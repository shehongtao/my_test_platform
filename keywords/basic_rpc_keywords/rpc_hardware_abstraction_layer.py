import time
import requests
from datetime import datetime
from google.protobuf import json_format
from common.util import proto_io
from common.util import http_helper
from common.util.generator_workspace import (RPC_HARDWARE_ABSTRACTION_LAYER, RPC_MOTION_PLAYER, SCALAR_TRAJECTORIES_FILE_NAME,
                                             FINGER_TRAJECTORIES_FILE_NAME, HEAD_TRAJECTORIES_FILE_NAME, BEHAVIOR_SPACE,
                                             BEHAVIOR_FILE_NAME)
from common.util.method_helper import chinese_name, ChineseDecorator


class RPCHardwareAbstractionLayer:
    """
    硬件抽象层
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

    @ChineseDecorator("rpc_获取电池状态数据")
    def rpc_get_bms_state(self):
        """
        获取电池状态数据
        :return:
        """
        api = RPC_HARDWARE_ABSTRACTION_LAYER["获取电池状态数据"]
        url = f"http://{self.x86_ip}:56421/rpc{api}"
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

    @ChineseDecorator("rpc_获取急停数据")
    def rpc_get_emergency_state(self):
        """
        :return:
        """
        api = RPC_HARDWARE_ABSTRACTION_LAYER["获取急停数据"]
        url = f"http://{self.x86_ip}:56421/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}
