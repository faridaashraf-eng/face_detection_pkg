#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2


class ImagePublisher(Node):
    def __init__(self):
        super().__init__('image_publisher')
        self.declare_parameter('video_path', '')
        path = self.get_parameter('video_path').value

        self.cap = cv2.VideoCapture(path if path else 0)
        if not self.cap.isOpened():
            self.get_logger().error('Cannot open video/camera!')

        self.bridge = CvBridge()
        self.pub = self.create_publisher(Image, '/image_raw', 10)
        self.timer = self.create_timer(1 / 30.0, self.timer_cb)  

    def timer_cb(self):
        ret, frame = self.cap.read()
        if not ret:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            return
        msg = self.bridge.cv2_to_imgmsg(frame, encoding='bgr8')
        msg.header.stamp = self.get_clock().now().to_msg()
        self.pub.publish(msg)


def main():
    rclpy.init()
    node = ImagePublisher()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()