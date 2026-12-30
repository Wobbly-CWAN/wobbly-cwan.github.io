#!/usr/bin/env bash
# One build and its checks, as the Site workflow runs them. Arguments go to build-site.sh.
# Needs the catalog in $RUNNER_TEMP/meta, the pictures in $RUNNER_TEMP/media, and in the environment BASE_PATH (where the
# site sits on its host) and LOGS (a folder for build.log and check.log).
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p "$LOGS"

tools/build-site.sh "$@" 2>&1 | tee "$LOGS/build.log"
python3 -I -B tools/site/build.py --meta "$RUNNER_TEMP/meta" --media "$RUNNER_TEMP/media" \
  --manuals _manuals --out _site --base-path "$BASE_PATH/" 2>&1 | tee -a "$LOGS/build.log"
tools/check-site.sh --publish 2>&1 | tee "$LOGS/check.log"
# The script calls must come from the release, not from the copy kept here.
if grep -q '^warning: WobblyScript: script calls left out' "$LOGS/build.log"; then
  echo 'ERROR: the script calls come from the kept copy, not from the release' | tee -a "$LOGS/check.log"; exit 1
fi
