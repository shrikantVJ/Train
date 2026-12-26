#!/bin/sh
# Checks new researched trains and lists them: tools/data/publish_routes.sh 12302,12622,...
# Trainset patch, map timetable, then coverage and the data tests with the numbers in detailed.json (without it both would look at the generated route); on any failure the list goes back to what it was.
cd "$(dirname "$0")/../.." || exit 1
python3 tools/data/patch_trainsets.py > /tmp/khidki-ts.log || exit 1
python3 tools/data/patch_detailed.py > /tmp/khidki-pd.log || { tail -5 /tmp/khidki-pd.log; exit 1; }
grep -v "^train, departs" /tmp/khidki-pd.log
cp public/data/detailed.json /tmp/khidki-detailed.bak; back() { cp /tmp/khidki-detailed.bak public/data/detailed.json; echo 'NOT listed'; exit 1; }
python3 - "$1" <<'P'
import json, sys
p = 'public/data/detailed.json'; r = json.load(open(p))['routes']; r += [n for n in sys.argv[1].split(',') if n and n not in r]; json.dump({'routes': r}, open(p, 'w')); print(len(r), 'trains listed')
P
node tools/data/coverage.mjs --out /tmp/khidki-cov.json --only "$1" || back
npx vitest run tests/data > /tmp/khidki-vt.log 2>&1 || { grep -E "Error|FAIL|expected" /tmp/khidki-vt.log | head -20; back; }
tail -5 /tmp/khidki-vt.log
