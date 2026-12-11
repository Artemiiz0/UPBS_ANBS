# Тема занятия 9 «Создание модели колёсного робота: URDF, TF и RViz2»

**Продолжительность:** 1 час 30 минут.

**Цель занятия:** научиться описывать геометрию и подвижные соединения колёсного робота в URDF, объяснять формирование его дерева координат и отображать модель в RViz2.

**План занятия:**

1. Подготовка среды **(0–5 мин)**.
2. Разбор ДЗ: пространства имён **(5–10 мин)**.
3. Теория URDF и путь данных до RViz2 **(10–30 мин)**.
4. Создание модели, файлов запуска и конфигурации **(30–60 мин)**.
5. Работа с моделью, проверка и самостоятельный эксперимент **(60–85 мин)**.
6. Подведение итогов и домашнее задание **(85–90 мин)**.

## 1. Подготовка среды

Все команды `bash` выполняются **в Ubuntu 22.04 внутри WSL2**, а не в PowerShell. Продолжаем проект занятий 7–8: `~/uav_ws/src/uav_control`. Открываем его в VS Code через подключение к WSL.

```bash
source /opt/ros/humble/setup.bash
printenv ROS_DISTRO
```

Ожидается `humble`. Зависимости устанавливаем до занятия:

```bash
sudo apt update
sudo apt install ros-humble-robot-state-publisher ros-humble-joint-state-publisher-gui ros-humble-rviz2 ros-humble-rqt-tf-tree ros-humble-tf2-tools liburdfdom-tools python3-colcon-common-extensions
```

Проверяем наличие пакета из прошлого занятия:

```bash
cd ~/uav_ws
ls src/uav_control
```

Должны присутствовать `package.xml`, `setup.py`, `setup.cfg` и каталог Python-пакета `uav_control`.

## 2. Разбор ДЗ: пространства имён

В занятии 8 узел в примере назывался `wandering`, а файл запуска ссылался на `patrol`. Используем одно имя. Проверяем зарегистрированные исполняемые файлы:

```bash
source ~/uav_ws/install/setup.bash
ros2 pkg executables uav_control
```

Если файл с классом блуждания называется `wandering.py`, в существующем списке `console_scripts` файла `setup.py` должна быть строка:

```python
'wandering = uav_control.wandering:main',
```

Внутри этого узла используем **относительные** топики `turtle1/cmd_vel` и `turtle1/pose`. Начального `/` нет, но часть `turtle1` сохраняется: именно такие имена использует turtlesim.

Пример `dual_turtles.launch.py`:

```python
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    nodes = []
    for group in ['robot_1', 'robot_2']:
        nodes.append(Node(
            package='turtlesim', executable='turtlesim_node',
            namespace=group, name='sim'))
        nodes.append(Node(
            package='uav_control', executable='wandering',
            namespace=group, name='controller', output='screen'))
    return LaunchDescription(nodes)
```

После сборки и запуска проверяем `ros2 topic list`: должны быть `/robot_1/turtle1/cmd_vel` и `/robot_2/turtle1/cmd_vel`.

Закрываем предыдущие launch-процессы через `Ctrl+C`, чтобы их сообщения не мешали следующему опыту.

## 3. Теория: как описание робота становится изображением

### 3.1. Что описывает URDF

**URDF (Unified Robot Description Format)** — XML-описание звеньев робота и соединений между ними. Структура представляет собой дерево: одно корневое звено, у каждого другого звена один родитель, замкнутых цепочек нет.

| Элемент | Назначение | Пример |
| :--- | :--- | :--- |
| `link` | Звено с собственной системой координат | Корпус, колесо, корпус датчика |
| `visual` | Видимая геометрия и цвет | Прямоугольный корпус |
| `collision` | Геометрия для проверки столкновений | Упрощённая оболочка детали |
| `inertial` | Масса, положение центра масс и тензор инерции | Физические свойства колеса |
| `joint` | Соединение родительского и дочернего звеньев | Крепление лидара, ось колеса |

