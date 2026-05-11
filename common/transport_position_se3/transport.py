#!/usr/bin/env python3

import random
import numpy as np
import json
import requests
import time
from datetime import datetime
from common.transport_position_se3.model_interface import ModelInterface


class RequestInfo:
    urdf_path = "./raise_a2_t2d0_flagship/model.urdf"
    srdf_path = "./raise_a2_t2d0_flagship/model.srdf"

    jnt_limits = [(-2.91, 2.91), (-0.46, 1.60), (-2.91, 2.91), (-2.00, -0.03), (-2.94, 2.94), (-0.45, 0.45),
                  (-0.35, 0.35),
                  (-2.91, 2.91), (-1.60, 0.46), (-2.91, 2.91), (0.03, 2.00), (-2.94, 2.94), (-0.45, 0.45),
                  (-0.35, 0.35)]

    left_arm_joint_names = ['idx13_left_arm_joint1',
                            'idx14_left_arm_joint2',
                            'idx15_left_arm_joint3',
                            'idx16_left_arm_joint4',
                            'idx17_left_arm_joint5',
                            'idx18_left_arm_joint6',
                            'idx19_left_arm_joint7']

    right_arm_joint_names = ['idx20_right_arm_joint1',
                             'idx21_right_arm_joint2',
                             'idx22_right_arm_joint3',
                             'idx23_right_arm_joint4',
                             'idx24_right_arm_joint5',
                             'idx25_right_arm_joint6',
                             'idx26_right_arm_joint7']

    arm_joint_names = left_arm_joint_names + right_arm_joint_names

    left_flange_tcp_array = np.array([-0.1, 0, 0, 0, 0, 0.70710678, 0.70710678])

    right_flange_tcp_array = np.array([0.1, 0, 0, -0.70710678, 0.70710678, 0, 0])

    def __init__(self):
        pass


def generate_jnt_pos(pos_list):
    return np.array(pos_list)

def generate_random_jnt_pos():
    pos_list = []
    for lim in RequestInfo.jnt_limits:
        pos = random.uniform(lim[0], lim[1])
        pos_list.append(pos)
    return np.array(pos_list)


def generate_random_tcp_pose(urdf_path, srdf_path, pos_list):
    import pinocchio as pin
    model_interface = ModelInterface(urdf_path, srdf_path)
    model_interface.build_reduced_models(RequestInfo.arm_joint_names)
    # jnt_pos = generate_random_jnt_pos()
    jnt_pos = generate_jnt_pos(pos_list)
    while not model_interface.check_collision(jnt_pos, 0.004):
        jnt_pos = generate_random_jnt_pos()

    pin.forwardKinematics(model_interface.model, model_interface.data, jnt_pos)
    pin.updateFramePlacements(model_interface.model, model_interface.data)

    left_flange = model_interface.data.oMf[model_interface.model.getFrameId('left_arm_end')]
    right_flange = model_interface.data.oMf[model_interface.model.getFrameId('right_arm_end')]

    left_flange_tcp = ModelInterface.pose_array_to_se3(RequestInfo.left_flange_tcp_array)
    right_flange_tcp = ModelInterface.pose_array_to_se3(RequestInfo.right_flange_tcp_array)
    left_tcp = left_flange * left_flange_tcp
    right_tcp = right_flange * right_flange_tcp

    left_tcp_array = ModelInterface.se3_to_pose_array(left_tcp)
    right_tcp_array = ModelInterface.se3_to_pose_array(right_tcp)
    return {"left_tcp": left_tcp_array, "right_tcp": right_tcp_array, "jnt_pos": jnt_pos}


def create_header():
    now = datetime.now()
    header = {
        "timestamp": {
            "seconds": int(now.timestamp()),
            "nanos": now.microsecond * 1000,
            "ms_since_epoch": int(now.timestamp() * 1000),
        },
        "control_source": "ControlSource_MANUAL"
    }
    return header


def send_json_data(json_data, url):
    json_str = json.dumps(json_data, indent=2)
    print("Sending JSON data:")
    print(json_str)
    print("")

    headers = {'content-type': 'application/json'}
    response = requests.post(url, headers=headers, data=json_str)

    print(f"Response: {response.status_code}")
    print(response.text)
    print("")


# if __name__ == "__main__":
#     url = "http://127.0.0.1:56322/rpc/aimdk.protocol.McMotionService/PlanningMove"
#     group = "McPlanningGroup_DUAL_ARM"
#
#     result = generate_random_tcp_pose()
#     left_tcp_array = result["left_tcp"]
#     right_tcp_array = result["right_tcp"]
#     jnt_pos = result["jnt_pos"]
#     # print(f"joint pos : {jnt_pos.tolist()}")
#     tar_SE3 = {
#         "type": "SE3",
#         "left": {
#             "position": {
#                 "x": left_tcp_array[0],
#                 "y": left_tcp_array[1],
#                 "z": left_tcp_array[2],
#             },
#             "orientation": {
#                 "w": left_tcp_array[3],
#                 "x": left_tcp_array[4],
#                 "y": left_tcp_array[5],
#                 "z": left_tcp_array[6],
#             },
#         },
#         "right": {
#             "position": {
#                 "x": right_tcp_array[0],
#                 "y": right_tcp_array[1],
#                 "z": right_tcp_array[2]
#             },
#             "orientation": {
#                 "w": right_tcp_array[3],
#                 "x": right_tcp_array[4],
#                 "y": right_tcp_array[5],
#                 "z": right_tcp_array[6],
#             },
#         },
#     }
#
#     if group == "McPlanningGroup_LEFT_ARM":
#         jnt_ref = jnt_pos[:7].tolist()
#     elif group == "McPlanningGroup_RIGHT_ARM":
#         jnt_ref = jnt_pos[7:].tolist()
#     elif group == "McPlanningGroup_DUAL_ARM":
#         jnt_ref = jnt_pos.tolist()
#     else:
#         raise Exception("Invalid group")
#
#     data = {
#         "header": create_header(),  # header is not necessary
#         "group": group,
#         "mode": "McPlanningMode_DEFAULT",
#         "target": tar_SE3,
#         "reference": {
#             "joint_position": jnt_ref
#         },
#     }
#     print(data)
    # send_json_data(data, url)




