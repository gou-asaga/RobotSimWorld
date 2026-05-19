from launch import LaunchDescription
from launch.actions import ExecuteProcess
from launch_ros.actions import Node
from launch.substitutions import PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    world = PathJoinSubstitution([FindPackageShare("robot_gazebo"), "worlds", "empty.world.sdf"])
    bridge_config = PathJoinSubstitution([FindPackageShare("sim_bridge_config"), "config", "bridge.sil.yaml"])
    return LaunchDescription([
        ExecuteProcess(cmd=["gz", "sim", "-r", world], output="screen"),
        Node(package="ros_gz_bridge", executable="parameter_bridge", parameters=[{"config_file": bridge_config}], output="screen"),
    ])