Сегодня задаём геометрию и кинематические связи. `collision` и `inertial` обозначаем обзорно: для этой визуализации они не нужны. Полученный URDF не является полностью подготовленной физической моделью для симулятора.

**Типы соединений:** `fixed` — неподвижное; `continuous` — вращение без заданного предела угла; `revolute` — вращение с пределами, для него задают `limit`. Здесь колёса используют `continuous`, остальные детали — `fixed`.

### 3.2. Системы координат, единицы и origin

Для корпуса выбираем X вперёд, Y влево, Z вверх. В RViz оси окрашены: X — красный, Y — зелёный, Z — синий. Длины задаём в метрах, углы — в радианах; 90° ≈ 1,5708 рад. Это направление осей корпуса, а не обязательное направление осей каждого повёрнутого звена.

`xyz` задаёт смещение, `rpy` — повороты roll, pitch, yaw. Нулевые значения означают отсутствие соответствующего смещения или поворота.

| Где записан `origin` | Относительно чего он задан |
| :--- | :--- |
| В `joint` | Родительского фрейма; определяет положение соединения и дочернего звена при нулевом положении сустава |
| В `visual` | Фрейма своего звена; перемещает или поворачивает только видимую геометрию |
| В `inertial` | Фрейма своего звена; задаёт систему инерционных характеристик с началом в центре масс |

Начало координат звена **не обязано совпадать с геометрическим центром детали**. `axis` в подвижном соединении задаёт ось движения в системе координат соединения.

Пример: центр левого колеса находится в `(-0.08, 0.17, 0)` относительно корпуса. Знак Y положительный, потому что колесо слева. Колесо вращается вокруг Y: `axis="0 1 0"`. Цилиндр по умолчанию вытянут вдоль Z, поэтому его **геометрию** разворачиваем в `visual` на −90° вокруг X.

### 3.3. Кто публикует данные и кто рисует

```text
URDF ── параметр robot_description ──► robot_state_publisher
                                             ▲
joint_state_publisher_gui ── /joint_states ────┘
         ▲                                   │
    ползунки углов                  /tf, /tf_static, /robot_description
                                             │
                                             ▼
                                           RViz2
```

| Компонент | Его работа |
| :--- | :--- |
| `joint_state_publisher_gui` | Публикует выбранные ползунками положения подвижных соединений |
| `/joint_states` | Сообщения `sensor_msgs/msg/JointState`: имена суставов и значения их состояния |
| `robot_state_publisher` | Вычисляет трансформации звеньев из URDF и состояний суставов |
| `/tf_static` | Трансформации неподвижных соединений |
| `/tf` | Трансформации подвижных соединений |
| `/robot_description` | Описание модели, которое RViz использует для отображения геометрии |
| RViz2 | Визуализирует описание и получаемые трансформации |

В launch описание передаём обоим издателям явно. GUI узнаёт, какие суставы показывать; `robot_state_publisher` знает дерево и геометрию связей.

**RViz2 не рассчитывает сцепление колёс с полом, движение от мотора или показания лидара.** Ползунок меняет угол колеса. Чтобы корпус двигался по миру, нужен отдельный источник положения корпуса. Сегодня его нет.

