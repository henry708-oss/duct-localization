import rclpy
from rclpy.node import Node

from geometry_msgs.msg import Twist

class TestNode(Node):
    def __init__(self):
        super().__init__('testVel')
        self.pub = self.create_publisher(
            Twist, 
            "X3/cmd_vel", 
            10) # from MRS_msgs, needed by MRS_UAV
        timer_period = 0.5  # seconds
        self.timer = self.create_timer(timer_period, self.timer_callback)

    def timer_callback(self):
        msg = Twist()
        msg.linear.x = -1.0
        self.pub.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    node = TestNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
   