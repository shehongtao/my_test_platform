from common.util import proto_io, http_helper
from common.util.generator_workspace import (RPC_SENSOR_DATA, SCALAR_TRAJECTORIES_FILE_NAME,
                                             FINGER_TRAJECTORIES_FILE_NAME, HEAD_TRAJECTORIES_FILE_NAME, BEHAVIOR_SPACE,
                                             BEHAVIOR_FILE_NAME)


class RPCSensorData:
    def __init__(self, config):
        self.config = config
        self.orin_ip = self.config.common_config.orin_ip
        self.x86_ip = self.config.common_config.x86_ip
        self.data_path = self.config.case_data.data_path
        self.common_header = {
            "Content-Type": "application/json",
            "timeout": "60000"
        }

    def rpc_get_cameras_intrinsic(self):
        """
        获取相机的内参
        :return:
        """
        api = RPC_SENSOR_DATA["获取相机的内参"]
        url = f"http://{self.orin_ip}:56422/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    def rpc_get_cameras_snapshots(self):
        """
        获取相机当前帧图像
        :return:
        """
        api = RPC_SENSOR_DATA["获取相机当前帧图像"]
        url = f"http://{self.orin_ip}:56422/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "names": []  # 包含单个相机快照请求的重复字段。就是相机所在的位置。
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

