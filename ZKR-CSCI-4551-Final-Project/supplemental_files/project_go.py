#
# Build file for term project CSCI_4551, FA 2026
#
# Zach Strahan, Kellan Henry
#

#----- DEPENDENCIES -----
import random
import mazecarver as mz
import numpy as np
import sys
import shutil
import pathlib
import open3d as o3d
import math
import time
import copy
import pickle

#----- HELPER FUNCS -----
def make_config(model_name: str):
    return f"""<?xml version="1.0"?>
<model>
    <name>{model_name}</name>
    <version>1.0</version>
    <sdf version="1.6">model.sdf</sdf>
    <author>
        <name>Your Name</name>
        <email>your.email@domain.com</email>
    </author>
    <description>A template for a ROS 2 / Gazebo model referencing an STL file.</description>
    </model>
"""

def make_sdf(model_name: str):
    return f"""<?xml version="1.0" ?>
<sdf version="1.6">
    <model name="{model_name}">
        <!-- Set to true if it shouldn't move or react to gravity -->
        <static>true</static> 

        <link name="base_link">
            <!-- Offset position (x y z r p y) of the link relative to model origin -->
            <pose>0 0 0 0 0 0</pose>



            <!-- 1. Collision boundaries (Handles physical interactions) -->
            <collision name="collision">
                <geometry>
                <mesh>
                    <!-- Relative URI syntax based on Gazebo model folder structure -->
                    <uri>model://{model_name}/meshes/{model_name}.stl</uri>
                    <!-- STL files are often modeled in mm. Scale to meters (0.001) if necessary -->
                    <scale>1.0 1.0 1.0</scale> 
                </mesh>
                </geometry>
            </collision>

            <!-- 2. Visual appearance (What you see in the simulator) -->
            <visual name="visual">
                <transparency>0.5</transparency>
                <geometry>
                <mesh>
                    <uri>model://{model_name}/meshes/{model_name}.stl</uri>
                    <scale>1.0 1.0 1.0</scale> 
                </mesh>
                </geometry>
                <material>
                    <ambient>0.2 0.4 0.8 1.0</ambient>
                    <diffuse>0.2 0.4 0.8 0.5</diffuse>
                    <specular>0.1 0.1 0.1 1.0</specular>
                </material>
            </visual>
        </link>
    </model>
</sdf>
"""

