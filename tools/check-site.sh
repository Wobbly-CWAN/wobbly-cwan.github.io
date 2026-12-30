#!/usr/bin/env bash
# Fails when _site/ is incomplete or holds something that mustn't be published. --local skips the GitHub lookup.
# --publish also fails on what must be settled first: open [... SESSION and [HOLD OWNER markers (holds.py),
# stand-in pictures, dead tiles.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -I -B -m unittest discover -q -s tools/site
exec python3 -I -B tools/check-site.py "$@"
