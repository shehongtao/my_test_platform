import os
import time
from common.util import proto_io, assert_helper
from common.util.generator_workspace import (SCALAR_TRAJECTORIES_FILE_NAME,
                                             FINGER_TRAJECTORIES_FILE_NAME, HEAD_TRAJECTORIES_FILE_NAME,
                                             BEHAVIOR_FILE_NAME, BEHAVIOR_SPACE, BODY_STATE_TRAJECTORIES_FILE_NAME)
from common.util.method_helper import chinese_name, ChineseDecorator
from proto_out.motion_control.scalar_trajectory_pb2 import BothScalarTrajectories
from proto_out.motion_control.finger_trajectory_pb2 import BothFingerTrajectories
from proto_out.motion_control.head_trajectory_pb2 import HeadTrajectories
from keywords.basic_ros2_keywords.basic_ros2_command import Ros2Command



class Ros2Runner(Ros2Command):

    @ChineseDecorator("ros2_透传手臂指令")
    def channel_set_arm_joint_cmd(self):
        both_scalar_trajs_obj = BothScalarTrajectories()
        arm_file_path = os.path.join(self.data_path, SCALAR_TRAJECTORIES_FILE_NAME)
        proto_io.get_pb_from_text_file(arm_file_path, both_scalar_trajs_obj)

        both_scalar_trajectory_obj = both_scalar_trajs_obj.both_scalar_trajectory[0]
        left_arm_pos_list = both_scalar_trajectory_obj.left_scalar_trajectory.positions
        right_arm_pos_list = both_scalar_trajectory_obj.right_scalar_trajectory.positions
        target_pos_list = list(left_arm_pos_list) + list(right_arm_pos_list)
        return self._channel_set_arm_joint_cmd(target_pos_list)

    @ChineseDecorator("ros2_透传手指指令")
    def channel_set_finger_cmd(self):
        both_finger_trajs_obj = BothFingerTrajectories()
        finger_file_path = os.path.join(self.data_path, FINGER_TRAJECTORIES_FILE_NAME)
        proto_io.get_pb_from_text_file(finger_file_path, both_finger_trajs_obj)
        both_scalar_trajectory_obj = both_finger_trajs_obj.both_finger_trajectory[0]
        left_pos_obj = both_scalar_trajectory_obj.left_finger_trajectory.pos
        right_pos_obj = both_scalar_trajectory_obj.right_finger_trajectory.pos
        left_toq_obj = both_scalar_trajectory_obj.left_finger_trajectory.toq
        right_toq_obj = both_scalar_trajectory_obj.right_finger_trajectory.toq

        left_finger_pos_list = [left_pos_obj.thumb_pos_0, left_pos_obj.thumb_pos_1, left_pos_obj.index_pos,
                                left_pos_obj.middle_pos, left_pos_obj.ring_pos, left_pos_obj.pinky_pos]
        right_finger_pos_list = [right_pos_obj.thumb_pos_0, right_pos_obj.thumb_pos_1, right_pos_obj.index_pos,
                                right_pos_obj.middle_pos, right_pos_obj.ring_pos, right_pos_obj.pinky_pos]
        left_finger_toq_list = [left_toq_obj.thumb_toq_0, left_toq_obj.thumb_toq_1, left_toq_obj.index_toq,
                                left_toq_obj.middle_toq, left_toq_obj.ring_toq, left_toq_obj.pinky_toq]
        right_finger_toq_list = [right_toq_obj.thumb_toq_0, right_toq_obj.thumb_toq_1, right_toq_obj.index_toq,
                                right_toq_obj.middle_toq, right_toq_obj.ring_toq, right_toq_obj.pinky_toq]
        target_pos_list = left_finger_pos_list + right_finger_pos_list
        target_toq_list = left_finger_toq_list + right_finger_toq_list
        return self._channel_set_finger_cmd(target_pos_list, target_toq_list)

    @ChineseDecorator("ros2_透传头部指令")
    def channel_set_head_cmd(self):
        head_trajs_obj = HeadTrajectories()
        finger_file_path = os.path.join(self.data_path, HEAD_TRAJECTORIES_FILE_NAME)
        proto_io.get_pb_from_text_file(finger_file_path, head_trajs_obj)
        head_trajectory = head_trajs_obj.head_trajectory[0]
        shake_position = head_trajectory.shake.position
        shake_v = head_trajectory.shake.velocity
        shake_e = head_trajectory.shake.effort

        nod_position = head_trajectory.nod.position
        nod_v = head_trajectory.nod.velocity
        nod_e = head_trajectory.nod.effort

        target_pos_list = [shake_position, nod_position]
        target_vel_list = [shake_v, nod_v]
        target_toq_list = [shake_e, nod_e]


        return self._channel_set_head_cmd(target_pos_list, target_vel_list, target_toq_list)

