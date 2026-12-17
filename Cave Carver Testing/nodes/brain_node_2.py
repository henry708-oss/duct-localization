# The central data processing node for drone goal orientation
#
# Authored by Zach Strahan & Kellen Henry
#
#
# Brain is subscribed to Localizer, goal_pose and status
# Brain publishes a string of the form "BOOL,X,Y,Z"
#

from enum import Enum
import numpy as np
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
        self.goal_pose = [0, 0, 0]
        self.lidar_loc_pose = [0, 0, 0]
        self.global_odom_pose = [0, 0, 0]
        self.expected_pose = [0, 0, 0]
        self.diff = [0.0, 0.0, 0.0, 0.0]
        self.mode = Mode.LOCALIZE
        self.driving = False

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

        self.update_lidar = self.create_publisher(
            String,
            '/refresh',
            10
        )

        self.enable = self.create_publisher(
            Bool,
            '/X3/enable',
            10
        )

        self.barom = self.create_subscription(
            PoseWithCovarianceStamped,
            '/X3/altitude',
            self.barom_callback,
            10
        )

        self.global_odom =  self.create_subscription(
            Odometry,
            '/odometry/global',
            self.odom_callback,
            10
        )

        self.close =  self.create_subscription(
            Bool,
            '/close',
            self.close_callback,
            10
        )

        self.pcl_pose_sub =  self.create_subscription(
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
        
        self.timer = self.create_timer(1.0, self.timer_callback)
    
     #----- LOCALIZE -----
    def barom_callback(self, pose):
        self.lidar_loc_pose[2] = round(pose.pose.pose.position.z)

    def odom_callback(self, odom):
        odom_x = odom.pose.pose.position.x 
        odom_y = odom.pose.pose.position.y
        odom_z = odom.pose.pose.position.z
        self.global_odom_pose = [odom_x, odom_y, odom_z]

    def pcl_pose_callback(self, pose):
            
        #if not self.localized:
            #Gather data from message
        x = round(pose.pose.pose.position.x)
        y = round(pose.pose.pose.position.y)
        #convert to expected form
        self.lidar_loc_pose[0] = x
        self.lidar_loc_pose[1] = y

        if self.mode == Mode.LOCALIZE:
            self.mode = Mode.ESCAPE
            pose_msg = String()
            pose_msg.data = f"True,{self.lidar_loc_pose[0]},{self.lidar_loc_pose[1]},{self.lidar_loc_pose[2]}" 
            self.pose_vec.publish(pose_msg)


    # ----- DRIVE -----
    #Expects string of X,Y,Z from goal
    def goal_callback(self, goal:str):
        target = goal.data.split(",")
        current = self.lidar_loc_pose
        
        targetX = int(target[0])
        targetY = int(target[1])
        targetZ = int(target[2])
        self.goal_pose = [targetX, targetY, targetZ]
        curX = int(current[0])
        curY = int(current[1])
        curZ = int(current[2])

        print(targetX, targetY, targetZ, curX, curY, curZ)

        #this should mean the drone will always move toward the correct direction. If cur is bigger than target, we want negative. If target is larger, we want positive
        diffX = abs(targetX-curX)
        diffY = abs(targetY-curY)
        diffZ = abs(targetZ-curZ)
        direction = 0
        diff_msg = String()
        if diffX > 0:
            if curX > targetX:
                direction = -0.5
            else:
                direction = 0.5
            flight_time = diffX * 2.0
            self.diff = [direction, 0.0, 0.0, flight_time]
            diff_msg.data = str(direction)+",0.0,0.0,"+str(flight_time)
        elif diffY > 0:
            if curY > targetY:
                direction = -0.5
            else:
                direction = 0.5
            flight_time = diffY * 2.0
            self.diff = [0.0, direction, 0.0, flight_time]
            diff_msg.data = "0.0,"+str(direction)+",0.0,"+str(flight_time)
        elif diffZ > 0:
            if curZ > targetZ:
                direction = -0.5
            else:
                direction = 0.5
            flight_time = diffZ * 2.0 
            self.diff = [0.0, 0.0, direction, flight_time]
            diff_msg.data = "0.0,0.0,"+str(direction)+","+str(flight_time)
        self.drive.publish(diff_msg)
        self.driving = True

    def close_callback(self, msg):
        if self.mode == Mode.LOCALIZE:
            return
        target = self.goal_pose
        current = self.lidar_loc_pose
        target_vec = np.array(target)
        current_vec = np.array(current)
        
        norm = np.linalg.norm(current_vec - target_vec)
        if 0 < norm and norm <= 3:
            targetX = int(target[0])
            targetY = int(target[1])
            targetZ = int(target[2])

            curX = int(current[0])
            curY = int(current[1])
            curZ = int(current[2])
            
            #this should mean the drone will always move toward the correct direction. If cur is bigger than target, we want negative. If target is larger, we want positive
            diffX = abs(targetX-curX)
            diffY = abs(targetY-curY)
            diffZ = abs(targetZ-curZ)

            direction = 0
            diff_msg = String()
            if diffX > 0:
                if curX > targetX:
                    direction = -0.5
                else:
                    direction = 0.5
                self.diff = [direction, 0.0, 0.0, 1.0]
                diff_msg.data = str(direction)+",0.0,0.0,1.0"
            elif diffY > 0:
                if curY > targetY:
                    direction = -0.5
                else:
                    direction = 0.5
                self.diff = [0.0, direction, 0.0, 1.0]
                diff_msg.data = "0.0,"+str(direction)+",0.0,1.0"
            elif diffZ > 0:
                if curZ > targetZ:
                    direction = -0.5
                else:
                    direction = 0.5
                self.diff = [0.0, 0.0, direction, 1.0]
                diff_msg.data = "0.0,0.0,"+str(direction)+",1.0"
            self.drive.publish(diff_msg)
        else:
            self.driving = False
            if self.diff[2] != 0.0:
                new_guess = String()
                new_guess.data = f"{self.lidar_loc_pose[0]},{self.lidar_loc_pose[1]}"
                self.update_lidar.publish(new_guess)

            pose_msg = String()
            pose_msg.data = f"True,{self.lidar_loc_pose[0]},{self.lidar_loc_pose[1]},{self.lidar_loc_pose[2]}" 
            self.pose_vec.publish(pose_msg)

    #----- EVENT LOOP -----
    def timer_callback(self):
        self.get_logger().info(f"GoalPose: {self.goal_pose}, Believed Pose: {self.global_odom_pose}, {self.lidar_loc_pose} Diff: {self.diff}")
    
def main(args=None):
    rclpy.init(args=args)
    node = Brain()
    time.sleep(5)
    enable_msg = Bool()
    enable_msg.data = True
    node.enable.publish(enable_msg)
    hover = String()
    hover.data = "0.0,0.0,0.5,2.5"
    node.driving = True
    node.drive.publish(hover)
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
        