def make_world(model_name:str, drone_path:str, drone_pose:str):
    return f"""<?xml version="1.0" ?>
<sdf version="1.8">
  <world name="my_custom_world">

    <!-- Core Gazebo Sim System Plugins -->
    <physics name="1ms" type="ignored">
      <max_step_size>0.001</max_step_size>
      <real_time_factor>1.0</real_time_factor>
    </physics>
    <plugin filename="gz-sim-physics-system" name="gz::sim::systems::Physics"/>
    <plugin filename="gz-sim-user-commands-system" name="gz::sim::systems::UserCommands"/>
    <plugin filename="gz-sim-scene-broadcaster-system" name="gz::sim::systems::SceneBroadcaster"/>

    <!-- Lighting -->
    <light type="directional" name="sun">
      <cast_shadows>true</cast_shadows>
      <pose>0 0 10 0 0 0</pose>
      <diffuse>0.8 0.8 0.8 1</diffuse>
      <specular>0.2 0.2 0.2 1</specular>
      <direction>-0.5 0.1 -0.9</direction>
    </light>

    <!-- Ground Plane -->
    <model name="ground_plane">
      <static>true</static>
      <link name="link">
        <collision name="collision">
          <geometry>
            <plane>
              <normal>0 0 1</normal>
              <size>100 100</size>
            </plane>
          </geometry>
        </collision>
        <visual name="visual">
          <geometry>
            <plane>
              <normal>0 0 1</normal>
              <size>100 100</size>
            </plane>
          </geometry>
          <material>
            <ambient>0.8 0.8 0.8 1</ambient>
            <diffuse>0.8 0.8 0.8 1</diffuse>
          </material>
        </visual>
      </link>
    </model>

    <include>
        <uri>model://{model_name}</uri>
        <name>{model_name}</name>
        <pose>0 0 0 0 0 0</pose>
    </include>

    <include>
      <uri>model://{drone_path}</uri>
      <pose>{drone_pose}</pose>
      <plugin
    filename="gz-sim-multicopter-control-system"
    name="gz::sim::systems::MulticopterVelocityControl">
    <robotNamespace>X3</robotNamespace>
    <commandSubTopic>cmd_vel</commandSubTopic>
    <enableSubTopic>enable</enableSubTopic>
    <comLinkName>X3/base_link</comLinkName>
    <velocityGain>2.7 2.7 2.7</velocityGain>
    <attitudeGain>2 3 0.15</attitudeGain>
    <angularRateGain>0.4 0.52 0.18</angularRateGain>
    <maximumLinearAcceleration>2 2 2</maximumLinearAcceleration>

    <rotorConfiguration>
      <rotor>
        <jointName>X3/rotor_0_joint</jointName>
        <forceConstant>8.54858e-06</forceConstant>
        <momentConstant>0.016</momentConstant>
        <direction>1</direction>
      </rotor>
      <rotor>
        <jointName>X3/rotor_1_joint</jointName>
        <forceConstant>8.54858e-06</forceConstant>
        <momentConstant>0.016</momentConstant>
        <direction>1</direction>
      </rotor>
      <rotor>
        <jointName>X3/rotor_2_joint</jointName>
        <forceConstant>8.54858e-06</forceConstant>
        <momentConstant>0.016</momentConstant>
        <direction>-1</direction>
      </rotor>
      <rotor>
        <jointName>X3/rotor_3_joint</jointName>
        <forceConstant>8.54858e-06</forceConstant>
        <momentConstant>0.016</momentConstant>
        <direction>-1</direction>
      </rotor>
    </rotorConfiguration>
  </plugin>

  <plugin filename="gz-sim-sensors-system" name="gz::sim::systems::Sensors">
    <render_engine>ogre</render_engine>
  </plugin>

  <plugin filename="gz-sim-imu-system" name="gz::sim::systems::Imu"></plugin>

  <plugin filename="gz-sim-air-pressure-system" name="gz::sim::systems::AirPressure"></plugin>

  <plugin
    filename="gz-sim-multicopter-motor-model-system"
    name="gz::sim::systems::MulticopterMotorModel">
    <robotNamespace>X3</robotNamespace>
    <jointName>X3/rotor_0_joint</jointName>
    <linkName>X3/rotor_0</linkName>
    <turningDirection>ccw</turningDirection>
    <timeConstantUp>0.0125</timeConstantUp>
    <timeConstantDown>0.025</timeConstantDown>
    <maxRotVelocity>800.0</maxRotVelocity>
    <motorConstant>8.54858e-06</motorConstant>
    <momentConstant>0.016</momentConstant>
    <commandSubTopic>gazebo/command/motor_speed</commandSubTopic>
    <motorNumber>0</motorNumber>
    <rotorDragCoefficient>8.06428e-05</rotorDragCoefficient>
    <rollingMomentCoefficient>1e-06</rollingMomentCoefficient>
    <motorSpeedPubTopic>motor_speed/0</motorSpeedPubTopic>
    <rotorVelocitySlowdownSim>10</rotorVelocitySlowdownSim>
    <motorType>velocity</motorType>
  </plugin>

  <plugin
    filename="gz-sim-multicopter-motor-model-system"
    name="gz::sim::systems::MulticopterMotorModel">
    <robotNamespace>X3</robotNamespace>
    <jointName>X3/rotor_1_joint</jointName>
    <linkName>X3/rotor_1</linkName>
    <turningDirection>ccw</turningDirection>
    <timeConstantUp>0.0125</timeConstantUp>
    <timeConstantDown>0.025</timeConstantDown>
    <maxRotVelocity>800.0</maxRotVelocity>
    <motorConstant>8.54858e-06</motorConstant>
    <momentConstant>0.016</momentConstant>
    <commandSubTopic>gazebo/command/motor_speed</commandSubTopic>
    <motorNumber>1</motorNumber>
    <rotorDragCoefficient>8.06428e-05</rotorDragCoefficient>
    <rollingMomentCoefficient>1e-06</rollingMomentCoefficient>
    <motorSpeedPubTopic>motor_speed/1</motorSpeedPubTopic>
    <rotorVelocitySlowdownSim>10</rotorVelocitySlowdownSim>
    <motorType>velocity</motorType>
  </plugin>

  <plugin
    filename="gz-sim-multicopter-motor-model-system"
    name="gz::sim::systems::MulticopterMotorModel">
    <robotNamespace>X3</robotNamespace>
    <jointName>X3/rotor_2_joint</jointName>
    <linkName>X3/rotor_2</linkName>
    <turningDirection>cw</turningDirection>
    <timeConstantUp>0.0125</timeConstantUp>
    <timeConstantDown>0.025</timeConstantDown>
    <maxRotVelocity>800.0</maxRotVelocity>
    <motorConstant>8.54858e-06</motorConstant>
    <momentConstant>0.016</momentConstant>
    <commandSubTopic>gazebo/command/motor_speed</commandSubTopic>
    <motorNumber>2</motorNumber>
    <rotorDragCoefficient>8.06428e-05</rotorDragCoefficient>
    <rollingMomentCoefficient>1e-06</rollingMomentCoefficient>
    <motorSpeedPubTopic>motor_speed/2</motorSpeedPubTopic>
    <rotorVelocitySlowdownSim>10</rotorVelocitySlowdownSim>
    <motorType>velocity</motorType>
  </plugin>

  <plugin
    filename="gz-sim-multicopter-motor-model-system"
    name="gz::sim::systems::MulticopterMotorModel">
    <robotNamespace>X3</robotNamespace>
    <jointName>X3/rotor_3_joint</jointName>
    <linkName>X3/rotor_3</linkName>
    <turningDirection>cw</turningDirection>
    <timeConstantUp>0.0125</timeConstantUp>
    <timeConstantDown>0.025</timeConstantDown>
    <maxRotVelocity>800.0</maxRotVelocity>
    <motorConstant>8.54858e-06</motorConstant>
    <momentConstant>0.016</momentConstant>
    <commandSubTopic>gazebo/command/motor_speed</commandSubTopic>
    <motorNumber>3</motorNumber>
    <rotorDragCoefficient>8.06428e-05</rotorDragCoefficient>
    <rollingMomentCoefficient>1e-06</rollingMomentCoefficient>
    <motorSpeedPubTopic>motor_speed/3</motorSpeedPubTopic>
    <rotorVelocitySlowdownSim>10</rotorVelocitySlowdownSim>
    <motorType>velocity</motorType>
  </plugin>

  <plugin
    filename="gz-sim-navsat-system"
    name="gz::sim::systems::NavSat">
  </plugin>

  </include>
  <!-- Sets the world origin (0,0,0) to a real-world latitude/longitude -->
  <spherical_coordinates>
    <surface_model>EARTH_WGS84</surface_model>
    <world_frame_orientation>ENU</world_frame_orientation>
    <latitude_deg>44.9778</latitude_deg>
    <longitude_deg>-93.2650</longitude_deg>
    <elevation>260.0</elevation>
    <heading_deg>0</heading_deg>
  </spherical_coordinates>

  </world>
</sdf>
"""

