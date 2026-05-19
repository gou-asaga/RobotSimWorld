# RobotSimWorld

RobotSimWorld, abbreviated as RSW, is an edge autonomy simulation and validation
workspace for robot and ECU software.

Jetson OrinなどのECUに搭載する自律移動システムを、実機投入前にSIL/HILで検証するためのエッジベース物理シミュレータ。

## 目的

本プロジェクトは、実機ロボットに搭載する自律移動ソフトウェアを、Gazebo上の仮想物理環境で検証するための基盤を構築する。

Gazeboは検証対象ではなく、仮想物理環境・仮想センサ・仮想アクチュエータを提供するエンジンである。

## 最初のMVP

MVPでは以下を実現する。

1. Gazebo上に最小ロボットを配置する
2. 2D LiDAR、IMU、Odometry、TFをROS 2に流す
3. /cmd_velでGazebo上のロボットを動かす
4. slam_toolboxで地図作成する
5. Nav2でゴール自律移動する
6. rosbag2とmetrics_loggerで検証結果を保存する
7. GLB / PLYからGazebo worldを生成するWorld Importerの最小版を作る

## 全体構成

```text
Simulation PC
  ├─ Gazebo Sim
  ├─ ros_gz_bridge
  ├─ World Importer
  ├─ Scenario Runner
  ├─ Fault Injector
  ├─ Metrics Logger
  └─ Report Generator

Jetson Orin / ECU under test
  ├─ Sensor Processing
  ├─ robot_localization
  ├─ SLAM / Localization
  ├─ Nav2 / Custom Planner
  ├─ Controller
  └─ Safety Monitor
```

## Implemented MVP

This repository now contains a ROS 2 workspace skeleton plus a dependency-light
2D scenario simulator that can be executed on a plain Python environment.

Detailed documents:

- Current status: `docs/CURRENT_STATUS.md`
- Windows setup guide: `docs/WINDOWS_SETUP.md`

### Run the local simulator

PowerShell:

```powershell
$env:PYTHONPATH="ros2_ws/src/scenario_runner;ros2_ws/src/fault_injector;ros2_ws/src/metrics_logger;ros2_ws/src/safety_monitor"
python -m scenario_runner.simulation --scenario configs/scenario_example.yaml --output reports/latest
```

Outputs:

- `reports/latest/metrics.json`
- `reports/latest/metrics.csv`
- `reports/latest/trajectory.json`

### Generate a report

```powershell
$env:PYTHONPATH="ros2_ws/src/report_generator"
python -m report_generator.generate_report --metrics reports/latest/metrics.json --output reports/latest/report.md
```

### Generate a Gazebo world bundle

```powershell
$env:PYTHONPATH="ros2_ws/src/world_importer"
python -m world_importer.import_world --input data/office.glb --format glb --output worlds/generated/office --generate-collision primitive --generate-nav-map
```

### ROS 2 / Gazebo entry points

On Ubuntu 22.04 with ROS 2 Humble and Gazebo installed:

```bash
./scripts/build.sh
./scripts/run_sil.sh
```

## 実行モード

- SIL: Gazeboと自律移動スタックを同一PCで実行
- HIL: GazeboはSimulation PC、自律移動スタックはJetson Orinで実行
- Replay: rosbag2で記録したデータを再生して回帰検証

## 想定リポジトリ構成

```text
edge_autonomy_simulator/
├─ AGENTS.md
├─ README.md
├─ docs/
├─ tasks/
├─ configs/
├─ docker/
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
├─ maps/
├─ bags/
├─ reports/
└─ scripts/
```
