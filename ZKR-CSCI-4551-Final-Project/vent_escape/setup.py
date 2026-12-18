import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'vent_escape'

# Helper to recursively collect all files in models/ while keeping folder structure
data_files = [
    ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
    ('share/' + package_name, ['package.xml']),
    (os.path.join('share', package_name, 'launch'), glob('launch/*launch.[pxy][yma]*')),
    (os.path.join('share', package_name, 'worlds'), glob('worlds/*')),
]

#This loop was taken from a ai Summary of "How to inlcude several custom models to a gazebo launch file"
for root, dirs, files in os.walk('models'):
    if files:
        install_dir = os.path.join('share', package_name, root)
        file_paths = [os.path.join(root, f) for f in files]
        data_files.append((install_dir, file_paths))

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=data_files,
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='strah046',
    maintainer_email='strah046@umn.edu',
    description='Vent Escape for Kidnapped Drone',
    license='BSD-2-Clause',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            "gps_add_covar = vent_escape.add_covariance_node:main",
            "barom_to_z = vent_escape.barom_to_z_node:main",
            "cmd_vel_odom = vent_escape.cmdvel_odom_node:main",
            "drive = vent_escape.drive_node:main",
            "brain = vent_escape.brain_node_2:main",
            "goal_pose = vent_escape.goal_pose:main",
            "init_pose = vent_escape.initial_pose_node:main",
            'my_node_executable = my_robot_pkg.my_node_script:main',
        ],
    },
)
