# The central data processing node for drone goal orientation
#
# Authored by Zach Strahan & Kellen Henry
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

class Mode(Enum):
    EXPLORE = 0
    ESCAPE = 1

class Brain(Node):
    def __init__(self):
        super().__init__('brain_node')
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