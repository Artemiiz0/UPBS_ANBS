Код:

```python
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

class FlightController(Node):
    def __init__(self):
        super().__init__('controller_kv')
        self.publisher_ = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        # Таймер срабатывает каждые 0.5 секунды
        self.timer = self.create_timer(0.5, self.timer_callback)
        self.step = 0
        self.get_logger().info('Автопилот запущен! Начинаю полет по квадрату.')

    def timer_callback(self):
        msg = Twist()
        
        # Цикл из 6 шагов (6 * 0.5 сек = 3 секунды на одну сторону и поворот)
        phase = self.step % 6
        
        if phase < 4:
            # 2 секунды (4 шага) летим прямо
            msg.linear.x = 2.0
            msg.angular.z = 0.0
        else:
            # 1 секунду (2 шага) поворачиваем на 90 градусов (1.57 рад/с)
            msg.linear.x = 0.0
            msg.angular.z = 1.57
            
        self.publisher_.publish(msg)
        self.step += 1

def main(args=None):
    rclpy.init(args=args)
    node = FlightController()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

```bash
cd ~/uav_ws
colcon build --packages-select uav_control
source install/setup.bash
ros2 run uav_control controller_kv
```