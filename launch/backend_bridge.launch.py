"""RELAX paths for the shared hardware launch."""
from pathlib import Path
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    common = Path(get_package_share_directory('advrf_ros2_bringup')) / 'launch/backend_bridge.launch.py'
    return LaunchDescription([
        # Backend.
        DeclareLaunchArgument(
            'bridge_config',
            default_value=str(Path(get_package_share_directory('advrf_ros2_relax_bringup')) / 'config/robot/advrf_bridge.yaml'),
            description='YAML file with EtherCAT ROS bridge parameters',
        ),
        DeclareLaunchArgument(
            'active_tx_on_first_msg',
            default_value='',
            choices=['', 'true', 'false'],
            description=(
                'Bridge transmission activation on first message; empty keeps the '
                'bridge configuration'
            ),
        ),
        # Robot namespace.
        DeclareLaunchArgument(
            'namespace',
            default_value='/advrf/relax',
            description='Robot ROS namespace',
        ),
        # Backend.
        DeclareLaunchArgument(
            'control_mode',
            default_value='',
            description='Motor control profile; empty uses the robot configuration default',
        ),
        DeclareLaunchArgument(
            'motor_start_config',
            default_value='',
            description='Motor startup profile file; empty uses the selected bridge profile',
        ),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(str(common)),
            launch_arguments={
                name: LaunchConfiguration(name)
                for name in ('bridge_config', 'namespace', 'active_tx_on_first_msg',
                             'control_mode', 'motor_start_config')
            }.items(),
        ),
    ])
