# Face Detection with ROS 2 (Image Topics & Custom Messages)
 Lab 4.

A ROS 2 (Humble) package implemented in Python (`rclpy`) with two nodes:

- **image_publisher**: reads frames from the webcam and publishes them on `/image_raw`.
- **detector**: subscribes to `/image_raw`, detects faces using an OpenCV Haar cascade, then publishes:
  - `/image_with_detection` (`sensor_msgs/Image`): the image with green bounding boxes and the estimated distance.
  - `/raw_detection` (`face_detection_pkg/BBoxArray`): the list of detected boxes, each with an estimated pose.

## Custom messages

`msg/BBox.msg`
```
float64 x
float64 y
float64 w
float64 h
geometry_msgs/Pose pose
```

`msg/BBoxArray.msg`
```
BBox[] boxes
```

## Topics

| Topic | Type | Purpose |
|---|---|---|
| `/image_raw` | `sensor_msgs/Image` | Input frames from the webcam |
| `/image_with_detection` | `sensor_msgs/Image` | Annotated image with bounding boxes |
| `/raw_detection` | `face_detection_pkg/BBoxArray` | List of detected bounding boxes (with pose) |

## Requirements

- Ubuntu 22.04 + ROS 2 Humble
- A working webcam
- Packages:

```bash
sudo apt install python3-opencv ros-humble-cv-bridge ros-humble-rqt-image-view opencv-data
```

Note: the detector loads the Haar cascade from
`/usr/share/opencv4/haarcascades/haarcascade_frontalface_default.xml`.
If it is elsewhere on your machine, find it with
`find /usr -name "haarcascade_frontalface_default.xml"` and edit `scripts/detector.py`.

## Build

```bash
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src
git clone https://github.com/faridaashraf-eng/face_detection_pkg.git
cd ~/ros2_ws
source /opt/ros/humble/setup.bash
chmod +x src/face_detection_pkg/scripts/*.py
colcon build --packages-select face_detection_pkg
source install/setup.bash
```

## Run

Open 3 terminals. In each one, run first:

```bash
source /opt/ros/humble/setup.bash
source ~/ros2_ws/install/setup.bash
```

**Terminal 1: image publisher (webcam)**
```bash
ros2 run face_detection_pkg image_publisher.py
```

**Terminal 2: detector**
```bash
ros2 run face_detection_pkg detector.py
```

**Terminal 3: visualization**
```bash
ros2 run rqt_image_view rqt_image_view
```
Select `/image_with_detection` from the drop-down list.

Check the detected boxes (optional, 4th terminal):
```bash
ros2 topic echo /raw_detection
```

## Bonus: Pose estimation

Each `BBox` also contains a `geometry_msgs/Pose`.

- **Position**: estimated with the pinhole camera model from the box width, assuming a real
  face width of 0.16 m and an approximate focal length of 600 px (the camera is not calibrated,
  so values are approximate). The distance is also drawn above each box.
- **Orientation**: estimated as the viewing direction (yaw/pitch) from the camera axis towards
  the face centre. The face's own rotation is not estimated, since a Haar cascade gives no head pose.

## Results

![Detection results](images/rqt_image_view.png)

## Notes

- The detector only detects frontal faces (Haar cascade `haarcascade_frontalface_default.xml`).
- Detection parameters (`scaleFactor`, `minNeighbors`, `minSize`) can be tuned in `scripts/detector.py`.
