"""Launch MoveIt with the RELAX robot configuration."""

from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    root = Path(get_package_share_directory('advrf_ros2_relax_bringup'))
    return LaunchDescription([
        # Robot and control configuration.
        DeclareLaunchArgument(
            'robot_config',
            default_value=str(root / 'config/robot/robot_config.yaml'),
            description='YAML file with motor IDs, gain profiles and optional operating limits',
        ),
        DeclareLaunchArgument(
            'controller_nodes_config',
            default_value=str(root / 'config/operator/advrf_controllers.yaml'),
            description='YAML file with ROS parameters for the controller nodes',
        ),
        # Backend.
        DeclareLaunchArgument(
            'bridge_config',
            default_value=str(root / 'config/robot/advrf_bridge.yaml'),
            description='YAML file with EtherCAT ROS bridge parameters',
        ),
        # Robot configuration.
        DeclareLaunchArgument(
            'robot_description_file',
            default_value=str(root / 'urdf/relax.urdf.xacro'),
            description='URDF or Xacro robot model file; empty disables the model',
        ),

        # MoveIt planning and visualization configuration.
        DeclareLaunchArgument(
            'robot_srdf_file',
            default_value=str(root / 'srdf/relax.srdf'),
            description='SRDF file defining the MoveIt semantic robot model',
        ),
        DeclareLaunchArgument(
            'kinematics_file',
            default_value=str(root / 'config/operator/moveit_kinematics.yaml'),
            description='YAML file defining MoveIt kinematics solvers',
        ),
        # Robot configuration.
        DeclareLaunchArgument(
            'trajectory_controller_config',
            default_value=str(root / 'config/operator/moveit_controllers.yaml'),
            description=(
                'YAML file defining the trajectory controller, action and optional '
                'joint list'
            ),
        ),
        # MoveIt.
        DeclareLaunchArgument(
            'moveit_planning_config',
            default_value=str(root / 'config/operator/moveit_planning.yaml'),
            description='YAML file with default MoveIt velocity and acceleration scaling',
        ),
        DeclareLaunchArgument(
            'pilz_cartesian_limits_file',
            default_value=str(root / 'config/operator/moveit_pilz_cartesian_limits.yaml'),
            description='YAML file defining Pilz Cartesian planning limits',
        ),
        # Visualization.
        DeclareLaunchArgument(
            'rviz_config',
            default_value=str(root / 'rviz/moveit.rviz'),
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
            'start_bridge',
            default_value='true',
            choices=['true', 'false'],
            description='Launch the ROS EtherCAT bridge when using the bridge backend',
        ),
        DeclareLaunchArgument(
            'start_motors',
            default_value='false',
            choices=['true', 'false'],
            description='Request motor startup through the middleware backend',
        ),
        DeclareLaunchArgument(
            'control_mode',
            default_value='',
            choices=['', 'position', 'impedance', 'velocity', 'torque', 'current'],
            description='Motor control profile; empty uses the robot configuration default',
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

        # Namespace and optional displays.
        DeclareLaunchArgument(
            'namespace',
            default_value='/advrf/relax',
            description='Robot ROS namespace',
        ),
        # MoveIt.
        DeclareLaunchArgument(
            'moveit_namespace',
            default_value='',
            description='MoveIt ROS namespace; empty uses <namespace>/moveit',
        ),
        # Simulation.
        DeclareLaunchArgument(
            'gui',
            default_value='true',
            description='Show the Gazebo graphical interface',
        ),
        # Visualization.
        DeclareLaunchArgument(
            'use_rviz',
            default_value='true',
            description='Launch RViz for robot visualization',
        ),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(str(Path(
                get_package_share_directory('advrf_ros2_bringup')) / 'launch/moveit.launch.py')),
            launch_arguments={
                'robot_name': 'relax',
                'robot_package': 'advrf_ros2_relax_bringup',
                'gazebo_launch_file': str(root / 'launch/gazebo.launch.py'),
                **{name: LaunchConfiguration(name) for name in (
                    'backend', 'start_bridge', 'start_motors', 'gui', 'use_rviz',
                    'robot_config', 'controller_nodes_config', 'bridge_config', 'moveit_namespace',
                    'active_tx_on_first_msg', 'robot_description_file', 'robot_srdf_file',
                    'kinematics_file', 'trajectory_controller_config', 'pilz_cartesian_limits_file',
                    'moveit_planning_config',
                    'rviz_config', 'namespace', 'control_mode',
                )},
            }.items(),
        ),
    ])
