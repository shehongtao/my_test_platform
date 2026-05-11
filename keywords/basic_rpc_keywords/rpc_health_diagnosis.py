import time
import requests
from datetime import datetime
from google.protobuf import json_format
from common.util import proto_io, http_helper
from common.util.method_helper import chinese_name, ChineseDecorator
from common.util.generator_workspace import (RPC_HEALTH_DIAGNOSIS, SCALAR_TRAJECTORIES_FILE_NAME,
                                             FINGER_TRAJECTORIES_FILE_NAME, HEAD_TRAJECTORIES_FILE_NAME, BEHAVIOR_SPACE,
                                             BEHAVIOR_FILE_NAME)

class RPCHealthDiagnosis:
    def __init__(self, config):
        self.config = config
        self.orin_ip = self.config.common_config.orin_ip
        self.x86_ip = self.config.common_config.x86_ip
        self.data_path = self.config.case_data.data_path
        self.common_header = {
            "Content-Type": "application/json",
            "timeout": "60000"
        }

    @ChineseDecorator("rpc_获取当前的告警列表")
    def rpc_get_alert_list(self):
        """
        获取当前的告警列表
        """
        api = RPC_HEALTH_DIAGNOSIS["获取当前的告警列表"]
        url = f"http://{self.orin_ip}:50587/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    @ChineseDecorator("rpc_尝试清除当前的告警")
    def rpc_clean_alert_req(self, alert_id):
        """
        尝试清除当前的告警
        :param alert_id: 要清除的告警码ID
        :return:
        """
        api = RPC_HEALTH_DIAGNOSIS["尝试清除当前的告警"]
        url = f"http://{self.orin_ip}:50587/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "id": alert_id
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": alert_id}

    @ChineseDecorator("rpc_获取系统中所有的告警_包含历史")
    def rpc_get_total_alert_list_req(self):
        """
        获取系统中所有的告警（包含历史）
        :return:
        """
        api = RPC_HEALTH_DIAGNOSIS["获取系统中所有的告警"]
        url = f"http://{self.orin_ip}:50587/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            # "start_timestamp": start_timestamp,
            "limit_size": 10
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": self.orin_ip}

    @ChineseDecorator("rpc_获取系统中当前存在的所有告警个数s")
    def rpc_get_alert_count(self):
        """
        获取系统中当前存在的所有告警个数
        :return:
        """
        api = RPC_HEALTH_DIAGNOSIS["获取系统中当前存在的所有告警个数"]
        url = f"http://{self.orin_ip}:50587/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE')
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    @ChineseDecorator("rpc_获取系统中的故障事件")
    def rpc_get_exception_event(self):
        """
        获取系统中的故障事件
        :return:
        """
        return self._rpc_get_exception_event()

    def _rpc_get_exception_event(self):
        """
        获取系统中的故障事件
        :return:
        """
        now = time.time()
        api = RPC_HEALTH_DIAGNOSIS["获取系统中的故障事件"]
        url = f"http://{self.orin_ip}:50587/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE')
            # "start_timestamp": start_timestamp,
            # "limit_size": limit_size,
            # "query": query
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": now}

    @ChineseDecorator("rpc_屏蔽某个等级及其之下的所有告警")
    def rpc_set_shield_alert_level(self, level):
        """
        屏蔽某个等级及其之下的所有告警
        :return:
        """
        api = RPC_HEALTH_DIAGNOSIS["屏蔽某个等级及其之下的所有告警"]
        url = f"http://{self.orin_ip}:50587/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "level": level
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": level}

