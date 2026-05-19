# AGENTS.md

このリポジトリは「自律移動ECU検証用エッジベース物理シミュレータ」を実装するためのプロジェクトである。

## Codexへの最重要指示

あなたは、単なるGazeboデモ環境ではなく、Jetson OrinなどのECUに搭載する自律移動システムを、実機投入前にSIL/HILで検証するための物理シミュレーション基盤を実装する。

このプロジェクトでの検証対象はGazeboではない。検証対象は、Jetson/ECU上で動く自律移動ソフトウェアである。Gazeboは仮想物理環境、仮想センサ、仮想アクチュエータ応答を提供するエンジンとして扱う。

## 実装方針

1. まずROS 2 + Gazebo + ros_gz_bridgeで最小構成を作る。
2. 次にLiDAR、IMU、Odometry、TF、/cmd_velの接続を確認する。
3. その後、Nav2、slam_toolbox、robot_localizationを接続する。
4. 3D空間データ取り込み機能 World Importer は、最初は GLB / OBJ / STL / PLY を優先する。
5. 3D Tiles と SuperSplat / Gaussian Splat は初期MVP後に追加する。
6. HILでは、GazeboはSimulation PC、自律移動スタックはJetson Orinで動かす。
7. すべての主要機能に受け入れ条件を定義し、テスト可能にする。

## 採用技術

- OS: Ubuntu 22.04 を初期標準とする
- Middleware: ROS 2 Humble
- Simulator: Gazebo Sim / Gazebo Harmonic
- Bridge: ros_gz_bridge
- Robot model: URDF/Xacro + SDF
- Localization: robot_localization
- SLAM: slam_toolbox
- Navigation: Nav2
- Logging: rosbag2
- 3D processing: Open3D / trimesh / Blender CLI
- 3D Tiles conversion: Cesium 3D Tiles Tools
- Gaussian Splat input: SuperSplat exported PLY or compatible point cloud

## ライセンス方針

- 自作コードは Apache-2.0 を推奨する。
- 依存OSSは Apache-2.0 / MIT / BSD 系を優先する。
- GPL系依存は原則避ける。必要な場合は理由と影響範囲を明記する。
- 3Dモデル、点群、地図、テクスチャは個別にライセンスを確認する。

## コーディング方針

- ROS 2 package単位で責務を分ける。
- YAMLで設定可能にする。
- launch.pyでSIL/HILを切り替えられるようにする。
- Gazebo world、bridge設定、Nav2設定、シナリオ定義を分離する。
- 実機移行を想定し、トピック名、TF名、QoSを明示する。
- visual mesh と collision mesh を必ず分ける。
- collision meshは軽量化し、必要ならbox/primitiveで近似する。

## 重要な禁止事項

- 自律移動ソフトをシミュレータ専用に作り直さない。
- 高精細3Dスキャンメッシュをそのままcollisionに使わない。
- Gazebo上で動けばよい、という設計にしない。
- HILでJetson側のノード構成を変えすぎない。
- センサノイズ、遅延、欠損を無視した理想環境だけで完了としない。
- 3D TilesやSuperSplatをそのまま物理環境として扱える前提にしない。

## 参照すべき文書

- docs/SYSTEM_SPEC.md
- docs/ARCHITECTURE.md
- docs/WORLD_IMPORTER_SPEC.md
- tasks/IMPLEMENTATION_PLAN.yaml
- configs/bridge_example.yaml
- configs/scenario_example.yaml
