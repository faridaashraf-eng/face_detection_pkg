#!/usr/bin/env python3
import math
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
from face_detection_pkg.msg import BBox, BBoxArray
from geometry_msgs.msg import Pose


class Detector(Node):
    def __init__(self):
        super().__init__('detector')
        self.bridge = CvBridge()
        self.face_cascade = cv2.CascadeClassifier(
            '/usr/share/opencv4/haarcascades/haarcascade_frontalface_default.xml')
        if self.face_cascade.empty():
            self.get_logger().error('Could not load Haar cascade file!')

        self.sub = self.create_subscription(
            Image, '/image_raw', self.image_cb, 1)
        self.img_pub = self.create_publisher(Image, '/image_with_detection', 10)
        self.box_pub = self.create_publisher(BBoxArray, '/raw_detection', 10)

        self.FACE_WIDTH_M = 0.16
        self.FOCAL_PX = 600.0
        self.SCALE = 0.5

    def image_cb(self, msg):
        frame = self.bridge.imgmsg_to_cv2(msg, 'bgr8')

        small = cv2.resize(frame, None, fx=self.SCALE, fy=self.SCALE)
        gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(
            gray, scaleFactor=1.2, minNeighbors=5, minSize=(30, 30))

        h_img, w_img = frame.shape[:2]
        cx, cy = w_img / 2.0, h_img / 2.0

        out = BBoxArray()
        for (fx, fy, fw, fh) in faces:
            x = int(fx / self.SCALE)
            y = int(fy / self.SCALE)
            w = int(fw / self.SCALE)
            h = int(fh / self.SCALE)

            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

            z = (self.FOCAL_PX * self.FACE_WIDTH_M) / float(w)
            u = x + w / 2.0
            v = y + h / 2.0
            px = (u - cx) * z / self.FOCAL_PX
            py = (v - cy) * z / self.FOCAL_PX

            box = BBox()
            box.x, box.y, box.w, box.h = float(x), float(y), float(w), float(h)
            box.pose.position.x = float(px)
            box.pose.position.y = float(py)
            box.pose.position.z = float(z)

            yaw = math.atan2(px, z)
            pitch = -math.atan2(py, z)
            cy_, sy_ = math.cos(yaw / 2), math.sin(yaw / 2)
            cp_, sp_ = math.cos(pitch / 2), math.sin(pitch / 2)
            box.pose.orientation.w = cp_ * cy_
            box.pose.orientation.x = -sp_ * sy_
            box.pose.orientation.y = sp_ * cy_
            box.pose.orientation.z = cp_ * sy_
            out.boxes.append(box)

            cv2.putText(frame, f'{z:.2f} m', (x, y - 8),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

        self.box_pub.publish(out)
        img_msg = self.bridge.cv2_to_imgmsg(frame, 'bgr8')
        img_msg.header = msg.header
        self.img_pub.publish(img_msg)


def main():
    rclpy.init()
    node = Detector()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()