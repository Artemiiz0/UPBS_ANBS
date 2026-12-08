# Тема занятия 7 "Знакомство с ROS2. Создание первого пакета"

**Продолжительность:** 1 час 30 минут

**План занятия:**

1. Узлы и телеуправление (turtlesim): запуск симулятора и пульта, просмотр активных узлов (ros2 node list). **(10–25 мин)**	

2. Топики и перехват управления: чтение телеметрии (topic echo) и отправка команд скорости из терминала (topic pub). **(25–40 мин)**	

3. Архитектура проекта и сборка: cоздание рабочего пространства uav_ws, генерация Python-пакета и сборка через colcon. **(40–55 мин)**	

4. Написание кода: нода, отправляющая команды движения по таймеру. **(55–75 мин)**	

5. Самостоятельная работа **(75–85 мин)**

6. Подведение итогов и ДЗ **(85–90 мин)**	

[Установка среды (WSL + Ubuntu 22.04 + ROS2 + VSCode)](environment_setup.md)

## 1. Узлы и телеуправление (turtlesim)

<div align="justify">
Запустим официальный легкий 2D-симулятор и учебный полигон для изучения базовых принципов ROS 2. Он позволяет без сложной настройки физики и 3D-графики наглядно увидеть, как программные модули (узлы) обмениваются командами и телеметрией:
</div>

- по началу команду система не распознает:

```bash
~$ ros2 run turtlesim turtlesim_node
ros2: command not found
```

- поэтому следует прописать подключить системный файл настройки ROS 2 из папки ```/opt/ros/``` и сохранить эту команду в автозагрузку терминала ```~/.bashrc```:

```bash
source /opt/ros/*/setup.bash
```
- далее прописываем в автозагрузку терминала:

```bash
echo "source /opt/ros/$(ls /opt/ros)/setup.bash" >> ~/.bashrc
source ~/.bashrc
```

- запустим ноду:

```bash
ros2 run turtlesim turtlesim_node
```

- логи успешного запуска ноды:
```bash
[INFO] [1794860388.448196245] [turtlesim]: Starting turtlesim with node name /turtlesim
[INFO] [1794860388.467820232] [turtlesim]: Spawning turtle [turtle1] at x=[5.544445], y=[5.544445], theta=[0.000000]
```

![Черепашка](les_7_img/image.png)

<div align="justify">
Перед вами открылся экран с черепашкой, которая может выглядеть чуть корявой из-за особенностей отображения в WSL. Теперь запустим вторую ноду телеуправляения во втором терминале в VSCode и введем следующую команду:
</div>

```bash
ros2 run turtlesim turtle_teleop_key
```

- логи успешного запуска ноды:

```bash
Reading from keyboard
---------------------------
Use arrow keys to move the turtle.
Use G|B|V|C|D|E|R|T keys to rotate to absolute orientations. 'F' to cancel a rotation.
'Q' to quit.
```

![Черепашка](les_7_img/image_2.png)

<div align="justify">
Теперь с помощью клавиш можно управлять черепешкой. На рисунке выше вы видите другой вид черепашки с реактивными двигателями (её вид может менять от запуска к запуску ноды).
</div>

Посмотрим список запущенных активных скриптов **(нод)**:

```bash
ros2 node list
```

Вывод:

```bash
/teleop_turtle
/turtlesim
```

<div align="justify">
Всё необходимые ноды запущены и отображаются при подаче команды, теперь исследуем *каналы передачи* между ними и какой формат данных через них проходит.</div>

## 2. Топики и перехват управления

В реальной беспилотной системе навигационный контроллер постоянно шлет координаты и углы наклона. Посмотрим, есть ли у нас такой *канал передачи*, в который транслируются навигационное решение:

```bash
ros2 topic list
```

- список топиков:

```
/parameter_events
/rosout
/turtle1/cmd_vel
/turtle1/color_sensor
/turtle1/pose
```

<div align="justify">
Рассмотрим назначение каждого из топиков и найдем подходящий для нас. Существуют служебные топики ROS2, которые для нас не представляют особого интереса, а также топики, которые были созданы при запуске ноды.
<div>

**1) Системные топики:**

- ```/rosout``` — общий журнал событий, куда все узлы в системе сбрасывают свои текстовые сообщения о работе, предупреждения и ошибки. Например, строчка в коде:

