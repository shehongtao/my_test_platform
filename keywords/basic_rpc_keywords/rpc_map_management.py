from common.util import proto_io, http_helper
from common.util.generator_workspace import (RPC_MAP_MANAGEMENT, RPC_HEALTH_DIAGNOSIS_DICT, SCALAR_TRAJECTORIES_FILE_NAME,
                                             FINGER_TRAJECTORIES_FILE_NAME, HEAD_TRAJECTORIES_FILE_NAME, BEHAVIOR_SPACE,
                                             BEHAVIOR_FILE_NAME)


class RPCMapManagement:
    def __init__(self, config):
        self.config = config
        self.orin_ip = self.config.common_config.orin_ip
        self.x86_ip = self.config.common_config.x86_ip
        self.data_path = self.config.case_data.data_path
        self.common_header = {
            "Content-Type": "application/json",
            "timeout": "60000"
        }
        pass

    def rpc_get_2d_whole_map(self, map_id):
        api = RPC_MAP_MANAGEMENT["获取2D地图数据"]
        url = f"http://{self.orin_ip}:50807/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "command": "MappingCommand_GET_2D_WHOLE_MAP",
            "map_id": map_id
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}


    def rpc_get_stored_map_names(self):
        api = RPC_MAP_MANAGEMENT["获取已存储的地图列表"]
        url = f"http://{self.orin_ip}:50807/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "command": "MappingCommand_GET_STORED_MAP_NAME"
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    def rpc_get_current_working_map(self):
        api = RPC_MAP_MANAGEMENT["当前工作地图id"]
        url = f"http://{self.orin_ip}:50807/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "command": "MappingCommand_GET_CURRENT_WORKING_MAP"
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    def rpc_get_topo_msgs(self, map_id):
        api = RPC_MAP_MANAGEMENT["获取相关地图的所有拓扑数据"]
        url = f"http://{self.orin_ip}:50807/rpc{api}"
        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "command": "TopoCommand_GET_TOPO_MSG",
            "map_id": map_id
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

