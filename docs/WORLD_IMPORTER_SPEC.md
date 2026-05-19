# WORLD_IMPORTER_SPEC.md

# World Importer 設計仕様

## 1. 目的

World Importerは、SuperSplat、3D Tiles、点群、GLB、OBJ、PLYなどの3D空間データをGazebo用の物理環境に変換するモジュールである。

ただし、入力3Dデータをそのまま物理環境にするのではない。必ず次を分離する。

```text
visual mesh:
  見た目用。高精細でもよい。

collision mesh:
  物理判定用。軽量化・単純化する。
```

## 2. 入力形式

| 形式 | 初期対応 | 用途 |
|---|---:|---|
| GLB / glTF | high | 3Dモデル |
| OBJ | high | 3Dモデル |
| STL | high | collision向き |
| PLY | high | 点群・メッシュ |
| 3D Tiles | medium | 都市・建物・大規模空間 |
| SuperSplat / 3DGS | medium-low | 見た目・空間復元 |
| LAS / LAZ | future | LiDAR点群 |
| NeRF | future | 見た目再現のみ |

## 3. 基本処理

```text
Input
  ↓
Load
  ↓
Normalize coordinate
  ↓
Crop area
  ↓
Generate visual mesh
  ↓
Generate collision mesh
  ↓
Generate SDF model
  ↓
Generate Gazebo world
  ↓
Generate Nav2 occupancy map
```

## 4. GLB / OBJ / STL / PLY処理

### 4.1 処理フロー

```text
input.glb / input.obj / input.stl / input.ply
  ↓
trimesh or Open3Dで読み込み
  ↓
スケール補正
  ↓
原点再配置
  ↓
visual meshとして保存
  ↓
collision meshを生成
  ↓
model.sdf生成
  ↓
world.sdf生成
```

### 4.2 collision生成方法

初期実装では次の3種類を選べるようにする。

```yaml
collision_generation:
  mode: primitive  # primitive | simplified_mesh | none
```

- primitive: 床、壁、机、棚などをboxで近似する
- simplified_mesh: decimation済みメッシュをcollisionに使う
- none: visualのみで衝突判定なし

## 5. 3D Tiles処理

3D Tilesは大規模地理空間データ向けであるため、Gazeboに全体を読み込まない。

### 5.1 処理フロー

```text
tileset.json
  ↓
crop範囲を指定
  ↓
該当tileを抽出
  ↓
B3DM / GLB / PNTSを解析
  ↓
ローカルENUまたはGazebo座標へ変換
  ↓
visual mesh生成
  ↓
collision生成
  ↓
world.sdf生成
```

### 5.2 注意点

- 地理座標系をGazeboローカル座標へ変換する
- 大きすぎる座標値は原点近くへ再配置する
- 必ず走行範囲だけを切り出す
- collisionは単純化する

## 6. SuperSplat / Gaussian Splat処理

SuperSplat / Gaussian Splatは見た目の再現に強いが、Gazeboの物理衝突にはそのまま使わない。

### 6.1 処理フロー

```text
SuperSplat
  ↓
PLY export
  ↓
点群として読み込み
  ↓
ノイズ除去
  ↓
voxel downsampling
  ↓
床・壁・障害物抽出
  ↓
mesh reconstruction or primitive fitting
  ↓
collision生成
  ↓
Gazebo world生成
```

## 7. CLI仕様

### 7.1 GLB

```bash
ros2 run world_importer import_world \
  --input data/office.glb \
  --format glb \
  --output worlds/imported/office \
  --scale 1.0 \
  --origin auto \
  --generate-collision primitive \
  --generate-nav-map true
```

### 7.2 3D Tiles

```bash
ros2 run world_importer import_world \
  --input data/tokyo_area/tileset.json \
  --format 3dtiles \
  --crop-center 35.0 139.0 \
  --crop-size 50 50 \
  --output worlds/imported/tokyo_test_area \
  --generate-collision simplified_mesh
```

### 7.3 PLY

```bash
ros2 run world_importer import_world \
  --input data/office_scan.ply \
  --format ply \
  --output worlds/imported/office_scan \
  --reconstruct-mesh true \
  --floor-detection true \
  --generate-collision primitive
```

## 8. 出力

```text
output_world/
├─ model.config
├─ model.sdf
├─ world.sdf
├─ meshes/
│  ├─ visual.glb
│  └─ collision.stl
├─ maps/
│  ├─ occupancy.yaml
│  └─ occupancy.pgm
└─ metadata/
   ├─ import_config.yaml
   └─ coordinate_transform.json
```

## 9. 受け入れ条件

- GLBを読み込み、Gazebo worldとして配置できる
- visual meshとcollision meshが別々に生成される
- ロボットが床上にspawnできる
- 壁・障害物に衝突判定がある
- Nav2用occupancy mapが生成される
- 入力スケール、原点、回転をCLIで指定できる
