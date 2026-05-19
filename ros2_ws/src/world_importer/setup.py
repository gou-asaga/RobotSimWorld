from setuptools import find_packages, setup

package_name = "world_importer"

setup(
    name=package_name,
    version="0.1.0",
    packages=find_packages(),
    data_files=[
        ("share/ament_index/resource_index/packages", [f"resource/{package_name}"]),
        (f"share/{package_name}", ["package.xml"]),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="edge-autonomy",
    maintainer_email="edge-autonomy@example.com",
    description="World importer CLI for Gazebo visual/collision/world bundles.",
    license="Apache-2.0",
    entry_points={"console_scripts": ["import_world = world_importer.import_world:main"]},
)

