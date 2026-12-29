"""Expose motor START/STOP for RELAX through an existing middleware."""
from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    robot_share = Path(get_package_share_directory('advrf_ros2_relax_bringup'))
    common = Path(get_package_share_directory('advrf_ros2_bringup')) / 'launch/backend_middleware.launch.py'
    arguments = ('namespace', 'robot_config', 'robot_description_file', 'control_mode', 'service_timeout', 'start_motors')

    return LaunchDescription([
        # Robot namespace.
        DeclareLaunchArgument(
            'namespace',
            default_value='/advrf/relax',
            description='Robot ROS namespace',
        ),
        # Robot configuration.
        DeclareLaunchArgument(
            'robot_config',
            default_value=str(robot_share / 'config/robot/robot_config.yaml'),
            description='YAML file with motor IDs, gain profiles and optional operating limits',
        ),
        DeclareLaunchArgument(
            'robot_description_file',
            default_value=str(robot_share / 'urdf/relax.urdf.xacro'),
            description='URDF or Xacro model with joint limits',
        ),
        # Backend.
        DeclareLaunchArgument(
            'control_mode',
            default_value='',
            description='Motor control profile; empty uses the robot configuration default',
        ),
        DeclareLaunchArgument(
            'service_timeout',
            default_value='3.0',
            description='Maximum time in seconds to wait for the middleware service',
        ),
        DeclareLaunchArgument(
            'start_motors',
            default_value='false',
            choices=['true', 'false'],
            description='Request motor startup through the middleware backend',
        ),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(str(common)),
            launch_arguments={name: LaunchConfiguration(name) for name in arguments}.items(),
        ),
    ])