def make_points(stl_file_path,model_name,model_size,flag):
    # Adapted from google AI summary, query "How to convert .STL to .PCD"
    # Load the STL file as a triangle mesh
    mesh = o3d.io.read_triangle_mesh(stl_file_path)
    mesh.compute_vertex_normals()
    pcd = mesh.sample_points_poisson_disk(number_of_points=math.floor(model_size**3.2))

    # Save as a .pcd file (set write_ascii=True if you need human-readable text)
    o3d.io.write_point_cloud(f"{model_name}.pcd", pcd, write_ascii=False)

    # Optional: Visualize the result
    if flag:
      o3d.visualization.draw_geometries([pcd])

def make_launch(model_name:str):
    return f"""
import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import AppendEnvironmentVariable, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node

#following incorporates elements discovered from AI summary of "How launch Gazebo from ros2 with custom models"
def generate_launch_description():
    pkg_name = 'vent_escape'
    pkg_share = get_package_share_directory(pkg_name)
    ros_gz_sim_share = get_package_share_directory('ros_gz_sim')

    world_path = os.path.join(pkg_share, 'worlds', '{model_name}_world.sdf')
    pkl_path = os.path.join(pkg_share, "map", "{model_name}.pkl")
    pcd_path = os.path.join(pkg_share, "map", "{model_name}.pcd")
    models_path = os.path.join(pkg_share, 'models')
    config_file = os.path.join(pkg_share,
        "config",
        "ekf_navsat_config.yaml"
    )

    # Add your package's models directory so Gazebo finds model:// URIs
    set_gz_resource_path = AppendEnvironmentVariable(
        name='GZ_SIM_RESOURCE_PATH',
        value=models_path
    )

    # Launch Gazebo Harmonic with your custom world (-r runs the simulation immediately)
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(ros_gz_sim_share, 'launch', 'gz_sim.launch.py')
        ),
        launch_arguments={{'gz_args': f'-r {{world_path}}'}}.items(),
    )

    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=['/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',
                   '/X3/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist',
                   '/X3/enable@std_msgs/msg/Bool]gz.msgs.Boolean',
                   '/X3/lidar/points@sensor_msgs/msg/PointCloud2[gz.msgs.PointCloudPacked',
                   '/X3/navsat@sensor_msgs/msg/NavSatFix[gz.msgs.NavSat',
                   '/X3/air_pressure@sensor_msgs/msg/FluidPressure[gz.msgs.FluidPressure',
                   '/X3/imu@sensor_msgs/msg/Imu[gz.msgs.IMU'
                   ],
        output='screen'
    )

    #NODES
    covar = Node(
        package = pkg_name,
        executable= 'gps_add_covar',
        name = "gps_covariance_adder",
        output='screen',
        parameters=[{{'use_sim_time': True}}]
    )
    barom_to_z = Node(
        package=pkg_name,
        executable='barom_to_z',
        name = "baromZ",
        output='screen',
        parameters=[{{'use_sim_time': True}}]
    )
    cmd_vel_odom = Node(
        package=pkg_name,
        executable='cmd_vel_odom',
        name = "cmd_vel_odom",
        output='screen',
        parameters=[{{'use_sim_time': True}}]
    )
    ekf_local= Node(
        package= "robot_localization",
        executable='ekf_node',
        name = "ekf_local",
        output='screen',
        parameters=[{{'use_sim_time': True}}, config_file]
    )
    ekf_global= Node(
        package="robot_localization",
        executable='ekf_node',
        name = "ekf_global",
        output='screen',
        parameters=[{{'use_sim_time': True}}, config_file]
    )
    navsat= Node(
        package= "robot_localization",
        executable='navsat_transform_node',
        name = "navsat_transform_node",
        output='screen',
        parameters=[{{'use_sim_time': True}}, config_file],
        remappings=[('/imu', '/X3/imu'), ("/gps/fix", "/X3/navsat_fixed")]
    )
    drive = Node(
        package=pkg_name,
        executable="drive",
        name = "drive_node",
        output='screen',
        parameters=[{{'use_sim_time': True}}]
    )
    brain = Node(
        package=pkg_name,
        executable='brain',
        name = "brain_node",
        output='screen',
        parameters=[{{'use_sim_time': True}}]
    )
    goal_pose = Node(
        package=pkg_name,
        executable='goal_pose',
        name = "goal_pose",
        output='screen',
        parameters=[{{'use_sim_time': True, "pkl_path": pkl_path}}]
    )

    init_p = Node(
        package=pkg_name,
        executable='init_pose',
        name = 'initial_pose_node',
        output='screen',
        parameters=[{{'use_sim_time': True}}]
    )

    # obstacle_avoidance = Node(
    #     package=pkg_name,
    #     executable='EDIT-ME: Node.py name',
    #     name = "EDIT-ME: NAME",
    #     parameters=[{{'use_sim_time': True}}]
    # )
    
    return LaunchDescription([
        set_gz_resource_path,
        gazebo,
        bridge,
        covar,
        barom_to_z,
        cmd_vel_odom,
        ekf_local,
        ekf_global,
        navsat,
        drive,
        brain,
        goal_pose,
        init_p,
    ])
"""

