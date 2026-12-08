### 1. Установка Ubuntu 22.04 и ROS2

- Установить Ubuntu 22.04:

```powershell
wsl --install -d Ubuntu-22.04
```

- Назначить её системой по умолчанию (чтобы команда wsl всегда открывала 22.04):

```powershell
wsl --set-default Ubuntu-22.04
```

- Запустить терминал Ubuntu 22.04:

```powershell
wsl -d Ubuntu-22.04
```

Выполняется уже внутри терминала Ubuntu 22.04:

- Перейти в домашнюю папку Linux и обновить базовые пакеты:

```bash
cd ~
sudo apt update && sudo apt upgrade -y
```

- Включить поддержку UTF-8 и репозиторий universe:

```bash
sudo apt install locales software-properties-common -y
sudo locale-gen en_US en_US.UTF-8
sudo update-locale LC_ALL=en_US.UTF-8 LANG=en_US.UTF-8
export LANG=en_US.UTF-8
sudo add-apt-repository universe -y
```

- Добавить репозиторий ROS 2 с флагом trusted=yes (через переменные, чтобы браузер не обрезал URL, и без привязки к просроченному GPG-ключу):

```bash
R1="http://ros.org"
R2="/ros2/ubuntu"
echo "deb [arch=amd64 trusted=yes] ${R1}${R2} jammy main" | sudo tee /etc/apt/sources.list.d/ros2.list
```

- Установить пакеты ROS 2 и инструменты разработчика:

```bash
sudo apt update && sudo apt install ros-humble-desktop ros-dev-tools -y
```

- Прописать автозагрузку окружения ROS 2 в терминале:

```bash
echo "source /opt/ros/humble/setup.bash" >> ~/.bashrc
source ~/.bashrc
```

- Проверить работу (команда должна вывести список доступных подкоманд ROS 2):

```bash
ros2 --help
```

### 2. Создание рабочего пространства в WSl и открытие VSCode:

В VSCode установите расширения для работы с WSL (официальное от Microsoft)

- Создание рабочего пространства:
 ```bash
 mkdir -p ~/uav_ws/src
cd ~/uav_ws
code .
 ```
- VSCode подгрузит необходимые настройки и откроется внутри Wsl:

 ```powershell
                                                                                                                  Installing VS Code Server for Linux x64 (69047191fc427f2f92828279aae1d90d8eeda7ab)                                      Downloading: 100%                                                                                                       Unpacking: 100%                                                                                                         Unpacked 4505 files and folders to /home/developer/.vscode-server/bin/69047191fc427f2f92828279aae1d90d8eeda7ab.         Looking for compatibility check script at /home/developer/.vscode-server/bin/69047191fc427f2f92828279aae1d90d8eeda7ab/bin/helpers/check-requirements.sh                                                                                         Running compatibility check script                                                                                      Compatibility check successful (0) 
 ```

Откроется окно VSCode в самом WSL.