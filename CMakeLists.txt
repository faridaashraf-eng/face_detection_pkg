cmake_minimum_required(VERSION 3.8)
project(face_detection_pkg)

find_package(ament_cmake REQUIRED)
find_package(rclpy REQUIRED)
find_package(sensor_msgs REQUIRED)
find_package(rosidl_default_generators REQUIRED)
find_package(geometry_msgs REQUIRED)

rosidl_generate_interfaces(${PROJECT_NAME}
  "msg/BBox.msg"
  "msg/BBoxArray.msg"
  DEPENDENCIES geometry_msgs
)

install(PROGRAMS
  scripts/image_publisher.py
  scripts/detector.py
  DESTINATION lib/${PROJECT_NAME}
)

ament_package()