#----- MAIN -----
#Error check on CL Args        
if (len(sys.argv)<3):
  print("Error: Bad Args")
  print("Usage: python3 project_go.py mapsize model_name")
  print("EG: python3 project_go.py 80 myModel")
  print("Optional args: -s to display pcd")
  print("EG: python3 project_go.py 80 myModel -s")
  sys.exit(1)

#init variables
starttime = time.time()
model_name = sys.argv[2]
flag = False
if len(sys.argv) == 4:
    if sys.argv[3] == "-s":
        flag = True
cleanFlag = True
if len(sys.argv) == 5:
    if sys.argv[4] == "-d":
      cleanFlag = False
curDir = str(pathlib.Path.cwd()) #get working Dir

#create directories
print("Building Directories", end= " ")
pathlib.Path(curDir + "/Project_Assets").mkdir(parents=True, exist_ok=True)
pathlib.Path(curDir + "/Project_Assets/Gazebo_resources").mkdir(parents=True, exist_ok=True)
pathlib.Path(curDir + "/Project_Assets/Gazebo_resources/models").mkdir(parents=True, exist_ok=True)
pathlib.Path(curDir + f"/Project_Assets/Gazebo_resources/models/{model_name}").mkdir(parents=True, exist_ok=True)
pathlib.Path(curDir + f"/Project_Assets/Gazebo_resources/models/{model_name}/meshes").mkdir(parents=True, exist_ok=True)
pathlib.Path(curDir + "/Project_Assets/Gazebo_resources/worlds").mkdir(parents=True, exist_ok=True)
pathlib.Path(curDir + "/Project_Assets/Gazebo_resources/launch").mkdir(parents=True, exist_ok=True)
print("-- Done")

