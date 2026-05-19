#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
PYTHONPATH="ros2_ws/src/scenario_runner:ros2_ws/src/fault_injector:ros2_ws/src/metrics_logger:ros2_ws/src/safety_monitor:${PYTHONPATH:-}" \
python -m scenario_runner.simulation --scenario "${1:-configs/scenario_example.yaml}" --output "${2:-reports/latest}"

