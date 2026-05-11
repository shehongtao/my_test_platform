import time
import requests
from datetime import datetime
from google.protobuf import json_format
from common.util import proto_io, http_helper
from common.util.generator_workspace import (RPC_MOTION_PLAYER, RPC_ROBOT_SETTING,
                                             FINGER_TRAJECTORIES_FILE_NAME, HEAD_TRAJECTORIES_FILE_NAME, BEHAVIOR_SPACE,
                                             BEHAVIOR_FILE_NAME)
from common.util.method_helper import chinese_name


class RPCMotionPlayer:
    def __init__(self, config):
        self.config = config
        self.orin_ip = self.config.common_config.orin_ip
        self.x86_ip = self.config.common_config.x86_ip
        self.data_path = self.config.case_data.data_path
        self.common_header = {
            "Content-Type": "application/json",
            "timeout": "60000"
        }

    @chinese_name("rpc_动作播放命令")
    def rpc_send_motion_command(self):
        api = RPC_MOTION_PLAYER["动作播放命令"]
        url = f"http://{self.x86_ip}:56444/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "motion_id": "",  # string
            "duration_ms": "",  # int64
            "cmd_pause": "",  # bool
            "cmd_reset": "",  # bool
            "cmd_repeat": "",  # bool
            "cmd_end": ""  # bool
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}
