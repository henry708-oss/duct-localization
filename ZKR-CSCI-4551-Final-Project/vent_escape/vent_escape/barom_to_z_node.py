import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseWithCovarianceStamped
from sensor_msgs.msg import FluidPressure

# this one is by Kellen & Zach
# simple conversion from air pressure out of gazebo to a z value/altitude above z = 0
# this is calibrated with the assumption that pressure at sea level = 101325 and temperature is 15 deg c
# which i found through solving given the actual z value and pressure reading 

class BaromZ(Node):
    def __init__(self):
        super().__init__('baromZ')
        self.p0 = 101325.0

        self.pose = PoseWithCovarianceStamped()

        self.lister = self.create_subscription(FluidPressure,'/X3/air_pressure', self.list_callback,10)

        self.broadcast = self.create_publisher(PoseWithCovarianceStamped, '/X3/altitude',10)

    def list_callback(self, msg:FluidPressure):
        current_p = msg.fluid_pressure
        z_pos = 44330.0 * (1.0 - (current_p / self.p0) ** (1.0 / 5.255))
        self.pose.pose.pose.position.z = z_pos
        self.pose.pose.covariance[14] = 1
        self.broadcast.publish(self.pose)

def main(args=None):
    rclpy.init(args=args)

    node = BaromZ()

    rclpy.spin(node)

    goal_pose.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()

