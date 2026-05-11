import time

from common.util import proto_io, http_helper
from common.util.method_helper import chinese_name, ChineseDecorator
from common.util.generator_workspace import (SCALAR_TRAJECTORIES_FILE_NAME,
                                             FINGER_TRAJECTORIES_FILE_NAME, HEAD_TRAJECTORIES_FILE_NAME, BEHAVIOR_SPACE,
                                             BEHAVIOR_FILE_NAME, CHANNEL_MOTION_CONTROL)


class ChannelMotionControl:
    """
    运动控制Channel接口
    """
    def __init__(self, config):
        self.config = config
        self.orin_ip = self.config.common_config.orin_ip
        self.x86_ip = self.config.common_config.x86_ip
        self.data_path = self.config.case_data.data_path
        self.common_header = {
            "Content-Type": "application/json"
        }

    @ChineseDecorator("channel_下肢控制指令")
    def channel_locomotion_velocity(self, locomotion_velocity):
        """
        channel - 下肢控制指令
        :param locomotion_velocity: 数据
        :return: result
        """
        range_count = locomotion_velocity.range_count
        api = CHANNEL_MOTION_CONTROL["下肢控制指令"]
        url = f"http://{self.x86_ip}:56322/channel{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "data": {
                "forward_velocity": locomotion_velocity.forward_velocity,
                "lateral_velocity": locomotion_velocity.lateral_velocity,
                "angular_velocity": locomotion_velocity.angular_velocity
            }
        }
        single_res = {"status_code": 200, "text": "no text"}
        for i in range(range_count):
            res = http_helper.basic_request(url, self.common_header, body)
            time.sleep(0.05)
            if res['status_code'] != 200:
                single_res = res
                break
        return {"res": single_res, "param": locomotion_velocity}

    @ChineseDecorator("channel_下蹲指令")
    def channel_move_waist_lift(self, waist_lift_trajectory):
        """
        channel - 下蹲指令
        :param waist_lift_trajectory: 腰部垂直位移值；范围：-0.15~0.04；单位: m；方向：-为下蹲，+为上升
        :return:
        """
        api = CHANNEL_MOTION_CONTROL["下蹲指令"]
        url = f"http://{self.x86_ip}:56322/channel{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "waist_lift_value": waist_lift_trajectory.waist_lift_value
        }
        range_count = waist_lift_trajectory.range_count
        single_res = {"status_code": 200, "text": "no text"}
        for x in range(range_count):
            res = http_helper.basic_request(url, self.common_header, body)
            time.sleep(0.05)
            if res['status_code'] != 200:
                single_res = res
                break
        return {"res": single_res, "param": waist_lift_trajectory}

    @ChineseDecorator("channel_侧身指令")
    def channel_move_waist_sideways(self, waist_sideways_trajectory):
        """
        channel - 侧身指令
        :param waist_sideways_trajectory: 腰部侧身角度值；范围：-0.5236~0.5236；单位: rad；方向：-为左侧身，+为右侧
        :return:
        """
        range_count = waist_sideways_trajectory.range_count
        api = CHANNEL_MOTION_CONTROL["侧身指令"]
        url = f"http://{self.x86_ip}:56322/channel{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "waist_sideways_value": waist_sideways_trajectory.waist_sideways_value
        }
        single_res = {"status_code": 200, "text": "no text"}
        for x in range(range_count):
            res = http_helper.basic_request(url, self.common_header, body)
            time.sleep(0.05)
            if res['status_code'] != 200:
                single_res = res
                break
        return {"res": single_res, "param": waist_sideways_trajectory}

    @ChineseDecorator("channel_弯腰指令")
    def channel_move_waist_pitch(self, waist_pitch_trajectory):
        """
        channel - 弯腰指令
        :param waist_pitch_value: 腰部俯仰角度值；范围：-0.5236~0.5236；单位: rad；方向：-为俯，+为仰
        :return:
        """
        api = CHANNEL_MOTION_CONTROL["弯腰指令"]
        url = f"http://{self.x86_ip}:56322/channel{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "waist_pitch_value": waist_pitch_trajectory.waist_pitch_value
        }
        range_count = waist_pitch_trajectory.range_count
        single_res = {"status_code": 200, "text": "no text"}
        for x in range(range_count):
            res = http_helper.basic_request(url, self.common_header, body)
            time.sleep(0.05)
            if res['status_code'] != 200:
                single_res = res
                break
        return {"res": single_res, "param": waist_pitch_trajectory}

    @ChineseDecorator("channel_转身指令")
    def channel_move_waist_twist(self, waist_twist_trajectory):
        """
        channel - 转身指令
        :param waist_twist_trajectory: 腰部转身角度值；范围：-0.5236~0.5236；单位: rad；方向：-为左转，+为右转
        :return:
        """
        api = CHANNEL_MOTION_CONTROL["转身指令"]
        url = f"http://{self.x86_ip}:56322/channel{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "waist_twist_value": waist_twist_trajectory.waist_twist_value
        }
        range_count = waist_twist_trajectory.range_count
        single_res = {"status_code": 200, "text": "no text"}
        for x in range(range_count):
            res = http_helper.basic_request(url, self.common_header, body)
            time.sleep(0.05)
            if res['status_code'] != 200:
                single_res = res
                break
        return {"res": single_res, "param": waist_twist_trajectory}