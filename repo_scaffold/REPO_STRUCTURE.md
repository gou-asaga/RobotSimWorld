# REPO_STRUCTURE.md

```text
edge_autonomy_simulator/
├─ AGENTS.md
├─ README.md
├─ LICENSE
├─ docs/
│  ├─ SYSTEM_SPEC.md
│  ├─ ARCHITECTURE.md
│  └─ WORLD_IMPORTER_SPEC.md
├─ tasks/
│  └─ IMPLEMENTATION_PLAN.yaml
├─ configs/
│  ├─ bridge_example.yaml
│  └─ scenario_example.yaml
├─ prompts/
│  └─ CODEX_PROMPTS.md
├─ docker/
│  ├─ Dockerfile.sim
│  ├─ Dockerfile.jetson
│  ├─ docker-compose.sil.yaml
│  └─ docker-compose.hil.yaml
├─ ros2_ws/
│  └─ src/
│     ├─ robot_description/
│     ├─ robot_gazebo/
│     ├─ robot_bringup/
│     ├─ sim_bridge_config/
│     ├─ world_importer/
│     ├─ scenario_runner/
│     ├─ fault_injector/
│     ├─ metrics_logger/
│     ├─ safety_monitor/
│     └─ report_generator/
├─ worlds/
│  ├─ standard/
│  ├─ imported/
│  └─ generated/
├─ maps/
│  ├─ occupancy/
│  ├─ semantic/
│  └─ costmap_filters/
├─ bags/
├─ reports/
├─ scripts/
│  ├─ build.sh
│  ├─ run_sil.sh
│  ├─ run_hil_sim_host.sh
│  ├─ run_hil_jetson.sh
│  ├─ import_world.sh
│  └─ run_scenario.sh
└─ tests/
   ├─ unit/
   ├─ integration/
   └─ scenario/
```
