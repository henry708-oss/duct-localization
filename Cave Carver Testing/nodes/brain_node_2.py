# The central data processing node for drone goal orientation
#
# Authored by Zach Strahan & Kellen Henry
#
#
# Brain is subscribed to Localizer, goal_pose and status
# Brain publishes a string of the form "BOOL,X,Y,Z"
#

from enum import Enum
import time
import math
import rclpy
from rclpy.node import Node
from std_msgs.msg import String, Bool
from nav_msgs.msg import Odometry
from geometry_msgs.msg import PoseWithCovarianceStamped

class Mode(Enum):
    LOCALIZE = 0
    ESCAPE = 1

class Brain(Node):
    def __init__(self):
        super().__init__('brain_node')
        self.goal_pose = "0,0,0"
        self.lidar_loc_pose = "0,0,0"
        self.global_odom_pose = "0,0,0"
        self.expected_pose = "0,0,0"
        self.diff = "0,0,0,0"
        self.mode = Mode.LOCALIZE

        #publishes "BOOL,X,Y,Z"
        self.pose_vec = self.create_publisher(
            String, 
            '/believed_pose',
            10
        )

        # publishes "X,Y,Z"
        # Where the axis of required motion
        # is +/- 1 and others 0
        self.drive = self.create_publisher(
            String,
            '/drive',
            10
        )

        self.enable = self.create_publisher(
            Bool,
            '/X3/enable',
            10
        )

        self.global_odom =  self.create_subscription(
            Odometry,
            '/odometry/global',
            self.odom_callback,
            10
        )

        self.pcl_pose =  self.create_subscription(
            PoseWithCovarianceStamped,
            '/pcl_pose',
            self.pcl_pose_callback,
            10
        )
        

        self.goal = self.create_subscription(
            String,
            '/goal_pose',
            self.goal_callback,
            10
        )
        
        self.timer = self.create_timer(0.1, self.timer_callback)
    
     #----- LOCALIZE -----
    def odom_callback(self, odom):
        odom_x = str(odom.pose.pose.position.x) 
        odom_y = str(odom.pose.pose.position.y)
        odom_z = str(odom.pose.pose.position.z)
        self.global_odom_pose = f"{odom_x},{odom_y},{odom_z}"

    def pcl_pose_callback(self, pose):
        if self.mode == Mode.LOCALIZE:
            self.mode == Mode.ESCAPE
        #if not self.localized:
            #Gather data from message
        x = str(round(pose.pose.pose.position.x))
        y = str(round(pose.pose.pose.position.y))
        z = str(round(pose.pose.pose.position.z))
        #convert to expected form
        pcl_pose = f"{x},{y},{z}"
        self.pcl_pose = pcl_pose


    # ----- DRIVE -----
    #Expects string of X,Y,Z from goal
    def goal_callback(self, goal:str):
        self.goal = goal.data
        target = goal.data.split(",")
        current = self.pcl_pose.split(",") #this has a leading bool value. Pose begins at current[1]
        targetX = int(target[0])
        targetY = int(target[1])
        targetZ = int(target[2])
        curX = int(current[1])
        curY = int(current[2])
        curZ = int(current[3])

        print(targetX, targetY, targetZ, curX, curY, curZ)

        #this should mean the drone will always move toward the correct direction. If cur is bigger than target, we want negative. If target is larger, we want positive
        diffX = abs(targetX-curX)
        diffY = abs(targetY-curY)
        diffZ = abs(targetZ-curZ)
        direction = 0
        if diffX > 0:
            if curX > targetX:
                direction = -0.5
            else:
                direction = 0.5
            flight_time = diffX * 2.0
            self.diff = str(direction)+",0.0,0.0"+str(flight_time)
        elif diffY > 0:
            if curY > targetY:
                direction = -0.5
            else:
                direction = 0.5
            self.diff = "0.0,"+str(direction)+",0.0"+str(flight_time)
            flight_time = diffY * 2.0
        elif diffZ > 0:
            if curZ > targetZ:
                direction = -0.5
            else:
                direction = 0.5
            self.diff = "0.0,0.0,"+str(direction)+str(flight_time)
            flight_time = diffZ * 2.0 
        diff_msg = String()
        diff_msg.data = self.diff
        self.drive.publish(diff_msg)

    #----- EVENT LOOP -----
    def timer_callback(self):
        self.get_logger().info(f"GoalPose: {self.goal}, Believed Pose: {self.global_odom_pose}, {self.pcl_pose} Diff: {self.diff}")
        if self.mode == Mode.LOCALIZE:
            return
        else:
            pose_msg = String()
            pose_msg.data = "True," + self.pcl_pose
            self.pose_vec.publish(pose_msg)
    
def main(args=None):
    rclpy.init(args=args)
    node = Brain()
    time.sleep(5)
    enable_msg = Bool()
    enable_msg.data = True
    node.enable.publish(enable_msg)
    hover = String()
    hover.data = "0.0,0.0,0.5,1.0"
    node.drive.publish(hover)
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
        