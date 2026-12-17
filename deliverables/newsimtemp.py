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

    world_path = os.path.join(pkg_share, 'worlds', 'EDIT-ME-WORLD.sdf')
    models_path = os.path.join(pkg_share, 'models')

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
        launch_arguments={'gz_args': f'-r {world_path}'}.items(),
    )

    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=['/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',
                   '/X3/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist',
                   '/X3/enable@std_msgs/msg/Bool]gz.msgs.Boolean',
                   '/X3/lidar/points@sensor_msgs/msg/PointCloud2[gz.msgs.PointCloudPacked',
                   '/X3/navsat@sensor_msgs/msg/NavSatFix[gz.msgs.NavSat',
                   #THE BAROMOTER ONE
                   ],
        output='screen'
    )

    #NODES
    covar = Node(
        package = pkg_name,
        executable= 'EDIT-ME: Node.py name',
        name = "EDIT-ME: NAME",
        parameters=[{'use_sim_time': True}]
    )
    pcl_gate = Node(
        package=pkg_name,
        executable='EDIT-ME: Node.py name',
        name = "EDIT-ME: NAME",
        parameters=[{'use_sim_time': True}]
    )
    cmd_vel_odom = Node(
        package=pkg_name,
        executable='EDIT-ME: Node.py name',
        name = "EDIT-ME: NAME",
        parameters=[{'use_sim_time': True}]
    )
    ekf_local= Node(
        package=pkg_name,
        executable='EDIT-ME: Node.py name',
        name = "EDIT-ME: NAME",
        parameters=[{'use_sim_time': True}]
    )
    ekf_global= Node(
        package=pkg_name,
        executable='EDIT-ME: Node.py name',
        name = "EDIT-ME: NAME",
        parameters=[{'use_sim_time': True}]
    )
    navsat= Node(
        package=pkg_name,
        executable='EDIT-ME: Node.py name',
        name = "EDIT-ME: NAME",
        parameters=[{'use_sim_time': True}]
    )
    brain = Node(
        package=pkg_name,
        executable='EDIT-ME: Node.py name',
        name = "EDIT-ME: NAME",
        parameters=[{'use_sim_time': True}]
    )
    goal_pose = Node(
        package=pkg_name,
        executable='EDIT-ME: Node.py name',
        name = "EDIT-ME: NAME",
        parameters=[{'use_sim_time': True}]
    )
    # LIDAR HAS TO GO HERE?
    init_p = Node(
        package=pkg_name,
        executable='EDIT-ME: Node.py name',
        name = "EDIT-ME: NAME",
        parameters=[{'use_sim_time': True}]
    )

    # obstacle_avoidance = Node(
    #     package=pkg_name,
    #     executable='EDIT-ME: Node.py name',
    #     name = "EDIT-ME: NAME",
    #     parameters=[{'use_sim_time': True}]
    # )
    
    return LaunchDescription([
        set_gz_resource_path,
        gazebo,
        bridge,
        covar,
        pcl_gate,
        cmd_vel_odom,
        ekf_local,
        ekf_global,
        navsat,
    ])


