import os
import time
from common.util import proto_io, assert_helper
from common.util.generator_workspace import (SCALAR_TRAJECTORIES_FILE_NAME,
                                             FINGER_TRAJECTORIES_FILE_NAME, HEAD_TRAJECTORIES_FILE_NAME,
                                             BEHAVIOR_FILE_NAME, BEHAVIOR_SPACE, BODY_STATE_TRAJECTORIES_FILE_NAME)
from common.util.method_helper import chinese_name, ChineseDecorator
from keywords.basic_rpc_keywords.rpc_hardware_abstraction_layer import RPCHardwareAbstractionLayer
from keywords.basic_rpc_keywords.rpc_health_diagnosis import RPCHealthDiagnosis
from keywords.basic_rpc_keywords.rpc_motion_player import RPCMotionPlayer
from keywords.basic_rpc_keywords.rpc_system_management import RPCSystemManagement
from proto_out.behavior_pb2 import McAction08, Behavior
from proto_out.motion_control.body_state_pb2 import BodyJointTrajectory
from proto_out.motion_control.finger_trajectory_pb2 import BothFingerTrajectories
from proto_out.motion_control.head_trajectory_pb2 import HeadTrajectories
from proto_out.motion_control.scalar_trajectory_pb2 import BothScalarTrajectories
from keywords.basic_rpc_keywords.rpc_motion_control import RPCMotionControl

from common.util.action_transform import AdvancedStateMachine, State, State08


