import rclpy
from rclpy.node import Node
from sensor_msgs.msg import NavSatFix

# by Kellen Henry
# theres a known bug with gazebo gps that causes covariance from noise added in the gps sdf
# to not be reflected in the published gps odometry (its all 0s) this was messing up my ekfs
# so i manually add the covariance values that should be there given our noise parameters

class GpsCovarianceAdder(Node):
    def __init__(self):
        super().__init__('gps_covariance_adder')

        horizontal_std_dev = 0.5
        veritcal_std_dev = 1.0

        self.cov = [
            horizontal_std_dev * horizontal_std_dev, 0.0, 0.0,
            0.0, horizontal_std_dev * horizontal_std_dev, 0.0,
            0.0, 0.0, veritcal_std_dev * veritcal_std_dev
        ]

        self.gps_sub = self.create_subscription(NavSatFix, "/X3/navsat", self.add_cov, 10)
        self.fixed_gps_pub = self.create_publisher(NavSatFix, "/X3/navsat_fixed", 10)

    def add_cov(self, msg):
        fixed = NavSatFix()
        fixed.header = msg.header
        fixed.status = msg.status
        fixed.latitude = msg.latitude
        fixed.longitude = msg.longitude
        fixed.altitude = msg.altitude
        fixed.position_covariance = self.cov
        fixed.position_covariance_type = NavSatFix.COVARIANCE_TYPE_KNOWN
        self.fixed_gps_pub.publish(fixed)

def main(args=None):
    rclpy.init(args=args)
    node = GpsCovarianceAdder()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
