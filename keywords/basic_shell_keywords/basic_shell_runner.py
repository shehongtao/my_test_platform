import os
from common.util.method_helper import chinese_name, ChineseDecorator

class BasicShellRunner:

    def __init__(self, config):
        self.config = config
        self.orin_ip = self.config.common_config.orin_ip
        self.x86_ip = self.config.common_config.x86_ip
        self.data_path = self.config.case_data.data_path
        self.common_header = {
            "Content-Type": "application/json",
            "timeout": "60000"
        }

    @ChineseDecorator("执行Shell命令")
    def basic_exec_shell_command(self, command):
        return self._basic_exec_shell_command(command)

    def _basic_exec_shell_command(self, command):
        try:
            res = os.popen(command).read().strip()
            return {"res": {"status_code": 200, "text": str(res)}, 'param': command}
        except Exception as e:
            return {"res": {"status_code": 500, "text": str(e)}, 'param': command}