```python
self.get_logger().info('Нода turtlesim_node запущена!')
```

- ```/parameter_events``` — шина изменения настроек, в которую транслируются уведомление об изменении параметров ноды.

**2) Рабочие топики:**

- ```/turtle1/cmd_vel``` — канал управления (command Velocity). В топик отправляются команды требуемой скорости движения: линейной (вперед/назад) и угловой (поворот влево/вправо). В реальных беспилотных системах этот топик почти всегда называется точно так же (/cmd_vel).

- ```/turtle1/pose``` — телеметрия и навигация (позиция). В топик симулятор 62 раза в секунду публикует текущие координаты аппарата (x, y), угол поворота (theta) и его фактическую скорость. Аналог данных с полетного контроллера и GPS. **- это именно тот топик, который мы искали**

- ```turtle1/color_sensor``` — датчик цвета под аппаратом. В топик непрерывно приходят RGB-значения (красный, зеленый, синий) пикселя экрана прямо под центром черепашки. Это простейшая модель оптического датчика — на ее примере можно научить аппарат ехать по нарисованной линии или останавливаться, если он наехал на «красную зону».

Посмотрим как в сыром виде выглядят координаты черепашки:

```bash
ros2 topic echo /turtle1/pose
```

- логи:

```bash
---
x: 5.185598373413086
y: 3.616849660873413
theta: -0.2031853049993515
linear_velocity: 0.0
angular_velocity: 0.0
---
x: 5.185598373413086
y: 3.616849660873413
theta: -0.2031853049993515
linear_velocity: 0.0
angular_velocity: 0.0
---
x: 5.185598373413086
y: 3.616849660873413
theta: -0.2031853049993515
linear_velocity: 0.0
angular_velocity: 0.0
---
```

> Вопрос. Под каким углом в градусах направлена шерепашка? Где начало координат полигона, на котором она находится?

<div align="justify">
Для систем управления движением критически важно знать, как часто обновляются данные (в Герцах). Проверим <b>частоту публикации</b> позиции:
</div>

```bash
ros2 topic hz /turtle1/pose
```

- логи:

```bash
average rate: 62.486
	min: 0.015s max: 0.017s std dev: 0.00045s window: 64
average rate: 62.484
	min: 0.015s max: 0.017s std dev: 0.00045s window: 127
average rate: 62.499
	min: 0.015s max: 0.017s std dev: 0.00045s window: 190
average rate: 62.502
	min: 0.015s max: 0.017s std dev: 0.00045s window: 253
average rate: 62.494
	min: 0.015s max: 0.017s std dev: 0.00045s window: 316
average rate: 62.492
	min: 0.015s max: 0.017s std dev: 0.00045s window: 379
average rate: 62.494
	min: 0.015s max: 0.017s std dev: 0.00045s window: 442
```

<div align="justify">
Как и говорилось ранее симулятор действительно отправляет команды с частотой 62 Гц. Теперь рассмотрим структуру управляющей команды (info и interface). Прежде чем отправить команду беспилотнику, нужно узнать, в каком формате он ее ждет:
</div>

```bash
ros2 topic info /turtle1/cmd_vel
```

- логи:

```bash
Type: geometry_msgs/msg/Twist
Publisher count: 1
Subscription count: 1
```

Раскроем внутреннюю структуру сообщения:

```bash
ros2 interface show geometry_msgs/msg/Twist
```

- логи:

```bash
# This expresses velocity in free space broken into its linear and angular parts.

Vector3  linear
	float64 x
	float64 y
	float64 z
Vector3  angular
	float64 x
	float64 y
	float64 z
```

<div align="justify">
Теперь имитируем работу автопилота: отправим управляющее сообщение прямо из терминала с частотой 1 раз в секунду (--rate 1), заставив аппарат лететь по кругу:
</div>

```bash
ros2 topic pub --rate 1 /turtle1/cmd_vel geometry_msgs/msg/Twist "{linear: {x: 2.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 1.8}}"
```

![Черепашка](les_7_img/image_3.png)


- логи:

