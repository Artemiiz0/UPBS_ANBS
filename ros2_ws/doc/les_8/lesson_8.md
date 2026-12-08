# Тема занятия 8 " Launch-файлы, системы координат (`tf2`) и визуализация в RViz2"

**Продолжительность:** 1 час 30 минут

**План занятия:**

1. Подготовка среды **(5 мин.)**

2. Разбор ДЗ **(5–15 мин)**	

3. Launch-файлы **(15–45 мин)**	

4. Теория tf2: Системы координат БС **(45–65 мин)**	

5. Практика в RViz2 **(65–85 мин)**	

6. Подведение итогов и ДЗ **(85–90 мин)**	

## 1. Подготовка среды

Установите стандартные учебные пакеты для работы с 3D-моделями и графическим интерфейсом управления суставами:

```bash
sudo apt update
sudo apt install ros-${ROS_DISTRO}-urdf-tutorial ros-${ROS_DISTRO}-joint-state-publisher-gui
```

После обновления пакетов нажмите букву ```y``` для соглашения загрузки пакетов:

```bash
Get:24 http://archive.ubuntu.com/ubuntu jammy-backports/universe amd64 Packages [30.8 kB]                                                 
Get:25 http://archive.ubuntu.com/ubuntu jammy-backports/universe Translation-en [16.9 kB]                                                 
Get:26 http://packages.ros.org/ros2/ubuntu jammy/main amd64 Packages [1,879 kB]                                                           
Fetched 32.5 MB in 1min 32s (351 kB/s)                                                                                                    
Reading package lists... Done
Building dependency tree... Done
Reading state information... Done
401 packages can be upgraded. Run 'apt list --upgradable' to see them.
Reading package lists... Done
Building dependency tree... Done
Reading state information... Done
The following additional packages will be installed:
  ros-humble-urdf-launch ros-humble-xacro
The following NEW packages will be installed:
  ros-humble-joint-state-publisher-gui ros-humble-urdf-launch ros-humble-urdf-tutorial ros-humble-xacro
0 upgraded, 4 newly installed, 0 to remove and 401 not upgraded.
Need to get 795 kB of archives.
After this operation, 1,308 kB of additional disk space will be used.
Do you want to continue? [Y/n] Y
```

Успешная установка и распаковка пакетов:

```bash
Setting up ...
```


## 2. Разбор ДЗ

<div align="justify">
Скрипт ноды блуждания робота:
</div>

```python
import random
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose

class Wandering(Node):
    def __init__(self):
        super().__init__('wandering')
        
        # публикатор для управления скоростью
        self.publisher_ = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        
        # Подписчик на текущие координаты робота
        self.subscription = self.create_subscription(
            Pose,
            '/turtle1/pose',
            self.pose_callback,
            10
        )
        
        # Переменные для хранения актуальных координат
        self.x = 5.5
        self.y = 5.5
        
        # Таймер управления (срабатывает 5 раз в секунду для быстрой реакции у стен)
        self.timer = self.create_timer(0.2, self.control_loop)
        self.get_logger().info('Режим блуждания запущен!')

    def pose_callback(self, msg: Pose):
        # Обновляем координаты каждый раз, когда приходят данные с датчика
        self.x = msg.x
        self.y = msg.y

    def control_loop(self):
        cmd = Twist()
        
        # Проверяем, не приблизился ли аппарат к границам полигона (размер поля 11x11)
        near_wall = (self.x < 1.5 or self.x > 9.5 or self.y < 1.5 or self.y > 9.5)
        
        if near_wall:
            # Режим возврата: сбрасываем газ и активно разворачиваемся от границы
            cmd.linear.x = 0.8
            cmd.angular.z = 2.0
            self.get_logger().warn(f'Граница рядом (x={self.x:.1f}, y={self.y:.1f})! Выполняю разворот.')
        else:
            # Режим патрулирования: летим вперед и случайно подруливаем
            cmd.linear.x = 2.0
            cmd.angular.z = random.uniform(-1.5, 1.5)
            
        self.publisher_.publish(cmd)

def main(args=None):
    rclpy.init(args=args)
    node = Wandering()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

Создайте новую ноду и зарегиструйте её в ``` setup.py ```. Имя ноды ```wandering```.

```python
'console_scripts': [
    'controller = uav_control.flight_controller:main',
    'wandering = uav_control.wandering:main',
],
```

 Забилдите пакет, запустите ноду блуждания и убедитесь в работе скрипта:

 ```bash
colcon build --packages-select uav_control
source install/setup.bash
 ```


## 3. Launch-файлы

<div align="justify">
В реальном беспилотной системе одновременно работают десятки узлов (модуль сбора измерений камеры, лидары, полетный контроллер, навигация). Запускать их вручную в отдельных окнах невозможно. Для автоматизации запуска используются <b>Launch-файлы</b>.
</div>

#### 3.1. Создание папки и файла запуска
1. В корне пакета `~/uav_ws/src/uav_control/` (рядом с `setup.py`) создайте папку `launch`.
2. Внутри создайте файл `patrol.launch.py`:

```python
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
            executable='patrol',
            name='autopilot',
            output='screen'  # Вывод логов get_logger() в текущий терминал
        )
    ])
