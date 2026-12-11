import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    # Ищем установленный пакет, не используем путь конкретного пользователя.
    pkg_share = get_package_share_directory('uav_control')
    urdf_file = os.path.join(pkg_share, 'urdf', 'my_robot.urdf')
    rviz_file = os.path.join(pkg_share, 'rviz', 'rover.rviz')

    with open(urdf_file, encoding='utf-8') as model:
        robot_description = model.read()

    return LaunchDescription([
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            parameters=[{'robot_description': robot_description}],
            output='screen'
        ),
        Node(
            package='joint_state_publisher_gui',
            executable='joint_state_publisher_gui',
            name='joint_state_publisher_gui',
            parameters=[{'robot_description': robot_description}],
            output='screen'
        ),
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            arguments=['-d', rviz_file],
            output='screen'
        ),
    ])

