import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from std_msgs.msg import String, Bool
import random
import time


headings = ["0.5,0.0,0.0,20.0","0.0,0.0,-0.5,5.0","0.0,0.5,0.0,15.0"]

class DummyBrain(Node):
    def __init__(self):
        super().__init__('Dummy')
        self.ready = True
        self.timer = self.create_timer(0.5, self.timer_callback)
        self.dummy = self.create_publisher(String,'/drive',10)

        self.wait = self.create_subscription(Bool,'/dummy_chat', self.dummy_callback,10)
        self.time = None
        

    def timer_callback(self):
        if self.ready:
            self.ready = False
            choice = random.randint(0,2)
            msg = String()
            msg.data = headings[choice]
            self.dummy.publish(msg)
            self.get_logger().info(f"SENT {headings[choice]}")
            self.time = int(time.time())

    def dummy_callback(self, msg:Bool):
        now = int(time.time())-self.time
        self.get_logger().info(f"Recieved after {now}")
        self.ready = msg.data

def main(args=None):
    rclpy.init(args=args)
    node = DummyBrain()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
