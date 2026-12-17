import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from std_msgs.msg import String, Bool
from sensor_msgs.msg import PointCloud2
from sensor_msgs_py import point_cloud2
import numpy as np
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
        
        self.subscription = self.create_subscription(PointCloud2, 
            '/X3/lidar/points',
        self.lidar_callback, qos_profile_sensor_data)
        self.pub = self.create_publisher(
            Bool, 
            '/safe', 
            10)
        self.safe_distance = 0.15 # in meters
        self.clear = True
        self.timer = self.create_timer(0.05, self.timer_callback)


    def lidar_callback(self, msg):

        points = point_cloud2.read_points_numpy(
            msg, field_names=("x", "y", "z"), skip_nans=True
        )
        clean_points = points[np.isfinite(points).all(axis=1)]
        # Squared distances of the lidar points
        squared_distances = np.sum(clean_points**2, axis=1)

        # Filter lidar points within 5cm
        clean_points = clean_points[squared_distances > 0.05**2]
        squared_distances = squared_distances[squared_distances > 0.05**2]
        min_distance = np.sqrt(np.min(squared_distances))
        # distances = {
        #     "forward": 0.5,
        #     "left": 0.8,
        #     "right": 3.5,
        #     "backward": 2.0,
        #     "up": 0.7,
        #     "down": 1.5
        # }
        distances = {}
        # Determine the closest obstacle
        for x, y, z in clean_points:
            distance = np.sqrt(x**2 + y**2 + z**2)
            axis = max(abs(x), abs(y), abs(z))

            if axis == abs(x):
                if x > 0:
                    direction = "forward"
                else:
                    direction = "backward"
            elif axis == abs(y):
                if y > 0:
                    direction = "left"
                else:
                    direction = "right"
            else:
                if z > 0:
                    direction = "up" 
                else:
                    direction = "down"
            # Store the distance to the closest obstacle in each direction
            distances[direction] = min(
                distances.get(direction, float("inf")), distance
            )
        # Obstacle detected
        if min_distance < self.safe_distance:
                self.clear = False
                # Just get the maximum value in the library for the greatest clearance
                best_direction = max(distances, key=distances.get)
                
                # The best direction could be lower than the safe distance so we have to check
                if distances[best_direction] >= self.safe_distance:
                    print(f"Best move: {best_direction}")
                else:
                    print("No safe direction available")
        else:
            self.clear = True

        #self.get_logger().info(f'Closest point distance: {min_distance:.3f} m')

    def timer_callback(self):
        safe_msg = Bool()
        safe_msg.data = self.clear
        self.pub.publish(safe_msg)
    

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
Getting the maximum value in the dictionary: https://stackoverflow.com/questions/268272/getting-key-with-maximum-value-in-dictionary 
# certainty publish a float between 0 and 1..
# as long as the number is less than .9 keep running 
# send a command to localize 
# publish to local that tells the local to run and moves the drone
'''
  