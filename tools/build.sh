#!/usr/bin/env bash
# Hosted build into dist, models stored gzipped.
set -e; cd "$(dirname "$0")/.."; npx tsc --noEmit; npx vite build 2>&1 | tail -1; node tools/site.mjs --gz dist; touch dist/.nojekyll; node tools/version.mjs dist; du -sh dist | cut -f1
