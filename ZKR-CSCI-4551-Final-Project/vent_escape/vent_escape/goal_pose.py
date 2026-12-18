# Copyright 2016 Open Source Robotics Foundation, Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

# goal pose node by Kellen Henry
# waits for poses from the brain
# that are only sent when the drone is sure its at a goal
# this node constructs a path given the known intersection graph
# and pops off goals to send to the brain one by one as the brain sends more poses

import rclpy
import graph as g
import pickle
from rclpy.node import Node

from std_msgs.msg import String

# def get_valid(drone_pos, start_pos):
#     cx = round((drone_pos[0] - start_pos[0]) / 3)


class GoalPoseNode(Node):

    def __init__(self):
        super().__init__('goal_pose')
        self.declare_parameter("pkl_path", "map.pkl")
        pkl_path = self.get_parameter("pkl_path").get_parameter_value().string_value
        self.subscription = self.create_subscription(
            String,
            '/believed_pose',
            self.listener_callback,
            10)
        self.subscription  # prevent unused variable warning
        self.publisher_ = self.create_publisher(String, '/goal_pose', 10)

        with open(f"{pkl_path}.pkl", "rb") as file:
            self.graph = pickle.load(file)
        
        self.distances = g.pathfind(self.graph, self.graph.start)

        self.path = None
        self.next = None
        print("Done init")

    def listener_callback(self, msg):
        data = msg.data.split(",")
        print(data)
        match data[0]:
            case "True":
                believed = [int(data[1]), int(data[2]), int(data[3])]
                if self.path == None:
                    self.path = g.get_path(self.graph, self.distances, self.graph.start, self.graph.dict[data[1] + "," + data[2] + "," + data[3]])
                    self.next = (self.path.pop()).pos[:3]
                
                if believed == self.next:
                    self.next = (self.path.pop()).pos[:3]
                    msg = String()
                    msg.data = f"{self.next[0]},{self.next[1]},{self.next[2]}"
                    self.publisher_.publish(msg)
                    self.get_logger().info('Publishing: "%s"' % msg.data)
                else:
                    next_pos = f"{self.next[0]},{self.next[1]},{self.next[2]}"
                    self.get_logger().info('Waiting until is reached: "%s"' % next_pos)
            case "False":
                pass
            case _:
                pass


def main(args=None):
    rclpy.init(args=args)

    goal_pose = GoalPoseNode()

    rclpy.spin(goal_pose)

    goal_pose.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
