from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition, UnlessCondition
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    desc_pkg = FindPackageShare("youbot_description")
    bringup_pkg = FindPackageShare("youbot_bringup")

    gui = LaunchConfiguration("gui")
    model_path = PathJoinSubstitution([desc_pkg, "robots", [LaunchConfiguration("robot"), ".urdf.xacro"]])
    rviz_cfg_path = PathJoinSubstitution([bringup_pkg, "rviz", "view_robot.rviz"])

    robot_description = ParameterValue(Command(["xacro ", model_path]), value_type=str)

    return LaunchDescription(
        [
            DeclareLaunchArgument(
                name="robot",
                default_value="youbot",
                choices=[
                    "youbot",
                    "youbot_arm_only",
                    "youbot_base_only",
                    "youbot_dual_arm",
                ],
                description="Robot variant to load from youbot_description/robots",
            ),
            DeclareLaunchArgument(
                name="gui",
                default_value="True",
                description="Use joint_state_publisher_gui instead of joint_state_publisher",
            ),
            Node(
                package="joint_state_publisher",
                executable="joint_state_publisher",
                condition=UnlessCondition(gui),
            ),
            Node(
                package="joint_state_publisher_gui",
                executable="joint_state_publisher_gui",
                condition=IfCondition(gui),
            ),
            Node(
                package="robot_state_publisher",
                executable="robot_state_publisher",
                parameters=[{"robot_description": robot_description}],
            ),
            Node(
                package="rviz2",
                executable="rviz2",
                name="rviz2",
                output="screen",
                arguments=["-d", rviz_cfg_path],
            ),
        ]
    )
