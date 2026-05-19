# Current Implementation Status

このドキュメントは、現時点の `RobotSimWorld`、略称 `RSW` がどこまで実装済みかを整理したものです。

## 要約

現状は「ROS 2 / Gazebo向けエッジ自律移動シミュレータのMVP骨格」と「Windows上でも依存追加なしで動かせる簡易2D検証シミュレータ」が実装済みです。

実機相当のGazebo物理シミュレーション、ROS 2トピック通信、Nav2、slam_toolbox、robot_localizationの実稼働確認は、Windowsローカル環境では未検証です。これらはUbuntu 22.04 + ROS 2 Humble + Gazebo環境、またはDocker環境で検証する前提です。

## 実装済み

### 1. リポジトリ構造

設計書の想定構造に沿って、以下を配置済みです。

- `ros2_ws/src/robot_description`
- `ros2_ws/src/robot_gazebo`
- `ros2_ws/src/robot_bringup`
- `ros2_ws/src/sim_bridge_config`
- `ros2_ws/src/world_importer`
- `ros2_ws/src/scenario_runner`
- `ros2_ws/src/fault_injector`
- `ros2_ws/src/metrics_logger`
- `ros2_ws/src/safety_monitor`
- `ros2_ws/src/report_generator`
- `docker`
- `scripts`
- `tests`
- `reports`
- `worlds`

### 2. Windowsで動く簡易2Dシナリオシミュレータ

`scenario_runner` に、純Pythonで動く2Dシミュレータを実装済みです。

できること:

- `configs/scenario_example.yaml` を読み込む
- ロボット初期姿勢、ゴール、箱型障害物を解釈する
- 2D平面上で差動移動ロボット風の移動をシミュレートする
- 障害物を避けるための簡易ウェイポイントを生成する
- LiDAR dropout、LiDAR delay、network delay、odometry scale errorなどの障害設定を一部反映する
- ゴール到達、衝突回数、near miss、経路長、走行時間、最小障害物距離、RTF、drop message数、latencyを出力する
- `metrics.json`、`metrics.csv`、`trajectory.json` を生成する

確認済みのサンプル結果:

- `success_rate`: `1.0`
- `collision_count`: `0`
- `path_length`: 約 `8.83 m`
- `travel_time`: 約 `15.05 s`
- `min_obstacle_distance`: 約 `0.92 m`
- `latency_ms`: `50.0`

### 3. Metrics Logger

`metrics_logger` にメトリクス集計とJSON/CSV出力を実装済みです。

出力可能な主な指標:

- `success_rate`
- `collision_count`
- `near_miss_count`
- `path_length`
- `travel_time`
- `min_obstacle_distance`
- `localization_error_rmse`
- `heading_error`
- `control_smoothness`
- `real_time_factor`
- `dropped_messages`
- `latency_ms`

### 4. Fault Injector

`fault_injector` に簡易障害注入ロジックを実装済みです。

対応済み:

- LiDAR dropout rate
- LiDAR delay
- IMU gyro / accel biasの設定読み込み
- network delay
- odometry scale error

注意:

IMU biasは現状では設定として読み込まれますが、詳細なIMU物理モデルにはまだ反映していません。

### 5. Safety Monitor

`safety_monitor` に、障害物距離に基づく簡易安全判定を実装済みです。

対応済み:

- 衝突距離判定
- protective stop距離判定

### 6. Report Generator

`report_generator` に、`metrics.json` からMarkdownレポートを生成する機能を実装済みです。

生成物:

- `reports/latest/report.md`

### 7. World Importer MVP

`world_importer` に、Gazebo world bundleを生成する最小CLIを実装済みです。

対応済み入力形式:

- GLB
- OBJ
- STL
- PLY
- 3D TilesはCLI引数上は受け付けますが、実処理はまだ本格対応ではありません

生成物:

- `model.config`
- `model.sdf`
- `world.sdf`
- `meshes/visual.glb`
- `meshes/collision.stl`
- `maps/occupancy.pgm`
- `maps/occupancy.yaml`
- `metadata/import_config.json`
- `metadata/coordinate_transform.json`

注意:

現状のWorld ImporterはMVPです。trimesh/Open3Dによる本格メッシュ処理、実GLBのジオメトリ解析、mesh decimation、床・壁・障害物抽出は未実装です。

### 8. ROS 2パッケージ骨格

以下のROS 2パッケージ骨格を作成済みです。

- `robot_description`
- `robot_gazebo`
- `robot_bringup`
- `sim_bridge_config`
- `world_importer`
- `scenario_runner`
- `fault_injector`
- `metrics_logger`
- `safety_monitor`
- `report_generator`

Python系パッケージには `setup.py` と `package.xml` を配置済みです。

CMake系パッケージには `CMakeLists.txt` と `package.xml` を配置済みです。

