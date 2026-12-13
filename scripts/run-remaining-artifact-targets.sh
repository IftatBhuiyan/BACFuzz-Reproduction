#!/usr/bin/env bash

set -uo pipefail

PROJECT_ROOT="${PROJECT_ROOT:-/srv/bacfuzz/BACFuzz-Project}"
UPSTREAM_ROOT="$PROJECT_ROOT/.upstream/BACFuzz"
FUZZER_DIR="$UPSTREAM_ROOT/bacfuzz/fuzzer"
WUT_ROOT="$UPSTREAM_ROOT/WUT"
PYTHON="$PROJECT_ROOT/.local/venv/bin/python"
RUN_ROOT="${RUN_ROOT:-/srv/bacfuzz/runs}"
TARGET_WAIT_ATTEMPTS="${TARGET_WAIT_ATTEMPTS:-60}"

declare -a TARGETS=(
  CVE_2023_43663
  CVE_2023_46449
  CVE_2024_3139
  CVE_2024_40480
  CVE_2024_55232
  CVE_2024_7658
)

if [[ -n "${TARGETS_OVERRIDE:-}" ]]; then
  read -r -a TARGETS <<< "$TARGETS_OVERRIDE"
fi

declare -A TARGET_URLS=(
  [CVE_2023_43663]="http://localhost:8088/"
  [CVE_2023_46449]="http://localhost:8088/ample"
  [CVE_2024_3139]="http://localhost:8088/lms"
  [CVE_2024_40480]="http://localhost:8088/"
  [CVE_2024_55232]="http://localhost:8088/"
  [CVE_2024_7658]="http://localhost:8088/"
)

declare -A TARGET_ROLES=(
  [CVE_2023_43663]="Admin Logistician Translator Salesman Customer Anonymous"
  [CVE_2023_46449]="Admin Staff Anonymous"
  [CVE_2024_3139]="Admin Staff Anonymous"
  [CVE_2024_40480]="Admin User Anonymous"
  [CVE_2024_55232]="Admin User Anonymous"
  [CVE_2024_7658]="Admin Manager Uploader Client Anonymous"
)

umask 0002
campaign_stamp="$(date -u +%Y%m%dT%H%M%SZ)"
campaign_dir="$RUN_ROOT/remaining-cves-$campaign_stamp"
mkdir -p "$campaign_dir"
printf '%s\n' "$campaign_dir" > "$RUN_ROOT/current-remaining-campaign.txt"
exec > >(tee -a "$campaign_dir/campaign.log") 2>&1

restored=0
active_target=""

record_status() {
  local target="$1"
  local stage="$2"
  local status="$3"
  printf '%s\t%s\t%s\t%s\n' \
    "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$target" "$stage" "$status" \
    | tee -a "$campaign_dir/status.tsv"
}

wait_for_target() {
  local url="$1"
  local code=""
  local attempt
  for attempt in $(seq 1 "$TARGET_WAIT_ATTEMPTS"); do
    code="$(curl -sS -o /dev/null -w '%{http_code}' --max-time 3 "$url" 2>/dev/null || true)"
    if [[ "$code" == 200 || "$code" == 301 || "$code" == 302 ]]; then
      printf '%s\n' "$code"
      return 0
    fi
    sleep 2
  done
  printf '%s\n' "${code:-000}"
  return 1
}

stop_target() {
  local target="$1"
  [[ -d "$WUT_ROOT/$target" ]] || return 0
  (cd "$WUT_ROOT/$target" && sudo docker compose down) || true
}

restore_primary_target() {
  [[ "$restored" == 1 ]] && return 0
  restored=1
  [[ -n "$active_target" ]] && stop_target "$active_target"
  local target="CVE_2025_0802"
  local url="http://localhost:8088/"
  if [[ ! -d "$WUT_ROOT/$target" ]]; then
    record_status "$target" restore missing_target_directory
    return 0
  fi
  if ! (cd "$WUT_ROOT/$target" && sudo docker compose up --detach --force-recreate --no-build); then
    record_status "$target" restore compose_failed
    return 0
  fi
  local code
  if code="$(wait_for_target "$url")"; then
    record_status "$target" restore "http_$code"
  else
    record_status "$target" restore "http_${code:-000}"
  fi
}

trap restore_primary_target EXIT
trap 'restore_primary_target; exit 130' INT TERM

