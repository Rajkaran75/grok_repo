#!/usr/bin/env bash
# AAOS Security Lab: full test run. Self-contained: installs its pinned Node dependencies and the Playwright browser if missing.
# Usage: tests/run_all.sh [BASE_URL]
#   BASE_URL defaults to a local server: if http://127.0.0.1:8781/aaos_security/ does not serve this course, the script
#   starts `python3 -m http.server` on a free port in the PARENT folder of aaos_security and uses that.
#   A BASE_URL you pass must already serve the course (checked before the browser suites run).
# The run does not modify the tree: generated files (data/, tools/glossary.py, RESEARCH.md) are only compared with a fresh
# build and reported as stale. Set REBUILD=1 to regenerate them first.
# Needs: python3 with `cryptography` (native exercise checks), node >= 18 and npm (first run downloads ~150 MB of Chromium).
set -u
HERE=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$HERE/.." && pwd)
USER_BASE=${1:-}
BASE=${USER_BASE:-http://127.0.0.1:8781/aaos_security/}
cd "$ROOT"
declare -a NAMES RESULTS; FAILS=0; SERVER_PID=""
run() { # name, command...
  local name=$1; shift; echo; echo "=== $name: $*"
  local log; log=$(mktemp); "$@" 2>&1 | tee "$log"; local rc=${PIPESTATUS[0]}
  local last; last=$(grep -v '^\s*$' "$log" | tail -1 | cut -c1-110); rm -f "$log"
  NAMES+=("$name"); if [ "$rc" = 0 ]; then RESULTS+=("PASS  $last"); else RESULTS+=("FAIL  (exit $rc) $last"); FAILS=$((FAILS+1)); fi
}
cleanup() { [ -n "$SERVER_PID" ] && kill "$SERVER_PID" 2>/dev/null; }
trap cleanup EXIT

if [ "${REBUILD:-0}" = 1 ]; then
  run build      bash -c 'python3 tools/gen_glossary.py && python3 tools/build.py && python3 tools/gen_research.py'
else
  run build      bash -c 'AL_CHECK=1 python3 tools/gen_glossary.py >/dev/null && AL_CHECK=1 python3 tools/build.py && AL_CHECK=1 python3 tools/gen_research.py'
fi
run privacy      python3 tests/check_privacy.py
run questions    python3 tests/check_questions.py
run glossary     python3 tests/check_glossary.py data/course.json
run exercises    python3 tests/check_exercises.py
run content      python3 tests/check_content.py

# --- Node dependencies (pinned in tests/package.json + package-lock.json) and the Playwright browser
deps_ok=1
if [ ! -d "$HERE/node_modules/playwright" ] || [ "$HERE/package-lock.json" -nt "$HERE/node_modules/.package-lock.json" ]; then
  echo; echo "=== installing Node test dependencies (npm ci)"
  (cd "$HERE" && npm ci --no-audit --no-fund) || deps_ok=0
fi
if [ "$deps_ok" = 1 ] && ! (cd "$HERE" && node -e "const fs=require('fs');const {chromium}=require('playwright');process.exit(fs.existsSync(chromium.executablePath())?0:1)"); then
  echo; echo "=== installing the Playwright Chromium build"
  (cd "$HERE" && npx playwright install chromium) || deps_ok=0
fi
[ "$deps_ok" = 1 ] || { NAMES+=("node_deps"); RESULTS+=("FAIL  npm ci or playwright install failed"); FAILS=$((FAILS+1)); }

# --- a server that really serves this course
serves() { curl -sf -m 5 "${1}index.html" 2>/dev/null | grep -q '<title>AAOS Security Lab'; }
if ! serves "$BASE"; then
  if [ -n "$USER_BASE" ]; then
    echo "ERROR: $BASE does not serve the AAOS Security Lab (no response, or another site/listener on that port)."; exit 2
  fi
  PORT=$(python3 -c 'import socket;s=socket.socket();s.bind(("127.0.0.1",0));print(s.getsockname()[1]);s.close()')
  BASE="http://127.0.0.1:$PORT/$(basename "$ROOT")/"
  echo; echo "=== starting python3 -m http.server $PORT in $(dirname "$ROOT") -> $BASE"
  (cd "$(dirname "$ROOT")" && exec python3 -m http.server "$PORT" --bind 127.0.0.1 >/dev/null 2>&1) & SERVER_PID=$!
  for _ in $(seq 1 50); do serves "$BASE" && break; sleep 0.2; done
  serves "$BASE" || { echo "ERROR: could not start a local server"; exit 2; }
fi
export BASE
cd "$HERE"
run smoke          node smoke.mjs "$BASE"
run field_guide    node field_guide.mjs "$BASE"
run widgets_logic  node widgets_logic.mjs
run widgets_ui     node widgets_ui.mjs "$BASE"
run structure      node structure.mjs "$BASE"
run ux             node ux.mjs "$BASE"
run a11y           node a11y.mjs "$BASE"
run python_cells   node python_cells.mjs "$BASE"
TXT=$(mktemp --suffix=.json)
run rendered_glossary bash -c "node dump_text.mjs '$TXT' '$BASE' && python3 '$HERE/check_glossary.py' '$ROOT/data/course.json' --rendered '$TXT'"
rm -f "$TXT"

echo; echo "================ SUMMARY ($BASE) ================"
for i in "${!NAMES[@]}"; do printf '%-18s %s\n' "${NAMES[$i]}" "${RESULTS[$i]}"; done
echo "${#NAMES[@]} suites, $FAILS failing"
exit $([ "$FAILS" = 0 ] && echo 0 || echo 1)