### 9. ロボットモデル

`robot_description` に最小差動二輪ロボットのURDF/Xacroを実装済みです。

含まれる要素:

- `base_link`
- `wheel_left_link`
- `wheel_right_link`
- `lidar_link`
- `imu_link`
- `camera_link`
- Gazebo DiffDrive plugin設定

### 10. Gazebo world / launch骨格

`robot_gazebo` と `robot_bringup` に、Gazebo起動・spawn・bridge用launch骨格を配置済みです。

含まれるもの:

- `empty.world.sdf`
- `spawn_robot.launch.py`
- `run_sil.launch.py`
- `run_hil_sim_host.launch.py`
- `run_hil_jetson.launch.py`
- `bridge.sil.yaml`

## 動作確認済み

Windowsローカル環境で確認済み:

```powershell
python -m compileall -q ros2_ws\src tests
```

結果:

- 成功

サンプルシナリオ実行:

```powershell
$env:PYTHONPATH="ros2_ws/src/scenario_runner;ros2_ws/src/fault_injector;ros2_ws/src/metrics_logger;ros2_ws/src/safety_monitor"
python -m scenario_runner.simulation --scenario configs/scenario_example.yaml --output reports/latest
```

結果:

- 成功
- `reports/latest/metrics.json` 生成
- `reports/latest/metrics.csv` 生成
- `reports/latest/trajectory.json` 生成

World Importer実行:

```powershell
$env:PYTHONPATH="ros2_ws/src/world_importer"
python -m world_importer.import_world --input data\missing.glb --format glb --output worlds\generated\smoke --scale 1.0 --origin auto --generate-collision primitive --generate-nav-map
```

結果:

- 成功
- `worlds/generated/smoke` 以下にGazebo world bundleを生成

Report Generator実行:

```powershell
$env:PYTHONPATH="ros2_ws/src/report_generator"
python -m report_generator.generate_report --metrics reports\latest\metrics.json --output reports\latest\report.md
```

結果:

- 成功
- `reports/latest/report.md` 生成

## 未完了 / 未検証

### 1. ROS 2 / Gazebo実機能

未検証:

- `colcon build`
- Gazebo Harmonic / Gazebo Simでのworld起動
- robot spawn
- `/cmd_vel` によるGazebo上のロボット駆動
- `/scan`
- `/imu/data`
- `/odom`
- `/tf`
- `ros_gz_bridge` 実通信

理由:

現在の確認環境がWindowsであり、`colcon`、ROS 2 Humble、Gazeboがインストールされていないためです。

### 2. Nav2 / SLAM / Localization

未実装または未接続:

- `robot_localization` の実launch統合
- `slam_toolbox` の実launch統合
- Nav2 bringup
- RViz2設定
- map save
- goal pose送信による自律移動

### 3. rosbag2

未実装:

- rosbag2 recording launch
- replay mode
- bag保存先管理

### 4. 本格World Importer

未実装:

- trimesh/Open3D連携
- GLBメッシュ解析
- OBJ/STL/PLYの高精度解析
- collision mesh simplification
- primitive fitting
- floor/wall/obstacle extraction
- 3D Tiles crop
- SuperSplat / Gaussian Splat由来PLY処理

### 5. HIL

骨格のみ:

- Simulation PC側launch
- Jetson側launch
- Docker compose HIL雛形

未実装:

- DDS/QoS詳細設定
- Jetson performance monitor
- 実Jetson接続試験

## 現在の完成度

| 領域 | 状態 | 完成度目安 |
|---|---|---:|
| リポジトリ構造 | 実装済み | 90% |
| Windows簡易2Dシミュレータ | 実装済み | 70% |
| metrics_logger | 実装済み | 70% |
| fault_injector | 一部実装 | 45% |
| safety_monitor | 簡易実装 | 50% |
| report_generator | 簡易実装 | 60% |
| World Importer | MVP実装 | 35% |
| ROS 2 package骨格 | 実装済み | 75% |
| Gazebo起動構成 | 骨格実装 | 35% |
| Nav2 / SLAM / localization | 未接続 | 10% |
| rosbag2 | 未実装 | 0% |
| HIL | 骨格のみ | 10% |

## 次にやるべきこと

優先順:

1. Ubuntu 22.04 + ROS 2 Humble環境で `colcon build` を通す
2. `run_sil.launch.py` でGazebo起動、robot spawn、bridge起動を確認する
3. `/cmd_vel` でGazebo上のロボットが動くことを確認する
4. `/odom`、`/tf`、`/scan`、`/imu/data` をROS 2側で確認する
5. `robot_localization`、`slam_toolbox`、Nav2を順に接続する
6. rosbag2記録をlaunchに追加する
7. World Importerをtrimesh/Open3Dベースに拡張する
8. HIL用DDS/QoSとJetson側bringupを整備する
