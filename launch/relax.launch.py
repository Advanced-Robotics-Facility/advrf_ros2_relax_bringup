"""Launch RELAX controllers, operator tools and an optional backend."""

from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import EqualsSubstitution, LaunchConfiguration
from launch_ros.actions import SetParameter
from advrf_ros2_bringup.utils.topic_names import RobotTopics


ROOT = Path(get_package_share_directory('advrf_ros2_relax_bringup'))


def validate_options(context):
    if context.launch_configurations.get('ec_middleware'):
        raise ValueError('ec_middleware is no longer supported; use backend:=middleware')
    if (LaunchConfiguration('start_motors').perform(context) == 'true'
            and LaunchConfiguration('backend').perform(context) != 'middleware'):
        raise ValueError('start_motors:=true requires backend:=middleware')
    return []


def gazebo_setup(context):
    def value(name):
        return LaunchConfiguration(name).perform(context)

    return [
        SetParameter(name='use_sim_time', value=True),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(str(ROOT / 'launch/gazebo.launch.py')),
            launch_arguments={
                'gui': value('gui'),
                'model_file': value('robot_description_file'),
                'gazebo_ecat_namespace': RobotTopics(value('namespace')).ecat_namespace,
                'active_tx_on_first_msg': value('active_tx_on_first_msg') or 'false',
            }.items(),
        ),
    ]


def generate_launch_description():
    # Robot-specific files. Each argument can be overridden independently.
    arguments = [
        # Robot configuration.
        DeclareLaunchArgument(
            'robot_config',
            default_value=str(ROOT / 'config/robot/robot_config.yaml'),
            description='YAML file with motor IDs, gain profiles and optional operating limits',
        ),
        DeclareLaunchArgument(
            'trajectory_controller_config',
            default_value=str(ROOT / 'config/operator/moveit_controllers.yaml'),
            description=(
                'YAML file defining the trajectory controller, action and optional '
                'joint list'
            ),
        ),
        DeclareLaunchArgument(
            'controller_nodes_config',
            default_value=str(ROOT / 'config/operator/advrf_controllers.yaml'),
            description='YAML file with ROS parameters for the controller nodes',
        ),
        DeclareLaunchArgument(
            'joint_control_config',
            default_value=str(ROOT / 'config/operator/joystick_control.yaml'),
            description='YAML file with joystick and manual joint control parameters',
        ),
        # Backend.
        DeclareLaunchArgument(
            'bridge_config',
            default_value=str(ROOT / 'config/robot/advrf_bridge.yaml'),
            description='YAML file with EtherCAT ROS bridge parameters',
        ),
        # Robot configuration.
        DeclareLaunchArgument(
            'robot_description_file',
            default_value=str(ROOT / 'urdf/relax.urdf.xacro'),
            description='URDF or Xacro robot model file; empty disables the model',
        ),
        # Visualization.
        DeclareLaunchArgument(
            'rviz_config',
            default_value=str(ROOT / 'rviz/relax.rviz'),
            description='RViz configuration file; empty uses RViz defaults',
        ),

        # Backend and motor startup.
        DeclareLaunchArgument(
            'backend',
            default_value='external',
            choices=['external', 'bridge', 'middleware', 'gazebo'],
            description='Robot backend: external, bridge, middleware or gazebo',
        ),
        DeclareLaunchArgument(
            'start_motors',
            default_value=EqualsSubstitution(LaunchConfiguration('backend'), 'middleware'),
            choices=['true', 'false'],
            description='Request motor startup through the middleware backend',
        ),
        DeclareLaunchArgument(
            'active_tx_on_first_msg',
            default_value='',
            description=(
                'Bridge transmission activation on first message; empty keeps the '
                'bridge configuration'
            ),
        ),

        # Namespace and optional operator tools.
        DeclareLaunchArgument(
            'namespace',
            default_value='/advrf/relax',
            description='Robot ROS namespace',
        ),
        # Visualization.
        DeclareLaunchArgument(
            'use_rviz',
            default_value='true',
            description='Launch RViz for robot visualization',
        ),
        # Simulation.
        DeclareLaunchArgument(
            'gui',
            default_value='true',
            description='Show the Gazebo graphical interface',
        ),
    ]
    common = Path(get_package_share_directory('advrf_ros2_bringup')) / 'launch/robot_bringup.launch.py'
    return LaunchDescription([
        *arguments,
        OpaqueFunction(function=validate_options),
        OpaqueFunction(
            function=gazebo_setup,
            condition=IfCondition(EqualsSubstitution(LaunchConfiguration('backend'), 'gazebo')),
        ),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(str(common)),
            # ROS checks required arguments on the include itself, even when
            # their values already exist in the shared launch context.
            launch_arguments={name: LaunchConfiguration(name) for name in (
                'robot_config', 'trajectory_controller_config', 'controller_nodes_config',
            )}.items(),
        ),
    ])
