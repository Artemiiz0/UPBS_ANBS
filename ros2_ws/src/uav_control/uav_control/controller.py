import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

class FlightController(Node):
    def __init__(self):
        # 1. Инициализируем узел с именем 'controller'
        super().__init__('controller')
        
        # 2. Создаем издателя (Publisher) в топик управления скоростью
        self.publisher_ = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        
        # 3. Запускаем таймер: функция timer_callback будет вызываться каждые 0.5 сек (2 Гц)
        self.timer = self.create_timer(0.5, self.timer_callback)
        self.get_logger().info('Автопилот запущен! Начинаю движение по кругу.')

    def timer_callback(self):
        # Формируем сообщение с заданными скоростями
        msg = Twist()
        msg.linear.x = 1.5   # Линейная скорость вперед
        msg.angular.z = 1.0  # Угловая скорость поворота
        
        # Публикуем команду в топик
        self.publisher_.publish(msg)

def main(args=None):
    rclpy.init(args=args)          # Запускаем систему коммуникаций ROS 2
    node = FlightController()      # Создаем экземпляр нашего узла
    rclpy.spin(node)               # Зацикливаем работу узла, чтобы таймер тикал
    node.destroy_node()            # Корректно удаляем узел при остановке (Ctrl+C)
    rclpy.shutdown()               # Выключаем ROS 2

if __name__ == '__main__':
    main()