class RpcRunner(RPCMotionControl, RPCHealthDiagnosis, RPCHardwareAbstractionLayer, RPCSystemManagement,
                RPCMotionPlayer):
    @chinese_name("RPC_上肢运动")
    def set_arm_scalar(self):
        # 修改手臂关节角度
        arm_scalar_res_list = []
        scalar_trajectories_obj = BothScalarTrajectories()
        case_data_path = os.path.join(self.data_path, SCALAR_TRAJECTORIES_FILE_NAME)
        proto_io.get_pb_from_text_file(case_data_path, scalar_trajectories_obj)
        for scalar_trajectory_obj in scalar_trajectories_obj.both_scalar_trajectory:
            res_scalar_traj_move = self.rpc_arm_trajectory_move(scalar_trajectory_obj)
            arm_scalar_res_list.append(res_scalar_traj_move)
            # print(f"scalar: {res_scalar_traj_move}")
        return arm_scalar_res_list

    @chinese_name("RPC_手指运动")
    def set_finger(self):
        finger_res_list = []
        both_finger_traj_objs = BothFingerTrajectories()
        data_file = os.path.join(self.data_path, FINGER_TRAJECTORIES_FILE_NAME)
        proto_io.get_pb_from_text_file(data_file, both_finger_traj_objs)
        for lr_finger_traj_obj in both_finger_traj_objs.both_finger_trajectory:
            res_finger_traj_move = self.rpc_A2_set_hand_command(lr_finger_traj_obj)
            finger_res_list.append(res_finger_traj_move)
            # print(f"finger: {res_finger_traj_move}")
        return finger_res_list

    @chinese_name("RPC_头部运动")
    def set_neck(self):
        head_res_list = []
        neck_traj_objs = HeadTrajectories()
        data_file = os.path.join(self.data_path, HEAD_TRAJECTORIES_FILE_NAME)
        proto_io.get_pb_from_text_file(data_file, neck_traj_objs)
        for head_traj in neck_traj_objs.head_trajectory:
            res_head_traj_move = self.rpc_set_neck_command(head_traj)
            head_res_list.append(res_head_traj_move)
        return head_res_list

    @chinese_name("RPC_站立")
    def set_stand(self):
        stance_res_list = []
        behavior_obj = Behavior()
        case_data_path = os.path.join(self.data_path, BEHAVIOR_FILE_NAME)
        proto_io.get_pb_from_text_file(case_data_path, behavior_obj)
        for stance in behavior_obj.stances:
            res = self.rpc_stand(stance)
            stance_res_list.append(res)
        return stance_res_list

    @chinese_name("RPC_设置Action")
    def set_mc_action(self):
        action_res_list = []
        behavior_obj = Behavior()
        case_data_path = os.path.join(self.data_path, BEHAVIOR_FILE_NAME)
        proto_io.get_pb_from_text_file(case_data_path, behavior_obj)
        for action in behavior_obj.mc_actions:
            res = self.rpc_set_action(McAction08.Name(action))
            action_res_list.append(res)
            time.sleep(BEHAVIOR_SPACE)
        return action_res_list

    @chinese_name("RPC_获取任务状态")
    def get_task_state(self):
        task_res_list = []
        behavior_obj = Behavior()
        case_data_path = os.path.join(self.data_path, BEHAVIOR_FILE_NAME)
        proto_io.get_pb_from_text_file(case_data_path, behavior_obj)
        for task_id in behavior_obj.task_ids:
            res = self.rpc_get_task_state(task_id)
            task_res_list.append(res)
        return task_res_list

    @chinese_name("RPC_设置步态")
    def set_gait_type(self):
        gait_res_list = []
        behavior_obj = Behavior()
        case_data_path = os.path.join(self.data_path, BEHAVIOR_FILE_NAME)
        proto_io.get_pb_from_text_file(case_data_path, behavior_obj)
        for mc_gait in behavior_obj.mc_gaits:
            keep_seconds = mc_gait.keep_seconds
            gait_type = mc_gait.gait_type
            res = self.rpc_set_gait_type(gait_type)
            gait_res_list.append(res)
            time.sleep(keep_seconds)
        return gait_res_list

    @ChineseDecorator("RPC_智能切换状态")
    def smart_set_action(self):
        """
        根据behavior 中 mc_actions中的最后一个参数为target_action
        :return:
        """
        behavior_obj = Behavior()
        case_data_path = os.path.join(self.data_path, BEHAVIOR_FILE_NAME)
        proto_io.get_pb_from_text_file(case_data_path, behavior_obj)
        target_action = McAction08.Name(behavior_obj.mc_actions[-1])
        print(f'target_action: {target_action}')
        get_action_res = self.rpc_get_action()
        if get_action_res['res']['status_code'] != 200:
            return get_action_res
        print(get_action_res)
        current_action = get_action_res['res']['text']['info']['current_action']
        print(f"current_action:{current_action}")
        if target_action == current_action:  # 若current与target 相等，则直接set
            return self._rpc_set_action(target_action)
        target_action_ = ''
        current_action_ = ''
        for state in State08:
            if state.name == target_action:
                target_action_ = state
            if state.name == current_action:
                current_action_ = state
        machine = AdvancedStateMachine(current_action_, '08')
        # 执行转移（自动选择最短路径）
        machine.transition(target_action_)
        # machine.transition(target_action_, path_selector=machine.select_longest)
        res_list = []
        for state in machine.history:
            res = self._rpc_set_action(state['to'].name)
            time.sleep(BEHAVIOR_SPACE)
            res_list.append(res)
        print(res_list[-1])
        return res_list[-1]

    @ChineseDecorator("RPC_切换到指定状态")
    def set_design_mc_action(self, design_num):
        behavior_obj = Behavior()
        case_data_path = os.path.join(self.data_path, BEHAVIOR_FILE_NAME)
        proto_io.get_pb_from_text_file(case_data_path, behavior_obj)
        target_action = McAction08.Name(behavior_obj.mc_actions[design_num])  # 指定状态
        get_action_res = self._rpc_get_action()  # 查询状态
        current_action = get_action_res['res']['text']['info']['current_action']  # 当前状态
        if target_action == current_action:  # 若current与target 相等，则直接set
            return self._rpc_set_action(target_action)
        target_action_ = ''
        current_action_ = ''
        for state in State08:
            if state.name == target_action:
                target_action_ = state
            if state.name == current_action:
                current_action_ = state
        machine = AdvancedStateMachine(current_action_, '08')
        # 执行转移（自动选择最短路径）
        machine.transition(target_action_)
        # machine.transition(target_action_, path_selector=machine.select_longest)
        res_list = []
        for state in machine.history:
            res = self._rpc_set_action(state['to'].name)
            time.sleep(BEHAVIOR_SPACE)
            res_list.append(res)
        print(res_list[-1])
        return res_list[-1]

    @ChineseDecorator("RPC_校验指定Action状态")
    def assert_design_mc_action(self, design_num):
        behavior_obj = Behavior()
        case_data_path = os.path.join(self.data_path, BEHAVIOR_FILE_NAME)
        proto_io.get_pb_from_text_file(case_data_path, behavior_obj)
        action_res = self.rpc_get_action()
        pred_action = action_res['res']['text']['info']['current_action']
        gt_action = McAction08.Name(behavior_obj.mc_actions[design_num])
        if pred_action == gt_action:
            return {'res': {'text': '相同', 'status_code': 200}, 'param': f"pred_action:{pred_action}, gt_action:{gt_action}"}
        else:
            return {'res': {'text': '不相同', 'status_code': 500}, 'param': f"pred_action:{pred_action}, gt_action:{gt_action}"}

    @ChineseDecorator("RPC_执行指定手臂动作")
    def set_design_scalar_trajectory(self, design_num):
        both_scalar_trajs = BothScalarTrajectories()
        case_data_path = os.path.join(self.data_path, SCALAR_TRAJECTORIES_FILE_NAME)
        proto_io.get_pb_from_text_file(case_data_path, both_scalar_trajs)
        both_scalar_traj = both_scalar_trajs.both_scalar_trajectory[design_num]
        res_scalar_traj_move = self._rpc_arm_trajectory_move_08(both_scalar_traj)
        return res_scalar_traj_move

    @ChineseDecorator("RPC_校验指定手臂状态")
    def assert_design_joint_state(self, design_num):
        both_scalar_trajs = BothScalarTrajectories()
        case_data_path = os.path.join(self.data_path, SCALAR_TRAJECTORIES_FILE_NAME)
        proto_io.get_pb_from_text_file(case_data_path, both_scalar_trajs)
        pred_scalar_list = self._rpc_get_joint_state()['res']['text']['states']
        both_scalar_traj = both_scalar_trajs.both_scalar_trajectory[design_num]
        assert_result_list = assert_helper.assert_arm_scalar_state(both_scalar_traj, pred_scalar_list)
        if len(assert_result_list) == 0:
            return {'res': {'text': '相同', 'status_code': 200},
                'param': f"pred_data:{pred_scalar_list}, gt_data:{both_scalar_traj}"}
        else:
            return {'res': {'text': str(assert_result_list), 'status_code': 0},
                'param': f"pred_data:{pred_scalar_list}, gt_data:{both_scalar_traj}"}

    @ChineseDecorator("RPC_执行指定头部动作")
    def set_design_head_trajectory(self, design_num):
        head_trajs = HeadTrajectories()
        case_data_path = os.path.join(self.data_path, HEAD_TRAJECTORIES_FILE_NAME)
        proto_io.get_pb_from_text_file(case_data_path, head_trajs)
        head_trajectory = head_trajs.head_trajectory[design_num]
        res_neck_command = self._rpc_set_neck_command(head_trajectory)
        return res_neck_command

    @ChineseDecorator("RPC_校验指定头部状态")
    def assert_design_head_state(self, design_num):
        head_trajs_obj = HeadTrajectories()
        head_file_path = os.path.join(self.data_path, HEAD_TRAJECTORIES_FILE_NAME)
        proto_io.get_pb_from_text_file(head_file_path, head_trajs_obj)
        gt_head_obj = head_trajs_obj.head_trajectory[design_num]
        pred_head_data = self._rpc_get_neck_state()['res']['text']['data']
        assert_result_list = assert_helper.assert_head_state(gt_head_obj, pred_head_data)
        if len(assert_result_list) == 0:
            return {'res': {'text': '相同', 'status_code': 200},
                    'param': f"pred_data:{pred_head_data}, gt_data:{gt_head_obj}"}
        else:
            return {'res': {'text': str(assert_result_list), 'status_code': 0},
                    'param': f"pred_data:{pred_head_data}, gt_data:{gt_head_obj}"}

    @ChineseDecorator("RPC_执行指定手部动作")
    def set_design_finger_trajectory(self, design_num):
        finger_trajs = BothFingerTrajectories()
        case_data_path = os.path.join(self.data_path, FINGER_TRAJECTORIES_FILE_NAME)
        proto_io.get_pb_from_text_file(case_data_path, finger_trajs)
        finger_trajectory = finger_trajs.both_finger_trajectory[design_num]
        res_finger_command = self._rpc_A2_set_hand_command(finger_trajectory)
        return res_finger_command

    @ChineseDecorator("RPC_校验指定手部动作")
    def assert_design_finger_state(self, design_num):
        finger_trajs = BothFingerTrajectories()
        case_data_path = os.path.join(self.data_path, FINGER_TRAJECTORIES_FILE_NAME)
        proto_io.get_pb_from_text_file(case_data_path, finger_trajs)
        gt_finger_obj = finger_trajs.both_finger_trajectory[design_num]
        pred_finger_data = self._rpc_get_hand_state()['res']['text']['data']
        assert_result_list = assert_helper.assert_finger_state(gt_finger_obj, pred_finger_data)
        if len(assert_result_list) == 0:
            return {'res': {'text': '相同', 'status_code': 200},
                    'param': f"pred_data:{pred_finger_data}, gt_data:{gt_finger_obj}"}
        else:
            return {'res': {'text': str(assert_result_list), 'status_code': 0},
                    'param': f"pred_data:{pred_finger_data}, gt_data:{gt_finger_obj}"}

    @ChineseDecorator("RPC_校验指定全身状态")
    def assert_design_body_state(self):
        body_scalar_obj = BodyJointTrajectory()
        case_data_path = os.path.join(self.data_path, BODY_STATE_TRAJECTORIES_FILE_NAME)
        proto_io.get_pb_from_text_file(case_data_path, body_scalar_obj)
        pred_scalar_list = self._rpc_get_joint_state()['res']['text']['states']
        assert_result_list = assert_helper.assert_body_state(body_scalar_obj, pred_scalar_list)
        if len(assert_result_list) == 0:
            return {'res': {'text': '相同', 'status_code': 200},
                    'param': f"pred_data:{pred_scalar_list}, gt_data:{body_scalar_obj}"}
        else:
            return {'res': {'text': str(assert_result_list), 'status_code': 0},
                    'param': f"pred_data:{pred_scalar_list}, gt_data:{body_scalar_obj}"}