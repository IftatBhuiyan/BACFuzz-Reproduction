# Run a fresh bounded BACFuzz checker experiment

This procedure uses the shared December runner, a clean instance of the supplied `CVE_2025_0802` target, and the preserved 310-request MainDriver corpus. It does not require a model API key because it runs ActiveChecker from the saved corpus.

## Open the runner

1. Sign in to [BACFuzz JupyterHub](https://dev-bacfuzz.xdc.sphere-testbed.net/jupyter/).
2. Click **Start My Server**.
3. Select **vm: runner**, then start the server.
4. Open a terminal in JupyterLab.

The shared workspace is:

```text
/srv/bacfuzz/BACFuzz-Project
```

The three project members have read and write access. Each person uses their own SPHERE account and sudo password.

## Verify the prepared environment

```bash
cd /srv/bacfuzz/BACFuzz-Project

.local/venv/bin/python -V
curl -sS -o /dev/null -w 'target HTTP %{http_code}\n' http://127.0.0.1:8088/

cd .upstream/BACFuzz/WUT/CVE_2025_0802
sudo docker compose ps
```

Expected results are Python 3.11, target HTTP 200, and running `db`, `web`, and `phpmyadmin` containers.

## Reset the disposable target

ActiveChecker changes the fixture database. Recreate the containers before every experiment so each run begins from the supplied seed:

```bash
cd /srv/bacfuzz/BACFuzz-Project/.upstream/BACFuzz/WUT/CVE_2025_0802

sudo docker compose up --detach --force-recreate --no-build

for attempt in $(seq 1 30); do
  status=$(curl -sS -o /dev/null -w '%{http_code}' \
    --max-time 3 http://127.0.0.1:8088/ 2>/dev/null || true)
  [ "$status" = 200 ] && break
  sleep 2
done

echo "target HTTP $status"
```

Do not start the checker unless this prints `target HTTP 200`.

## Run the five-minute checker

```bash
umask 0002
run_stamp=$(date -u +%Y%m%dT%H%M%SZ)
run_dir="/srv/bacfuzz/runs/checker-$run_stamp"
mkdir -p "$run_dir"

cd /srv/bacfuzz/BACFuzz-Project/.upstream/BACFuzz/bacfuzz/fuzzer
date -u +%Y-%m-%dT%H:%M:%SZ > "$run_dir/start-utc.txt"

timeout --signal=TERM --kill-after=30s 10m \
  xvfb-run -a \
  /srv/bacfuzz/BACFuzz-Project/.local/venv/bin/python -u \
  fuzzer.py --config group-driver-smoke.yaml --only-checker y \
  > "$run_dir/checker.log" 2>&1

run_status=$?
echo "$run_status" > "$run_dir/exit-status.txt"
date -u +%Y-%m-%dT%H:%M:%SZ > "$run_dir/end-utc.txt"

find ../final_result -maxdepth 1 -type f \
  -newer "$run_dir/start-utc.txt" -exec cp {} "$run_dir/" \;

echo "checker exit $run_status"
find "$run_dir" -maxdepth 1 -type f -printf '%f\n' | sort
```

The normal bounded result is exit `0`, a private `checker.log`, and at least one `FR-CVE_2025_0802-*.txt` recap file.

## Create a reviewed summary

Pass the new recap through the allowlist-based sanitizer before sharing it:

```bash
recap=$(find "$run_dir" -maxdepth 1 -name 'FR-CVE_2025_0802-*.txt' \
  -print -quit)

/srv/bacfuzz/BACFuzz-Project/.local/venv/bin/python \
  /srv/bacfuzz/BACFuzz-Project/scripts/summarize-checker-results.py \
  "$recap" --output "$run_dir/summary.json"
```

Raw logs, recap files, login states, request values, response bodies, cookies, and SQL values remain in `/srv/bacfuzz/runs/`. Share `summary.json` after reviewing it.

## Collecting a new corpus

The prepared checker uses the November corpus already restored under the upstream `attack_surface/CVE_2025_0802` directory. A new MainDriver collection is a separate experiment and requires the group's approved model-provider credential. Coordinate before replacing the shared corpus.
