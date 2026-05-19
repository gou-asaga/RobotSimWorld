from argparse import Namespace

from world_importer.import_world import import_world


def test_import_world_generates_expected_bundle(tmp_path):
    out = import_world(
        Namespace(
            input=str(tmp_path / "missing.glb"),
            format="glb",
            output=str(tmp_path / "world"),
            scale=1.0,
            origin="auto",
            generate_collision="primitive",
            generate_nav_map=True,
            crop_center=None,
            crop_size=None,
            reconstruct_mesh=False,
            floor_detection=False,
        )
    )
    assert (out / "model.config").exists()
    assert (out / "model.sdf").exists()
    assert (out / "world.sdf").exists()
    assert (out / "meshes" / "visual.glb").exists()
    assert (out / "meshes" / "collision.stl").exists()
    assert (out / "maps" / "occupancy.yaml").exists()

