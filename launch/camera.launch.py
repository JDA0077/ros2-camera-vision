from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(
            package="ros2_camera_project",
            executable="camera_publisher",
            name="camera_publisher",
            output="screen",
        ),
        Node(
            package="ros2_camera_project",
            executable="camera_processor",
            name="camera_processor",
            output="screen",
        ),
    ])
