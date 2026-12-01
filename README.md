# Jarvis AI-Based Smart Car - ROS 2 & Gazebo Digital Twin

**Author:** Ahmad Ali (SAP ID: 70177681)  
**Environment:** Ubuntu 22.04 LTS | ROS 2 Humble Hawksbill | Gazebo Classic 11 | RViz2

A physics-accurate digital twin and autonomous simulation of the **Jarvis AI-Based Smart Car** (ESP32 DevKit V1, L298N Dual H-Bridge Motor Driver, and HC-SR04 Ultrasonic Sensor). Built with modular Xacro/URDF modeling, differential drive kinematics, ultrasonic obstacle avoidance, RViz2 live sensor visualization, and an HTTPS mobile phone voice/touch control bridge.

## Installation & Build

    sudo apt update
    sudo apt install -y ros-humble-gazebo-ros-pkgs ros-humble-xacro ros-humble-robot-state-publisher ros-humble-joint-state-publisher ros-humble-teleop-twist-keyboard ros-humble-rviz2 openssl

    mkdir -p ~/jarvis_ws/src && cd ~/jarvis_ws/src
    git clone https://github.com/ahmad-is94/jarvis-ros2-smart-car-Gazeebo-.git jarvis_car
    mkdir -p ~/jarvis_ws/src/jarvis_car/certs
    openssl req -x509 -newkey rsa:2048 -keyout ~/jarvis_ws/src/jarvis_car/certs/key.pem -out ~/jarvis_ws/src/jarvis_car/certs/cert.pem -days 365 -nodes -subj "/CN=jarvis.local"
    cd ~/jarvis_ws && colcon build --symlink-install && source ~/jarvis_ws/install/setup.bash

## Running & Controlling the Simulation

1. **Launch Full System (Terminal 1):** ros2 launch jarvis_car jarvis_full_system.launch.py
2. **Mobile Phone Mic & Touch (Terminal 2 - Option A):** ros2 run jarvis_car jarvis_mobile_bridge.py
3. **Laptop Text Console (Terminal 2 - Option B):** ros2 run jarvis_car jarvis_voice_simulator.py
4. **Keyboard Teleop Keys (Terminal 2 - Option C):** ros2 run teleop_twist_keyboard teleop_twist_keyboard
