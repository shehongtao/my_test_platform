import os
from common.util import proto_io, http_helper
from common.util.generator_workspace import (RPC_OTA, RPC_ROBOT_SETTING,
                                             FINGER_TRAJECTORIES_FILE_NAME, HEAD_TRAJECTORIES_FILE_NAME, BEHAVIOR_SPACE,
                                             BEHAVIOR_FILE_NAME)
from common.util.method_helper import ChineseDecorator


class RPCOta:
    def __init__(self, config):
        self.config = config
        self.orin_ip = self.config.common_config.orin_ip
        self.x86_ip = self.config.common_config.x86_ip
        self.data_path = self.config.case_data.data_path
        self.common_header = {
            "Content-Type": "application/json",
            "timeout": "60000"
        }

    @ChineseDecorator("OTA确认升级")
    def rpc_start_upgrade(self):
        url = f'http://{self.x86_ip}:57904/rpc/aimdk.protocol.OTAGatewayService/StartUpgrade'
        payload = {}
        resp = http_helper.basic_request(url, self.common_header, payload)
        return {"res": resp, "param": ""}

    @ChineseDecorator("查询机器人模型信息和机器人版本信息_orin")
    def rpc_get_robot_ota_info_orin(self):
        """
        查询机器人模型信息和机器人版本信息
        :return:
        """
        api = RPC_OTA["查询机器人模型信息和机器人版本信息"]
        url = f"http://{self.orin_ip}:57900/rpc{api}"
        # pb:/aimdk.protocol.OTAService/GetRobotOtaInfo
        # /%2Fmotion%2Fcontrol%2Flocomotion_velocity/pb%3Aaimdk.protocol.OTAService/GetRobotOtaInfo
        # url = f"http://{self.orin_ip}:57900/channel"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE')
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    @ChineseDecorator("查询机器人模型信息和机器人版本信息_x86")
    def rpc_get_robot_ota_info_x86(self):
        """
        查询机器人模型信息和机器人版本信息
        :return:
        """
        return self._rpc_get_robot_ota_info_x86()


    def _rpc_get_robot_ota_info_x86(self):
        api = RPC_OTA["查询机器人模型信息和机器人版本信息"]
        url = f"http://{self.x86_ip}:57900/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE')
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    @ChineseDecorator("查询机器人当前OTA升级进度_orin")
    def rpc_get_current_ota_progress_orin(self):
        """
        查询机器人当前OTA升级进度
        :return:
        """
        api = RPC_OTA["查询机器人当前OTA升级进度"]
        url = f"http://{self.orin_ip}:57900/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE')
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    @ChineseDecorator("查询机器人当前OTA升级进度_x86")
    def rpc_get_current_ota_progress_x86(self):
        """
        查询机器人当前OTA升级进度
        :return:
        """
        return self._rpc_get_current_ota_progress_x86()


    def _rpc_get_current_ota_progress_x86(self):
        api = RPC_OTA["查询机器人当前OTA升级进度"]
        url = f"http://{self.x86_ip}:57900/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE')
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}
