# The central data processing node for drone goal orientation
#
# Authored by Zach Strahan
#
#
# Brain is subscribed to Localizer, goal_pose and status
# Brain publishes a string of the form "BOOL,X,Y,Z"
#



from enum import Enum
import math
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from geometry_msgs.msg import PoseWithCovarianceStamped
from sensor_msgs.msg import Imu, PointCloud2
from sensor_msgs_py import point_cloud2
import open3d
    #Form:
    #msg.position. =x,y,z as FLOAT64
    #msg.oriention = rotation stuff(Probably not needed for us)
    #msg.covarience = 6x6 covarmat

class Mode(Enum):
    EXPLORE = 0
    ESCAPE = 1

class Brain(Node):
    def __init__(self):
        super().__init__('Overseer')
        self.goal_pose = ""
        self.localized = False
        self.potens_pose = ""
        self.cert_pose = ""
        self.diff = ""
        self.mode = Mode.EXPLORE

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

        self.localize =  self.create_subscription(
            PoseWithCovarianceStamped,
            '/pcl_pose', #the topic rasaski's localizer uses
            self.local_callback,
            10
        )

        self.floor = self.create_subscription(
            PointCloud2,
            '/X3/floor_distance/points',
            self.floor_callback,
            10
        )

        self.update =  self.create_subscription(
            Imu,
            '/X3/imu', #the topic rasaski's localizer uses
            self.imu_callback,
            10
        )

        # self.found = self.create_subscriber(
        #    #localizer args 2
        # )

        self.goal = self.create_subscription(
            String,
            '/goal_pose',
            self.goal_callback,
            10
        )
        
        self.timer = self.create_timer(0.5, self.timer_callback)


    #----- LOCALIZE -----
    def local_callback(self, pose:PoseWithCovarianceStamped):
        #if not self.localized:
            #Gather data from message
            x = str(round(pose.pose.pose.position.x))
            y = str(round(pose.pose.pose.position.y))
            z = str(round(pose.pose.pose.position.z))
            #convert to expected form
            local_pose = f"{x},{y},{z}"
            self.potens_pose = local_pose
            self.localize = True
            self.cert_pose = str(self.localize)+","+self.potens_pose
            self.get_logger().info(f"{self.cert_pose}")

    # ----- DRIVE -----
    #Expects string of X,Y,Z from goal
    def goal_callback(self, goal:str):
        self.goal = goal.data
        target = goal.data.split(",")
        current = self.cert_pose.split(",") #this has a leading bool value. Pose begins at current[1]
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

    def floor_callback(self, msg):
        pts = point_cloud2.read_points_numpy(
            msg, field_names=('x', 'y', 'z'), skip_nans=True
        )
        if len(pts) <= 3:
            return

        pcd = open3d.geometry.PointCloud()
        pcd.points = open3d.utility.Vector3dVector(pts)
        
        plane_model, inliers = pcd.segment_plane(
            distance_threshold=0.03,
            ransac_n=3,
            num_iterations=100
        )
        a, b, c, d = plane_model

        if np.mean(xyz[inliers, 2]) < 0 and c < 0:
            a, b, c, d = -a, -b, -c, -d
        elif np.mean(xyz[inliers, 2]) > 0 and c > 0:
            a, b, c, d = -a, -b, -c, -d

        floor_distance = abs(c * (-0.08) + d) / np.sqrt(a**2 + b**2 + c**2)
        self.get_logger().info(f'Distance to floor: {floor_distance:.3f} m')

    #----- EVENT LOOP -----
    def timer_callback(self):
        self.get_logger().info(f"GoalPose: {self.goal}, Believed Pose: {self.potens_pose}, Diff: {self.diff}")
        pose_msg = String()
        pose_msg.data = self.cert_pose
        self.pose_vec.publish(pose_msg)
        

    def imu_callback(self, update):
        pass



def main(args=None):
    rclpy.init(args=args)
    node = Brain()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()