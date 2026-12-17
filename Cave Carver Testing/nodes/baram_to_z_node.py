import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseWithCovarianceStamped
from sensor_msgs.msg import FluidPressure

class BaromZ(Node):
    def __init__(self):
        super().__init__('baromZ')
        self.p0 = 101325.0#average pascals of the twin cities, where our GPS is centered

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

