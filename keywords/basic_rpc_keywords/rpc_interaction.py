import time
import requests
from datetime import datetime
from google.protobuf import json_format
from common.util import proto_io
from common.util import http_helper
from common.util.generator_workspace import (RPC_INTERACTION, RPC_MOTION_PLAYER, SCALAR_TRAJECTORIES_FILE_NAME,
                                             FINGER_TRAJECTORIES_FILE_NAME, HEAD_TRAJECTORIES_FILE_NAME, BEHAVIOR_SPACE,
                                             BEHAVIOR_FILE_NAME)


class RPCInteraction:
    """
    语音交互模块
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

    def rpc_set_status(self):
        """
        设置交互状态
        :return:
        """
        api = RPC_INTERACTION["设置交互状态"]
        url = f"http://{self.x86_ip}:59201/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "status": ""
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    def rpc_get_status(self):
        """
        获取当前交互状态
        :return:
        """
        api = RPC_INTERACTION["获取当前交互状态"]
        url = f"http://{self.x86_ip}:59201/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),

        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    def rpc_get_interaction_status(self):
        """
        获取当前交互任务状态
        :return:
        """
        api = RPC_INTERACTION["获取当前交互任务状态"]
        url = f"http://{self.x86_ip}:59201/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),

        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    def rpc_start_interaction_task(self):
        """
        开始进行tts播放任务,可以附加动作和表情一起播放
        :return:
        """
        api = RPC_INTERACTION["开始进行tts播放任务"]
        url = f"http://{self.x86_ip}:59201/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "task": {
                "task_name": "",
                "interaction_list": [],
                "task_type": ""
            }
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    def rpc_start_special_interaction_task(self):
        """
        开始音频播放，可以附加动作和表情一起播放
        :return:
        """
        api = RPC_INTERACTION["开始音频播放"]
        url = f"http://{self.x86_ip}:59201/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "audio_name": "",
            "motion_name": "",
            "emotion_name": ""

        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}
