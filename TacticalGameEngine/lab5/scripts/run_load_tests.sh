#!/usr/bin/env bash
# Reproducible load-test campaign for Tactical Game Engine (lab5).
set -u

LAB5_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ROOT_DIR="$(cd "$LAB5_DIR/.." && pwd)"
SERVER="$LAB5_DIR/build/session_server"
LOCUST="$LAB5_DIR/.venv/bin/locust"
PYTHON="$LAB5_DIR/.venv/bin/python"
RESULTS="$LAB5_DIR/results"

if [[ ! -x "$SERVER" ]]; then
  echo "session_server not found: $SERVER" >&2
  echo "run: $LAB5_DIR/scripts/build_session_server.sh" >&2
  exit 2
fi
if [[ ! -x "$LOCUST" ]]; then
  echo "locust not found: $LOCUST" >&2
  echo "run: python3 -m venv $LAB5_DIR/.venv && $LAB5_DIR/.venv/bin/pip install -r $LAB5_DIR/requirements.txt" >&2
  exit 2
fi

mkdir -p "$RESULTS"

run_stage() {
  local id="$1"
  local users="$2"
  local duration="$3"
  local pause_min="$4"
  local pause_max="$5"
  local map_w="$6"
  local map_h="$7"
  local units="$8"
  local items="$9"
  local world_units="${10}"

  local out="$RESULTS/$id"
  rm -rf "$out"
  mkdir -p "$out/sessions"

  echo "[stage] $id: users=$users duration=${duration}s pause=${pause_min}-${pause_max}s " \
       "map=${map_w}x${map_h} units=$units world=$world_units items=$items"

  # Export for both the sampler and Locust.  (Prefixing only the sampler would
  # silently leave Locust on its default profile.)
  export TGE_RUN_DIR="$out/sessions"
  export TGE_SESSION_SERVER="$SERVER"
  export TGE_MAP_W="$map_w"
  export TGE_MAP_H="$map_h"
  export TGE_UNITS="$units"
  export TGE_ITEMS="$items"
  export TGE_WORLD_UNITS="$world_units"
  export TGE_PAUSE_MIN="$pause_min"
  export TGE_PAUSE_MAX="$pause_max"
  export TGE_TIMEOUT=10

  "$PYTHON" "$LAB5_DIR/scripts/system_sampler.py" "$out/system.csv" &
  local sampler=$!

  (
    cd "$LAB5_DIR/loadtest" || exit 2
    "$LOCUST" \
      -f locustfile.py \
      --headless \
      -u "$users" \
      -r "$users" \
      -t "${duration}s" \
      --csv "$out/stats" \
      --only-summary \
      --loglevel WARNING
  ) >"$out/locust.log" 2>&1
  local locust_status=$?

  kill "$sampler" 2>/dev/null || true
  wait "$sampler" 2>/dev/null || true

  cat >"$out/stage.json" <<EOF
{
  "id": "$id",
  "users": $users,
  "duration_s": $duration,
  "pause_min_s": $pause_min,
  "pause_max_s": $pause_max,
  "map_w": $map_w,
  "map_h": $map_h,
  "units": $units,
  "world_units": $world_units,
  "items": $items,
  "locust_exit_code": $locust_status
}
EOF

  if [[ $locust_status -ne 0 ]]; then
    echo "[stage] $id finished with exit code $locust_status (see $out/locust.log)" >&2
  fi
}

# Baseline: one user, normal think time.  Reference latency for all operations.
run_stage baseline_1u 1 30 0.2 0.8 100 100 200 100 150

# Expected load: ten concurrent local sessions.
run_stage load_10u 10 45 0.2 0.8 100 100 200 100 150

# Stress: same workload, no think time; grow the number of sessions until
# latency/error criteria degrade.
run_stage stress_10u 10 25 0.0 0.02 100 100 200 100 150
run_stage stress_20u 20 25 0.0 0.02 100 100 200 100 150
run_stage stress_30u 30 25 0.0 0.02 100 100 200 100 150
run_stage stress_40u 40 25 0.0 0.02 100 100 200 100 150
run_stage stress_60u 60 25 0.0 0.02 100 100 200 100 150
run_stage stress_80u 80 25 0.0 0.02 100 100 200 100 150
run_stage stress_100u 100 25 0.0 0.02 100 100 200 100 150

# Recovery: the same baseline profile after the stress run.
run_stage recovery_1u 1 20 0.2 0.8 100 100 200 100 150

# NFR-PERF-03 probe: 500 units on a 100x100 map.
run_stage probe_500_1u 1 20 0.2 0.8 100 100 500 100 400
run_stage probe_500_10u 10 20 0.2 0.8 100 100 500 100 400

"$PYTHON" "$LAB5_DIR/scripts/plot_results.py"
echo "done: $RESULTS"
