cmake_minimum_required(VERSION 3.8)
project(jarvis_car)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

find_package(ament_cmake REQUIRED)

install(
  DIRECTORY urdf launch worlds config certs
  DESTINATION share/${PROJECT_NAME}
)

install(
  PROGRAMS
    scripts/obstacle_avoidance.py
    scripts/jarvis_command_controller.py
    scripts/jarvis_voice_simulator.py
    scripts/jarvis_mobile_bridge.py
  DESTINATION lib/${PROJECT_NAME}
)

ament_package()
