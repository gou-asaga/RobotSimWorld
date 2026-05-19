# Windows Setup Guide

このドキュメントは、何も入っていないWindows環境から、このシミュレータの「Windowsで動く部分」を実行するための手順です。

対象は `RobotSimWorld`、略称 `RSW` のうち、純Pythonで動く簡易2Dシナリオシミュレータ、World Importer MVP、Report Generatorです。

ROS 2 / Gazebo / Nav2 / slam_toolboxをWindowsネイティブで完全に動かす手順ではありません。本格的なROS 2 / Gazebo検証はUbuntu 22.04、WSL2 Ubuntu、またはDocker環境を推奨します。

## できるようになること

この手順で実行できるもの:

- サンプルシナリオの2Dシミュレーション
- メトリクスJSON/CSV生成
- 走行軌跡JSON生成
- Markdownレポート生成
- Gazebo world bundleのMVP生成
- Pythonコードの構文チェック

この手順だけでは実行できないもの:

- Gazebo GUI
- ROS 2トピック通信
- `colcon build`
- Nav2
- slam_toolbox
- robot_localization
- rosbag2
- Jetson HIL

## 前提

Windows 10またはWindows 11を想定します。

PowerShellを使います。コマンドプロンプトではなくPowerShellで進めてください。

## 1. Pythonをインストールする

### 1.1 Python公式サイトを開く

ブラウザで以下を開きます。

```text
https://www.python.org/downloads/windows/
```

### 1.2 Python 3.11以上をインストールする

推奨:

- Python 3.11
- Python 3.12でも可

インストーラ起動時に、必ず以下にチェックを入れてください。

```text
Add python.exe to PATH
```

その後、`Install Now` を選択します。

### 1.3 インストール確認

PowerShellを新しく開き、以下を実行します。

```powershell
python --version
```

期待例:

```text
Python 3.11.x
```

続けてpipも確認します。

```powershell
python -m pip --version
```

ここまで通ればPythonは準備完了です。

## 2. Gitをインストールする

まだGitが無い場合は、以下からGit for Windowsをインストールします。

```text
https://git-scm.com/download/win
```

インストール後、PowerShellを新しく開きます。

```powershell
git --version
```

期待例:

```text
git version 2.x.x.windows.x
```

## 3. プロジェクトを配置する

すでにこのフォルダがある場合は、この章は読み飛ばして構いません。

例として `C:\Users\<ユーザー名>\github` に配置します。

```powershell
mkdir $HOME\github
cd $HOME\github
```

Gitリポジトリ化されている場合:

```powershell
git clone <repository-url> RobotSimWorld
cd RobotSimWorld
```

ZIPで受け取った場合:

1. ZIPを展開する
2. 展開された `RobotSimWorld` フォルダに移動する

```powershell
cd $HOME\github\RobotSimWorld
```

この環境での現在の配置例:

```powershell
cd C:\Users\gouch\github\RobotSimWorld
```

## 4. ファイルが揃っているか確認する

PowerShellで以下を実行します。

```powershell
dir
```

少なくとも以下が見えればOKです。

```text
AGENTS.md
README.md
configs
docs
ros2_ws
scripts
tests
```

## 5. Python仮想環境を作る

依存なしでも動きますが、Windowsを汚さないため仮想環境を作ることを推奨します。

```powershell
python -m venv .venv
```

仮想環境を有効化します。

```powershell
.\.venv\Scripts\Activate.ps1
```

PowerShellの先頭に `(.venv)` が表示されればOKです。

もし実行ポリシーのエラーが出る場合:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

その後、もう一度有効化します。

```powershell
.\.venv\Scripts\Activate.ps1
```

## 6. 依存関係について

現状のWindows実行部分は、追加pipパッケージなしで動きます。

つまり、以下は不要です。

```powershell
pip install -r requirements.txt
```

`pytest` を使ってテストしたい場合だけ、任意で入れます。

```powershell
python -m pip install pytest
```

ただし、シミュレータを動かすだけなら不要です。

## 7. Pythonパスを設定する

このプロジェクトはROS 2ワークスペース風の構造になっているため、Windowsで直接Python実行する場合は `PYTHONPATH` を設定します。

PowerShellで以下を実行します。

```powershell
$env:PYTHONPATH="ros2_ws/src/scenario_runner;ros2_ws/src/fault_injector;ros2_ws/src/metrics_logger;ros2_ws/src/safety_monitor"
```

この設定は、現在開いているPowerShellウィンドウ内だけ有効です。

PowerShellを閉じたら、次回また設定してください。

## 8. サンプルシナリオを実行する

以下を実行します。

```powershell
python -m scenario_runner.simulation --scenario configs/scenario_example.yaml --output reports/latest
```

成功すると、メトリクスがPowerShellに表示されます。

期待例:

```json
{
  "success_rate": 1.0,
  "collision_count": 0,
  "near_miss_count": 0,
  "path_length": 8.825317538052444,
  "travel_time": 15.050000000000079,
  "min_obstacle_distance": 0.9196190373423218,
  "localization_error_rmse": 0.0,
  "heading_error": 0.06581630986560695,
  "control_smoothness": 0.016627166594787756,
  "dropped_messages": 14,
  "latency_ms": 50.0
}
```

`real_time_factor` はPC性能や実行タイミングで変わります。

## 9. 出力ファイルを確認する

以下を実行します。

```powershell
dir reports\latest
```

以下が生成されていれば成功です。

