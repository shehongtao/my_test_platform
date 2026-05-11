from common.util import proto_io, http_helper
from common.util.generator_workspace import (RPC_REMOTE_CONTROL, RPC_ROBOT_SETTING,
                                             FINGER_TRAJECTORIES_FILE_NAME, HEAD_TRAJECTORIES_FILE_NAME, BEHAVIOR_SPACE,
                                             BEHAVIOR_FILE_NAME, RPC_PLANNING_AND_CONTROL)
from common.util.method_helper import ChineseDecorator


class RPCPlanningAndControl:
    def __init__(self, config):
        self.config = config
        self.orin_ip = self.config.common_config.orin_ip
        self.x86_ip = self.config.common_config.x86_ip
        self.data_path = self.config.case_data.data_path
        self.common_header = {
            "Content-Type": "application/json",
            "timeout": "60000"
        }

    @ChineseDecorator('下发给定目标点ID的规划导航任务')
    def planning_navi_to_goal(self, task_id, map_id, target_id):
        """
        下发给定目标点ID的规划导航任务
        """
        api = RPC_PLANNING_AND_CONTROL["下发给定目标点ID的规划导航任务"]
        url = f"http://{self.orin_ip}:53176/rpc{api}"

        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "task_id": task_id,  # 任务id
            "map_id": map_id,  # 地图id
            "target_id": target_id,  # 目标点id
            # "guide_line_id": 0,  # 引导路线id，保留字段，未使用
            # "ackerman_mode": False  # 阿克曼模式，保留字段，未使用
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    @ChineseDecorator('下发给定目标点位姿的规划导航任务')
    def planning_navi_to_Pose2D(self, task_id, map_id):
        """
        下发给定目标点位姿的规划导航任务
        """
        api = RPC_PLANNING_AND_CONTROL["下发给定目标点位姿的规划导航任务"]
        url = f"http://{self.orin_ip}:53176/rpc{api}"

        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "task_id": task_id,  # 任务id
            "map_id": map_id,  # 地图id
            "pose": {  # 目标点位姿
                "position": {  # 2d 位姿，单位：米
                    "x": 10.0,
                    "y": 5.0
                },
                "angle": 3.14159  # 角度，单位：弧度
            },
              "ackerman_mode": False  # 阿克曼模式，保留字段，未使用
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    @ChineseDecorator('下发给定相对目标点位姿的直线导航任务')
    def linear_navi_to_relative(self):
        """
        下发给定相对目标点位姿的直线导航任务
        """
        api = RPC_PLANNING_AND_CONTROL["下发给定相对目标点位姿的直线导航任务"]
        url = f"http://{self.orin_ip}:53176/rpc{api}"

        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "task_id": 0,  # 任务id
            "map_id": 1,  # 地图id
            "pose": {  # 目标点位姿
                "position": {  # 2d 位姿，单位：米
                    "x": 10.0,
                    "y": 5.0
                },
                "angle": 3.14159  # 角度，单位：弧度
            }
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    @ChineseDecorator('下发给定目标点ID的直线导航任务')
    def linear_navi_to_goal(self, task_id, map_id, target_id):
        """
        下发给定目标点ID的直线导航任务
        """
        api = RPC_PLANNING_AND_CONTROL["下发给定目标点ID的直线导航任务"]
        url = f"http://{self.orin_ip}:53176/rpc{api}"

        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "task_id": task_id,  # 任务id
            "map_id": map_id,  # 地图id
            "target_id": target_id  # 目标点ID
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    @ChineseDecorator('下发给定目标点位姿的直线导航任务')
    def linear_navi_to_Pose2D(self, task_id, map_id):
        """
        下发给定目标点位姿的直线导航任务
        """
        api = RPC_PLANNING_AND_CONTROL["下发给定目标点位姿的直线导航任务"]
        url = f"http://{self.orin_ip}:53176/rpc{api}"

        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "task_id": task_id,  # 任务id
            "map_id": map_id,  # 地图id
            "pose": {  # 目标点位姿
                "position": {  # 2d 位姿，单位：米
                    "x": 10.0,
                    "y": 5.0
                },
                "angle": 3.14159  # 角度，单位：弧度
            }
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    @ChineseDecorator('下发给定目标点ID的直接移动任务')
    def direct_navi_to_relative_goal(self, task_id, map_id, target_id):
        """
        下发给定目标点ID的直接移动任务
        """
        api = RPC_PLANNING_AND_CONTROL["下发给定目标点ID的直接移动任务"]
        url = f"http://{self.orin_ip}:53176/rpc{api}"

        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "task_id": task_id,  # 任务id
            "map_id": map_id,  # 地图id
            "target_id": target_id  # 目标点ID
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    @ChineseDecorator('下发给定相对目标点位姿的直接移动任务')
    def direct_navi_to_relative(self, task_id, map_id):
        """
        下发给定相对目标点位姿的直接移动任务
        """
        api = RPC_PLANNING_AND_CONTROL["下发给定相对目标点位姿的直接移动任务"]
        url = f"http://{self.orin_ip}:53176/rpc{api}"

        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "task_id": task_id,  # 任务id
            "map_id": map_id,  # 地图id
            "pose": {
                "position": {
                  "x": 1.0,
                  "y": 1.0
                },
                "angle": 0.0
            }
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    @ChineseDecorator('下发给原地旋转_直线前进任务_会先执行原地旋转_再执行直线前进')
    def spin_turn_and_move_forward(self, task_id, map_id):
        """
        下发给原地旋转_直线前进任务_会先执行原地旋转_再执行直线前进
        """
        api = RPC_PLANNING_AND_CONTROL["下发给原地旋转_直线前进任务_会先执行原地旋转_再执行直线前进"]
        url = f"http://{self.orin_ip}:53176/rpc{api}"

        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "task_id": task_id,  # 任务id
            "map_id": map_id,  # 地图id
            "angle": 3.14,  # 相对机器当前朝向的旋转角度，单位：弧度
            "distance": 1  # 相对机器当前位置的前进距离，单位：米
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    @ChineseDecorator('下发原地旋转任务')
    def spin_turn(self, task_id, map_id):
        """
        下发原地旋转任务
        """
        api = RPC_PLANNING_AND_CONTROL["下发原地旋转任务"]
        url = f"http://{self.orin_ip}:53176/rpc{api}"

        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "task_id": task_id,  # 任务id
            "map_id": map_id,  # 地图id
            "angle": 3.14,  # 相对机器当前朝向的旋转角度，单位：弧度
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    @ChineseDecorator('下发直线平移任务')
    def move_forward(self, task_id, map_id):
        """
        下发直线平移任务
        """
        api = RPC_PLANNING_AND_CONTROL["下发直线平移任务"]
        url = f"http://{self.orin_ip}:53176/rpc{api}"

        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "task_id": task_id,  # 任务id
            "map_id": map_id,  # 地图id
            "angle": 3.14,  # 相对机器当前朝向的旋转角度，单位：弧度
            "distance": 1  # 相对机器当前位置的平移距离，单位：米
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    @ChineseDecorator('下发给定目标点ID的高精度导航任务')
    def precise_navi_to_goal(self, task_id, map_id):
        """
        下发给定目标点ID的高精度导航任务
        """
        api = RPC_PLANNING_AND_CONTROL["下发给定目标点ID的高精度导航任务"]
        url = f"http://{self.orin_ip}:53176/rpc{api}"

        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "task_id": task_id,  # 任务id
            "map_id": map_id,  # 地图id
            "pose_offset": {  # 目标点相对偏移
                "position": {
                    "x": 1.0,
                    "y": 1.0
                },
                "angle": 0.0
            }
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    @ChineseDecorator('下发取消任务指令')
    def action_cancel(self, task_id):
        """
        下发取消任务指令
        """
        api = RPC_PLANNING_AND_CONTROL["下发取消任务指令"]
        url = f"http://{self.orin_ip}:53176/rpc{api}"

        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "task_id": task_id  # 任务id
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    @ChineseDecorator('下发暂停任务指令')
    def action_pause(self, task_id):
        """
        下发暂停任务指令
        """
        api = RPC_PLANNING_AND_CONTROL["下发暂停任务指令"]
        url = f"http://{self.orin_ip}:53176/rpc{api}"

        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "task_id": task_id  # 任务id
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    @ChineseDecorator('下发恢复暂停中的任务指令')
    def action_resume(self, task_id):
        """
        下发恢复暂停中的任务指令
        """
        api = RPC_PLANNING_AND_CONTROL["下发恢复暂停中的任务指令"]
        url = f"http://{self.orin_ip}:53176/rpc{api}"

        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "task_id": task_id  # 任务id
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}

    @ChineseDecorator('获取导航任务状态')
    def action_get_state(self, task_id):
        """
        获取导航任务状态
        """
        api = RPC_PLANNING_AND_CONTROL["获取导航任务状态"]
        url = f"http://{self.orin_ip}:53176/rpc{api}"

        body = {
            "header": http_helper.create_request_body_header('ControlSource_SAFE'),
            "task_id": task_id  # 任务id
        }
        res = http_helper.basic_request(url, self.common_header, body)
        return {"res": res, "param": ""}