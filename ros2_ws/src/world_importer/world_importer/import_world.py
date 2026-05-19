from __future__ import annotations

import argparse
import json
import math
import shutil
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Bounds:
    min_x: float = -5.0
    min_y: float = -5.0
    min_z: float = 0.0
    max_x: float = 5.0
    max_y: float = 5.0
    max_z: float = 2.0

    @property
    def size(self) -> tuple[float, float, float]:
        return (self.max_x - self.min_x, self.max_y - self.min_y, self.max_z - self.min_z)

    @property
    def center(self) -> tuple[float, float, float]:
        return ((self.min_x + self.max_x) / 2.0, (self.min_y + self.max_y) / 2.0, (self.min_z + self.max_z) / 2.0)


def import_world(args: argparse.Namespace) -> Path:
    input_path = Path(args.input)
    out = Path(args.output)
    mesh_dir = out / "meshes"
    map_dir = out / "maps"
    meta_dir = out / "metadata"
    for directory in (mesh_dir, map_dir, meta_dir):
        directory.mkdir(parents=True, exist_ok=True)

    bounds = read_bounds(input_path, args.format)
    visual = mesh_dir / "visual.glb"
    collision = mesh_dir / "collision.stl"
    if input_path.exists() and input_path.suffix.lower() == ".glb":
        shutil.copyfile(input_path, visual)
    else:
        write_placeholder_glb(visual, bounds)
    if args.generate_collision != "none":
        write_box_stl(collision, bounds)

    write_model_config(out / "model.config")
    write_model_sdf(out / "model.sdf", visual, collision if collision.exists() else None)
    write_world_sdf(out / "world.sdf")
    if args.generate_nav_map:
        write_occupancy_map(map_dir, bounds)
    (meta_dir / "import_config.json").write_text(json.dumps(vars(args), indent=2), encoding="utf-8")
    (meta_dir / "coordinate_transform.json").write_text(
        json.dumps({"scale": args.scale, "origin": args.origin, "bounds": bounds.__dict__}, indent=2),
        encoding="utf-8",
    )
    return out


def read_bounds(path: Path, fmt: str) -> Bounds:
    if not path.exists():
        return Bounds()
    if fmt in {"obj", "ply", "stl"} or path.suffix.lower() in {".obj", ".ply", ".stl"}:
        points = list(_read_points(path))
        if points:
            xs, ys, zs = zip(*points)
            return Bounds(min(xs), min(ys), min(zs), max(xs), max(ys), max(zs))
    return Bounds()


def _read_points(path: Path):
    suffix = path.suffix.lower()
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        parts = line.strip().split()
        if suffix == ".obj" and parts[:1] == ["v"] and len(parts) >= 4:
            yield float(parts[1]), float(parts[2]), float(parts[3])
        elif suffix == ".ply" and len(parts) >= 3 and _is_float(parts[0]) and _is_float(parts[1]) and _is_float(parts[2]):
            yield float(parts[0]), float(parts[1]), float(parts[2])
        elif suffix == ".stl" and parts[:1] == ["vertex"] and len(parts) >= 4:
            yield float(parts[1]), float(parts[2]), float(parts[3])


def write_placeholder_glb(path: Path, bounds: Bounds) -> None:
    path.write_text(json.dumps({"placeholder": "visual mesh", "bounds": bounds.__dict__}), encoding="utf-8")


def write_box_stl(path: Path, bounds: Bounds) -> None:
    sx, sy, sz = bounds.size
    cx, cy, cz = bounds.center
    path.write_text(
        f"solid collision_box\n"
        f"  facet normal 0 0 1\n"
        f"    outer loop\n"
        f"      vertex {cx - sx/2} {cy - sy/2} {cz}\n"
        f"      vertex {cx + sx/2} {cy - sy/2} {cz}\n"
        f"      vertex {cx + sx/2} {cy + sy/2} {cz}\n"
        f"    endloop\n"
        f"  endfacet\n"
        f"endsolid collision_box\n",
        encoding="utf-8",
    )


def write_model_config(path: Path) -> None:
    path.write_text(
        """<?xml version="1.0"?>
<model>
  <name>imported_world</name>
  <version>1.0</version>
  <sdf version="1.9">model.sdf</sdf>
  <author><name>Codex</name></author>
  <description>Imported world model with separate visual and collision meshes.</description>
</model>
""",
        encoding="utf-8",
    )


def write_model_sdf(path: Path, visual: Path, collision: Path | None) -> None:
    collision_xml = ""
    if collision is not None:
        collision_xml = f"""
      <collision name="collision">
        <geometry><mesh><uri>meshes/{collision.name}</uri></mesh></geometry>
      </collision>"""
    path.write_text(
        f"""<?xml version="1.0"?>
<sdf version="1.9">
  <model name="imported_world">
    <static>true</static>
    <link name="world_mesh">
      <visual name="visual">
        <geometry><mesh><uri>meshes/{visual.name}</uri></mesh></geometry>
      </visual>{collision_xml}
    </link>
  </model>
</sdf>
""",
        encoding="utf-8",
    )


def write_world_sdf(path: Path) -> None:
    path.write_text(
        """<?xml version="1.0"?>
<sdf version="1.9">
  <world name="imported_world">
    <include><uri>model://imported_world</uri></include>
  </world>
</sdf>
""",
        encoding="utf-8",
    )


def write_occupancy_map(map_dir: Path, bounds: Bounds, resolution: float = 0.05) -> None:
    width = max(20, min(400, int(math.ceil(bounds.size[0] / resolution))))
    height = max(20, min(400, int(math.ceil(bounds.size[1] / resolution))))
    pgm = map_dir / "occupancy.pgm"
    yaml = map_dir / "occupancy.yaml"
    pixels = "\n".join(" ".join(["254"] * width) for _ in range(height))
    pgm.write_text(f"P2\n{width} {height}\n255\n{pixels}\n", encoding="ascii")
    yaml.write_text(
        f"image: occupancy.pgm\nresolution: {resolution}\norigin: [{bounds.min_x}, {bounds.min_y}, 0.0]\nnegate: 0\noccupied_thresh: 0.65\nfree_thresh: 0.196\n",
        encoding="utf-8",
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Convert a 3D asset into a Gazebo-ready world bundle.")
    parser.add_argument("--input", required=True)
    parser.add_argument("--format", choices=["glb", "obj", "stl", "ply", "3dtiles"], required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--scale", type=float, default=1.0)
    parser.add_argument("--origin", default="auto")
    parser.add_argument("--generate-collision", choices=["primitive", "simplified_mesh", "none"], default="primitive")
    parser.add_argument("--generate-nav-map", action="store_true")
    parser.add_argument("--crop-center", nargs=2, type=float)
    parser.add_argument("--crop-size", nargs=2, type=float)
    parser.add_argument("--reconstruct-mesh", action="store_true")
    parser.add_argument("--floor-detection", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    output = import_world(parser.parse_args(argv))
    print(output)
    return 0


def _is_float(value: str) -> bool:
    try:
        float(value)
    except ValueError:
        return False
    return True


if __name__ == "__main__":
    raise SystemExit(main())

