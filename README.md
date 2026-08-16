# ROS 2 Camera Vision Project

ROS 2 Humble computer-vision pipeline using Python and OpenCV.

## Features

- Synthetic RGB camera
- 320x240 image stream
- Approximately 30 FPS
- ROS 2 sensor_msgs/Image
- /camera/image_raw input
- OpenCV object detection
- Object tracking with IDs
- Bounding boxes and object centers
- /camera/processed output
- Visualization with rqt_image_view
- Single launch command

## Build

cd ~/ros2_ws
colcon build --symlink-install
source ~/ros2_ws/install/setup.bash

## Run

source ~/ros2_ws/install/setup.bash
ros2 launch ros2_camera_project camera.launch.py

## Visualization

source ~/ros2_ws/install/setup.bash
ros2 run rqt_image_view rqt_image_view /camera/processed

## Technologies

- ROS 2 Humble
- Python
- OpenCV
- NumPy
- Ubuntu 22.04 / WSL2

## Status

Successfully tested with real-time image publishing, processing, object detection and tracking at approximately 30 FPS.
