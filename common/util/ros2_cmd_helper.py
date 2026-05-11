from datetime import datetime
import requests
import math


def get_current_joint_state(x86_ip):
    api = "/aimdk.protocol.McDataService/GetJointState"
    url = f"http://{x86_ip}:56322/rpc{api}"
    now = datetime.now()
    common_header = {
        "Content-Type": "application/json",
        "timeout": "60000"
    }
    body = {
        "header": {
            "timestamp": {
                "seconds": int(now.timestamp()),
                "nanos": now.microsecond * 1000,
                "ms_since_epoch": int(now.timestamp() * 1000),
            },
            "control_source": "ControlSource_SAFE"
        }
    }
    res = requests.post(url, headers=common_header, json=body)
    eval_res = eval(res.text)
    return eval_res

def get_current_finger_state(x86_ip):
    api = "/aimdk.protocol.McDataService/GetHandState"
    url = f"http://{x86_ip}:56322/rpc{api}"
    now = datetime.now()
    common_header = {
        "Content-Type": "application/json",
        "timeout": "60000"
    }
    body = {
        "header": {
            "timestamp": {
                "seconds": int(now.timestamp()),
                "nanos": now.microsecond * 1000,
                "ms_since_epoch": int(now.timestamp() * 1000),
            },
            "control_source": "ControlSource_SAFE"
        }
    }
    res = requests.post(url, headers=common_header, json=body)
    eval_res = eval(res.text)
    return eval_res

def get_current_head_state(x86_ip):
    api = "/aimdk.protocol.McDataService/GetNeckState"
    url = f"http://{x86_ip}:56322/rpc{api}"
    now = datetime.now()
    common_header = {
        "Content-Type": "application/json",
        "timeout": "60000"
    }
    body = {
        "header": {
            "timestamp": {
                "seconds": int(now.timestamp()),
                "nanos": now.microsecond * 1000,
                "ms_since_epoch": int(now.timestamp() * 1000),
            },
            "control_source": "ControlSource_SAFE"
        }
    }
    res = requests.post(url, headers=common_header, json=body)
    eval_res = eval(res.text)
    return eval_res

def interpolate_arm_lists(current_list, target_list):
    # 验证列表长度一致
    if len(current_list) != len(target_list):
        raise ValueError("a_list和b_list的长度必须相同")

    # 计算每个元素需要的步数（精确到小数点后四位）
    steps_needed = []
    for a, b in zip(current_list, target_list):
        a_rounded = round(float(a), 3)
        b_rounded = round(float(b), 3)
        if a_rounded == b_rounded:
            steps_needed.append(0)
        else:
            diff = b_rounded - a_rounded
            steps = math.ceil(abs(diff) / 0.002)
            steps_needed.append(steps)

    # 获取最大步数
    max_steps = max(steps_needed)

    # 初始化当前值（保留4位小数）
    current_values = [round(float(x), 3) for x in current_list]
    b_list_rounded = [round(float(x), 3) for x in target_list]

    origin_list = [round(float(x), 3) for x in current_list]
    result_list = [*[origin_list]*100]
    for _ in range(max_steps):
        new_values = []
        for i in range(len(current_values)):
            current_val = current_values[i]
            target = b_list_rounded[i]

            if round(current_val, 3) == target:
                # 已到达目标值
                new_val = target
            else:
                # 计算步长方向
                step_dir = 0.002 if target > current_val else -0.002
                new_val = round(current_val + step_dir, 3)

                # 边界检查（精确到4位小数）
                if (step_dir > 0 and new_val > target) or (step_dir < 0 and new_val < target):
                    new_val = target

            new_values.append(new_val)
            current_values[i] = new_val  # 立即更新当前值

        # 记录当前状态（深拷贝避免引用问题）
        result_list.append([x for x in new_values])

    return result_list

def interpolate_finger_lists(current_list, target_list):
    # 验证列表长度一致
    if len(current_list) != len(target_list):
        raise ValueError("a_list和b_list的长度必须相同")

    # 计算每个元素需要的步数（精确到小数点后四位）
    steps_needed = []
    for a, b in zip(current_list, target_list):
        a_rounded = int(a)
        b_rounded = int(b)
        if a_rounded == b_rounded:
            steps_needed.append(0)
        else:
            diff = b_rounded - a_rounded
            steps = math.ceil(abs(diff) / 100)
            steps_needed.append(steps)

    # 获取最大步数
    max_steps = max(steps_needed)

    # 初始化当前值（保留4位小数）
    current_values = [int(x) for x in current_list]
    b_list_rounded = [int(x) for x in target_list]

    origin_list = [int(x) for x in current_list]
    result_list = [*[origin_list] * 100]
    for _ in range(max_steps):
        new_values = []
        for i in range(len(current_values)):
            current_val = current_values[i]
            target = b_list_rounded[i]

            if current_val == target:
                # 已到达目标值
                new_val = target
            else:
                # 计算步长方向
                step_dir = 100 if target > current_val else -100
                new_val = int(current_val + step_dir)

                # 边界检查（精确到4位小数）
                if (step_dir > 0 and new_val > target) or (step_dir < 0 and new_val < target):
                    new_val = target

            new_values.append(new_val)
            current_values[i] = new_val  # 立即更新当前值

        # 记录当前状态（深拷贝避免引用问题）
        result_list.append([x for x in new_values])

    return result_list

def interpolate_head_lists(current_list, target_list):
    # 验证列表长度一致
    if len(current_list) != len(target_list):
        raise ValueError("a_list和b_list的长度必须相同")

    # 计算每个元素需要的步数（精确到小数点后四位）
    steps_needed = []
    for a, b in zip(current_list, target_list):
        a_rounded = round(float(a), 3)
        b_rounded = round(float(b), 3)
        if a_rounded == b_rounded:
            steps_needed.append(0)
        else:
            diff = b_rounded - a_rounded
            steps = math.ceil(abs(diff) / 0.002)
            steps_needed.append(steps)

    # 获取最大步数
    max_steps = max(steps_needed)

    # 初始化当前值（保留4位小数）
    current_values = [round(float(x), 3) for x in current_list]
    b_list_rounded = [round(float(x), 3) for x in target_list]

    origin_list = [round(float(x), 3) for x in current_list]
    result_list = [*[origin_list]*100]
    for _ in range(max_steps):
        new_values = []
        for i in range(len(current_values)):
            current_val = current_values[i]
            target = b_list_rounded[i]

            if round(current_val, 3) == target:
                # 已到达目标值
                new_val = target
            else:
                # 计算步长方向
                step_dir = 0.002 if target > current_val else -0.002
                new_val = round(current_val + step_dir, 3)

                # 边界检查（精确到4位小数）
                if (step_dir > 0 and new_val > target) or (step_dir < 0 and new_val < target):
                    new_val = target

            new_values.append(new_val)
            current_values[i] = new_val  # 立即更新当前值

        # 记录当前状态（深拷贝避免引用问题）
        result_list.append([x for x in new_values])

    return result_list