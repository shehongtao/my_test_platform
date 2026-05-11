from common.util import proto_io, http_helper
from common.util.generator_workspace import (RPC_REMOTE_CONTROL, RPC_ROBOT_SETTING,
                                             FINGER_TRAJECTORIES_FILE_NAME, HEAD_TRAJECTORIES_FILE_NAME, BEHAVIOR_SPACE,
                                             BEHAVIOR_FILE_NAME)


class RPCRemoteControl:
    def __init__(self, config):
        self.config = config
        self.orin_ip = self.config.common_config.orin_ip
        self.x86_ip = self.config.common_config.x86_ip
        self.data_path = self.config.case_data.data_path
        self.common_header = {
            "Content-Type": "application/json",
            "timeout": "60000"
        }

    def rpc_set_remote_control_enable_mode(self):
        """
        设置远程控制模式
        :return:
        """
        api = RPC_REMOTE_CONTROL["设置远程控制模式"]
        url = f"http://{self.orin_ip}:59001/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "mode": ""
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    def rpc_get_remote_control_enable_mode(self):
        """
        获取远程控制模式
        :return:
        """
        api = RPC_REMOTE_CONTROL["获取远程控制模式"]
        url = f"http://{self.orin_ip}:59001/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE')
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    def rpc_begin_send_motion_stream(self):
        """
        开始发送动作数据
        :return:
        """
        api = RPC_REMOTE_CONTROL["开始发送动作数据"]
        url = f"http://{self.orin_ip}:59001/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "file_name": "",
            "client_md5": ""
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    def rpc_end_send_motion_stream(self):
        """
        结束发送动作数据
        :return:
        """
        api = RPC_REMOTE_CONTROL["结束发送动作数据"]
        url = f"http://{self.orin_ip}:59001/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "file_name": "",
            "client_md5": ""
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    def rpc_send_motion_stream(self):
        """
        发送动作数据
        :return:
        """
        api = RPC_REMOTE_CONTROL["发送动作数据"]
        url = f"http://{self.orin_ip}:59001/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "client_md5": "",
            "total_frame": "",
            "current_frame": "",
            "motion_stream": ""
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    def rpc_get_motion_list(self):
        """
        获取动作列表
        :return:
        """
        api = RPC_REMOTE_CONTROL["获取动作列表"]
        url = f"http://{self.orin_ip}:59001/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE')
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    def rpc_delete_motion(self):
        """
        删除动作
        :return:
        """
        api = RPC_REMOTE_CONTROL["删除动作"]
        url = f"http://{self.orin_ip}:59001/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "motion_id": ""
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    def rpc_rename_motion(self):
        """
        重命名动作
        :return:
        """
        api = RPC_REMOTE_CONTROL["重命名动作"]
        url = f"http://{self.orin_ip}:59001/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "motion_id": "",
            "motion_name": ""
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    def rpc_player_motion(self):
        """
        播放动作
        :return:
        """
        api = RPC_REMOTE_CONTROL["播放动作"]
        url = f"http://{self.orin_ip}:59001/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "motion_id": ""
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    def rpc_reset_motion(self):
        """
        复位动作
        :return:
        """
        api = RPC_REMOTE_CONTROL["复位动作"]
        url = f"http://{self.orin_ip}:59001/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE')
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    def rpc_begin_send_emotion_stream(self):
        """
        开始发送表情数据
        :return:
        """
        api = RPC_REMOTE_CONTROL["开始发送表情数据"]
        url = f"http://{self.orin_ip}:59001/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "file_name": "",
            "expand_name": "",
            "client_md5": ""
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    def rpc_end_send_emotion_stream(self):
        """
        结束发送表情数据
        :return:
        """
        api = RPC_REMOTE_CONTROL["结束发送表情数据"]
        url = f"http://{self.orin_ip}:59001/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "file_name": "",
            "expand_name": "",
            "client_md5": ""
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    def rpc_send_emotion_stream(self):
        """
        发送表情数据
        :return:
        """
        api = RPC_REMOTE_CONTROL["发送表情数据"]
        url = f"http://{self.orin_ip}:59001/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "client_md5": "",
            "total_frame": "",
            "current_frame": "",
            "emoticon_stream": ""
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    def rpc_get_emotion_list(self):
        """
        获取表情列表
        :return:
        """
        api = RPC_REMOTE_CONTROL["获取表情列表"]
        url = f"http://{self.orin_ip}:59001/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE')
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    def rpc_get_delete_emotion(self):
        """
        删除表情
        :return:
        """
        api = RPC_REMOTE_CONTROL["删除表情"]
        url = f"http://{self.orin_ip}:59001/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "emoticon_id": ""
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    def rpc_rename_emotion(self):
        """
        重命名表情
        :return:
        """
        api = RPC_REMOTE_CONTROL["重命名表情"]
        url = f"http://{self.orin_ip}:59001/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "emoticon_id": "",
            "emoticon_name": ""
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    def rpc_player_emotion(self):
        """
        播放表情
        :return:
        """
        api = RPC_REMOTE_CONTROL["播放表情"]
        url = f"http://{self.orin_ip}:59001/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "emoticon_id": "",
            "is_need_data": ""
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}
