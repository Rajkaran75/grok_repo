#!/usr/bin/env bash
# Run every check. Usage: tests/run_all.sh [BASE_URL]
#   one-time setup:  cd tests && npm install && npx playwright install chromium
#   serve the app:   python3 -m http.server 8765 --bind 127.0.0.1   (from the repo root)
set -u
BASE=${1:-http://127.0.0.1:8765/}
ROOT=$(cd "$(dirname "$0")/.." && pwd); cd "$ROOT"
python3 tools/content.py && python3 tools/questions.py           # rebuild data + verify worked examples / answers with numpy
python3 tests/check_questions.py                                 # rationale completeness, duplicates, anchors, numeric answers
cd tests
BASE=$BASE node dump_text.mjs /tmp/linalg_lesson_text.json && python3 check_glossary.py /tmp/linalg_lesson_text.json
status=0
for t in smoke python_cells widgets_math structure ux; do echo "=== $t"; node $t.mjs "$BASE" || status=1; done
exit $status
# Retrigger Pages deploy 2026-12-02 (no functional change; deploy runs 9-10 failed).
