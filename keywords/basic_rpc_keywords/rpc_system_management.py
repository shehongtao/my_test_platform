import datetime
import time

import yaml

from common.util import proto_io, http_helper
from common.util.generator_workspace import (RPC_SYSTEM_MANAGEMENT, SCALAR_TRAJECTORIES_FILE_NAME,
                                             FINGER_TRAJECTORIES_FILE_NAME, HEAD_TRAJECTORIES_FILE_NAME, BEHAVIOR_SPACE,
                                             BEHAVIOR_FILE_NAME)
from common.util.method_helper import chinese_name, ChineseDecorator


class RPCSystemManagement:
    def __init__(self, config):
        self.config = config
        self.orin_ip = self.config.common_config.orin_ip
        self.x86_ip = self.config.common_config.x86_ip
        self.data_path = self.config.case_data.data_path
        self.common_header = {
            "Content-Type": "application/json",
            "timeout": "60000"
        }

    @ChineseDecorator("rpc_获取系统状态")
    def rpc_get_system_state(self):
        """
        获取系统状态
        :return:
        """
        return self._rpc_get_system_state()

    def _rpc_get_system_state(self):
        """
        获取系统状态
        :return:
        """
        api = RPC_SYSTEM_MANAGEMENT["获取系统状态"]
        url = f"http://{self.orin_ip}:51011/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    @ChineseDecorator("rpc_切换系统状态")
    def rpc_set_system_state(self, target):
        """
        获取系统状态
        :return:
        """
        return self._rpc_set_system_state(target)

    def _rpc_set_system_state(self, target):
        if target.lower() == 'estop':
            api = RPC_SYSTEM_MANAGEMENT["急停状态"]
            body = {
                "header": http_helper.create_request_body_header('ControlSource_SAFE')
            }
        else:
            api = RPC_SYSTEM_MANAGEMENT["设置系统状态"]
            body = {
                "header": http_helper.create_request_body_header('ControlSource_SAFE'),
                "state": target
            }
        url = f"http://{self.orin_ip}:51011/rpc{api}"

        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    @ChineseDecorator("等待SM切换至目标状态")
    def until_system_state_to_target(self, current_state, target_state):
        num = 0
        while num < 600:
            # self._rpc_set_system_state(target_state)

            now_sys_res = self._rpc_get_system_state()
            now_state = now_sys_res['res']['text']['cur_state']
            if current_state != now_state:
                res = {"status_code": 200, "text": datetime.datetime.now()}
                return {"res": res, "param": target_state}
            if now_state == target_state:
                res = {"status_code": 200, "text": datetime.datetime.now()}
                return {"res": res, "param": target_state}
            else:
                print(f'Wait {now_state} to {target_state} {num}')
                time.sleep(1)
                num += 1
        res = {"status_code": 500, "text": datetime.datetime.now()}
        return {"res": res, "param": target_state}

