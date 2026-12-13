#!/usr/bin/env bash

set -uo pipefail

PROJECT_ROOT="${PROJECT_ROOT:-/srv/bacfuzz/BACFuzz-Project}"
UPSTREAM_ROOT="$PROJECT_ROOT/.upstream/BACFuzz"
FUZZER_DIR="$UPSTREAM_ROOT/bacfuzz/fuzzer"
WUT_ROOT="$UPSTREAM_ROOT/WUT"
PYTHON="$PROJECT_ROOT/.local/venv/bin/python"
RUN_ROOT="${RUN_ROOT:-/srv/bacfuzz/runs}"
TARGET_WAIT_ATTEMPTS="${TARGET_WAIT_ATTEMPTS:-180}"

declare -a TARGETS=(
  CVE_2023_43663 CVE_2023_46449 CVE_2024_3139 CVE_2024_40480
  CVE_2024_55232 CVE_2024_7658 CVE_2024_9082 CVE_2025_0802
  CVE_2025_0843 CVE_2025_3537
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
  [CVE_2024_9082]="http://localhost:8088/oews"
  [CVE_2025_0802]="http://localhost:8088/"
  [CVE_2025_0843]="http://localhost:8088/login.php"
  [CVE_2025_3537]="http://localhost:8088/"
)

declare -A TARGET_ROLES=(
  [CVE_2023_43663]="Admin Logistician Translator Salesman Customer Anonymous"
  [CVE_2023_46449]="Admin Staff Anonymous"
  [CVE_2024_3139]="Admin Staff Anonymous"
  [CVE_2024_40480]="Admin User Anonymous"
  [CVE_2024_55232]="Admin User Anonymous"
  [CVE_2024_7658]="Admin Manager Uploader Client Anonymous"
  [CVE_2024_9082]="Admin Staff Anonymous"
  [CVE_2025_0802]="Admin LeaveManager Salary BorrowManager Anonymous"
  [CVE_2025_0843]="Admin User Anonymous"
  [CVE_2025_3537]="Admin Employee Anonymous"
)

umask 0002
stamp="$(date -u +%Y%m%dT%H%M%SZ)"
campaign_dir="$RUN_ROOT/deepseek-checkers-$stamp"
mkdir -p "$campaign_dir"
printf '%s\n' "$campaign_dir" > "$RUN_ROOT/current-deepseek-checkers.txt"
exec > >(tee -a "$campaign_dir/campaign.log") 2>&1

active_target=""
restored=0

status() {
  printf '%s\t%s\t%s\t%s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$1" "$2" "$3" \
    | tee -a "$campaign_dir/status.tsv"
}

wait_for_target() {
  local url="$1" code="" attempt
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
  [[ -d "$WUT_ROOT/$1" ]] || return 0
  (cd "$WUT_ROOT/$1" && sudo docker compose down) || true
}

restore_primary() {
  [[ "$restored" == 1 ]] && return 0
  restored=1
  [[ -n "$active_target" ]] && stop_target "$active_target"
  if (cd "$WUT_ROOT/CVE_2025_0802" && sudo docker compose up --detach --force-recreate --no-build); then
    local code
    if code="$(wait_for_target http://localhost:8088/)"; then
      status CVE_2025_0802 restore "http_$code"
    else
      status CVE_2025_0802 restore "http_${code:-000}"
    fi
  else
    status CVE_2025_0802 restore compose_failed
  fi
}

trap restore_primary EXIT
trap 'restore_primary; exit 130' INT TERM

status campaign batch starting
stop_target CVE_2025_0802

for target in "${TARGETS[@]}"; do
  url="${TARGET_URLS[$target]}"
  read -r -a roles <<< "${TARGET_ROLES[$target]}"
  run_dir="$RUN_ROOT/${target}-deepseek-$(date -u +%Y%m%dT%H%M%SZ)"
  mkdir -p "$run_dir"
  status "$target" campaign starting
  active_target="$target"

  (cd "$WUT_ROOT/$target" && sudo docker compose up --detach --force-recreate) \
    > "$run_dir/target-build.log" 2>&1
  build_status=$?
  printf '%s\n' "$build_status" > "$run_dir/target-build-exit.txt"
  if [[ "$build_status" -ne 0 ]]; then
    status "$target" target "build_failed_$build_status"
    stop_target "$target"
    active_target=""
    continue
  fi

  if ! code="$(wait_for_target "$url")"; then
    status "$target" target "not_ready_${code:-000}"
    (cd "$WUT_ROOT/$target" && sudo docker compose logs --tail=200) \
      > "$run_dir/target-runtime.log" 2>&1 || true
    stop_target "$target"
    active_target=""
    continue
  fi
  printf '%s\n' "$code" > "$run_dir/target-http.txt"
  status "$target" target "ready_$code"

  date -u +%Y-%m-%dT%H:%M:%SZ > "$run_dir/checker-start-utc.txt"
  (
    cd "$FUZZER_DIR"
    timeout --signal=TERM --kill-after=30s 8m \
      xvfb-run -a "$PYTHON" -u fuzzer.py \
      --hour 0 --minute 5 --url "$url" --name "$target" \
      --only-checker y --roles "${roles[@]}"
  ) > "$run_dir/checker.log" 2>&1
  checker_status=$?
  printf '%s\n' "$checker_status" > "$run_dir/checker-exit.txt"
  date -u +%Y-%m-%dT%H:%M:%SZ > "$run_dir/checker-end-utc.txt"
  wc -l < "$run_dir/checker.log" > "$run_dir/checker-log-lines.txt"
  grep -c Traceback "$run_dir/checker.log" > "$run_dir/checker-tracebacks.txt" || true

  while IFS= read -r recap; do
    cp "$recap" "$run_dir/"
  done < <(find "$UPSTREAM_ROOT/bacfuzz/final_result" -maxdepth 1 -type f \
    -newer "$run_dir/checker-start-utc.txt" -name "FR-$target-*" -print)
  recap="$(find "$run_dir" -maxdepth 1 -type f -name "FR-$target-*" -print -quit)"
  if [[ -n "$recap" ]]; then
    "$PYTHON" "$PROJECT_ROOT/scripts/summarize-checker-results.py" \
      "$recap" --output "$run_dir/summary.json" || true
  fi
  chmod -R g+rwX "$run_dir" || true

  if [[ "$checker_status" -eq 0 ]]; then
    status "$target" checker complete
  else
    status "$target" checker "failed_$checker_status"
  fi
  stop_target "$target"
  active_target=""
done

status campaign batch complete
restore_primary

