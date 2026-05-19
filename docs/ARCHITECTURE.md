# ARCHITECTURE.md

# アーキテクチャ設計

## 1. レイヤ構造

```text
Layer 1: Physics / World Layer
  ├─ Gazebo Sim
  ├─ Robot Model
  ├─ Sensor Model
  ├─ Actuator Model
  └─ Imported 3D World

Layer 2: Bridge / Interface Layer
  ├─ ros_gz_bridge
  ├─ ROS 2 topics
  ├─ TF
  ├─ QoS settings
  └─ HIL network

Layer 3: Autonomy Under Test Layer
  ├─ Jetson Orin
  ├─ Sensor Processing
  ├─ Localization
  ├─ SLAM
  ├─ Planner
  ├─ Controller
  └─ Safety Monitor

Layer 4: Verification Layer
  ├─ Scenario Runner
  ├─ Fault Injector
  ├─ Metrics Logger
  ├─ rosbag2
  └─ Report Generator
```

## 2. SIL構成

```text
Simulation PC
  ├─ Gazebo
  ├─ ros_gz_bridge
  ├─ robot_localization
  ├─ slam_toolbox
  ├─ Nav2
  ├─ Scenario Runner
  ├─ Fault Injector
  └─ Metrics Logger
```

## 3. HIL構成

```text
Simulation PC
  ├─ Gazebo
  ├─ ros_gz_bridge
  ├─ Virtual Sensors
  ├─ Virtual Actuators
  └─ Metrics Logger

Ethernet / ROS 2 DDS

Jetson Orin
  ├─ robot_localization
  ├─ slam_toolbox or localization
  ├─ Nav2 or custom planner
  ├─ controller
  ├─ safety_monitor
  └─ /cmd_vel publisher
```

## 4. パッケージ責務

### robot_description

- URDF/Xacroを管理する
- 実機とシミュレーション共通のリンク・ジョイント・センサ位置を定義する
- robot_state_publisherに渡すrobot_descriptionを生成する

### robot_gazebo

- Gazebo worldを管理する
- ロボットspawnを行う
- Gazebo pluginを管理する
- シミュレーション用launchを提供する

### sim_bridge_config

- ros_gz_bridgeのYAML設定を管理する
- SIL/HIL別のbridge設定を提供する

### robot_bringup

- robot_state_publisher
- robot_localization
- Nav2
- slam_toolbox
- RViz2
- bridge
- Gazebo spawn
をまとめて起動するlaunchを提供する。

### world_importer

- GLB / OBJ / STL / PLY / 3D Tiles / SuperSplat由来データを読み込む
- visual meshとcollision meshを生成する
- Gazebo model.sdf / world.sdfを出力する
- Nav2用occupancy mapを生成する

### scenario_runner

- YAMLで定義されたシナリオを読み込む
- ロボット初期位置、ゴール、障害物、異常注入を設定する
- 実行結果をmetrics_loggerへ渡す

### fault_injector

- センサ欠損
- センサノイズ増加
- 通信遅延
- TF異常
- Odometryスリップ
- CPU負荷
を注入する。

### metrics_logger

- ゴール到達率
- 衝突回数
- 経路長
- 自己位置推定誤差
- 遅延
- RTF
- CPU/GPU使用率
を記録する。

### report_generator

- metrics_loggerの結果をCSV/JSON/Markdown/HTMLに変換する
- 前回実験との比較結果を出力する

## 5. データフロー

```text
Gazebo Sensor
  ↓
ros_gz_bridge
  ↓
ROS 2 sensor topics
  ↓
Localization / SLAM / Nav2
  ↓
/cmd_vel
  ↓
ros_gz_bridge
  ↓
Gazebo Actuator
  ↓
Robot Motion
  ↓
Metrics Logger
```

## 6. World Importer データフロー

```text
3D input data
  ↓
input adapter
  ↓
coordinate converter
  ↓
preprocessor
  ↓
geometry extractor
  ↓
physics builder
  ↓
gazebo exporter
  ↓
navigation exporter
```
