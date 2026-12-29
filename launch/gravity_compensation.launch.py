from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    share = get_package_share_directory('advrf_ros2_relax_bringup')
    common = Path(get_package_share_directory('advrf_ros2_bringup')) / 'launch'
    gravity_file = common / 'gravity_compensation.launch.py'

    arguments = [
        # Robot configuration.
        DeclareLaunchArgument(
            'robot_config',
            default_value=str(Path(share) / 'config/robot/robot_config.yaml'),
            description='YAML file with motor IDs, gain profiles and optional operating limits',
        ),
        DeclareLaunchArgument(
            'trajectory_controller_config',
            default_value=str(Path(share) / 'config/operator/moveit_controllers.yaml'),
            description=(
                'YAML file defining the trajectory controller, action and optional '
                'joint list'
            ),
        ),
        DeclareLaunchArgument(
            'controller_nodes_config',
            default_value=str(Path(share) / 'config/operator/advrf_controllers.yaml'),
            description='YAML file with ROS parameters for the controller nodes',
        ),
        # Backend.
        DeclareLaunchArgument(
            'bridge_config',
            default_value=str(Path(share) / 'config/robot/advrf_bridge.yaml'),
            description='YAML file with EtherCAT ROS bridge parameters',
        ),
        # Robot namespace.
        DeclareLaunchArgument(
            'namespace',
            default_value='/advrf/relax',
            description='Robot ROS namespace',
        ),
        # Robot configuration.
        DeclareLaunchArgument(
            'robot_description_file',
            default_value=str(Path(share) / 'urdf/relax.urdf.xacro'),
            description='URDF or Xacro robot model file; empty disables the model',
        ),
        # Gravity compensation.
        DeclareLaunchArgument(
            'gravity_config',
            default_value='',
            description='ROS parameter YAML selecting joints; empty selects all configured joints',
        ),
        DeclareLaunchArgument(
            'gain_ramp_duration',
            default_value='3.0',
            description='Duration in seconds of the gravity compensation gain ramp',
        ),
        # Backend.
        DeclareLaunchArgument(
            'start_bridge',
            default_value='false',
            choices=['true', 'false'],
            description='Launch the ROS EtherCAT bridge alongside gravity compensation',
        ),
        DeclareLaunchArgument(
            'active_tx_on_first_msg',
            default_value='false',
            choices=['true', 'false'],
            description=(
                'Bridge transmission activation on first message; empty keeps the '
                'bridge configuration'
            ),
        ),
        # Visualization.
        DeclareLaunchArgument(
            'use_rviz',
            default_value='false',
            choices=['true', 'false'],
            description='Launch RViz for robot visualization',
        ),
        DeclareLaunchArgument(
            'rviz_config',
            default_value=str(Path(share) / 'rviz/view_robot.rviz'),
            description='RViz configuration file; empty uses RViz defaults',
        ),
    ]

    bridge = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(str(common / 'backend_bridge.launch.py')),
        condition=IfCondition(LaunchConfiguration('start_bridge')),
        launch_arguments={
            'bridge_config': LaunchConfiguration('bridge_config'),
            'namespace': LaunchConfiguration('namespace'),
            'active_tx_on_first_msg': LaunchConfiguration('active_tx_on_first_msg'),
            'control_mode': 'impedance',
        }.items(),
    )
    view = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(str(common / 'robot_visualization.launch.py')),
        launch_arguments={
            'namespace': LaunchConfiguration('namespace'),
            'robot_description_file': LaunchConfiguration('robot_description_file'),
            'use_rviz': LaunchConfiguration('use_rviz'),
            'rviz_config': LaunchConfiguration('rviz_config'),
        }.items(),
    )
    gravity = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(str(gravity_file)),
        launch_arguments={
            'robot_config': LaunchConfiguration('robot_config'),
            'trajectory_controller_config': LaunchConfiguration('trajectory_controller_config'),
            'controller_nodes_config': LaunchConfiguration('controller_nodes_config'),
            'namespace': LaunchConfiguration('namespace'),
            'robot_description_file': LaunchConfiguration('robot_description_file'),
            'gravity_config': LaunchConfiguration('gravity_config'),
            'gain_ramp_duration': LaunchConfiguration('gain_ramp_duration'),
        }.items(),
    )
    return LaunchDescription(arguments + [bridge, view, gravity])
