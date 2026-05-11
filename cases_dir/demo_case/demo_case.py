import os.path

from keywords.all_keywords import AllKeyWords
from common.util.method_helper import ChineseDecorator
from common.util.generator_workspace import SCALAR_TRAJECTORIES_FILE_NAME, HEAD_TRAJECTORIES_FILE_NAME, FINGER_TRAJECTORIES_FILE_NAME
from proto_out.motion_control.scalar_trajectory_pb2 import BothScalarTrajectories
from proto_out.motion_control.head_trajectory_pb2 import HeadTrajectories
from proto_out.motion_control.finger_trajectory_pb2 import BothFingerTrajectories
from common.util import proto_io


class DemoCase:

    def range_run_head(self, config):
        runner = AllKeyWords(config)
        # 读取测试数据中的实际数组长度
        data_path = config.case_data.data_path

        # 读取测试数据中的实际数组长度
        head_scalar_file_path = os.path.join(data_path, HEAD_TRAJECTORIES_FILE_NAME)
        head_traj_objs = HeadTrajectories()
        proto_io.get_pb_from_text_file(head_scalar_file_path, head_traj_objs)
        length_head = len(head_traj_objs.head_trajectory)

        runner.set_design_mc_action(0)  # 设置指定mc_action
        runner.assert_design_mc_action(0)  # 校验指定的mc_action
        range_count = 0
        while range_count < 60: # 头部跑13个数据大约1分钟，所以60次大概在1小时以上。
            for i in range(length_head):
                runner.set_design_head_trajectory(i)
                runner.assert_design_head_state(i)
            range_count += 1
            print(f'range_count: {range_count}')

    def demo_case_arm(self, config):
        runner = AllKeyWords(config)
        # 读取测试数据中的实际数组长度
        data_path = config.case_data.data_path
        arm_scalar_file_path = os.path.join(data_path, SCALAR_TRAJECTORIES_FILE_NAME)
        scalar_traj_obj = BothScalarTrajectories()
        proto_io.get_pb_from_text_file(arm_scalar_file_path, scalar_traj_obj)
        length_arm = len(scalar_traj_obj.both_scalar_trajectory)  # 手臂数据的数量

        runner.set_design_mc_action(0)  # 设置指定mc_action
        runner.assert_design_mc_action(0)  # 校验指定的mc_action

        for i in range(length_arm):  # 根据手臂数据 的长度去进行循环
            runner.set_design_scalar_trajectory(i)
            runner.assert_design_joint_state(i)

    def demo_case_head(self, config):
        runner = AllKeyWords(config)
        # 读取测试数据中的实际数组长度
        data_path = config.case_data.data_path

        # 读取测试数据中的实际数组长度
        head_scalar_file_path = os.path.join(data_path, HEAD_TRAJECTORIES_FILE_NAME)
        head_traj_objs = HeadTrajectories()
        proto_io.get_pb_from_text_file(head_scalar_file_path, head_traj_objs)
        length_head = len(head_traj_objs.head_trajectory)
        for i in range(length_head):
            runner.set_design_head_trajectory(i)
            runner.assert_design_head_state(i)

    def demo_case_finger(self, config):
        runner = AllKeyWords(config)
        # 读取测试数据中的实际数组长度
        data_path = config.case_data.data_path

        runner.set_design_mc_action(0)  # 设置指定mc_action
        runner.assert_design_mc_action(0)  # 校验指定的mc_action

        # 读取测试数据中的实际数组长度
        finger_file_path = os.path.join(data_path, FINGER_TRAJECTORIES_FILE_NAME)
        finger_traj_obj = BothFingerTrajectories()
        proto_io.get_pb_from_text_file(finger_file_path, finger_traj_obj)
        length_finger = len(finger_traj_obj.both_finger_trajectory)
        for i in range(length_finger):
            runner.set_design_finger_trajectory(i)
            runner.assert_design_finger_state(i)

    def demo_case_2(self, config):
        runner = AllKeyWords(config)
        runner.set_design_mc_action(0)  # 设置指定的mc_action
        runner.assert_design_mc_action(0)  # 校验指定的mc_action
        runner.set_design_scalar_trajectory(0)  # 设置指定的手臂动作
        runner.assert_design_joint_state(0)  # 校验指定的手臂动作
        runner.set_design_head_trajectory(0)  # 设置指定的头部动作
        runner.assert_design_head_state(0)  # 校验指定的头部动作
        runner.set_design_finger_trajectory(0)  # 设置指定的手指动作
        runner.assert_design_finger_state(0)  # 校验指定的手指动作

    def demo_case_ota(self, config):
        runner = AllKeyWords(config)
        # orin_ip = config.common_config.orin_ip
        # x86_ip = config.common_config.x86_ip
        # orin_command = f"""ssh agi@{orin_ip} -P 1 '升级命令 &'"""  # orin升级命令 后台执行
        # runner.exec_shell_command(orin_command)
        # while True:
        runner.rpc_get_robot_ota_info_orin()
        runner.rpc_get_current_ota_progress_orin()
        runner.rpc_get_robot_ota_info_x86()
        runner.rpc_get_current_ota_progress_x86()

        #     if True:
        #         break
        # x86_command = f"""ssh agi@{x86_ip} -P 1 '升级命令 &'"""


