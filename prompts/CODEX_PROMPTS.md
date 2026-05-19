# CODEX_PROMPTS.md

## 初回プロンプト

このリポジトリは、Jetson/ECUに搭載する自律移動システムをSIL/HIL検証するためのエッジベース物理シミュレータです。

まず AGENTS.md、docs/SYSTEM_SPEC.md、docs/ARCHITECTURE.md、tasks/IMPLEMENTATION_PLAN.yaml を読み、M0とM1を実装してください。

優先事項:
1. ROS 2 workspace skeletonを作成する
2. robot_description, robot_gazebo, sim_bridge_config, robot_bringupの最小packageを作成する
3. Gazebo worldに最小ロボットをspawnする
4. /scan, /imu/data, /odom, /tf, /cmd_velを接続できる構成にする
5. colcon buildが通る状態にする

禁止事項:
- いきなり3D TilesやSuperSplat対応に進まない
- 高精細メッシュをcollisionに使わない
- 実機と異なる特殊なトピック名にしない
- 設計意図と異なる大幅な簡略化をしない

完了後、実装したファイル一覧、起動コマンド、未実装項目を報告してください。

## World Importer実装プロンプト

docs/WORLD_IMPORTER_SPEC.md と tasks/IMPLEMENTATION_PLAN.yaml のM3を読み、GLB/PLYからGazebo worldを生成する最小World Importerを実装してください。

最初は以下だけでよいです。
- GLB/OBJ/STL/PLY読み込み
- scale/origin/rotation補正
- visual mesh出力
- primitiveまたは簡略collision生成
- model.sdf, model.config, world.sdf生成
- occupancy map生成はスタブでもよい

## HIL実装プロンプト

docs/ARCHITECTURE.md と tasks/IMPLEMENTATION_PLAN.yaml のM6を読み、Simulation PC側とJetson側でlaunchを分けるHIL構成を実装してください。

目的:
- GazeboはSimulation PCで実行
- 自律移動stackはJetsonで実行
- ROS 2 DDSで /scan, /imu/data, /odom, /tf をJetsonへ送る
- Jetsonから /cmd_vel をSimulation PCへ返す
