from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    gazebo = Path(get_package_share_directory('advrf_ros2_gazebo'))
    relax = Path(get_package_share_directory('advrf_ros2_relax_bringup'))
    return LaunchDescription([
        # Simulation.
        DeclareLaunchArgument(
            'gui',
            default_value='true',
            description='Show the Gazebo graphical interface',
        ),
        DeclareLaunchArgument(
            'model_file',
            default_value=str(relax / 'urdf/relax.urdf.xacro'),
            description='URDF or Xacro robot model file used by Gazebo',
        ),
        DeclareLaunchArgument(
            'gazebo_ecat_namespace',
            default_value='/advrf/relax/ecat',
            description='EtherCAT namespace used by the Gazebo simulation',
        ),
        # Backend.
        DeclareLaunchArgument(
            'active_tx_on_first_msg',
            default_value='false',
            description='Activate simulated transmission on the first command',
        ),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(str(gazebo / 'launch/gazebo.launch.py')),
            launch_arguments={
                'model_file': LaunchConfiguration('model_file'),
                'robot_name': 'relax',
                'resource_paths': str(relax.parent),
                'gui': LaunchConfiguration('gui'),
                'gazebo_ecat_namespace': LaunchConfiguration('gazebo_ecat_namespace'),
                'active_tx_on_first_msg': LaunchConfiguration('active_tx_on_first_msg'),
            }.items(),
        ),
        Node(
            package='ros_gz_bridge',
            executable='parameter_bridge',
            arguments=['/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock'],
            output='screen',
        ),
    ])
