#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Range
from geometry_msgs.msg import Twist

class ObstacleAvoidanceNode(Node):
    def __init__(self):
        super().__init__('obstacle_avoidance_node')

        # Subscribe to Ultrasonic Sensor
        self.subscription = self.create_subscription(
            Range,
            '/ultrasonic',
            self.ultrasonic_callback,
            10
        )

        # Publish Velocity Commands
        self.publisher_ = self.create_publisher(Twist, '/cmd_vel', 10)

        # Control loop timer (10 Hz)
        self.timer = self.create_timer(0.1, self.control_loop)

        self.current_distance = float('inf')
        self.safe_threshold = 0.55   # 55 cm par ruk kar murega
        self.clear_threshold = 0.70  # 70 cm rasta saaf hone par seedha chalega
        self.avoiding = False

        self.get_logger().info('Jarvis Obstacle Avoidance Node Started!')

    def ultrasonic_callback(self, msg: Range):
        # Valid range filter
        if msg.min_range <= msg.range <= msg.max_range:
            self.current_distance = msg.range
        else:
            self.current_distance = float('inf')

    def control_loop(self):
        cmd = Twist()

        if not self.avoiding:
            if self.current_distance <= self.safe_threshold:
                self.avoiding = True
                self.get_logger().warn(
                    f'Obstacle at {self.current_distance:.2f}m! Turning left to avoid...'
                )
            else:
                # Move Forward
                cmd.linear.x = 0.25
                cmd.angular.z = 0.0
        else:
            if self.current_distance >= self.clear_threshold:
                self.avoiding = False
                self.get_logger().info(
                    f'Path clear ({self.current_distance:.2f}m). Moving forward!'
                )
                cmd.linear.x = 0.25
                cmd.angular.z = 0.0
            else:
                # Turn Left in place until path is clear
                cmd.linear.x = 0.0
                cmd.angular.z = 0.8

        self.publisher_.publish(cmd)

    def stop_robot(self):
        cmd = Twist()
        self.publisher_.publish(cmd)

def main(args=None):
    rclpy.init(args=args)
    node = ObstacleAvoidanceNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Stopping Jarvis Car...')
        node.stop_robot()
    finally:
        node.destroy_node()
        if rclpy.ok(): rclpy.shutdown()

if __name__ == '__main__':
    main()
