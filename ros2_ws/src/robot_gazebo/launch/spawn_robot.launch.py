from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    world = PathJoinSubstitution([FindPackageShare("robot_gazebo"), "worlds", "empty.world.sdf"])
    robot = PathJoinSubstitution([FindPackageShare("robot_description"), "urdf", "robot.urdf.xacro"])
    robot_description = {"robot_description": Command(["xacro ", robot])}
    return LaunchDescription([
        DeclareLaunchArgument("world", default_value=world),
        ExecuteProcess(cmd=["gz", "sim", "-r", LaunchConfiguration("world")], output="screen"),
        Node(package="robot_state_publisher", executable="robot_state_publisher", parameters=[robot_description], output="screen"),
        ExecuteProcess(
            cmd=["ros2", "run", "ros_gz_sim", "create", "-name", "robot", "-topic", "robot_description", "-x", "0", "-y", "0", "-z", "0.10"],
            output="screen",
        ),
    ])
