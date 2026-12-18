import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from std_msgs.msg import Bool, String
from geometry_msgs.msg import PoseWithCovarianceStamped

# takes gps and barometer readings to give an initial guess to the lidar localization system
# also subscribes to refresh which gets an "x,y" string from the brain when the drone
# believes it has finished traversing a vertical tunnel
# after receiving this message it takes the last known x,y of the lidar and the last known barometer z
# and sends these to the lidar localization system to reset its tracking
# this was done as the lidar localization tracked well in every situation except vertical tunnels

class InitialPoseNode(Node):
    def __init__(self):
        super().__init__('initial_pose_node')

        self.gps_estimate_sub = self.create_subscription(Odometry, "/odometry/gps", self.pose_callback, 10)
        self.initial_pose_pub = self.create_publisher(PoseWithCovarianceStamped, "/initialpose", 10)
        self.altitude_sub = self.create_subscription(PoseWithCovarianceStamped,'/X3/altitude', self.altitude_callback,10)
        self.refresh_sub = self.create_subscription(String, '/refresh', self.refresh_callback, 10)

        self.frame_id = "map"
        self.pose_guess = PoseWithCovarianceStamped()
        self.pose_guess.header.frame_id = self.frame_id
        self.published = False
        self.altitude_received = False

        self.refreshing = False

        self.cov = [0.0] * 36
        self.cov[0] = 25.0
        self.cov[7] = 25.0
        self.cov[21] = 9999.0
        self.cov[28] = 9999.0
        self.cov[35] = 0.0685

    def refresh_callback(self, msg):
        self.refreshing = True
        new_guess = msg.data.split(",")
        self.pose_guess.pose.pose.position.x = float(new_guess[0])
        self.pose_guess.pose.pose.position.y = float(new_guess[1])
        self.initial_pose_pub.publish(self.pose_guess)
        self.refreshing = False

    def pose_callback(self, msg):
        if not self.refreshing:
            self.pose_guess.header.stamp = msg.header.stamp
            self.pose_guess.pose.pose.position.x = msg.pose.pose.position.x
            self.pose_guess.pose.pose.position.y = msg.pose.pose.position.y
            print(self.pose_guess.pose.pose.position)
            if self.pose_guess.pose.pose.position.x <= 1.0:
                self.pose_guess.pose.pose.position.x = 3.0
            if self.pose_guess.pose.pose.position.y <= 4.0:
                self.pose_guess.pose.pose.position.y = 4.0
            self.pose_guess.pose.covariance = self.cov

            sub_count = self.initial_pose_pub.get_subscription_count()

            if self.altitude_received and not self.published and sub_count > 0: 
                self.initial_pose_pub.publish(self.pose_guess)
                self.published = True
            else:
                return

    def altitude_callback(self, msg):
        self.altitude_received = True
        self.pose_guess.pose.pose.position.z = msg.pose.pose.position.z
        self.cov[14] = msg.pose.covariance[14]


def main(args=None):
    rclpy.init(args=args)
    node = InitialPoseNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