#create maze
print("Creating Maze", end= " ")
mode = 1
size = int(sys.argv[1])
shape = (size,size,size)
matrix = np.zeros(shape, dtype=bool)
maze, graph, mesh_pos = mz.Carve(matrix, mode, cleanFlag)
matrix = 1 - matrix
print("-- Done")

#create maze STL and Graph Pickle
print(f"Creating {model_name}.stl and {model_name}.pkl", end= " ")
mz.CreateMesh(maze,graph,model_name,mesh_pos)
print("-- Done")

#Create path variables for shutil
stl_file = curDir + (f"/{model_name}"+".stl")
pkl_file = curDir + (f"/{model_name}"+".pkl")
meshDir = curDir + f"/Project_Assets/Gazebo_resources/models/{model_name}/meshes"
modelDir = curDir + f"/Project_Assets/Gazebo_resources//models/{model_name}"
simModDir = curDir + "/Project_Assets/Gazebo_resources/models"
assetsDir = curDir + "/Project_Assets"
worldDir = curDir + "/Project_Assets/Gazebo_resources/worlds"
drone_path = curDir + "/X3"
launchDir = curDir + "/Project_Assets/Gazebo_resources/launch"
shutil.move(stl_file,meshDir)
shutil.move(pkl_file, assetsDir)

