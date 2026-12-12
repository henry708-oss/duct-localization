import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseWithCovarianceStamped

class DummyNode(Node):
    def __init__(self):
        super().__init__('Dummy')

        #Internals
        self.timer = self.create_timer(0.5, self.timer_callback) #.5sec timer
        self.msg = PoseWithCovarianceStamped()
        self.msg.pose.pose.position.x = 54.0
        self.msg.pose.pose.position.z = 22.0
        self.msg.pose.pose.position.x = 60.0
        #Publishers

        self.pub = self.create_publisher(
            PoseWithCovarianceStamped, 
            "/pcl_pose", 
            10)

        self.timer = self.create_timer(0.5, self.timer_callback)

    def timer_callback(self, msg):
        self.pub.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    node = DummyNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()