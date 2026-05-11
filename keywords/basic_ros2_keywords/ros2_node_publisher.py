import threading
import time
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from rclpy.qos import QoSHistoryPolicy, QoSProfile, QoSReliabilityPolicy
from sensor_msgs.msg import JointState


class JointStatePublisher(Node):
    def __init__(self, topic_name, pos_list, vel_list, toq_list):
        super().__init__('timed_publisher')
        # 创建Publisher，队列长度10
        qos_profile = QoSProfile(
            history=QoSHistoryPolicy.KEEP_LAST, depth=10, reliability=QoSReliabilityPolicy.BEST_EFFORT
        )

        self.pos_list = pos_list
        self.vel_list = vel_list
        self.toq_list = toq_list
        self.topic_name = topic_name
        self.index = 0
        self.max_index = len(pos_list) - 1
        self.current_pos_offset = 0.0
        self.increasing = True
        self.step = 0.01
        self.pos_offset_max = 0.8
        self.pos_offset_min = -0.8

        self.publisher_ = self.create_publisher(JointState, topic_name, qos_profile)
        # 创建周期为10Hz的定时器，用于持续发布消息
        self.publish_timer = self.create_timer(0.01, self.publish_callback)
        # 创建单次定时器，10秒后触发停止操作
        self.stop_timer = self.create_timer(len(pos_list)/100 + 3, self.stop_callback)
        self.get_logger().info(f"Node启动，{len(pos_list)/100 + 3}秒后自动停止...")

    def publish_callback(self):
        """定时发布消息的回调函数"""
        msg = JointState()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.position = [float(x) for x in self.pos_list[self.index]]
        if self.topic_name != '/motion/control/arm_joint_command':
            msg.effort = [float(x) for x in self.toq_list]
        if self.topic_name == '/motion/control/neck_joint_command':
            msg.name = ['neck_shake', 'neck_nod']
            msg.velocity = [float(x) for x in self.vel_list]
        print(f'===================={msg}')
        self.publisher_.publish(msg)
        if self.index < self.max_index:
            self.index += 1
        self.get_logger().info(
            f"Publishing: {msg.position}"
        )

    def stop_callback(self):
        """停止发布并销毁节点的回调函数"""
        self.get_logger().warning(f"{len(self.pos_list)/100+3}秒已到，停止发布并销毁节点！")
        # 销毁定时器和Publisher
        self.destroy_timer(self.publish_timer)
        self.destroy_timer(self.stop_timer)
        self.destroy_publisher(self.publisher_)
        # 销毁节点并关闭ROS2上下文
        self.destroy_node()

