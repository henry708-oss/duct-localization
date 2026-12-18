import rclpy
from scipy.spatial.transform import Rotation
import numpy as np
from rclpy.node import Node
from geometry_msgs.msg import Twist, TransformStamped
from nav_msgs.msg import Odometry
from tf2_ros import TransformBroadcaster
import math

# Standard dead reckoning node for 6 degrees of freedom
# by kellen henry

class CmdVelOdom(Node):
    def __init__(self):
        super().__init__('cmd_vel_odom')
        self.cmd_vel_sub = self.create_subscription(Twist, '/X3/cmd_vel', self.cmd_vel_callback, 10)
        self.odom_pub = self.create_publisher(Odometry, '/X3/odom', 10)
        self.tf_broadcaster = TransformBroadcaster(self)
        self.odom_frame = "odom"
        self.base_frame = "/X3/base_link"
        self.publish_tf = True
        self.pos = np.zeros(3)
        self.rot = Rotation.identity()

        self.pose_cov = [0] * 36
        self.twist_cov = [0] * 36
        self.pose_cov[0] = 4.0
        self.pose_cov[7] = 4.0
        self.pose_cov[14] = 4.0
        self.pose_cov[21] = 0.5
        self.pose_cov[28] = 0.5
        self.pose_cov[35] = 0.2
        self.twist_cov[0] = 0.05
        self.twist_cov[7] = 0.05
        self.twist_cov[14] = 0.1
        self.twist_cov[21] = 0.05
        self.twist_cov[28] = 0.05
        self.twist_cov[35] = 0.05

        self.v_body = np.zeros(3)
        self.w_body = np.zeros(3)

        self.last_time = self.get_clock().now()

        self.timer = self.create_timer(0.02, self.update_odometry)
    
    def cmd_vel_callback(self, msg):
        self.v_body = np.array([msg.linear.x, msg.linear.y, msg.linear.z])
        self.w_body = np.array([msg.angular.x, msg.angular.y, msg.angular.z])
    
    def update_odometry(self):
        current_time = self.get_clock().now()
        dt = (current_time - self.last_time).nanoseconds / 1e9
        self.last_time = current_time

        if dt <= 0.0:
            return
        
        delta_rot = Rotation.from_rotvec(self.w_body * dt)

        half_rot = Rotation.from_rotvec(self.w_body * (dt * 0.5))
        mid_orientation = self.rot * half_rot

        v_world = mid_orientation.apply(self.v_body)
        self.pos += v_world * dt

        self.rot = self.rot * delta_rot

        quat = self.rot.as_quat()
        now_msg = current_time.to_msg()

        if self.publish_tf:
            t = TransformStamped()
            t.header.stamp = now_msg
            t.header.frame_id = self.odom_frame
            t.child_frame_id = self.base_frame

            t.transform.translation.x = float(self.pos[0])
            t.transform.translation.y = float(self.pos[1])
            t.transform.translation.z = float(self.pos[2])

            t.transform.rotation.x = float(quat[0])
            t.transform.rotation.y = float(quat[1])
            t.transform.rotation.z = float(quat[2])
            t.transform.rotation.w = float(quat[3])
            self.tf_broadcaster.sendTransform(t)
        
        odom = Odometry()
        odom.header.stamp = now_msg
        odom.header.frame_id = self.odom_frame
        odom.child_frame_id = self.base_frame

        odom.pose.pose.position.x = float(self.pos[0])
        odom.pose.pose.position.y = float(self.pos[1])
        odom.pose.pose.position.z = float(self.pos[2])
        print(self.pos[0], self.pos[1], self.pos[2])
        odom.pose.pose.orientation.x = float(quat[0])
        odom.pose.pose.orientation.y = float(quat[1])
        odom.pose.pose.orientation.z = float(quat[2])
        odom.pose.pose.orientation.w = float(quat[3])
        odom.pose.covariance = self.pose_cov

        odom.twist.twist.linear.x = float(self.v_body[0])
        odom.twist.twist.linear.y = float(self.v_body[1])
        odom.twist.twist.linear.z = float(self.v_body[2])
        odom.twist.twist.angular.x = float(self.w_body[0])
        odom.twist.twist.angular.y = float(self.w_body[1])
        odom.twist.twist.angular.z = float(self.w_body[2])
        odom.twist.covariance = self.twist_cov



        self.odom_pub.publish(odom)



def main(args=None):
    rclpy.init(args=args)
    node = CmdVelOdom()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
