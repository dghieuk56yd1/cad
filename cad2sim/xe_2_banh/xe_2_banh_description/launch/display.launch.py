from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    xacro_file = PathJoinSubstitution([FindPackageShare("xe_2_banh_description"), "urdf", "xe_2_banh.urdf.xacro"])
    urdf = ParameterValue(Command(["xacro ", xacro_file]), value_type=str)
    gui = IfCondition(LaunchConfiguration("gui"))
    return LaunchDescription([
        DeclareLaunchArgument("gui", default_value="true"),
        Node(package="robot_state_publisher", executable="robot_state_publisher", parameters=[{"robot_description": urdf}]),
        Node(package="joint_state_publisher_gui", executable="joint_state_publisher_gui", condition=gui),
        Node(package="rviz2", executable="rviz2", arguments=["-f", "base_footprint"], condition=gui),
    ])
