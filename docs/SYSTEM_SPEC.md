# SYSTEM_SPEC.md

# 自律移動ECU検証用エッジベース物理シミュレータ 仕様書

## 1. システム概要

本システムは、NVIDIA Jetson Orinなどの制御用ECUに組み込む自律移動システムを、実機投入前に物理シミュレーション環境で検証するためのエッジベースシミュレータである。

中核には Gazebo Sim を用いる。ただし、Gazeboは完成品として使うのではなく、物理環境、センサ、ロボットダイナミクス、アクチュエータ応答を再現するOSSシミュレーションエンジンとして使う。

検証対象は次の自律移動スタックである。

```text
Jetson / ECU上の自律移動ソフトウェア
  ├─ センサ入力処理
  ├─ 自己位置推定
  ├─ SLAM / 地図利用
  ├─ 経路計画
  ├─ 障害物回避
  ├─ 速度制御
  ├─ 安全監視
  └─ 実機制御インターフェース
```

Gazebo側は次を提供する。

```text
Gazebo
  ├─ 仮想物理環境
  ├─ ロボットモデル
  ├─ LiDAR / IMU / Camera / GPSなどの仮想センサ
  ├─ 床・壁・障害物・坂・段差
  ├─ 接触・摩擦・慣性
  └─ /cmd_vel等に対する仮想ロボット応答
```

## 2. 目標

### 2.1 初期目標

- Gazebo上の仮想環境でロボットを動かす
- ROS 2トピックとして仮想LiDAR、IMU、Odometry、TFを配信する
- /cmd_velでロボットを制御する
- slam_toolboxで地図作成する
- Nav2でゴール自律移動する
- rosbag2で記録・再生できる
- 評価指標をCSVまたはJSONで出力する
- GLB / PLY / OBJ / STLをGazebo worldに変換できる

### 2.2 中期目標

- Jetson OrinとSimulation PCを接続したHIL検証を実現する
- 3D TilesをGazebo worldへ変換する
- SuperSplat / Gaussian Splatから出力したPLYをGazebo worldに変換する
- センサノイズ、遅延、欠損、通信遅延を注入できる
- シナリオをYAMLで自動実行できる

### 2.3 長期目標

- 水上ロボット、船舶、自律航行システムの検証に拡張する
- 簡易的な風、流れ、波、抵抗モデルを実装する
- 必要に応じてProject Chronoなどの高忠実度物理基盤との連携を検討する

## 3. 実行モード

### 3.1 SIL

Software-in-the-Loop。Simulation PC上でGazeboと自律移動スタックを同時に実行する。

用途:
- 開発初期検証
- Nav2パラメータ調整
- SLAM検証
- シナリオ回帰試験

### 3.2 HIL

Hardware-in-the-Loop。GazeboはSimulation PC、自律移動スタックはJetson Orin上で実行する。

用途:
- Jetson上のCPU/GPU負荷検証
- DDS通信遅延検証
- 実機と同じDockerイメージの検証
- 実機投入前の統合検証

### 3.3 Replay

rosbag2で記録したセンサデータを再生し、自律移動ソフトの動作を再検証する。

## 4. 採用技術

| 分野 | 採用技術 | 目的 |
|---|---|---|
| Simulator | Gazebo Sim / Gazebo Harmonic | 物理・センサ・環境再現 |
| Middleware | ROS 2 Humble | 実機・シミュレータ共通通信 |
| Bridge | ros_gz_bridge | Gazebo TransportとROS 2の接続 |
| Robot model | URDF/Xacro + SDF | 実機/シミュレータ共通モデル |
| Control IF | ros2_control | 実機/シミュレータ駆動系抽象化 |
| Localization | robot_localization | IMU/Odometry/GPS融合 |
| SLAM | slam_toolbox | 2D LiDAR SLAM |
| Navigation | Nav2 | 経路計画・障害物回避 |
| Logging | rosbag2 | 記録・再生 |
| 3D processing | Open3D / trimesh | 点群・メッシュ処理 |
| 3D Tiles | Cesium 3D Tiles Tools | 3D Tiles変換 |
| Splat input | SuperSplat export | Gaussian Splat由来のPLY入力 |

## 5. トピック仕様

### 5.1 Gazebo to ROS 2

| Topic | Type | 内容 |
|---|---|---|
| /clock | rosgraph_msgs/msg/Clock | シミュレーション時刻 |
| /scan | sensor_msgs/msg/LaserScan | 2D LiDAR |
| /points | sensor_msgs/msg/PointCloud2 | 3D LiDAR |
| /imu/data | sensor_msgs/msg/Imu | IMU |
| /camera/image_raw | sensor_msgs/msg/Image | Camera |
| /camera/camera_info | sensor_msgs/msg/CameraInfo | Camera info |
| /joint_states | sensor_msgs/msg/JointState | 関節状態 |
| /odom | nav_msgs/msg/Odometry | Odometry |
| /tf | tf2_msgs/msg/TFMessage | 動的TF |
| /tf_static | tf2_msgs/msg/TFMessage | 静的TF |

### 5.2 ROS 2 to Gazebo

| Topic | Type | 内容 |
|---|---|---|
| /cmd_vel | geometry_msgs/msg/Twist | 速度指令 |
| /joint_command | robot-specific | 関節指令 |
| /reset_world | service | ワールドリセット |
| /spawn_entity | service | モデル追加 |
| /set_fault_mode | custom service | 異常注入 |

## 6. TF仕様

```text
map
 └─ odom
     └─ base_link
         ├─ lidar_link
         ├─ imu_link
         ├─ camera_link
         ├─ gps_link
         ├─ wheel_left_link
         └─ wheel_right_link
```

## 7. センサノイズ設定例

```yaml
lidar:
  update_rate: 10.0
  range_noise_std: 0.01
  dropout_rate: 0.02
  max_range: 30.0
  min_range: 0.1
  delay_ms: 20

imu:
  update_rate: 100.0
  accel_noise_std: 0.02
  gyro_noise_std: 0.001
  bias_random_walk: true
  delay_ms: 5

camera:
  fps: 30
  resolution: [1280, 720]
  exposure_randomization: true
  motion_blur: false
  delay_ms: 50

gps:
  update_rate: 5.0
  position_noise_std: 0.5
  dropout_rate: 0.01
```

## 8. 評価指標

| 指標 | 内容 |
|---|---|
| success_rate | ゴール到達率 |
| collision_count | 衝突回数 |
| near_miss_count | 危険接近回数 |
| path_length | 走行距離 |
| travel_time | 移動時間 |
| min_obstacle_distance | 最小障害物距離 |
| localization_error_rmse | 自己位置推定RMSE |
| heading_error | 姿勢誤差 |
| control_smoothness | 制御入力の滑らかさ |
| cpu_usage | CPU使用率 |
| gpu_usage | GPU使用率 |
| memory_usage | メモリ使用量 |
| real_time_factor | 実時間比 |
| dropped_messages | 欠落メッセージ数 |
| latency_ms | センサ入力から制御出力までの遅延 |

## 9. 受け入れ条件

MVPの受け入れ条件は次の通り。

- Gazebo worldが起動できる
- ロボットがspawnできる
- /scan, /imu/data, /odom, /tfがROS 2で確認できる
- /cmd_velを送るとGazebo上のロボットが動く
- RViz2でTF、LaserScan、Odometryを表示できる
- slam_toolboxで地図を作成できる
- Nav2でゴールに到達できる
- rosbag2でセンサ・TF・cmd_velを記録できる
- metrics_loggerが評価結果をJSON/CSVで出力できる
- GLBまたはPLYからGazebo worldを生成できる
