import os.path
import time

from proto_out.ota_service.topic_frame_rate_pb2 import ExpectTopicList
from common.util.generator_workspace import TOPIC_FRAME_RATE_FILE_NAME
from common.util import proto_io

class BasicPowerSwitch:
    def __init__(self, config):
        self.config = config
        self.orin_ip = self.config.common_config.orin_ip
        self.x86_ip = self.config.common_config.x86_ip
        self.data_path = self.config.case_data.data_path
        self.remark_list = []
        self.common_header = {
            "Content-Type": "application/json",
            "timeout": "60000"
        }

    def _assert_frame_rate(self, topic_name, pred_frame_rate):
        expect_topic_list_obj = ExpectTopicList()
        topic_frame_file_path = os.path.join(self.data_path, TOPIC_FRAME_RATE_FILE_NAME)
        proto_io.get_pb_from_text_file(topic_frame_file_path, expect_topic_list_obj)
        for expect_topic_obj in expect_topic_list_obj.expect_topic_rate:
            if topic_name == expect_topic_obj.topic_name:
                if abs(pred_frame_rate - expect_topic_obj.expect_rate) <= expect_topic_obj.expect_rate * 0.1:
                    return {"res": {"status_code": 200, "text": round(pred_frame_rate, 2)}, 'param': topic_name}
                else:
                    return {"res": {"status_code": 500, "text": round(pred_frame_rate, 2)}, 'param': topic_name}
        return {"res": {"status_code": 500, "text": 'topic name not found'}, 'param': topic_name}

    def threading_ping_x86(self):
        cmd = f'ping -c 3 {self.x86_ip}'
        try:
            while True:
                res = os.popen(cmd).read().strip()
                if '64 bytes' in res:
                    self.remark_list.append(1)
                else:
                    self.remark_list.append(0)
                    break
                time.sleep(1)
        except Exception as e:
            print(e)