run_target() {
  local target="$1"
  local url="${TARGET_URLS[$target]}"
  local roles_text="${TARGET_ROLES[$target]}"
  local -a roles
  read -r -a roles <<< "$roles_text"

  local run_stamp
  run_stamp="$(date -u +%Y%m%dT%H%M%SZ)"
  local run_dir="$RUN_ROOT/$target-$run_stamp"
  mkdir -p "$run_dir"
  printf '%s\n' "$target" > "$run_dir/target.txt"
  printf '%s\n' "$url" > "$run_dir/target-url.txt"
  printf '%s\n' "$roles_text" > "$run_dir/roles.txt"
  record_status "$target" campaign starting

  if [[ ! -d "$WUT_ROOT/$target" ]]; then
    record_status "$target" target missing_directory
    return 0
  fi

  active_target="$target"
  local build_status
  (
    cd "$WUT_ROOT/$target"
    sudo docker compose up --detach --force-recreate
  ) > "$run_dir/target-build.log" 2>&1
  build_status=$?
  printf '%s\n' "$build_status" > "$run_dir/target-build-exit.txt"
  if [[ "$build_status" -ne 0 ]]; then
    record_status "$target" target "build_failed_$build_status"
    stop_target "$target"
    active_target=""
    return 0
  fi

  local code
  if ! code="$(wait_for_target "$url")"; then
    printf '%s\n' "${code:-000}" > "$run_dir/target-http.txt"
    (cd "$WUT_ROOT/$target" && sudo docker compose ps --all) > "$run_dir/target-ps.txt" 2>&1 || true
    (cd "$WUT_ROOT/$target" && sudo docker compose logs --tail=200) > "$run_dir/target-runtime.log" 2>&1 || true
    record_status "$target" target "not_ready_${code:-000}"
    stop_target "$target"
    active_target=""
    return 0
  fi
  printf '%s\n' "$code" > "$run_dir/target-http.txt"
  record_status "$target" target "ready_$code"

  local surface="$UPSTREAM_ROOT/bacfuzz/attack_surface/$target"
  if [[ -d "$surface" ]]; then
    mv "$surface" "$run_dir/preexisting-surface"
  fi

  date -u +%Y-%m-%dT%H:%M:%SZ > "$run_dir/driver-start-utc.txt"
  (
    cd "$FUZZER_DIR"
    timeout --signal=TERM --kill-after=30s 8m \
      xvfb-run -a "$PYTHON" -u fuzzer.py \
      --hour 0 --minute 5 --url "$url" --name "$target" \
      --only-driver y --roles "${roles[@]}"
  ) > "$run_dir/driver.log" 2>&1
  local driver_status=$?
  printf '%s\n' "$driver_status" > "$run_dir/driver-exit.txt"
  date -u +%Y-%m-%dT%H:%M:%SZ > "$run_dir/driver-end-utc.txt"

  {
    printf 'total_files='
    find "$surface" -type f 2>/dev/null | wc -l
    local role
    for role in "${roles[@]}"; do
      printf '%s=' "$role"
      find "$surface/$role" -type f 2>/dev/null | wc -l
    done
    printf 'authentication_errors='
    grep -c AuthenticationError "$run_dir/driver.log" || true
  } > "$run_dir/corpus-counts.txt"

  if [[ "$driver_status" -ne 0 ]]; then
    record_status "$target" driver "failed_$driver_status"
    stop_target "$target"
    active_target=""
    return 0
  fi
  record_status "$target" driver complete

  (
    cd "$WUT_ROOT/$target"
    sudo docker compose up --detach --force-recreate --no-build
  ) > "$run_dir/checker-reset.log" 2>&1
  local reset_status=$?
  if [[ "$reset_status" -ne 0 ]]; then
    record_status "$target" checker "reset_failed_$reset_status"
    stop_target "$target"
    active_target=""
    return 0
  fi
  if ! code="$(wait_for_target "$url")"; then
    record_status "$target" checker "reset_not_ready_${code:-000}"
    stop_target "$target"
    active_target=""
    return 0
  fi
  printf '%s\n' "$code" > "$run_dir/checker-reset-http.txt"

  date -u +%Y-%m-%dT%H:%M:%SZ > "$run_dir/checker-start-utc.txt"
  (
    cd "$FUZZER_DIR"
    timeout --signal=TERM --kill-after=30s 8m \
      xvfb-run -a "$PYTHON" -u fuzzer.py \
      --hour 0 --minute 5 --url "$url" --name "$target" \
      --only-checker y --roles "${roles[@]}"
  ) > "$run_dir/checker.log" 2>&1
  local checker_status=$?
  printf '%s\n' "$checker_status" > "$run_dir/checker-exit.txt"
  date -u +%Y-%m-%dT%H:%M:%SZ > "$run_dir/checker-end-utc.txt"
  printf '%s\n' "$(wc -l < "$run_dir/checker.log")" > "$run_dir/checker-log-lines.txt"
  printf '%s\n' "$(grep -c Traceback "$run_dir/checker.log" || true)" > "$run_dir/checker-tracebacks.txt"

  local recap
  while IFS= read -r recap; do
    cp "$recap" "$run_dir/"
  done < <(find "$UPSTREAM_ROOT/bacfuzz/final_result" -maxdepth 1 -type f \
    -newer "$run_dir/checker-start-utc.txt" -name "FR-$target-*" -print)

  recap="$(find "$run_dir" -maxdepth 1 -type f -name "FR-$target-*" -print -quit)"
  if [[ -n "$recap" ]]; then
    "$PYTHON" "$PROJECT_ROOT/scripts/summarize-checker-results.py" \
      "$recap" --output "$run_dir/summary.json" || true
  fi

  if [[ "$checker_status" -eq 0 ]]; then
    record_status "$target" checker complete
  else
    record_status "$target" checker "failed_$checker_status"
  fi

  chmod -R g+rwX "$run_dir" || true
  stop_target "$target"
  active_target=""
}

record_status campaign batch starting
stop_target CVE_2025_0802

for target in "${TARGETS[@]}"; do
  run_target "$target"
done

record_status campaign batch complete
restore_primary_target

