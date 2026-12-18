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
    pickle_path = os.path.join(pkg_share, "map", "world-name.pkl")
    pcd_path = os.path.join(pkg_share, "map", "world-name.pcd")
    models_path = os.path.join(pkg_share, 'models')
    config_file = os.path.join(pkg_share, ''
        get_package_share_directory(pkg_name),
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
        parameters=[{'use_sim_time': True}]
    )
    barom_to_z = Node(
        package=pkg_name,
        executable='barom_to_z',
        name = "baromZ",
        output='screen',
        parameters=[{'use_sim_time': True}]
    )
    cmd_vel_odom = Node(
        package=pkg_name,
        executable='cmd_vel_odom',
        name = "cmd_vel_odom",
        output='screen',
        parameters=[{'use_sim_time': True}]
    )
    ekf_local= Node(
        package= "robot_localization",
        executable='ekf_local',
        name = "ekf_local",
        output='screen',
        parameters=[{'use_sim_time': True}, config_file]
    )
    ekf_global= Node(
        package="robot_localization",
        executable='ekf_global',
        name = "ekf_global",
        output='screen',
        parameters=[{'use_sim_time': True}, config_file]
    )
    navsat= Node(
        package= "robot_localization",
        executable='navsat_transform',
        name = "navsat_transform_node",
        output='screen',
        parameters=[{'use_sim_time': True}, config_file]
    )
    drive = Node(
        package=pkg_name,
        executable="drive",
        name = "drive_node",
        output='screen',
        parameters=[{'use_sim_time': True}]
    )
    brain = Node(
        package=pkg_name,
        executable='brain',
        name = "brain_node",
        output='screen',
        parameters=[{'use_sim_time': True}]
    )
    goal_pose = Node(
        package=pkg_name,
        executable='goal_pose',
        name = "goal_pose",
        output='screen',
        parameters=[{'use_sim_time': True, "pkl_path": pkl_path}]
    )

    liadar_loc = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory("lidar_localization_ros2"),
                "launch",
                'lidar_localization.launch.py'
            )
        ),
        launch_arguments={
            "map_path": pcd_path,
            "cloud_topic": "/X3/lidar/points",
            "imu_topic": "/X3/imu",
            "odom_topic": "/odometry/filtered",
            "base_frame_id": "X3/base_link",
            "global_frame_id": "map"
            "odom_frame_id": "odom",
            "use_sim_time": True,
        }.items()
    )
    init_p = Node(
        package=pkg_name,
        executable='init_pose',
        name = "initial_pose_node',
        output='screen',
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
        barom_to_z,
        cmd_vel_odom,
        ekf_local,
        ekf_global,
        navsat,
        drive,
        brain,
        goal_pose,
        lidar_loc,
        init_p,
    ])


