from launch import LaunchDescription
from launch.actions import ExecuteProcess
from launch_ros.actions import Node
from launch.substitutions import Command, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    robot_xacro = PathJoinSubstitution([FindPackageShare("robot_description"), "urdf", "robot.urdf.xacro"])
    bridge_config = PathJoinSubstitution([FindPackageShare("sim_bridge_config"), "config", "bridge.sil.yaml"])
    world = PathJoinSubstitution([FindPackageShare("robot_gazebo"), "worlds", "empty.world.sdf"])
    robot_description = {"robot_description": Command(["xacro ", robot_xacro])}
    return LaunchDescription([
        ExecuteProcess(cmd=["gz", "sim", "-r", world], output="screen"),
        Node(package="robot_state_publisher", executable="robot_state_publisher", parameters=[robot_description], output="screen"),
        ExecuteProcess(cmd=["ros2", "run", "ros_gz_sim", "create", "-name", "robot", "-topic", "robot_description", "-z", "0.10"], output="screen"),
        Node(package="ros_gz_bridge", executable="parameter_bridge", parameters=[{"config_file": bridge_config}], output="screen"),
    ])

