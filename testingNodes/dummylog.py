import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from geometry_msgs.msg import PoseWithCovarianceStamped
from sensor_msgs.msg import LaserScan

class DummyNode(Node):
    def __init__(self):
        super().__init__('Dummy')
        self.init_pose = ""
        self.goal =  ""
        #self.brain_subscriber = self.create_subscription(String, '/believed_pose', self.brain_callback,10 )
        #self.goal_subscriber = self.create_subscription(String, '/goal_pose', self.goal_callback,10)

    def goal_callback(self, goal:String):
        if goal != self.goal:
            self.get_logger().info(f"New Goal Receive: {goal}")
        self.goal = goal

    #def brain_callback(self, brain:String):

def main(args=None):
    rclpy.init(args=args)
    node = DummyNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()