import sys
import os

sys.path.append(os.path.dirname('../'))
sys.path.append(os.path.dirname('../proto_out/'))
from common.util import proto_io
from proto_out.behavior_pb2 import BehaviorTree, McAction08
from proto_out.motion_control.head_trajectory_pb2 import HeadTrajectories
from proto_out.motion_control.finger_trajectory_pb2 import BothFingerTrajectories
from proto_out.motion_control.scalar_trajectory_pb2 import BothScalarTrajectories
from common.util.generator_workspace import (SCALAR_TRAJECTORIES_FILE_NAME, HEAD_TRAJECTORIES_FILE_NAME,
                                             FINGER_TRAJECTORIES_FILE_NAME, BEHAVIOR_FILE_NAME)

class DependVerifier:
    # 针对 最后一个动作的输入作为gt --> 查询的结果作为pred
    def __init__(self, data_path):
        self.data_path = data_path


    def verify_action(self, pred):
        # 校验Action
        head_obj = HeadTrajectories()
        finger_obj = BothFingerTrajectories()
        behavior_obj = BehaviorTree()
        scalar_obj = BothScalarTrajectories()
        head_data_file = os.path.join(self.data_path, HEAD_TRAJECTORIES_FILE_NAME)
        finger_data_file = os.path.join(self.data_path, FINGER_TRAJECTORIES_FILE_NAME)
        behavior_data_file = os.path.join(self.data_path, BEHAVIOR_FILE_NAME)
        scalar_data_file = os.path.join(self.data_path, SCALAR_TRAJECTORIES_FILE_NAME)
        proto_io.get_pb_from_text_file(head_data_file, head_obj)
        proto_io.get_pb_from_text_file(finger_obj, finger_data_file)
        proto_io.get_pb_from_text_file(behavior_data_file, behavior_obj)
        proto_io.get_pb_from_text_file(scalar_data_file, scalar_obj)
        current_action = pred[0]["text"]["info"]
        action_in = McAction08.Name(behavior_obj.mc_action)
        if action_in == current_action:
            return True
        else:
            return False


    def verify_task_state(self, gt, pred):
        # 校验任务状态
        pass

    def verify_joint_state(self, gt, pred):
        # 校验关节状态
        pass

    def verify_joint_angle(self, gt, pred):
        # 校验关节角度
        pass

    def verify_hand_state(self, gt, pred):
        # 校验手部状态
        pass

    def verify_head_state(self, gt, pred):
        # 校验头部状态
        pass