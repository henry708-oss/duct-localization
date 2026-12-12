import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from geometry_msgs.msg import PoseWithCovarianceStamped

class DummyNode(Node):
    def __init__(self):
        super().__init__('Dummy')

        #Internals
        self.timer = self.create_timer(0.5, self.timer_callback) #.5sec timer
        self.msg = Twist()
        
        #Publishers
        self.pub = self.create_publisher(
            Twist, 
            "X3/cmd_vel", 
            10)