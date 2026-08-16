import math
import time

import cv2
import numpy as np
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image


class ObjectTracker:
    def __init__(self):
        self.next_id = 1
        self.objects = {}

    def update(self, detections):
        """
        detections: list of (cx, cy, x, y, w, h)
        returns: list of (object_id, cx, cy, x, y, w, h)
        """
        results = []
        used_ids = set()

        for detection in detections:
            cx, cy, x, y, w, h = detection

            best_id = None
            best_distance = float("inf")

            for object_id, previous in self.objects.items():
                if object_id in used_ids:
                    continue

                old_cx, old_cy = previous
                distance = math.hypot(cx - old_cx, cy - old_cy)

                if distance < best_distance and distance < 70:
                    best_distance = distance
                    best_id = object_id

            if best_id is None:
                best_id = self.next_id
                self.next_id += 1

            self.objects[best_id] = (cx, cy)
            used_ids.add(best_id)

            results.append(
                (best_id, cx, cy, x, y, w, h)
            )

        # Remove objects that disappeared.
        self.objects = {
            object_id: center
            for object_id, center in self.objects.items()
            if object_id in used_ids
        }

        return results


class CameraProcessor(Node):
    def __init__(self):
        super().__init__("camera_processor")

        self.input_topic = "/camera/image_raw"
        self.output_topic = "/camera/processed"

        self.publisher = self.create_publisher(
            Image,
            self.output_topic,
            10,
        )

        self.subscription = self.create_subscription(
            Image,
            self.input_topic,
            self.image_callback,
            10,
        )

        self.tracker = ObjectTracker()

        self.frame_count = 0
        self.last_report_time = time.monotonic()

        self.get_logger().info(
            f"Object detector subscribed to {self.input_topic}"
        )
        self.get_logger().info(
            f"Publishing tracked objects on {self.output_topic}"
        )

    def image_callback(self, msg):
        # Convert ROS image into OpenCV BGR image.
        rgb = np.frombuffer(
            msg.data,
            dtype=np.uint8,
        ).reshape(
            (msg.height, msg.width, 3)
        )

        bgr = cv2.cvtColor(
            rgb,
            cv2.COLOR_RGB2BGR,
        )

        gray = cv2.cvtColor(
            bgr,
            cv2.COLOR_BGR2GRAY,
        )

        # Detect bright objects.
        _, binary = cv2.threshold(
            gray,
            70,
            255,
            cv2.THRESH_BINARY,
        )

        # Clean small noise.
        kernel = np.ones(
            (3, 3),
            np.uint8,
        )

        binary = cv2.morphologyEx(
            binary,
            cv2.MORPH_OPEN,
            kernel,
        )

        contours, _ = cv2.findContours(
            binary,
            cv2.RETR_EXTERNAL,
            cv2.CHAIN_APPROX_SIMPLE,
        )

        detections = []

        for contour in contours:
            area = cv2.contourArea(contour)

            if area < 80:
                continue

            x, y, w, h = cv2.boundingRect(contour)

            if h == 0 or w == 0:
                continue

            aspect = max(w, h) / min(w, h)

            # Ignore the long diagonal line.
            if aspect > 4.0:
                continue

            cx = x + w // 2
            cy = y + h // 2

            detections.append(
                (cx, cy, x, y, w, h)
            )

        tracked = self.tracker.update(
            detections
        )

        # Draw detections and tracking IDs.
        for object_id, cx, cy, x, y, w, h in tracked:
            cv2.rectangle(
                bgr,
                (x, y),
                (x + w, y + h),
                (0, 255, 0),
                2,
            )

            cv2.circle(
                bgr,
                (cx, cy),
                4,
                (0, 0, 255),
                -1,
            )

            label = f"ID {object_id}"

            cv2.putText(
                bgr,
                label,
                (x, max(20, y - 8)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (0, 255, 0),
                1,
                cv2.LINE_AA,
            )

        # Add status text.
        cv2.putText(
            bgr,
            f"Objects: {len(tracked)}",
            (10, 22),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 255, 255),
            2,
            cv2.LINE_AA,
        )

        # Convert BGR back to RGB for ROS.
        processed_rgb = cv2.cvtColor(
            bgr,
            cv2.COLOR_BGR2RGB,
        )

        output = Image()
        output.header = msg.header
        output.height = msg.height
        output.width = msg.width
        output.encoding = "rgb8"
        output.is_bigendian = 0
        output.step = msg.width * 3
        output.data = processed_rgb.tobytes()

        self.publisher.publish(output)

        self.frame_count += 1

        now = time.monotonic()
        elapsed = now - self.last_report_time

        if elapsed >= 5.0:
            fps = self.frame_count / elapsed

            self.get_logger().info(
                f"Object tracking | "
                f"FPS: {fps:.2f} | "
                f"Objects: {len(tracked)}"
            )

            self.frame_count = 0
            self.last_report_time = now


def main(args=None):
    rclpy.init(args=args)

    node = CameraProcessor()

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