```text
metrics.csv
metrics.json
trajectory.json
```

中身を見る例:

```powershell
Get-Content reports\latest\metrics.json
```

CSVを見る例:

```powershell
Get-Content reports\latest\metrics.csv
```

## 10. Markdownレポートを生成する

Report Generator用に `PYTHONPATH` を設定します。

```powershell
$env:PYTHONPATH="ros2_ws/src/report_generator"
```

レポート生成を実行します。

```powershell
python -m report_generator.generate_report --metrics reports\latest\metrics.json --output reports\latest\report.md
```

確認します。

```powershell
Get-Content reports\latest\report.md
```

## 11. World Importer MVPを実行する

World Importer用に `PYTHONPATH` を設定します。

```powershell
$env:PYTHONPATH="ros2_ws/src/world_importer"
```

サンプル実行します。

```powershell
python -m world_importer.import_world --input data\missing.glb --format glb --output worlds\generated\smoke --scale 1.0 --origin auto --generate-collision primitive --generate-nav-map
```

このコマンドは `data\missing.glb` が存在しなくても、プレースホルダのworld bundleを生成します。

確認します。

```powershell
dir worlds\generated\smoke
```

期待される出力:

```text
maps
meshes
metadata
model.config
model.sdf
world.sdf
```

さらに確認します。

```powershell
dir worlds\generated\smoke\meshes
dir worlds\generated\smoke\maps
dir worlds\generated\smoke\metadata
```

期待される主なファイル:

```text
meshes\visual.glb
meshes\collision.stl
maps\occupancy.pgm
maps\occupancy.yaml
metadata\import_config.json
metadata\coordinate_transform.json
```

## 12. 構文チェックを実行する

追加パッケージなしで、Pythonコードの構文チェックができます。

```powershell
python -m compileall -q ros2_ws\src tests
```

何も表示されず終了すれば成功です。

## 13. pytestでテストする場合

任意です。

まずpytestを入れます。

```powershell
python -m pip install pytest
```

テスト用に `PYTHONPATH` をまとめて設定します。

```powershell
$env:PYTHONPATH="ros2_ws/src/scenario_runner;ros2_ws/src/fault_injector;ros2_ws/src/metrics_logger;ros2_ws/src/safety_monitor;ros2_ws/src/world_importer;ros2_ws/src/report_generator"
```

テストを実行します。

```powershell
python -m pytest
```

期待:

```text
4 passed
```

## 14. よく使う一括コマンド

PowerShellを開き、プロジェクトルートにいる状態で以下を順番に実行します。

```powershell
.\.venv\Scripts\Activate.ps1
$env:PYTHONPATH="ros2_ws/src/scenario_runner;ros2_ws/src/fault_injector;ros2_ws/src/metrics_logger;ros2_ws/src/safety_monitor"
python -m scenario_runner.simulation --scenario configs/scenario_example.yaml --output reports/latest
```

レポート:

```powershell
$env:PYTHONPATH="ros2_ws/src/report_generator"
python -m report_generator.generate_report --metrics reports\latest\metrics.json --output reports\latest\report.md
```

World Importer:

```powershell
$env:PYTHONPATH="ros2_ws/src/world_importer"
python -m world_importer.import_world --input data\missing.glb --format glb --output worlds\generated\smoke --scale 1.0 --origin auto --generate-collision primitive --generate-nav-map
```

構文チェック:

```powershell
python -m compileall -q ros2_ws\src tests
```

## 15. トラブルシュート

### `python` が見つからない

原因:

- Pythonが未インストール
- インストール時に `Add python.exe to PATH` を選んでいない

対処:

Pythonを再インストールし、`Add python.exe to PATH` にチェックを入れてください。

### `Activate.ps1 cannot be loaded` と表示される

原因:

- PowerShellの実行ポリシー

対処:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
.\.venv\Scripts\Activate.ps1
```

### `ModuleNotFoundError: No module named 'scenario_runner'`

原因:

- `PYTHONPATH` が未設定
- プロジェクトルート以外で実行している

対処:

```powershell
cd C:\Users\gouch\github\RobotSimWorld
$env:PYTHONPATH="ros2_ws/src/scenario_runner;ros2_ws/src/fault_injector;ros2_ws/src/metrics_logger;ros2_ws/src/safety_monitor"
python -m scenario_runner.simulation --scenario configs/scenario_example.yaml --output reports/latest
```

### `No module named pytest`

原因:

- pytestが未インストール

対処:

テストしたい場合:

```powershell
python -m pip install pytest
python -m pytest
```

シミュレータを動かすだけならpytestは不要です。

### `colcon` が見つからない

原因:

- Windows側にROS 2 / colconが入っていない

対処:

Windows簡易シミュレータだけなら問題ありません。

ROS 2 / Gazeboを動かしたい場合は、Ubuntu 22.04、WSL2 Ubuntu、またはDocker環境を使ってください。

## 16. Windowsでの到達確認チェックリスト

以下が全部できれば、Windows上のMVP実行環境は完成です。

- `python --version` が成功する
- `.venv` を作成できる
- `.venv` を有効化できる
- `python -m scenario_runner.simulation ...` が成功する
- `reports/latest/metrics.json` が生成される
- `reports/latest/metrics.csv` が生成される
- `reports/latest/trajectory.json` が生成される
- `report_generator` で `report.md` が生成される
- `world_importer` で `worlds/generated/smoke` が生成される
- `python -m compileall -q ros2_ws\src tests` が成功する
