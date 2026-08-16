from setuptools import setup

package_name = "ros2_camera_project"

setup(
    name=package_name,
    version="0.1.0",
    packages=[package_name],
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
        ("share/" + package_name + "/launch", ["launch/camera.launch.py"]),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    entry_points={
        "console_scripts": [
            "camera_publisher = ros2_camera_project.camera_publisher:main",
            "camera_processor = ros2_camera_project.camera_processor:main",
        ],
    },
)
