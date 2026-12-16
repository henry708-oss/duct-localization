#Drive node for publishing velocity commands
# 
# Authored by Zach Strahan
#
# Drive_Node subscribes to Brain and receives a string that it converts into velocity commands
#


#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from std_msgs.msg import String, Bool

class DriveNode(Node):
    def __init__(self):
        super().__init__('Pilot')

        #Internals
        # self.timer = self.create_timer(0.5, self.timer_callback) #.5sec timer
        self.msg = Twist()
        self.safe = True
        
        #Publishers
        self.pub = self.create_publisher(
            Twist, 
            "/X3/cmd_vel", 
            10) 
        
        # TODO Subscriptions
        self.drive = self.create_subscription(
            String,
            "/drive",
            self.drive_callback,
            10
        )

        self.safe = self.create_subscription(
            Bool,
            "/safe",
            self.safe_callback,
            10
        )

    def drive_callback(self, heading):
        # Heading comes as a string of form
        # "x,y,z"
        # were one is +/-1 and rest zero
        # clear all velocities
        if self.safe:
            print("check")
            print(heading.data)
            self.msg.linear.x = 0.0
            self.msg.linear.y = 0.0
            self.msg.linear.z = 0.0
            bearing = heading.data.split(",")
            if bearing != ['']: #brain hasn't issued any commands yet, do nothing
                if float(bearing[0]) != 0.0:
                    self.msg.linear.x = float(bearing[0])
                if float(bearing[1]) != 0.0:
                    self.msg.linear.y = float(bearing[1])
                if float(bearing[2]) != 0.0:
                    self.msg.linear.z = float(bearing[2])

            print(self.msg)
            self.pub.publish(self.msg)
    
    def safe_callback(self, is_safe):
        self.safe = is_safe.data
        if not self.safe:
            self.msg.linear.x = 0.0
            self.msg.linear.y = 0.0
            self.msg.linear.z = 0.0
            self.pub.publish(self.msg)


def main(args=None):
    rclpy.init(args=args)
    node = DriveNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()