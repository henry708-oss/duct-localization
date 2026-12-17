import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseWithCovarianceStamped
from diagnostic_msgs.msg import DiagnosticArray

class PclGate(Node):
    def __init__(self):
        super().__init__("pcl_gate")
        self.pcl_sub = self.create_subscription(PoseWithCovarianceStamped, "/pcl_pose", self.pcl_pose_callback, 10)
        self.pcl_pub = self.create_publisher(PoseWithCovarianceStamped, "/pcl_pose_gated", 10)

        self.status_sub = self.create_subscription(DiagnosticArray, "/alignment_status", self.alignment_status_callback, 10)

    def alignment_status_callback(self, msg):
        for status in msg.status:
            if status.name == "lidar_localization_ros2/alignment":
                self.is_healthy = (status.message == "ok")
    
    def pcl_pose_callback(self, msg):
        if self.is_healthy:
            self.pcl_pub.publish(msg)
        else:
            return

def main(args=None):
    rclpy.init(args=args)
    node = PclGate()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
