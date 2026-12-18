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
        self.choke = None
        self.msg = Twist()
        self.safe = True
        
        
        #Publishers
        self.pub = self.create_publisher(
            Twist, 
            "/X3/cmd_vel", 
            10
        ) 

        #self.dummyPub = self.create_publisher(Bool, '/dummy_chat', 10)
        self.close = self.create_publisher(
            Bool,
            "/close",
            10
        )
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
        print(heading.data)
        # Heading comes as a string of form
        # "x,y,z,flight_time"
        # were one is +/-1 and rest zero
        # clear all velocities
        
        if self.safe:
            self.msg.linear.x = 0.0
            self.msg.linear.y = 0.0
            self.msg.linear.z = 0.0
            bearing = heading.data.split(",")
            self.get_logger().info(f"Received: {bearing}")
            flight_time = float(bearing[3])
            if bearing != ['']: #brain hasn't issued any commands yet, do nothing
                if float(bearing[0]) != 0.0:
                    self.msg.linear.x = float(bearing[0])
                if float(bearing[1]) != 0.0:
                    self.msg.linear.y = float(bearing[1])
                if float(bearing[2]) != 0.0:
                    self.msg.linear.z = float(bearing[2])
                self.pub.publish(self.msg)
                self.get_logger().info(f"Flying with {bearing[0]}, {bearing[1]}, {bearing[2]} for {flight_time}.")
                self.choke = self.create_timer(flight_time, self.stop_motion)
            
    def stop_motion(self):
        self.get_logger().info("Stopping")
        if self.choke is not None:
            self.choke.cancel()
            self.choke = None
        self.msg.linear.x = 0.0
        self.msg.linear.y = 0.0
        self.msg.linear.z = 0.0
        self.pub.publish(self.msg)
        close = Bool()
        close.data = True
        self.close.publish(close)
        #dummymsg = Bool()
        #dummymsg.data = True
        #self.dummyPub.publish(dummymsg)
    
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