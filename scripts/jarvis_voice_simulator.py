#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class JarvisVoiceSimulator(Node):
    def __init__(self):
        super().__init__('jarvis_voice_simulator')
        self.pub = self.create_publisher(String, '/jarvis/voice_command', 10)

def main(args=None):
    rclpy.init(args=args)
    node = JarvisVoiceSimulator()

    print("\n==========================================")
    print("   JARVIS AI VOICE SIMULATOR CONSOLE")
    print("==========================================")
    print("Speak (type) natural commands like:")
    print("  - Jarvis move forward")
    print("  - Turn left / Turn right")
    print("  - Go backward")
    print("  - Activate auto mode")
    print("  - Stop")
    print("Type 'exit' to quit.\n")

    try:
        while rclpy.ok():
            user_input = input("You (Mic) > ")
            if user_input.strip().lower() in ['exit', 'quit']:
                break
            if user_input.strip():
                msg = String()
                msg.data = user_input
                node.pub.publish(msg)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok(): rclpy.shutdown()

if __name__ == '__main__':
    main()