```bash
publisher: beginning loop
publishing #1: geometry_msgs.msg.Twist(linear=geometry_msgs.msg.Vector3(x=2.0, y=0.0, z=0.0), angular=geometry_msgs.msg.Vector3(x=0.0, y=0.0, z=1.8))

publishing #2: geometry_msgs.msg.Twist(linear=geometry_msgs.msg.Vector3(x=2.0, y=0.0, z=0.0), angular=geometry_msgs.msg.Vector3(x=0.0, y=0.0, z=1.8))

publishing #3: geometry_msgs.msg.Twist(linear=geometry_msgs.msg.Vector3(x=2.0, y=0.0, z=0.0), angular=geometry_msgs.msg.Vector3(x=0.0, y=0.0, z=1.8))

publishing #4: geometry_msgs.msg.Twist(linear=geometry_msgs.msg.Vector3(x=2.0, y=0.0, z=0.0), angular=geometry_msgs.msg.Vector3(x=0.0, y=0.0, z=1.8))

publishing #5: geometry_msgs.msg.Twist(linear=geometry_msgs.msg.Vector3(x=2.0, y=0.0, z=0.0), angular=geometry_msgs.msg.Vector3(x=0.0, y=0.0, z=1.8))

publishing #6: geometry_msgs.msg.Twist(linear=geometry_msgs.msg.Vector3(x=2.0, y=0.0, z=0.0), angular=geometry_msgs.msg.Vector3(x=0.0, y=0.0, z=1.8))

publishing #7: geometry_msgs.msg.Twist(linear=geometry_msgs.msg.Vector3(x=2.0, y=0.0, z=0.0), angular=geometry_msgs.msg.Vector3(x=0.0, y=0.0, z=1.8))

publishing #8: geometry_msgs.msg.Twist(linear=geometry_msgs.msg.Vector3(x=2.0, y=0.0, z=0.0), angular=geometry_msgs.msg.Vector3(x=0.0, y=0.0, z=1.8))

publishing #9: geometry_msgs.msg.Twist(linear=geometry_msgs.msg.Vector3(x=2.0, y=0.0, z=0.0), angular=geometry_msgs.msg.Vector3(x=0.0, y=0.0, z=1.8))
```

## 3. Архитектура проекта, создание пакета и сборка

Ранее мы игрались с встроенными нодами ROS2, теперь начнем создание своего проекта и его сборки.

Создадим рабочее пространство:

```bash
mkdir -p ~/uav_ws/src
cd ~/uav_ws/src
```

В этом рабочем пространстве будут лежат пакеты. Это единое пространство для всех ваших проектов, связанных с ROS2.

Создадим первый пакет:

```bash
ros2 pkg create --build-type ament_python uav_control --dependencies rclpy geometry_msgs turtlesim
```

```bash
going to create a new package
package name: uav_control
destination directory: /home/dimka/uav_ws/src
package format: 3
version: 0.0.0
description: TODO: Package description
maintainer: ['dimka <dimka@todo.todo>']
licenses: ['TODO: License declaration']
build type: ament_python
dependencies: ['rclpy', 'geometry_msgs', 'turtlesim']
creating folder ./uav_control
creating ./uav_control/package.xml
creating source folder
creating folder ./uav_control/uav_control
creating ./uav_control/setup.py
creating ./uav_control/setup.cfg
creating folder ./uav_control/resource
creating ./uav_control/resource/uav_control
creating ./uav_control/uav_control/__init__.py
creating folder ./uav_control/test
creating ./uav_control/test/test_copyright.py
creating ./uav_control/test/test_flake8.py
creating ./uav_control/test/test_pep257.py

[WARNING]: Unknown license 'TODO: License declaration'.  This has been set in the package.xml, but no LICENSE file has been created.
It is recommended to use one of the ament license identitifers:
Apache-2.0
BSL-1.0
BSD-2.0
BSD-2-Clause
BSD-3-Clause
GPL-3.0-only
LGPL-3.0-only
MIT
MIT-0
```

Описание:

- ```--build-type ament_python``` - написание системы на Python (если для С++, то ``` ament_cmake ```)
- ``` uav_control ``` - название пакета
- ```  rcply ``` - главная библиотека ROS2 для работы с узлами на Python 
- ``` geometry_msgs ``` - библиотека стандаратных сообщений для движения (отсуда берем Twist)

