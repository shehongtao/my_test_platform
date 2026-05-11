import json
import os
import time

import requests
from google.protobuf import json_format

from common.transport_position_se3 import transport
from common.util import proto_io, http_helper
from common.util.method_helper import MethodDispatcher, chinese_name, ChineseDecorator
from common.util.generator_workspace import (RPC_MOTION_CONTROL, SCALAR_TRAJECTORIES_FILE_NAME,
                                             FINGER_TRAJECTORIES_FILE_NAME, HEAD_TRAJECTORIES_FILE_NAME, BEHAVIOR_SPACE,
                                             BEHAVIOR_FILE_NAME)


class RPCMotionControl:
    """
    运动控制RPC接口
    """

    def __init__(self, config):
        self.config = config
        self.orin_ip = self.config.common_config.orin_ip
        self.x86_ip = self.config.common_config.x86_ip
        self.data_path = self.config.case_data.data_path
        self.common_header = {
            "Content-Type": "application/json",
            "timeout": "60000"
        }

    @ChineseDecorator("rpc_设置Action")
    def rpc_set_action(self, action):
        """
        rpc - 设置Action 接口
        :param action: 状态
        :return:
        """
        return self._rpc_set_action(action)

    def _rpc_set_action(self, action):
        """
        rpc - 设置Action 接口
        :param action: 状态
        :return:
        """
        api = RPC_MOTION_CONTROL["设置Action"]
        url = f"http://{self.x86_ip}:56322/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "command": {
                "action": action,
                "ext_action": ''
            }
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": action}

    @ChineseDecorator("rpc_获取Action")
    def rpc_get_action(self):
        return self._rpc_get_action()

    def _rpc_get_action(self):
        """
        获取Action
        :return:
        """
        api = RPC_MOTION_CONTROL["获取Action"]
        url = f"http://{self.x86_ip}:56322/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE')
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    @ChineseDecorator("rpc_获取可用Action列表")
    def rpc_get_available_actions(self):
        return self._rpc_get_available_actions()

    def _rpc_get_available_actions(self):
        """
        获取可用Action列表
        :return:
        """
        api = RPC_MOTION_CONTROL["获取可用Action列表"]
        url = f"http://{self.x86_ip}:56322/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE')
        }
        res = http_helper.basic_request(url, self.common_header, body)
        time.sleep(BEHAVIOR_SPACE)
        return {"res": res, "param": ""}

    @ChineseDecorator("rpc_获取Action切换命令")
    def rpc_get_available_commands(self):
        return self._rpc_get_available_commands()

    def _rpc_get_available_commands(self):
        """
        获取Action切换命令
        :return:
        """
        api = RPC_MOTION_CONTROL["获取Action切换命令"]
        url = f"http://{self.x86_ip}:56322/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE')
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    @ChineseDecorator("rpc_获取任务状态")
    def rpc_get_task_state(self, task_id):
        return self._rpc_get_task_state(task_id)

    def _rpc_get_task_state(self, task_id):
        """
        获取任务状态
        :param task_id:  任务ID
        :return:
        """
        api = RPC_MOTION_CONTROL["获取任务状态"]
        url = f"http://{self.x86_ip}:56322/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            'task_id': task_id
        }
        res = http_helper.basic_request(url, self.common_header, body)
        time.sleep(BEHAVIOR_SPACE)
        return {"res": res, "param": task_id}

    @ChineseDecorator("rpc_获取关节状态")
    def rpc_get_joint_state(self):
        return self._rpc_get_joint_state()

    def _rpc_get_joint_state(self):
        """
        获取关节状态
        :return:
        """
        api = RPC_MOTION_CONTROL["获取关节状态"]
        url = f"http://{self.x86_ip}:56322/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE')
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    @ChineseDecorator("rpc_获取关节角度")
    def rpc_get_joint_angle(self):
        return self._rpc_get_joint_angle()

    def _rpc_get_joint_angle(self):
        """
        获取关节角度
        :return:
        """
        api = RPC_MOTION_CONTROL["获取关节角度"]
        url = f"http://{self.x86_ip}:56322/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE')
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    @ChineseDecorator("rpc_上肢轨迹运动")
    def rpc_arm_trajectory_move(self, scalar_trajectory_obj):
        return self._rpc_arm_trajectory_move(scalar_trajectory_obj)

    def _rpc_arm_trajectory_move(self, scalar_trajectory_obj):
        """
        上肢轨迹运动
        :param scalar_trajectory_obj: 双手运动轨迹
        :return:
        """
        left_points = json_format.MessageToDict(scalar_trajectory_obj.left_scalar_trajectory,
                                                     preserving_proto_field_name=True)
        right_points = json_format.MessageToDict(scalar_trajectory_obj.right_scalar_trajectory,
                                                      preserving_proto_field_name=True)
        duration = scalar_trajectory_obj.duration
        api = RPC_MOTION_CONTROL["上肢轨迹运动"]
        url = f"http://{self.x86_ip}:56322/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "target": {
                "left": {
                    "reference_time": 0.0,  # double （可不填）参考基准时间，整条轨迹的基准时间，单位：秒。
                    "points": left_points
                },
                "right": {
                    "reference_time": 0.0,  # double （可不填）参考基准时间，整条轨迹的基准时间，单位：秒。
                    "points": right_points
                }
            }
        }
        res = http_helper.basic_request(url, self.common_header, body)
        time.sleep(duration)
        return {"res": res, "param": scalar_trajectory_obj}

    @ChineseDecorator("rpc_上肢轨迹运动_08")
    def rpc_arm_trajectory_move_08(self, scalar_trajectory_obj):
        return self._rpc_arm_trajectory_move_08(scalar_trajectory_obj)

    def _rpc_arm_trajectory_move_08(self, scalar_trajectory_obj):
        """
        上肢轨迹运动
        :param scalar_trajectory_obj: 双手运动轨迹
        :return:
        """
        group = "McPlanningGroup_DUAL_ARM"
        urdf_path = f'{self.config.common_config.agibot_eval_ws_path}/common/transport_position_se3/raise_a2_t2d0_flagship/model.urdf'
        srdf_path = f'{self.config.common_config.agibot_eval_ws_path}/common/transport_position_se3/raise_a2_t2d0_flagship/model.srdf'

        left_scalar_positions = [round(x, 2) for x in scalar_trajectory_obj.left_scalar_trajectory.positions]
        right_scalar_positions = [round(x, 2) for x in scalar_trajectory_obj.right_scalar_trajectory.positions]
        print(left_scalar_positions)
        duration = scalar_trajectory_obj.duration
        pos_list = left_scalar_positions + right_scalar_positions
        result = transport.generate_random_tcp_pose(urdf_path, srdf_path, pos_list)
        left_tcp_array = result["left_tcp"]
        right_tcp_array = result["right_tcp"]
        jnt_pos = result["jnt_pos"]
        # print(f"joint pos : {jnt_pos.tolist()}")
        tar_SE3 = {
            "type": "SE3",
            "left": {
                "position": {
                    "x": left_tcp_array[0],
                    "y": left_tcp_array[1],
                    "z": left_tcp_array[2],
                },
                "orientation": {
                    "w": left_tcp_array[3],
                    "x": left_tcp_array[4],
                    "y": left_tcp_array[5],
                    "z": left_tcp_array[6],
                },
            },
            "right": {
                "position": {
                    "x": right_tcp_array[0],
                    "y": right_tcp_array[1],
                    "z": right_tcp_array[2]
                },
                "orientation": {
                    "w": right_tcp_array[3],
                    "x": right_tcp_array[4],
                    "y": right_tcp_array[5],
                    "z": right_tcp_array[6],
                },
            },
        }

        if group == "McPlanningGroup_LEFT_ARM":
            jnt_ref = jnt_pos[:7].tolist()
        elif group == "McPlanningGroup_RIGHT_ARM":
            jnt_ref = jnt_pos[7:].tolist()
        elif group == "McPlanningGroup_DUAL_ARM":
            jnt_ref = jnt_pos.tolist()
        else:
            raise Exception("Invalid group")

        api = RPC_MOTION_CONTROL["上肢轨迹运动08"]
        url = f"http://{self.x86_ip}:56322/rpc{api}"
        data = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),  # header is not necessary
            "group": group,
            "mode": "McPlanningMode_DEFAULT",
            "target": tar_SE3,
            "reference": {
                "joint_position": jnt_ref
            },
        }
        json_str = json.dumps(data, indent=2)

        try:
            res_ = requests.post(url, headers=self.common_header, data=json_str)
            print(res_.text)
            if res_.text:
                eval_res = eval(res_.text)
            else:
                eval_res = "no text"
            time.sleep(duration)
            return {"res":{"status_code": res_.status_code, "text": {"status_code": res_.status_code, "text": eval_res}}, "param": scalar_trajectory_obj}
        except Exception as e:
            time.sleep(duration)
            return {"res":{"status_code": 500, "text": str(e)}, "param": scalar_trajectory_obj}


    @ChineseDecorator("rpc_安全停止")
    def rpc_safe_stop(self):
        return self._rpc_safe_stop()

    def _rpc_safe_stop(self):
        """
        安全停止
        :return:
        """
        api = RPC_MOTION_CONTROL["安全停止"]
        url = f"http://{self.x86_ip}:56322/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE')
        }
        res = http_helper.basic_request(url, self.common_header, body)
        time.sleep(BEHAVIOR_SPACE)
        return {"res": res, "param": ""}

    @ChineseDecorator("rpc_站立")
    def rpc_stand(self, stance):
        return self._rpc_stand(stance)

    def _rpc_stand(self, stance):
        """
        站立
        :param stance:
        :return:
        """
        api = RPC_MOTION_CONTROL["站立"]
        url = f"http://{self.x86_ip}:56322/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "stance": stance  # FREEZE 0 冻结, STAND 1 站立
        }
        res = http_helper.basic_request(url, self.common_header, body)
        time.sleep(BEHAVIOR_SPACE)
        return {"res": res, "param": stance}

    @ChineseDecorator("rpc_设置手部命令")
    def rpc_set_hand_command(self, lr_finger_traj_obj):
        return self._rpc_set_hand_command(lr_finger_traj_obj)

    def _rpc_set_hand_command(self, lr_finger_traj_obj):
        """
        设置手部命令
        :param lr_finger_traj_obj: 双手控制轨迹
        :return:
        """
        left_hand_cmd = json_format.MessageToDict(lr_finger_traj_obj.left_finger_trajectory,
                                                  preserving_proto_field_name=True)
        right_hand_cmd = json_format.MessageToDict(lr_finger_traj_obj.right_finger_trajectory,
                                                   preserving_proto_field_name=True)
        duration = lr_finger_traj_obj.duration
        api = RPC_MOTION_CONTROL["设置手部命令"]
        url = f"http://{self.x86_ip}:56322/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "data": {
                "left": {
                    "hand": left_hand_cmd
                },
                "right": {
                    "hand": right_hand_cmd
                }
            }
        }
        res = http_helper.basic_request(url, self.common_header, body)
        time.sleep(duration)
        return {"res": res, "param": lr_finger_traj_obj}

    @ChineseDecorator("rpc_A2_设置手部命令")
    def rpc_A2_set_hand_command(self, lr_finger_traj_obj):
        return self._rpc_A2_set_hand_command(lr_finger_traj_obj)

    def _rpc_A2_set_hand_command(self, lr_finger_traj_obj):
        """
        设置手部命令
        :param lr_finger_traj_obj: 双手控制轨迹
        :return:
        """
        left_finger_cmd = json_format.MessageToDict(lr_finger_traj_obj.left_finger_trajectory,
                                                  preserving_proto_field_name=True)
        right_finger_cmd = json_format.MessageToDict(lr_finger_traj_obj.right_finger_trajectory,
                                                   preserving_proto_field_name=True)
        duration = lr_finger_traj_obj.duration
        api = RPC_MOTION_CONTROL["设置手部命令"]
        url = f"http://{self.x86_ip}:56322/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "data": {
                "left":{
                    "agi_hand": {
                        "finger": left_finger_cmd
                    }
                },
                "right": {
                    "agi_hand": {
                        "finger": right_finger_cmd
                    }
                }
            }
        }
        res = http_helper.basic_request(url, self.common_header, body)
        time.sleep(duration)
        return {"res": res, "param": lr_finger_traj_obj}

    @ChineseDecorator("rpc_获取灵巧手状态")
    def rpc_get_hand_state(self):
        return self._rpc_get_hand_state()

    def _rpc_get_hand_state(self):
        """
        获取灵巧手状态
        :return:
        """
        api = RPC_MOTION_CONTROL["获取灵巧手状态"]
        url = f"http://{self.x86_ip}:56322/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE')
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    @ChineseDecorator("rpc_设置头部命令")
    def rpc_set_neck_command(self):
        return self._rpc_set_neck_command

    def _rpc_set_neck_command(self, head_traj):
        """
        设置头部命令
        :param head_traj:
        :return:
        """
        shake = json_format.MessageToDict(head_traj.shake, preserving_proto_field_name=True)
        nod = json_format.MessageToDict(head_traj.nod, preserving_proto_field_name=True)
        duration = head_traj.duration
        api = RPC_MOTION_CONTROL["设置头部命令"]
        url = f"http://{self.x86_ip}:56322/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "data": {
                "shake": shake,
                "nod": nod
            }
        }
        res = http_helper.basic_request(url, self.common_header, body)
        time.sleep(duration)
        return {"res": res, "param": head_traj}

    @ChineseDecorator("rpc_获取头部状态")
    def rpc_get_neck_state(self):
        return self._rpc_get_neck_state()

    def _rpc_get_neck_state(self):
        """
        获取头部状态
        :return:
        """
        api = RPC_MOTION_CONTROL["获取头部状态"]
        url = f"http://{self.x86_ip}:56322/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE')
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    @ChineseDecorator("rpc_设置步态")
    def rpc_set_gait_type(self, gait_type):
        return self._rpc_set_gait_type(gait_type)

    def _rpc_set_gait_type(self, gait_type):
        """
        设置步态
        :return:
        """
        api = RPC_MOTION_CONTROL["设置步态"]
        url = f"http://{self.x86_ip}:56322/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "gait": gait_type
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": gait_type}
