import os.path
import re
import time

import pexpect
import subprocess
import csv

from common.util import proto_io
from common.util.method_helper import ChineseDecorator
from keywords.basic_fault_code_keywords.basic_fault_code_keywords import BasicFaultCodeInjection
from proto_out.fault_code_injection.fault_code_injection_pb2 import FaultCodeInjection
from common.util.generator_workspace import FAULT_CODE_FILE_NAME

class FaultCodeInjectionRunner(BasicFaultCodeInjection):

    @ChineseDecorator("故障码解析")
    def split_by_zeros(self, code):

        try:
            m = re.match(r'(0x32)0+(.*)', code, flags=re.I)
            if not m:
                return {"res": {"status_code": 500, "text": "0x32 0x00"}, 'param': code}
            first, second = m.groups()
            real_code = f"{first} 0x{second.upper()}"
            return {"res": {"status_code": 200, "text": real_code}, 'param': code}
        except Exception as e:
            return {"res": {"status_code": 500, "text": str(e)}, 'param': code}

    @ChineseDecorator("故障码注入")
    def fault_code_inject(self, fault_code):
        # 故障码注入
        try:
            # 启动 SSH 连接
            child = pexpect.spawn(f'ssh agi@{self.x86_ip}', encoding='utf-8', timeout=30)
            time.sleep(3)
            ssh_password_result = child.expect([f"agi@{self.x86_ip}'s", ".*password"])
            if ssh_password_result == 1 or ssh_password_result == 0:
                # 输入 SSH 密码
                child.sendline('1')
            # 等待登录成功后的 shell 提示符（例如 $ 或 #）
            time.sleep(2)
            in_result = child.expect(['agi', '.*ubuntu'])
            if in_result == 0 or in_result == 1:
                print(f"请检查 {self.x86_ip} /agibot/data/hongtao/elink_tool/tool/abox.py 路径是否存在")
                # 发送 sudo 命令
                child.sendline('python3 /agibot/data/hongtao/elink_tool/tool/abox.py addif --ip 198.18.1.5')
            time.sleep(10)
            child.expect('Success')
            print(child.before)
            print("=========================>")
            print(child.after)
            print("<=========================")
            child.expect('\n')  # 跳过命令回显
            cmd = f"python3 /agibot/data/hongtao/elink_tool/tool/abox.py head_log 1003"
            child.sendline(cmd)
            time.sleep(3)
            print(child.before)
            power_board_result = child.expect("\n")
            print(f"power_board_result: {power_board_result}")
            print(child.after)
            # GetHeadFaultReportList 1
            set_cmd = f"TestFaultCode {fault_code}"
            now = time.time()
            for x in range(4):
                child.sendline(set_cmd)
                time.sleep(0.5)
            print('send ok')
            return {"res": {"status_code": 200, "text": now}, 'param': fault_code}
        except Exception as e:
            return {"res": {"status_code": 500, "text": str(e)}, 'param': fault_code}

    @ChineseDecorator("杀死elink进程")
    def kill_elink_process(self):
        cmd = [
            'sshpass', '-p', '1',
            'ssh', f'agi@{self.x86_ip}',
            """ps -aux|grep "shell 1011"|grep -v auto|awk '{print $2}'"""
        ]
        try:
            result = subprocess.run(
                cmd,
                timeout=30,  # 总执行超时
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True
            )
            text = result.stdout.strip()
            pid_list = text.split("\n")
            print(f"elink_pid_list: {pid_list}")
            for pid in pid_list:
                cmd_kill = [
                    'sshpass', '-p', '1',
                    'ssh', f'agi@{self.x86_ip}',
                    f"""kill -2 {pid}"""
                ]
                result = subprocess.run(
                    cmd_kill,
                    timeout=30,  # 总执行超时
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    universal_newlines=True
                )
            return {"res": {"status_code": 200, "text": str(pid_list)}, 'param': f"{self.x86_ip}"}
        except Exception as e:
            print(f"threading_write_netstat error: {str(e)}")
            return {"res": {"status_code": 500, "text": str(e)}, 'param': f"{self.x86_ip}"}

    @ChineseDecorator("关闭嵌入式进程")
    def kill_embedded_process(self):
        # 杀注入的进程
        find_elink_cmd = [
            'sshpass', '-p', '1',
            'ssh', f'agi@{self.x86_ip}',
            "ps -aux|grep elink|grep -v auto|awk '{print $2}'"
        ]
        try:
            result = subprocess.run(
                find_elink_cmd,
                timeout=5,  # 总执行超时
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True
            )
            print(result.stdout.strip())
            elink_pids = result.stdout.strip().split("\n")
            print(f"embedded_elink_pids: {elink_pids}")
            for elink_pid in elink_pids:
                kill_cmd = [
                    'sshpass', '-p', '1',
                    'ssh', '-o', 'ConnectTimeout=5',  # 连接阶段超时
                    f'agi@{self.x86_ip}',
                    f"""kill -9 {elink_pid}"""
                ]
                result_kill = subprocess.run(
                    kill_cmd,
                    timeout=5,  # 总执行超时
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    universal_newlines=True
                )
            return {"res": {"status_code": 200, "text": result.stdout.strip()}, 'param': self.x86_ip}
        except Exception as e:
            return {"res": {"status_code": 500, "text": str(e)}, 'param': self.x86_ip}

    @ChineseDecorator("验证故障码")
    def assert_fault_code(self, gt, pred):
        if gt.strip() == pred.strip():
            return {"res": {"status_code": 200, "text": '相同'}, 'param': f"gt: {gt}, pred: {pred}"}
        else:
            return {"res": {"status_code": 500, "text": '不相同'}, 'param': f"gt: {gt}, pred: {pred}"}

    @ChineseDecorator("验证故障名称")
    def assert_fault_name(self, gt, pred):
        if gt.strip() == pred.strip():
            return {"res": {"status_code": 200, "text": '相同'}, 'param': f"gt: {gt}, pred: {pred}"}
        else:
            return {"res": {"status_code": 500, "text": '不相同'}, 'param': f"gt: {gt}, pred: {pred}"}

    @ChineseDecorator("验证告警类型")
    def assert_warning_type(self, gt, pred):
        if gt.strip() in pred.strip():
            return {"res": {"status_code": 200, "text": '相同'}, 'param': f"gt: {gt}, pred: {pred}"}
        else:
            return {"res": {"status_code": 500, "text": '不相同'}, 'param': f"gt: {gt}, pred: {pred}"}

    @ChineseDecorator("验证告警码")
    def assert_warning_code(self, gt, pred):
        # 结果验证
        if gt.strip() == pred.strip():
            return {"res": {"status_code": 200, "text": '相同'}, 'param': f"gt: {gt}, pred: {pred}"}
        else:
            return {"res": {"status_code": 500, "text": '不相同'}, 'param': f"gt: {gt}, pred: {pred}"}


    @ChineseDecorator("验证告警码等级")
    def assert_warning_level(self, gt, pred):
        # 结果验证
        if gt.strip() == pred.strip():
            return {"res": {"status_code": 200, "text": '相同'}, 'param': f"gt: {gt}, pred: {pred}"}
        else:
            return {"res": {"status_code": 500, "text": '不相同'}, 'param': f"gt: {gt}, pred: {pred}"}


    @ChineseDecorator("验证告警文段")
    def assert_warning_text(self, gt, pred):
        # 结果验证
        if gt.strip() == pred.strip():
            return {"res": {"status_code": 200, "text": '相同'}, 'param': f"gt: {gt}, pred: {pred}"}
        else:
            return {"res": {"status_code": 500, "text": '不相同'}, 'param': f"gt: {gt}, pred: {pred}"}

    @ChineseDecorator("验证告警状态")
    def assert_warning_status(self, gt, pred):
        # 结果验证
        if gt.strip() == pred.strip():
            return {"res": {"status_code": 200, "text": '相同'}, 'param': f"gt: {gt}, pred: {pred}"}
        else:
            return {"res": {"status_code": 500, "text": '不相同'}, 'param': f"gt: {gt}, pred: {pred}"}

    @ChineseDecorator("验证告警灯光")
    def assert_warning_light(self, gt, pred):
        # 结果验证
        if gt.strip() == pred.strip():
            return {"res": {"status_code": 200, "text": '相同'}, 'param': f"gt: {gt}, pred: {pred}"}
        else:
            return {"res": {"status_code": 500, "text": '不相同'}, 'param': f"gt: {gt}, pred: {pred}"}

    @ChineseDecorator("验证告警语音")
    def assert_warning_voice(self, gt, pred):
        # 结果验证
        if gt.strip() == pred.strip():
            return {"res": {"status_code": 200, "text": '相同'}, 'param': f"gt: {gt}, pred: {pred}"}
        else:
            return {"res": {"status_code": 500, "text": '不相同'}, 'param': f"gt: {gt}, pred: {pred}"}