При создании пакета появились файлы в рабочей директории.

Теперь собирем проект строго из корня рабочей директории (билдить в папке src не следует):

```bash
cd ~/uav_ws
colcon build
```

- логи:

```bash
Starting >>> uav_control
Finished <<< uav_control [2.65s]          

Summary: 1 package finished [3.65s]
```

подключаем собраный пакет к системе (активация локального файла настроек):

```bash
source install/setup.bash
```

Теперь у нас есть готовый пакет со всей инфраструктурой, теперь начнем написание ноды.

## 4. Написание ноды

Через VSCode создадим python скрипт с названием ```controller.py```  в папке ```uav_control```.

Вставляем туда код:

```python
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
```

Немного о написанном коде ...

```rcply``` - официальная клиентская библиотека Python в ROS2, которая позволяет создавать узлы, издателей и таймеры
```Node``` - базовый класс из ``` rcply.node ```, от которого наследуется любой создаваемый узел
```Twist``` - стандартный формат данных из пакета ```geometry_msgs.msg```

Наследуемый класс:

```python
class FlightController(Node):
    ...
```

В конструкторе класса регистрирует программу в общей сети ROS2 как узел с названием ```controller```:
```python
    super().__init__('controller')
```

Создание того самого публикатора:

```python
self.publisher_ = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
```

>Вопрос. Что являются аргументами метода создания публикатора?

Создание таймера для вызова функции ``` self.timer_callback ```:

```python
self.timer = self.create_timer(0.5, self.timer_callback)
```

Логирование:

```python
self.get_logger().info('Автопилот запущен! Начинаю движение по кругу.')
```

>Вопрос: В какой топик транслируется текст?

Наш метод, который выполняет расчет команд управления:

``` python
def timer_callback(self):
        # Формируем сообщение с заданными скоростями
        msg = Twist()
        msg.linear.x = 1.5   # Линейная скорость вперед
        msg.angular.z = 1.0  # Угловая скорость поворота
        
        # Публикуем команду в топик
        self.publisher_.publish(msg)
```

> Вопрос. С какой частотой будут публиковаться команды управления? И как это определить с помощью кода и с помощью команд ROS2?

>Вопрос. Какой будет траектория движения и с каким радиусом кривизны черепашка будет двигаться?

Точка входа и жизненный цикл ноды:

```python
def main(args=None):
    rclpy.init(args=args)          # инициализирует внутреннюю систему коммуникаций ROS 2
    node = FlightController()      # Запускает конструктор нашего класса, создавая узел, издателя и таймер 
                                   # (создание экземпляра класс)
    rclpy.spin(node)               # Зацикливаем работу узла, чтобы таймер тикал
    node.destroy_node()            # Корректно удаляем узел при остановке (Ctrl+C)
    rclpy.shutdown()               # Выключаем ROS 2

if __name__ == '__main__':
    main()
```

После напимания кода ноды регистрируем её в ```setup.py```.

Чтобы ROS 2 знал, какой командой запускать ваш скрипт из консоли, нужно прописать «точку входа» (entry_points):

```python
    entry_points={
        'console_scripts': [
            'controller = uav_control.flight_controller:main',
        ],
    },
```

Собираем и запускаем наш первый автопилот:

```bash
cd ~/uav_ws
colcon build --packages-select uav_control
source install/setup.bash
ros2 run uav_control controller
```

- логи:

```bash
Starting >>> uav_control
Finished <<< uav_control [2.10s]          

Summary: 1 package finished [2.65s]
[INFO] [1794906589.857446854] [controller]: Автопилот запущен! Начинаю движение по кругу.
```

![Движение по кругу автономно](les_7_img/image_4.png)

<div align="justify">
Теперь переходим к самостоятельному программированию. Напишите ноду, которая отправляет такие команды управления, чтобы черепашка двигалась по квадрату.</div>

## 5. Самостоятельная работа: написать движение черепахи по квадрату

[Решение](lesson_7_iw)

## 6. ДЗ

1. Реализуйте ноду движения черепашки по равностороннему треугольнику
2. Реализовать ноду случайного блуждания черепашки, т.е. при приближении к границам полигона черпашка меняет своё направление движение в сторону отсутствия препятствия (как знак DVD гонял в 2010 по экрану)