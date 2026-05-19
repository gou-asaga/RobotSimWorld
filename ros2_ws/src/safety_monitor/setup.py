from setuptools import find_packages, setup

package_name = "safety_monitor"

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
    description="Safety distance checks for simulated autonomy validation.",
    license="Apache-2.0",
)

