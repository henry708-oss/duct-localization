import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
# from geometry_msgs.msg import Twist # built in lidar from gazebo text lidar from the drone
# figure out the message 
# Implemented by Paul Rotsen Piandong


class obstacle_avoidance(Node):
# internal logic through this node -- brain_callback
# lidar -- what topic the lidar is publishing
# position --> doesn't go through a certain thresold
# if it does change the internal node to publish 0 and run a check every half a second if it's safe or not. if not send another 
# 1 for safe/true 0 unsafe/false
# all python

# thresold of 25 cm and if the lidar distance is less than 20 cm in any direction then we're close to obstacles
#Want the robot to tell us which is the closest obstacle --> front, back, left or right under the distant thresold which is 25 cm


    # this is from drive_node that needs editing
    def __init__(self):
        super().__init__('object_avoidance_node')
        
        self.subscription = self.create_subscription(LaserScan, 'scan',
        self.lidar_callback, 10)
        self.pub = self.create_publisher(
            Bool, 
            'safe', 
            10) # from MRS_msgs, needed by MRS_UAV
        self.safe_distance = 0.10
        self.clear = True
        self.timer = self.create_timer(0.05, self.timer_callback)


    def lidar_callback(self, msg):
        ranges = msg.ranges
        min_distance = min(ranges)
        
        if min_disance < self.safe_distance:
            # Obstacle detected
            self.clear = False
            # ....

    def timer_callback(self):
        self.pub.publish(self.clear)
    

def main(args=None):
    rclpy.init(args=args)
    node = obstacle_avoidance()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()

# Explorer Node 
'''
Reference:
youtube.com/watcg>v=kL7RngVhKw8
# Subscribe to brain publishing on certainty 
# certainty publish a float between 0 and 1..
# as long as the number is less than .9 keep running 
# send a command to localize 
# publish to local that tells the local to run and moves the drone
'''
  