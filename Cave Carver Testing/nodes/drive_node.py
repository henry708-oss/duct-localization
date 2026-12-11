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

class DriveNode(Node):
    def __init__(self):
        super().__init__('Pilot')

        #Internals
        self.timer = self.create_timer(0.5, self.timer_callback) #.5sec timer
        self.msg = Twist()
        
        #Publishers
        self.pub = self.create_publisher(
            Twist, 
            "X3/cmd_vel", 
            10) 
        
        # TODO Subscriptions
        self.drive = self.create_subscriber()

    def drive_callback(self, heading:str):
        # Heading comes as a string of form
        # "x,y,z"
        # were one is +/-1 and rest zero
        # clear all velocities
        self.msg.linear.x = 0
        self.msg.linear.y = 0
        self.msg.linear.z = 0
        bearing = heading.split(",")
        if bearing ==['']: #brain hasn't issued any commands yet
            pass
        else:
            #Since only one will be non-zero, only that "channel" is updated
            if float(bearing[0]) != 0:
                self.msg.linear.x = float(bearing[0])
            if float(bearing[1]) != 0:
                self.msg.linear.y = float(bearing[1])
            if float(bearing[2]) != 0:
                self.msg.linear.z = float(bearing[2])

    def timer_callback(self):
        self.pub.publish(self.msg)

def main(args=None):
    rclpy.init(args=args)
    node = DriveNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()