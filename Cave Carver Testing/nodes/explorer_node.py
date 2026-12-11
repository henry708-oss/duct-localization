# Subscribe to brain publishing on certainty 
# certainty publish a float between 0 and 1..
# as long as the number is less than .9 keep running 
# send a command to localize 
# publish to local that tells the local to run and moves the drone 
class explorer(Node):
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
  