#creates map config
print("Creating model.config", end= " ")
with open("model.config","w") as file:
    file.write(make_config(model_name))
conf_file = curDir + ("/model.config")
shutil.move(conf_file, modelDir)
print("-- Done")

#create map Sdf
print("Creating model.sdf", end= " ")
with open("model.sdf", "w") as file:
    file.write(make_sdf(model_name))
sdf_file = curDir + (f"/model.sdf")
shutil.move(sdf_file, modelDir)
shutil.copytree(drone_path,simModDir+"/X3", dirs_exist_ok=True)
print("-- Done")

#print("Doing distance work")
# pose_init = False
# while not pose_init:
#   flight_distance = random.randint(150,250)
#   #All legal points from starting box of "-10,-10,1" lie at x+y+abs(z-1)= DIST-20 are solutions, where x,y,z must be positive and z>1. Upper bounds of MAPSIZE
#   #Generate all possile points
#   #Adapted to general form from a Gemini walkthrough of "Find all points in 1st octanct at taxicab distance 150 from point -10,-10,1"
#   points_at_dist  = [
#       (x, y, z)
#       for x in range(1, size)
#       for y in range(1, size)
#       if 2 <= (z:=flight_distance - x - y) <= size-1
#   ]

#   legal_points = []
#   for point in points_at_dist:
#       if matrix[point[0],point[1],point[2]] == 1:
#           legal_points.append(point)

#   num_points = len(legal_points)
#   if num_points > 0:
#       pose_init = True
# print(f"Choosing from {num_points} valid starting locations")

# starting_point = legal_points[random.randint(0,num_points)]
# min_point = []
# min_score = math.inf
# for node in graph.dict.values():
#     score = math.dist(starting_point, node.pos[:3])
#     if score < min_score:
#         min_score = score
#         min_point = copy.deepcopy(node.pos)

#this will be ground truth of the drone's initial pose
randomkey = random.choice(list(graph.dict.keys()))
pos = graph.dict[randomkey].pos
xpos = str(pos[0])
ypos = str(pos[1])
zpos = str(pos[2])
print(f"Starting Pose Ground Truth: {pos[:3]}")
#print(f"Flight Distance: {flight_distance}m")

#make pkl for scan match
# print(f"Creating landings.pkl", end=" ")
# with open("landings.pkl", "wb") as file:
#   pickle.dump(legal_points, file)
# lndpkl = curDir + "/landings.pkl"
# shutil.move(lndpkl,assetsDir)
# print("-- Done")

#create world file
print(f"Creating {model_name}_world.sdf", end= " ")
with open(f"{model_name}_world.sdf", "w") as file:
    file.write(make_world(model_name, drone_path, xpos + " " + ypos + " " + zpos + " " + "0 0 0"))
world_file = curDir + (f"/{model_name}_world.sdf")
shutil.move(world_file, worldDir)
print("-- Done")

#create launch
print("Creating sim.launch.py", end= " ")
with open("sim.launch.py", "w") as file:
    file.write(make_launch(model_name))
launch_file = curDir + "/sim.launch.py"
shutil.move(launch_file, launchDir)
print("-- Done")

# create pcd
print(f"Creating {model_name}.pcd NOTE: This could take a few minutes for large maps")
stl_file = curDir + f"/Project_Assets/Gazebo_resources/models/{model_name}/meshes" + (f"/{model_name}"+".stl")
make_points(stl_file, model_name,size,flag)
pcd_fil = curDir + (f"/{model_name}"+".pcd")
shutil.move(pcd_fil,assetsDir)
stoptime = time.time()

print(f"All assets built: {int(stoptime)-int(starttime)} secs")
