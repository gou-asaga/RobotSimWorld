#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
PYTHONPATH="ros2_ws/src/world_importer:${PYTHONPATH:-}" python -m world_importer.import_world "$@"

