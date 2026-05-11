import threading
import time
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from rclpy.qos import QoSHistoryPolicy, QoSProfile, QoSReliabilityPolicy
from sensor_msgs.msg import JointState
from common.util import ros2_cmd_helper
from keywords.basic_ros2_keywords.ros2_node_publisher import JointStatePublisher
from common.util.method_helper import ChineseDecorator


class Ros2Command:
    def __init__(self, config):
        self.config = config
        self.orin_ip = self.config.common_config.orin_ip
        self.x86_ip = self.config.common_config.x86_ip
        self.data_path = self.config.case_data.data_path
        self.common_header = {
            "Content-Type": "application/json",
            "timeout": "60000"
        }

    def _channel_set_arm_joint_cmd(self, target_pos_list):
        rclpy.init(args=None)
        res = ros2_cmd_helper.get_current_joint_state(self.x86_ip)
        states = res['states'][12: 26]
        current_pos_list = [x['position'] for x in states]
        # target_pos_list = [0, 0, 0, -0.04, 0, 0, 0, 0, 0, 0, 0.04, 0, 0, 0]
        pos_list = ros2_cmd_helper.interpolate_arm_lists(current_pos_list, target_pos_list)

        node = JointStatePublisher("/motion/control/arm_joint_command", pos_list, [], [])
        try:
            spin_thread = threading.Thread(target=rclpy.spin, args=(node,))
            spin_thread.start()
            time.sleep(len(pos_list)/100 + 5)
            rclpy.shutdown()
            spin_thread.join()
            return {"res": {"status_code": 200, "text": pos_list}, "param": target_pos_list}
        except Exception as e:
            return {"res": {"status_code": 500, "text": str(e)}, "param": target_pos_list}

    def _channel_set_finger_cmd(self, target_pos_list, target_toq_list):
        rclpy.init(args=None)
        res = ros2_cmd_helper.get_current_finger_state(self.x86_ip)
        left_finger = res['data']['left']['agi_hand']['finger']
        right_finger = res['data']['right']['agi_hand']['finger']
        left_finger_pos_list = [left_finger['pos']['thumb_pos_0'], left_finger['pos']['thumb_pos_1'], left_finger['pos']['index_pos'],
                                left_finger['pos']['middle_pos'], left_finger['pos']['ring_pos'], left_finger['pos']['pinky_pos'],]
        left_finger_toq_list = [left_finger['toq']['thumb_toq_0'], left_finger['toq']['thumb_toq_1'], left_finger['toq']['index_toq'],
                                left_finger['toq']['middle_toq'], left_finger['toq']['ring_toq'], left_finger['toq']['pinky_toq'],]
        right_finger_pos_list = [right_finger['pos']['thumb_pos_0'], right_finger['pos']['thumb_pos_1'], right_finger['pos']['index_pos'],
                                right_finger['pos']['middle_pos'], right_finger['pos']['ring_pos'], right_finger['pos']['pinky_pos'],]
        right_finger_toq_list = [right_finger['toq']['thumb_toq_0'], right_finger['toq']['thumb_toq_1'], right_finger['toq']['index_toq'],
                                right_finger['toq']['middle_toq'], right_finger['toq']['ring_toq'], right_finger['toq']['pinky_toq'],]

        current_pos_list = left_finger_pos_list + right_finger_pos_list
        # current_toq_list = left_finger_toq_list + right_finger_toq_list
        pos_list = ros2_cmd_helper.interpolate_finger_lists(current_pos_list, target_pos_list)
        # return pos_list
        node = JointStatePublisher("/motion/control/hand_joint_command", pos_list, [], target_toq_list)
        try:
            spin_thread = threading.Thread(target=rclpy.spin, args=(node,))
            spin_thread.start()
            time.sleep(len(pos_list)/100 + 5)
            rclpy.shutdown()
            spin_thread.join()
            return {"res": {"status_code": 200, "text": pos_list}, "param": target_pos_list}
        except Exception as e:
            return {"res": {"status_code": 500, "text": str(e)}, "param": target_pos_list}


    def _channel_set_head_cmd(self, target_pos_list, target_vel_list, target_toq_list):
        rclpy.init(args=None)
        res = ros2_cmd_helper.get_current_head_state(self.x86_ip)
        shake_pos = res['data']['shake']['position']
        nod_pos = res['data']['nod']['position']
        current_pos_list = [shake_pos, nod_pos]
        pos_list = ros2_cmd_helper.interpolate_head_lists(current_pos_list, target_pos_list)

        node = JointStatePublisher("/motion/control/neck_joint_command", pos_list, target_vel_list, target_toq_list)
        try:
            spin_thread = threading.Thread(target=rclpy.spin, args=(node,))
            spin_thread.start()
            time.sleep(len(pos_list)/100 + 5)
            rclpy.shutdown()
            spin_thread.join()
            return {"res": {"status_code": 200, "text": pos_list}, "param": target_pos_list}
        except Exception as e:
            return {"res": {"status_code": 500, "text": str(e)}, "param": target_pos_list}
