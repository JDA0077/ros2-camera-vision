import math

import cv2
import numpy as np
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image


class SyntheticCamera(Node):
    def __init__(self):
        super().__init__("synthetic_camera")

        self.declare_parameter("topic", "/camera/image_raw")
        self.declare_parameter("frame_id", "camera_link")
        self.declare_parameter("width", 320)
        self.declare_parameter("height", 240)
        self.declare_parameter("fps", 30.0)

        self.topic = str(self.get_parameter("topic").value)
        self.frame_id = str(self.get_parameter("frame_id").value)
        self.width = int(self.get_parameter("width").value)
        self.height = int(self.get_parameter("height").value)
        self.fps = float(self.get_parameter("fps").value)

        self.publisher = self.create_publisher(Image, self.topic, 10)
        self.frame_number = 0

        self.timer = self.create_timer(
            1.0 / self.fps,
            self.publish_image,
        )

        self.get_logger().info(
            f"Publishing synthetic RGB camera on {self.topic} "
            f"({self.width}x{self.height} @ {self.fps:.1f} FPS)"
        )

    def publish_image(self):
        t = self.frame_number * 0.05

        # Dark background.
        image = np.zeros(
            (self.height, self.width, 3),
            dtype=np.uint8,
        )

        # Large moving rectangle.
        rect_x = int(
            (self.width - 80) * (0.5 + 0.45 * math.sin(t))
        )
        rect_y = 75
        cv2.rectangle(
            image,
            (rect_x, rect_y),
            (rect_x + 70, rect_y + 55),
            (255, 255, 255),
            -1,
        )

        # Moving circle.
        cx = int(
            self.width / 2
            + 70 * math.cos(t * 1.3)
        )
        cy = int(
            self.height / 2
            + 40 * math.sin(t * 1.3)
        )
        cv2.circle(
            image,
            (cx, cy),
            25,
            (180, 180, 180),
            -1,
        )

        # Diagonal line.
        cv2.line(
            image,
            (20, self.height - 30),
            (self.width - 20, 30),
            (255, 255, 255),
            4,
        )

        # Small moving square.
        sx = int(
            self.width / 2
            + 100 * math.sin(t * 0.7)
        )
        sy = int(
            self.height / 2
            + 70 * math.cos(t * 0.9)
        )

        cv2.rectangle(
            image,
            (sx, sy),
            (sx + 20, sy + 20),
            (100, 255, 100),
            -1,
        )

        # OpenCV uses BGR; convert to RGB for ROS.
        rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

        msg = Image()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = self.frame_id
        msg.height = self.height
        msg.width = self.width
        msg.encoding = "rgb8"
        msg.is_bigendian = 0
        msg.step = self.width * 3
        msg.data = rgb.tobytes()

        self.publisher.publish(msg)
        self.frame_number += 1


def main(args=None):
    rclpy.init(args=args)
    node = SyntheticCamera()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
