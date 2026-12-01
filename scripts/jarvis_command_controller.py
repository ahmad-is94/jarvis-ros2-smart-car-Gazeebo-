#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from sensor_msgs.msg import Range
from geometry_msgs.msg import Twist

class JarvisCommandController(Node):
    def __init__(self):
        super().__init__('jarvis_command_controller')

        # Subscribe to Jarvis Voice Commands
        self.cmd_sub = self.create_subscription(
            String,
            '/jarvis/voice_command',
            self.voice_callback,
            10
        )

        # Subscribe to Ultrasonic Sensor for Safety Override
        self.sonar_sub = self.create_subscription(
            Range,
            '/ultrasonic',
            self.sonar_callback,
            10
        )

        # Velocity Publisher
        self.vel_pub = self.create_publisher(Twist, '/cmd_vel', 10)

        # Control loop (10 Hz)
        self.timer = self.create_timer(0.1, self.control_loop)

        self.mode = 'STOP'  # FORWARD, BACKWARD, LEFT, RIGHT, STOP, AUTO
        self.distance = float('inf')
        self.safety_limit = 0.45

        self.get_logger().info('Jarvis AI Controller Online! Waiting for commands on /jarvis/voice_command...')

    def sonar_callback(self, msg: Range):
        if msg.min_range <= msg.range <= msg.max_range:
            self.distance = msg.range
        else:
            self.distance = float('inf')

    def voice_callback(self, msg: String):
        text = msg.data.lower().strip()
        self.get_logger().info(f'Heard: "{text}"')

        if 'stop' in text or 'halt' in text or 'ruk' in text:
            self.mode = 'STOP'
            self.get_logger().info('Jarvis: Stopping all motors, Sir.')
        elif 'auto' in text or 'avoid' in text or 'pilot' in text:
            self.mode = 'AUTO'
            self.get_logger().info('Jarvis: Autonomous obstacle avoidance activated.')
        elif 'forward' in text or 'ahead' in text or 'aage' in text:
            self.mode = 'FORWARD'
            self.get_logger().info('Jarvis: Moving forward.')
        elif 'back' in text or 'reverse' in text or 'peeche' in text:
            self.mode = 'BACKWARD'
            self.get_logger().info('Jarvis: Reversing.')
        elif 'left' in text or 'baayein' in text:
            self.mode = 'LEFT'
            self.get_logger().info('Jarvis: Turning left.')
        elif 'right' in text or 'daayein' in text:
            self.mode = 'RIGHT'
            self.get_logger().info('Jarvis: Turning right.')
        else:
            self.get_logger().warn('Jarvis: Command not recognized. Try forward, backward, left, right, stop, or auto.')

    def control_loop(self):
        cmd = Twist()

        if self.mode == 'FORWARD':
            if self.distance <= self.safety_limit:
                self.mode = 'STOP'
                self.get_logger().error(
                    f'Jarvis Safety Alert: Obstacle at {self.distance:.2f}m! Emergency stop.'
                )
            else:
                cmd.linear.x = 0.25

        elif self.mode == 'BACKWARD':
            cmd.linear.x = -0.20

        elif self.mode == 'LEFT':
            cmd.angular.z = 0.8

        elif self.mode == 'RIGHT':
            cmd.angular.z = -0.8

        elif self.mode == 'AUTO':
            if self.distance <= 0.55:
                cmd.linear.x = 0.0
                cmd.angular.z = 0.8
            else:
                cmd.linear.x = 0.25
                cmd.angular.z = 0.0

        elif self.mode == 'STOP':
            cmd.linear.x = 0.0
            cmd.angular.z = 0.0

        self.vel_pub.publish(cmd)

def main(args=None):
    rclpy.init(args=args)
    node = JarvisCommandController()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.vel_pub.publish(Twist())
    finally:
        node.destroy_node()
        if rclpy.ok(): rclpy.shutdown()

if __name__ == '__main__':
    main()