```

Обозначение строк в ```launch```-файле:

- ```package``` - имя пакета ROS 2;
-  ```executable``` - имя самого исполняемого файла (ноды);
- ```name``` - уникальное имя, которое узел получит в графе ROS 2 при запуске. Оно переопределяет имя, зашитое внутри кода программы, и позволяет запускать один и тот же исполняемый файл несколько раз под разными именами;
- ```output``` - определяет, куда перенаправлять текстовый вывод и логи узла. Значение 'screen' заставляет печатать все сообщения (например, из get_logger()) прямо в окно текущего терминала, а не прятать их в скрытые файлы логов на диске.



#### 3.2. Настройка `setup.py` для копирования Launch-файлов
Система сборки `colcon` по умолчанию не переносит папку `launch` в директорию `install`. Добавьте импорт `os` и `glob` в начало `setup.py` и обновите `data_files`:

```python
import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'uav_control'

setup(
    # ... остальные параметры без изменений ...
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
    ],
    # ...
)
```


#### 3.3. Сборка и запуск
```bash
cd ~/uav_ws
colcon build --packages-select uav_control
source install/setup.bash
ros2 launch uav_control patrol.launch.py
```

<div align="justify">
В результате запустится 2 ноды из двух разных пакетов и робот будет блуждать по полигону:
</div>

![Черепашка](les_8_img/image.png)

*Остановка всех запущенных узлов выполняется одновременно нажатием `Ctrl + C`.*


---

## 4. Теория `tf2`: Системы координат беспилотных систем (20 мин)

**Проблема:** Камера на носу дрона обнаружила препятствие в 2 метрах перед собой. Чтобы безопасно облететь его, автопилоту нужно знать координаты препятствия относительно **центра масс** аппарата, а не объектива камеры.

**Решение:** Библиотека **`tf2` (Transform Library)** связывает все элементы робота и окружающего мира в единое **дерево систем координат (TF Tree)** и автоматически пересчитывает координаты между ними.

#### Стандартная иерархия фреймов (Frames) в ROS 2:
* **`map`** — неподвижная глобальная карта мира (полигон).
* **`odom`** — система координат одометрии (точка старта аппарата).
* **`base_link`** — центр корпуса самого робота/дрона (двигается вместе с аппаратом).
* **`lidar_link` / `camera_link`** — системы координат датчиков, закрепленных на корпусе со строгим геометрическим смещением относительно `base_link`.

> **Правило цветов осей в ROS 2 (Правило правой руки):**  
> **X** — Красный (вперед) | **Y** — Зеленый (влево) | **Z** — Синий (вверх) — *RGB = XYZ*.

---


### 5. Практика в RViz2: Оживляем 3D-робота (20 мин)

**RViz2 (ROS Visualization)** — это «глаза робота». В отличие от физических симуляторов (Gazebo), RViz2 показывает только то, как сам робот воспринимает себя и данные со своих датчиков.

#### 5.1. Запуск учебной 3D-модели
Выполните в терминале:
```bash
ros2 launch urdf_tutorial display.launch.py model:=urdf/06-flexible.urdf
```
Откроются два окна: 3D-сцена **RViz2** и панель управления суставами **Joint State Publisher**.

#### 5.2. Настройка и исследование в RViz2
1. **Проверка базового фрейма:** В левой панели (`Displays` -> `Global Options` -> `Fixed Frame`) убедитесь, что выбрана система координат `base_link`. При выборе несуществующего фрейма модель окрасится в красный цвет с ошибкой.
2. **Отображение дерева осей:** Раскройте пункт `TF` в левой панели и поставьте галочку **`Show Names`**. На всех узлах робота появятся подписанные трехцветные оси координат.
3. **Управление подвижными частями:** Подвигайте ползунки в окне `Joint State Publisher` — колеса и манипулятор в 3D-сцене начнут вращаться в реальном времени.
4. **Инспекция данных в терминале:** Откройте вторую вкладку терминала и посмотрите, в каком виде передаются трансформации:
   ```bash
   ros2 topic echo /tf
   ```

---


## Домашнее задание

1. **Масштабирование системы (Рой БПЛА):**  
   Создайте новый файл запуска `dual_turtles.launch.py`, который одновременно запускает **два** окна симулятора `turtlesim_node` в разных пространствах имен (`namespace='drone_1'` и `namespace='drone_2'`) и подключает к каждому свой узел патрулирования `patrol`.
   *Подсказка: передайте параметр `namespace='drone_1'` внутрь конструктора `Node(...)` в launch-файле и используйте относительные имена топиков (без ведущего слеша `/`) в коде узла.*

2. **Подготовка к следующему занятию (Сборка своего робота в URDF):**  
   * Установите утилиту визуализации графа координат:
     ```bash
     sudo apt install ros-${ROS_DISTRO}-rqt-tf-tree
     ```
   * Продумайте геометрию и размеры своего будущего учебного ровера (размеры корпуса, радиус колес, место установки лидара), который мы будем описывать с нуля на Занятии 3.
```