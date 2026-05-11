from common.util import proto_io, http_helper
from common.util.generator_workspace import (RPC_ROBOT_SETTING, SCALAR_TRAJECTORIES_FILE_NAME,
                                             FINGER_TRAJECTORIES_FILE_NAME, HEAD_TRAJECTORIES_FILE_NAME, BEHAVIOR_SPACE,
                                             BEHAVIOR_FILE_NAME)


class RPCRobotSetting:
    def __init__(self, config):
        self.config = config
        self.orin_ip = self.config.common_config.orin_ip
        self.x86_ip = self.config.common_config.x86_ip
        self.data_path = self.config.case_data.data_path
        self.common_header = {
            "Content-Type": "application/json",
            "timeout": "60000"
        }

    def rpc_system_wifi_control(self):
        """
        设置系统wifi状态
        :return:
        """
        api = RPC_ROBOT_SETTING["设置系统wifi状态"]
        url = f"http://{self.orin_ip}:51048/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "Operation": "",
            "connect_wifi_info": ""
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    def rpc_get_system_wifi_state(self):
        """
        获取连接的wifi状态
        :return:
        """
        api = RPC_ROBOT_SETTING["获取连接的wifi状态"]
        url = f"http://{self.orin_ip}:51048/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE')
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    def rpc_robot_info_setting(self):
        """
        设置机器人信息
        :return:
        """
        api = RPC_ROBOT_SETTING["设置机器人信息"]
        url = f"http://{self.orin_ip}:51048/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "robot_name": ""
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    def rpc_get_system_network_state(self):
        """
        获取系统网络状态
        :return:
        """
        api = RPC_ROBOT_SETTING["获取系统网络状态"]
        url = f"http://{self.orin_ip}:51048/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE')
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

