from google.protobuf import json_format

def assert_arm_scalar_state(both_scalar_traj, pred_scalar_list):

    gt_right_scalar_traj_positions = both_scalar_traj.right_scalar_trajectory.positions
    gt_left_scalar_traj_positions = both_scalar_traj.left_scalar_trajectory.positions

    pred_left_scalar_traj_list = [pred_scalar_list[12], pred_scalar_list[13],
                                        pred_scalar_list[14], pred_scalar_list[15],
                                        pred_scalar_list[16], pred_scalar_list[17],
                                        pred_scalar_list[18]]
    pred_right_scalar_traj_list = [pred_scalar_list[19], pred_scalar_list[20],
                                       pred_scalar_list[21], pred_scalar_list[22],
                                       pred_scalar_list[23], pred_scalar_list[24],
                                       pred_scalar_list[25]]
    assert_result_list = []
    for i in range(5):  # 验证1-5关节
        abs_right_dif = abs(gt_right_scalar_traj_positions[i] - pred_right_scalar_traj_list[i]['position'])
        abs_left_dif = abs(gt_left_scalar_traj_positions[i] - pred_left_scalar_traj_list[i]['position'])
        if abs_right_dif >= 0.001:
            assert_result_list.append({"name": pred_right_scalar_traj_list[i]['name'], 'gt_set': gt_right_scalar_traj_positions[i],
                                       'pred_get': pred_right_scalar_traj_list[i]['position'] ,'abs_right_dif': abs_right_dif})
        if abs_left_dif >= 0.001:
            assert_result_list.append({"name": pred_left_scalar_traj_list[i]['name'], 'gt_set': gt_left_scalar_traj_positions[i],
                                       'pred_get': pred_left_scalar_traj_list[i]['position'] ,'abs_left_dif': abs_left_dif})
    for i in range(5, 7):  # 验证6-7关节
        abs_right_dif = abs(gt_right_scalar_traj_positions[i] - pred_right_scalar_traj_list[i]['position'])
        abs_left_dif = abs(gt_left_scalar_traj_positions[i] - pred_left_scalar_traj_list[i]['position'])
        if abs_right_dif >= 0.2:
            assert_result_list.append(
                {"name": pred_right_scalar_traj_list[i]['name'], 'gt_set': gt_right_scalar_traj_positions[i],
                 'pred_get': pred_right_scalar_traj_list[i]['position'], 'abs_right_dif': abs_right_dif})
        if abs_left_dif >= 0.2:
            assert_result_list.append(
                {"name": pred_left_scalar_traj_list[i]['name'], 'gt_set': gt_left_scalar_traj_positions[i],
                 'pred_get': pred_left_scalar_traj_list[i]['position'], 'abs_left_dif': abs_left_dif})

    return assert_result_list

def assert_head_state(gt_head_obj, pred_head_data):
    gt_shake_position = gt_head_obj.shake.position
    gt_nod_position = gt_head_obj.nod.position
    pred_shake_position = pred_head_data['shake']['position']
    pred_nod_position = pred_head_data['nod']['position']
    assert_result_list = []
    abs_shake_dif = abs(gt_shake_position - pred_shake_position)
    abs_nod_dif = abs(gt_nod_position - pred_nod_position)
    if abs_shake_dif >= 0.001:
        assert_result_list.append({"name": 'shake', 'gt_set': gt_shake_position,
                                       'pred_get': pred_shake_position ,'abs_shake_dif': abs_shake_dif})
    if abs_nod_dif >= 0.001:
        assert_result_list.append({"name": 'nod', 'gt_set': gt_nod_position,
                                   'pred_get': pred_nod_position, 'abs_nod_dif': abs_nod_dif})
    return assert_result_list

def assert_finger_state(gt_finger_obj, pred_finger_data):
    gt_left_finger_trajectory_pos = gt_finger_obj.left_finger_trajectory.pos
    gt_right_finger_trajectory_pos = gt_finger_obj.right_finger_trajectory.pos
    pred_left_finger_trajectory_pos = pred_finger_data['left']['agi_hand']['finger']['pos']
    pred_right_finger_trajectory_pos = pred_finger_data['right']['agi_hand']['finger']['pos']
    gt_left_finger_pos_dict = json_format.MessageToDict(gt_left_finger_trajectory_pos, preserving_proto_field_name=True)
    gt_right_finger_pos_dict = json_format.MessageToDict(gt_right_finger_trajectory_pos, preserving_proto_field_name=True)
    assert_result_list = []
    # pos 校验
    pos_key_list = ['thumb_pos_0', 'thumb_pos_1', 'index_pos', 'middle_pos', 'ring_pos', 'pinky_pos']
    for key in pos_key_list:
        abs_right_dif = abs(gt_right_finger_pos_dict[key] - pred_right_finger_trajectory_pos[key])
        abs_left_dif = abs(gt_left_finger_pos_dict[key] - pred_left_finger_trajectory_pos[key])
        if abs_right_dif >= 20:
            assert_result_list.append({"name": f"right_{key}", 'gt_set': gt_right_finger_pos_dict[key],
                                       'pred_get': pred_right_finger_trajectory_pos[key], 'abs_right_dif': abs_right_dif})
        if abs_left_dif >= 20:
            assert_result_list.append({"name": f"left_{key}", 'gt_set': gt_left_finger_pos_dict[key],
                                       'pred_get': pred_left_finger_trajectory_pos[key],
                                       'abs_left_dif': abs_left_dif})
    return assert_result_list


