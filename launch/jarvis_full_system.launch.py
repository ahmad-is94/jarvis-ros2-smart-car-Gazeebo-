import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
import xacro

def generate_launch_description():
    pkg_share = get_package_share_directory('jarvis_car')
    pkg_gazebo_ros = get_package_share_directory('gazebo_ros')

    xacro_file = os.path.join(pkg_share, 'urdf', 'jarvis_car.urdf.xacro')
    robot_description = {'robot_description': xacro.process_file(xacro_file).toxml()}
    world_file = os.path.join(pkg_share, 'worlds', 'jarvis_world.world')
    rviz_config = os.path.join(pkg_share, 'config', 'jarvis.rviz')

    # 1. Robot State Publisher
    rsp_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[robot_description, {'use_sim_time': True}]
    )

    # 2. Gazebo Simulation
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_gazebo_ros, 'launch', 'gazebo.launch.py')
        ),
        launch_arguments={'world': world_file}.items()
    )

    # 3. Spawn Jarvis Car
    spawn_entity = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=['-topic', 'robot_description', '-entity', 'jarvis_car', '-x', '0.0', '-y', '0.0', '-z', '0.05'],
        output='screen'
    )

    # 4. Jarvis AI Command Controller
    jarvis_controller = Node(
        package='jarvis_car',
        executable='jarvis_command_controller.py',
        name='jarvis_command_controller',
        output='screen'
    )

    # 5. RViz2 Visualization
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=['-d', rviz_config],
        parameters=[{'use_sim_time': True}],
        output='screen'
    )

    return LaunchDescription([
        rsp_node,
        gazebo,
        spawn_entity,
        jarvis_controller,
        rviz_node
    ])