Неподвижные трансформации доступны и поздно подключившимся подписчикам с соответствующим QoS; их не требуется непрерывно переотправлять как движение суставов. Подробнее: [описание robot_state_publisher для Humble](https://github.com/ros/robot_state_publisher/blob/humble/README.md).

### 3.4. Дерево нашей модели

```text
base_footprint
└── base_link
    ├── left_wheel_link
    │   └── left_wheel_mark
    ├── right_wheel_link
    │   └── right_wheel_mark
    ├── caster_wheel_link
    └── lidar_link
```

`base_footprint` в этой плоской модели — опорный фрейм на уровне пола. Корпус расположен на высоте 0,08 м. Два ведущих колеса имеют радиус 0,08 м; центр опорного ролика радиусом 0,04 м расположен на 0,04 м ниже центра корпуса. Поэтому нижние точки всех колёс лежат на уровне Z=0.

Жёлтые метки нужны, чтобы видеть вращение: гладкий одноцветный цилиндр при вращении внешне не меняется. Метка жёстко соединена с колесом и вращается вместе с ним.

## 4. Создание робота в виде модели URDF

### 4.1. Каталоги и файлы

```bash
cd ~/uav_ws/src/uav_control
mkdir -p urdf launch rviz
```

Добавляем к существующему пакету:

```text
uav_control/
├── package.xml                 зависимости пакета
├── setup.py                    установка ресурсов и точек входа
├── setup.cfg                   настройки установки Python-скриптов
├── resource/uav_control        маркер пакета в индексе ROS2
├── uav_control/                Python-узлы прошлых занятий
├── urdf/my_rover.urdf           конструкция робота
├── launch/display_rover.launch.py  запуск компонентов
└── rviz/rover.rviz              настройки сцены
```

Каталоги `build`, `install`, `log` создаёт `colcon` в корне рабочего пространства. Исходники редактируем в `src`, а не в `install`.

### 4.2. Модель my_rover.urdf

Создайте `urdf/my_rover.urdf`. Разберите корпус и левое колесо с преподавателем, затем добавьте остальные звенья. Полный вариант:

```xml
<?xml version="1.0"?>
<robot name="my_rover">

  <!-- Материалы (цвета) -->
  <material name="blue">
    <color rgba="0.1 0.3 0.8 1.0"/>
  </material>
  <material name="black">
    <color rgba="0.1 0.1 0.1 1.0"/>
  </material>
  <material name="red">
    <color rgba="0.8 0.1 0.1 1.0"/>
  </material>

  <material name="yellow"><color rgba="1 0.85 0.05 1"/></material>

  <!-- 1. Базовый фрейм на уровне земли -->
  <link name="base_footprint"/>

  <!-- 2. Основной корпус ровера -->
  <link name="base_link">
    <visual>
      <geometry>
        <box size="0.4 0.3 0.1"/>
      </geometry>
      <material name="blue"/>
    </visual>
  </link>

  <joint name="base_joint" type="fixed">
    <parent link="base_footprint"/>
    <child link="base_link"/>
    <origin xyz="0.0 0.0 0.08" rpy="0.0 0.0 0.0"/>
  </joint>

  <!-- 3. Левое ведущее колесо -->
  <link name="left_wheel_link">
    <visual>
      <!-- Поворачиваем геометрию цилиндра, но не фрейм колеса -->
      <origin xyz="0 0 0" rpy="-1.5708 0 0"/>
      <geometry>
        <cylinder radius="0.08" length="0.04"/>
      </geometry>
      <material name="black"/>
    </visual>
  </link>

  <joint name="left_wheel_joint" type="continuous">
    <parent link="base_link"/>
    <child link="left_wheel_link"/>
    <!-- Центр колеса относительно корпуса; ось вращения задана ниже -->
    <origin xyz="-0.08 0.17 0.0" rpy="0 0 0"/>
    <axis xyz="0 1 0"/>
  </joint>

  <!-- 4. Правое ведущее колесо -->
  <link name="right_wheel_link">
    <visual>
      <!-- Поворачиваем геометрию цилиндра, но не фрейм колеса -->
      <origin xyz="0 0 0" rpy="-1.5708 0 0"/>
      <geometry>
        <cylinder radius="0.08" length="0.04"/>
      </geometry>
      <material name="black"/>
    </visual>
  </link>

  <joint name="right_wheel_joint" type="continuous">
    <parent link="base_link"/>
    <child link="right_wheel_link"/>
    <origin xyz="-0.08 -0.17 0.0" rpy="0 0 0"/>
    <axis xyz="0 1 0"/>
  </joint>

  <!-- 5. Переднее опорное колесо (ролик) -->
  <link name="caster_wheel_link">
    <visual>
      <geometry>
        <sphere radius="0.04"/>
      </geometry>
      <material name="black"/>
    </visual>
  </link>

  <joint name="caster_wheel_joint" type="fixed">
    <parent link="base_link"/>
    <child link="caster_wheel_link"/>
    <origin xyz="0.14 0.0 -0.04" rpy="0.0 0.0 0.0"/>
  </joint>

  <!-- 6. Лидар на крыше -->
  <link name="lidar_link">
    <visual>
      <geometry>
        <cylinder radius="0.04" length="0.05"/>
      </geometry>
      <material name="red"/>
    </visual>
  </link>

  <joint name="lidar_joint" type="fixed">
    <parent link="base_link"/>
    <child link="lidar_link"/>
    <origin xyz="0.1 0.0 0.075" rpy="0.0 0.0 0.0"/>
  </joint>

  <!-- Контрастная метка на внешней стороне колеса -->
  <link name="left_wheel_mark">
    <visual>
      <geometry><box size="0.065 0.006 0.012"/></geometry>
      <material name="yellow"/>
    </visual>
  </link>
  <joint name="left_mark_joint" type="fixed">
    <parent link="left_wheel_link"/>
    <child link="left_wheel_mark"/>
    <origin xyz="0.035 0.023 0" rpy="0 0 0"/>
  </joint>

  <!-- Контрастная метка на внешней стороне колеса -->
  <link name="right_wheel_mark">
    <visual>
      <geometry><box size="0.065 0.006 0.012"/></geometry>
      <material name="yellow"/>
    </visual>
  </link>
  <joint name="right_mark_joint" type="fixed">
    <parent link="right_wheel_link"/>
    <child link="right_wheel_mark"/>
    <origin xyz="0.035 -0.023 0" rpy="0 0 0"/>
  </joint>

</robot>
```

**Проверка понимания:** где задаётся ширина корпуса? Почему правое колесо имеет отрицательную координату Y? Почему цилиндр повёрнут в `visual`, а не в `joint`?

### 4.3. Установка ресурсов пакета

В существующем `setup.py` добавьте импорты, если их ещё нет:

```python
import os
from glob import glob
```

Внутри `setup(...)` дополните `data_files`. Остальные параметры, особенно существующие `entry_points`, сохраните:

```python
data_files=[
    ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
    ('share/' + package_name, ['package.xml']),
    (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
    (os.path.join('share', package_name, 'urdf'), glob('urdf/*.urdf')),
    (os.path.join('share', package_name, 'rviz'), glob('rviz/*.rviz')),
],
```

`glob` находит файлы по шаблону; `data_files` задаёт, куда установить их. `get_package_share_directory` затем найдёт этот каталог независимо от имени пользователя.

В `package.xml`, внутри `<package>`, добавьте отсутствующие зависимости, не дублируя существующие:

```xml
<exec_depend>ament_index_python</exec_depend>
<exec_depend>launch</exec_depend>
<exec_depend>launch_ros</exec_depend>
<exec_depend>robot_state_publisher</exec_depend>
<exec_depend>joint_state_publisher_gui</exec_depend>
<exec_depend>rviz2</exec_depend>
```

URDF и launch-файл не нужно регистрировать в `console_scripts`: это ресурсы, а не новые исполняемые Python-узлы.

### 4.4. Конфигурация RViz2

Скопируйте готовый [rover.rviz](ready_package/uav_control/rviz/rover.rviz) в `rviz/rover.rviz` своего пакета. В файле сохранены сетка, модель, TF, камера и `Fixed Frame: base_footprint`.

Это начальная конфигурация. Ниже настроим её через интерфейс и научимся сохранять собственный вид.

### 4.5. Файл запуска

Создайте `launch/display_rover.launch.py`:

```python
import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    # Ищем установленный пакет, не используем путь конкретного пользователя.
    pkg_share = get_package_share_directory('uav_control')
    urdf_file = os.path.join(pkg_share, 'urdf', 'my_rover.urdf')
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
```

| Строка или параметр | Значение |
| :--- | :--- |
| `get_package_share_directory` | Находит ресурсы установленного пакета |
| `with open(...)` | Читает XML модели в строку |
| `parameters` | Передаёт описание узлу как параметр |
| `package`, `executable` | Выбирают готовый компонент ROS2 |
| `name` | Задаёт имя узла |
| `arguments=['-d', rviz_file]` | Просит RViz загрузить сохранённую сцену |
| `output='screen'` | Показывает вывод процесса в терминале |

### 4.6. Проверка описания, сборка и запуск

```bash
cd ~/uav_ws
check_urdf src/uav_control/urdf/my_rover.urdf
colcon build --packages-select uav_control
source install/setup.bash
ros2 launch uav_control display_rover.launch.py
```

`check_urdf` должен успешно разобрать модель и показать дерево с корнем `base_footprint`. После успешной сборки открываются RViz2 и окно ползунков. При ошибке чтения URDF исправляем её до запуска.

В модели ожидаются **8 звеньев, 7 соединений, из них 2 подвижных**. Это ожидаемый результат, а не приложенный журнал запуска на конкретном компьютере.

> При изменении URDF, launch или конфигурации повторите сборку, подключите `install/setup.bash` и перезапустите launch. Уже работающий узел не перечитывает изменённый файл автоматически.

## 5. Работа с моделью и проверка результата

### 5.1. Настройка RViz2

Если используется готовая конфигурация, нужные отображения уже добавлены. Найдите каждую настройку и объясните её:

1. `Global Options → Fixed Frame`: `base_footprint`.
2. `Grid`: сетка пола, шаг 0,1 м.
3. `RobotModel`: источник описания `Topic`, `Description Topic` — `/robot_description`.
4. `TF`: включены `Show Names` и `Show Axes`.
5. В окне GUI есть ползунки `left_wheel_joint` и `right_wheel_joint`.

Если сцена пустая, добавьте `RobotModel` и `TF` кнопкой `Add`. У топика описания при необходимости выберите надёжность `Reliable` и сохранение последнего сообщения `Transient Local`.

Подвигайте левый ползунок. Жёлтая метка должна поворачиваться вместе с колесом. Правое колесо при этом остаётся в своём положении. Корпус не едет: здесь отсутствуют модель контакта с полом и источник перемещения корпуса.

### 5.2. Смотрим сообщения и дерево

В новом терминале Ubuntu подключите окружение:

```bash
source /opt/ros/humble/setup.bash
source ~/uav_ws/install/setup.bash
ros2 node list
ros2 topic list
ros2 topic echo /joint_states --once
```

Ожидаемые узлы: `/robot_state_publisher`, `/joint_state_publisher_gui`, `/rviz2`. В списке могут быть и служебные узлы. Нужные топики: `/joint_states`, `/robot_description`, `/tf`, `/tf_static`.

У `JointState`:

- `name` содержит имена соединений;
- `position` — их положения; для наших вращательных суставов это углы в радианах;
- элементы массивов сопоставляются по индексу: `position[i]` относится к `name[i]`;
- `velocity` и `effort` могут быть пустыми: GUI не является датчиком момента или скорости двигателя.

Поверните колесо и повторите команду. Найдите изменившееся значение. Не считайте, что левое колесо всегда стоит первым: смотрите `name`.

Проверка положения лидара:

```bash
ros2 run tf2_ros tf2_echo base_link lidar_link
```

Ожидаемое смещение: X=0,10 м, Y=0, Z=0,075 м. Относительно пола высота будет 0,08 + 0,075 = 0,155 м. Остановите просмотр `Ctrl+C`.

```bash
ros2 run tf2_ros tf2_echo base_footprint lidar_link
ros2 run rqt_tf_tree rqt_tf_tree
```

Первую команду остановите перед запуском второй либо используйте другой терминал. В графе дерева найдите путь от пола до колеса и его метки. `lidar_link` — геометрия крепления; `/scan` не появляется, потому что узла измерений нет.

### 5.3. Эксперимент: геометрия и система координат — не одно и то же

Перед опытом верните ползунки колёс в ноль.

1. В `visual` левого колеса измените только `origin xyz` с `0 0 0` на `0 0.05 0`. Пересоберите и перезапустите.
2. Геометрия колеса сдвинется; фрейм `left_wheel_link` и прикреплённая к нему отдельная метка останутся на прежнем месте.
3. Верните `visual origin` в ноль.
4. В `left_wheel_joint` измените координату Y с `0.17` на `0.22`. Повторите запуск.
5. Теперь вместе переместятся фрейм колеса, его геометрия и метка.
6. Восстановите исходное значение `0.17`.

### 5.4. Намеренная ошибка и диагностика

В `Fixed Frame` временно напишите `unknown_frame`. Прочитайте статус ошибки в `Global Status`/`RobotModel`, затем восстановите `base_footprint`.

| Симптом | Что проверить |
| :--- | :--- |
| `Package ... not found` | Успех сборки и `source install/setup.bash` в этом терминале |
| Файл URDF или RViz не найден | `data_files`, наличие файла в `src`, повторную сборку |
| Корпус виден, колесо отсутствует | Имена `parent`/`child`, публикацию `/joint_states`, статус TF |
| После изменения ничего не произошло | Редактируется ли `src`, выполнены ли сборка и перезапуск |
| Метка вращается, но робот не едет | Это ожидаемо: задан только угол сустава |
| В WSL не открывается окно | Наличие WSLg и переменных `DISPLAY`/`WAYLAND_DISPLAY`; это проверка GUI-среды, а не URDF |
| Лидар виден, но измерений нет | URDF не генерирует измерения; нужен отдельный источник `/scan` |

### 5.5. Сохранение сцены

Настройте удобный ракурс, размер осей, отображение подписей. В RViz выберите `File → Save Config As` и сохраните файл **в исходники**: `~/uav_ws/src/uav_control/rviz/rover.rviz` (в диалоге при необходимости раскройте свой домашний каталог).

Пересоберите пакет и запустите снова. Ракурс и отображения должны восстановиться. Файл `.rviz` сохраняет настройки визуализации, а не состояние физического робота и не запись измерений.

## 6. Итоги и домашнее задание

### 6.1. Контрольные вопросы

1. Что описывает `link`, а что — `joint`?
2. Чем отличаются `origin` в `joint` и `visual`?
3. Кто публикует `/joint_states`, а кто — `/tf`?
4. Почему вращение колеса не перемещает корпус?
5. Почему нет топика `/scan`, хотя лидар нарисован?
6. Что нужно изменить, чтобы камера оказалась на 5 см выше?

### 6.2. Самостоятельная работа

Добавьте на переднюю часть корпуса зелёную камеру:

- имя звена: `camera_link`;
- размер видимой геометрии: `0.02 × 0.08 × 0.03` м;
- родитель: `base_link`, соединение: `fixed`;
- центр камеры: `xyz="0.21 0 0.02"` относительно корпуса; ориентация нулевая.

Ширина корпуса по X равна 0,4 м, его передняя грань находится на X=0,2 м. Половина глубины камеры — 0,01 м, поэтому её центр на X=0,21 м размещает камеру у передней грани.

**Что сдать:** изменённый URDF, конфигурацию RViz, скриншот модели с TF и вывод `tf2_echo base_link camera_link`. Если используется Git — коммит только исходников, без каталогов `build`, `install`, `log`.

**Дополнительно:** измените радиус колёс и согласуйте высоту корпуса и положение опорного ролика так, чтобы колёса касались одного уровня пола.