def assert_body_state(body_traj, pred_scalar_list):

    gt_right_scalar_traj_positions = body_traj.both_scalar_traj.right_scalar_trajectory.positions
    gt_left_scalar_traj_positions = body_traj.both_scalar_traj.left_scalar_trajectory.positions
    gt_left_other_scalar_traj_positions = body_traj.both_other_traj.left_joint_traj.positions
    gt_right_other_scalar_traj_positions = body_traj.both_other_traj.right_joint_traj.positions

    pred_left_other_traj_list = [pred_scalar_list[0], pred_scalar_list[1], pred_scalar_list[2],
                                 pred_scalar_list[3], pred_scalar_list[4], pred_scalar_list[5]]
    pred_right_other_traj_list = [pred_scalar_list[6], pred_scalar_list[7], pred_scalar_list[8],
                                 pred_scalar_list[9], pred_scalar_list[10], pred_scalar_list[11]]

    pred_left_scalar_traj_list = [pred_scalar_list[12], pred_scalar_list[13],
                                        pred_scalar_list[14], pred_scalar_list[15],
                                        pred_scalar_list[16], pred_scalar_list[17],
                                        pred_scalar_list[18]]
    pred_right_scalar_traj_list = [pred_scalar_list[19], pred_scalar_list[20],
                                       pred_scalar_list[21], pred_scalar_list[22],
                                       pred_scalar_list[23], pred_scalar_list[24],
                                       pred_scalar_list[25]]
    assert_result_list = []
    for i in range(6):  # 验证下半身1-6关节
        abs_right_dif = abs(gt_right_other_scalar_traj_positions[i] - pred_right_other_traj_list[i]['position'])
        abs_left_dif = abs(gt_left_other_scalar_traj_positions[i] - pred_left_other_traj_list[i]['position'])
        if abs_right_dif >= 0.05:
            assert_result_list.append(
                {"name": pred_right_other_traj_list[i]['name'], 'gt_set': gt_right_other_scalar_traj_positions[i],
                 'pred_get': pred_right_other_traj_list[i]['position'], 'abs_right_dif': abs_right_dif})
        if abs_left_dif >= 0.05:
            assert_result_list.append(
                {"name": pred_left_other_traj_list[i]['name'], 'gt_set': gt_left_other_scalar_traj_positions[i],
                 'pred_get': pred_left_other_traj_list[i]['position'], 'abs_left_dif': abs_left_dif})

    for i in range(5):  # 验证手臂1-5关节
        abs_right_dif = abs(gt_right_scalar_traj_positions[i] - pred_right_scalar_traj_list[i]['position'])
        abs_left_dif = abs(gt_left_scalar_traj_positions[i] - pred_left_scalar_traj_list[i]['position'])
        if abs_right_dif >= 0.001:
            assert_result_list.append({"name": pred_right_scalar_traj_list[i]['name'], 'gt_set': gt_right_scalar_traj_positions[i],
                                       'pred_get': pred_right_scalar_traj_list[i]['position'] ,'abs_right_dif': abs_right_dif})
        if abs_left_dif >= 0.001:
            assert_result_list.append({"name": pred_left_scalar_traj_list[i]['name'], 'gt_set': gt_left_scalar_traj_positions[i],
                                       'pred_get': pred_left_scalar_traj_list[i]['position'] ,'abs_left_dif': abs_left_dif})
    for i in range(5, 7):  # 验证6-7关节
        abs_right_dif = abs(gt_right_scalar_traj_positions[i] - pred_right_scalar_traj_list[i]['position'])
        abs_left_dif = abs(gt_left_scalar_traj_positions[i] - pred_left_scalar_traj_list[i]['position'])
        if abs_right_dif >= 0.2:
            assert_result_list.append(
                {"name": pred_right_scalar_traj_list[i]['name'], 'gt_set': gt_right_scalar_traj_positions[i],
                 'pred_get': pred_right_scalar_traj_list[i]['position'], 'abs_right_dif': abs_right_dif})
        if abs_left_dif >= 0.2:
            assert_result_list.append(
                {"name": pred_left_scalar_traj_list[i]['name'], 'gt_set': gt_left_scalar_traj_positions[i],
                 'pred_get': pred_left_scalar_traj_list[i]['position'], 'abs_left_dif': abs_left_dif})

    return assert_result_list

