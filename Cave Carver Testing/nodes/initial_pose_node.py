import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from std_msgs.msg import Bool
from geometry_msgs.msg import PoseWithCovarianceStamped

class InitialPoseNode(Node):
    def __init__(self):
        super().__init__('initial_pose_node')

        self.gps_estimate_sub = self.create_subscription(Odometry, "/odometry/gps", self.pose_callback, 10)
        self.initial_pose_pub = self.create_publisher(PoseWithCovarianceStamped, "/initialpose", 10)

        self.frame_id = "map"
        self.pose_guess = PoseWithCovarianceStamped()
        self.pose_guess.header.frame_id = self.frame_id
        self.published = False

        

    def pose_callback(self, msg):
        if not self.published:
            self.pose_guess.header.stamp = msg.header.stamp
            self.pose_guess.pose.pose = msg.pose.pose
            print(self.pose_guess.pose.pose.position)
            if self.pose_guess.pose.pose.position.x <= 1.0:
                self.pose_guess.pose.pose.position.x = 3.0
            if self.pose_guess.pose.pose.position.y <= 4.0:
                self.pose_guess.pose.pose.position.y = 4.0
            if self.pose_guess.pose.pose.position.z <= 3.0:
                self.pose_guess.pose.pose.position.z = 4.0
            
            cov = [0.0] * 36
            cov[0] = 9.0
            cov[7] = 9.0
            cov[14] = 9.0
            cov[21] = 9999.0
            cov[28] = 9999.0
            cov[35] = 0.0685
            self.pose_guess.pose.covariance = cov
            self.initial_pose_pub.publish(self.pose_guess)
            self.published = True
        else:
            return


def main(args=None):
    rclpy.init(args=args)
    node = InitialPoseNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
