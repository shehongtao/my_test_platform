import requests
from datetime import datetime

def create_request_body_header(control_source):
    """
    :param control_source:
        ControlSource_AUTO      0   默认值，一般是自动算法发起
        ControlSource_MANUAL    1   手动控制，从遥控模块发起
        ControlSource_SAFE      2   安全模块，从安全模块发起
        ControlSource_DISABLED 255  无效控制源，为 MC 的默认值
    :return: dict
    """
    now = datetime.now()
    request_header = {
        "timestamp": {
            "seconds": int(now.timestamp()),
            "nanos": now.microsecond * 1000,
            "ms_since_epoch": int(now.timestamp() * 1000),
        },
        "control_source": f"{control_source}"
    }
    return request_header

def basic_request(url, header, payload):
    try:
        res = requests.post(url, headers=header, json=payload)
        res_text = res.text
        if 'true' in res.text:
            res_text = res.text.replace('true', 'True')
        if 'false' in res.text:
            res_text = res_text.replace('false', 'False')
        if res.text:
            eval_res = eval(res_text)
        else:
            eval_res = "no text"
        return {"status_code": res.status_code, "text": eval_res}
    except Exception as e:
        return {"status_code": 500, "text": str(e)}
