# The central data processing node for drone goal orientation
#
# Authored by Zach Strahan
#
#
# Brain is subscribed to Localizer, goal_pose and status
# Brain publishes a string of the form "BOOL,X,Y,Z"
#



from enum import Enum
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from geometry_msgs.msg import PoseWithCovarianceStamped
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
        self.axis = ""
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

        self.found = self.create_subscriber(
            #localizer args 2
        )

        self.goal = self.create_subscriber(
            String,
            self.goal_callback,
            10
        )
        
        self.timer = self.create_timer(0.5, self.timer_callback)


    #----- LOCALIZE -----
    def local_callback(self, pose:PoseWithCovarianceStamped):
        if not self.localize:
            #Gather data from message
            x = str(pose.pose.pose.position.x)
            y = str(pose.pose.pose.position.y)
            z = str(pose.pose.pose.position.z)
            #convert to expected form
            local_pose = f"{x},{y},{z}"
            self.potens_pose = local_pose
            self.localize = True
            self.cert_pose = str(self.localize)+","+self.potens_pose

    # ----- DRIVE -----
    #Expects string of X,Y,Z from goal
    def goal_callback(self, goal:str):
        self.goal = goal
        target = goal.split(",")
        current = self.cert_pose.split(",") #this has a leading bool value. Pose begins at current[1]
        targetX = float(target[0])
        targetY = float(target[1])
        targetZ = float(target[2])
        curX = float(target[1])
        curY = float(target[2])
        curZ = float(target[3])

        #this should mean the drone will always move toward the correct direction. If cur is bigger than target, we want negative. If target is larger, we want positive
        diffX = targetX-curX
        diffY = targetY-curY
        diffZ = targetZ-curZ
        direction = 0

        #The value here will translate to m/s, so we don't want to go too fast. Each "Block" of the maze is 1m cubed, so 1m/s is actually pretty quick in our maze.
        vector = max(diffX,diffY,diffZ)
        if vector == diffX:
            if diffX < 0:
                direction = -0.5
            else:
                direction = 0.5
            self.diff = str(direction)+",0.0,0.0"
        elif vector == diffY:
            if diffY < 0:
                direction = 0.5
            else:
                direction = -0.5
            self.diff = "0.0,"+str(direction)+",0.0"
        elif vector == diffZ:
            if diffZ < 0:
                direction = -0.5
            else:
                direction = 0.5
            self.diff = "0,0,"+str(direction) 
               
    #----- EVENT LOOP -----
    def timer_callback(self):
        self.get_logger().info(f"GoalPose: {self.goal}, Believed Pose: {self.potens_pose}")
        self.pose_vec.pub(self.cert_pose)
        self.drive.pub(self.axis)


def main(args=None):
    rclpy.init(args=args)
    node = Brain()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()