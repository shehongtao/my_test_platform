import os.path
import time

from proto_out.ota_service.topic_frame_rate_pb2 import ExpectTopicList
from common.util.generator_workspace import FAULT_CODE_FILE_NAME
from common.util import proto_io

class BasicFaultCodeInjection:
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



