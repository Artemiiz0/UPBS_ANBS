from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        # 1. Запуск узла симулятора
        Node(
            package='turtlesim',
            executable='turtlesim_node',
            name='sim'
        ),
        # 2. Запуск узла автономного патрулирования
        Node(
            package='uav_control',
            executable='controller',
            name='autopilot',
            output='screen'  # Вывод логов get_logger() в текущий терминал
        )
    ])
