import os.path
import time

from keywords.all_keywords import AllKeyWords
from common.util.method_helper import ChineseDecorator
from common.util.generator_workspace import (SCALAR_TRAJECTORIES_FILE_NAME, HEAD_TRAJECTORIES_FILE_NAME,
                                             FINGER_TRAJECTORIES_FILE_NAME, WAIST_TWIST_TRAJECTORIES_FILE_NAME,
                                             WAIST_PITCH_TRAJECTORIES_FILE_NAME, WAIST_SIDEWAYS_TRAJECTORIES_FILE_NAME,
                                             WAIST_LIFT_TRAJECTORIES_FILE_NAME)
from proto_out.motion_control.scalar_trajectory_pb2 import BothScalarTrajectories
from proto_out.motion_control.head_trajectory_pb2 import HeadTrajectories
from proto_out.motion_control.finger_trajectory_pb2 import BothFingerTrajectories
from common.util import proto_io


class FullCase:

    def run_full_head_by_http(self, config):
        runner = AllKeyWords(config)
        # 读取测试数据中的实际数组长度
        data_path = config.case_data.data_path

        # 读取测试数据中的实际数组长度
        head_scalar_file_path = os.path.join(data_path, HEAD_TRAJECTORIES_FILE_NAME)
        head_traj_objs = HeadTrajectories()
        proto_io.get_pb_from_text_file(head_scalar_file_path, head_traj_objs)

        runner.smart_set_action()  # 设置指定mc_action
        runner.set_design_head_trajectory(0)
        runner.assert_design_head_state(0)

    def run_full_arm_by_http(self, config):
        runner = AllKeyWords(config)
        # 读取测试数据中的实际数组长度
        data_path = config.case_data.data_path
        arm_scalar_file_path = os.path.join(data_path, SCALAR_TRAJECTORIES_FILE_NAME)
        scalar_traj_obj = BothScalarTrajectories()
        proto_io.get_pb_from_text_file(arm_scalar_file_path, scalar_traj_obj)
        runner.smart_set_action()
        runner.set_design_scalar_trajectory(0)
        runner.assert_design_joint_state(0)

    def run_full_finger_by_http(self, config):
        runner = AllKeyWords(config)
        data_path = config.case_data.data_path

        runner.smart_set_action()  # 设置状态
        finger_file_path = os.path.join(data_path, FINGER_TRAJECTORIES_FILE_NAME)
        finger_traj_obj = BothFingerTrajectories()
        proto_io.get_pb_from_text_file(finger_file_path, finger_traj_obj)
        runner.set_design_finger_trajectory(0)
        runner.assert_design_finger_state(0)

    def run_full_arm_by_ros2(self, config):
        runner = AllKeyWords(config)
        runner.smart_set_action()
        runner.channel_set_arm_joint_cmd()
        runner.assert_design_joint_state(0)

    def run_full_finger_by_ros2(self, config):
        runner = AllKeyWords(config)
        runner.smart_set_action()
        runner.channel_set_finger_cmd()
        runner.assert_design_finger_state(0)

    def run_full_head_by_ros2(self, config):
        runner = AllKeyWords(config)
        runner.smart_set_action()
        runner.channel_set_head_cmd()
        runner.assert_design_head_state(0)


    def run_full_waist(self, config):
        runner = AllKeyWords(config)
        data_path = config.case_data.data_path

        runner.smart_set_action()  # 13、set_action  设置行为
        waist_lift_file_path = os.path.join(data_path, WAIST_LIFT_TRAJECTORIES_FILE_NAME)
        waist_sideways_file_path = os.path.join(data_path, WAIST_SIDEWAYS_TRAJECTORIES_FILE_NAME)
        waist_pitch_file_path = os.path.join(data_path, WAIST_PITCH_TRAJECTORIES_FILE_NAME)
        waist_twist_file_path = os.path.join(data_path, WAIST_TWIST_TRAJECTORIES_FILE_NAME)

        if os.path.exists(waist_lift_file_path):
            runner.run_move_waist_lift()  # 下蹲指令

        if os.path.exists(waist_sideways_file_path):
            runner.run_move_waist_sideways()  # 侧身

        if os.path.exists(waist_pitch_file_path):
            runner.run_move_waist_pitch()  # 俯仰

        if os.path.exists(waist_twist_file_path):
            runner.run_move_waist_twist()  # 转身

        runner.rpc_get_joint_state()  # 4、获取关节角度
        runner.rpc_get_joint_angle()  # 5、获取关节状态

    def run_full_locomotion_velocities(self, config):
        runner = AllKeyWords(config)
        # data_path = config.case_data.data_path
        runner.smart_set_action()
        runner.run_trajectory_walk()  # 9、下肢行动指令

    def run_switch_mc_state(self, config):
        runner = AllKeyWords(config)
        csv_path = os.path.join(config.dataset_output_path, 'result.csv')
        result = {}
        result["timestamp"] = time.time()
        current_mc_action_res = runner.rpc_get_action()
        current_mc_action = current_mc_action_res['res']['text']['info']['current_action']
        runner.smart_set_action()
        target_mc_action_res = runner.rpc_get_action()
        target_mc_action = target_mc_action_res['res']['text']['info']['current_action']
        result['current_action'] = current_mc_action
        result['target_mc_action'] = target_mc_action
        runner.append_to_csv(result, csv_path)

