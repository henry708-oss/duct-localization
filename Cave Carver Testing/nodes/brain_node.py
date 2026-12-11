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

class Mode(Enum):
    EXPLORE = 0
    ESCAPE = 1

class Brain(Node):
    def __init__(self):
        super().__init__('Overseer')
        self.goal_pose = ""
        self.localized = False
        self.pose = ""
        self.axis = ""
        self.mode = Mode.EXPLORE

        #publishes "BOOL,X,Y,Z"
        self.pose_vec = self.create_publisher(
            #type, 
            #Topic, 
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

        self.status = self.create_subscriber(
            #status Node args
        )

        self.local =  self.create_subscriber(
            #locailizer args 
        )

        self.found = self.create_subscriber(
            #localizer args 2
        )

        self.goal = self.create_subscriber(
            #goal_pose args
            self.goal_callback,
            10
        )
        self.timer = self.create_timer(0.1, self.timer_callback)
    
    #Expects string of X,Y,Z from goal
    def goal_callback(self, goal:str):
        target = goal.split(",")
        current = self.pose.split(",") #this has a leading bool value. Pose begins at current[1]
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

        vector = max(diffX,diffY,diffZ)
        if vector == diffX:
            if diffX < 0:
                direction = -1
            else:
                direction = 1
            self.diff = str(direction)+",0,0"
        elif vector == diffY:
            if diffY < 0:
                direction = -1
            else:
                direction = 1
            self.diff = "0,"+str(direction)+",0"
        elif vector == diffZ:
            if diffZ < 0:
                direction = -1
            else:
                direction = 1
            self.diff = "0,0,"+str(direction) 
               

    def timer_callback(self):
        self.pose_vec.pub(self.pose)
        self.drive.pub(self.axis)



def main(args=None):
    rclpy.init(args=args)
    node = Brain()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()