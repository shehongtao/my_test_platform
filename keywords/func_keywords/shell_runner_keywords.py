import os
import time
import subprocess
import pexpect
import yaml
import pathlib
from common.util.method_helper import ChineseDecorator
from keywords.basic_shell_keywords.basic_shell_runner import BasicShellRunner
import logging
logger = logging.getLogger(__name__)

class ShellRunner(BasicShellRunner):

    @ChineseDecorator("删除orin上的文件")
    def remove_orin_file(self, file_path):
        try:
            # 启动 SSH 连接
            child = pexpect.spawn(f'ssh agi@{self.x86_ip}', encoding='utf-8', timeout=30)
            time.sleep(3)
            ssh_password_result = child.expect([f"agi@{self.x86_ip}'s", ".*password"])
            if ssh_password_result == 1 or ssh_password_result == 0:
                # 输入 SSH 密码
                child.sendline('1')
                # print('send ok')
            # 等待登录成功后的 shell 提示符（例如 $ 或 #）
            time.sleep(3)
            in_result = child.expect(['agi', '.*ubuntu'])
            if in_result == 0 or in_result == 1:
                # 发送 sudo 命令
                child.sendline(f'ssh agi@192.168.100.110')
            time.sleep(5)
            child.sendline('1')
            time.sleep(5)
            child.expect("\n")
            cmd = f"rm -rf {file_path}"
            child.sendline(cmd)
            time.sleep(3)
            child.expect('\n')  # 跳过命令回显
            logger.info(f"rm -rf {file_path} success")
            return {"res": {"status_code": 200, "text": f"rm -rf {file_path} success"},
                    'param': f"{file_path}"}
        except Exception as e:
            logger.warning(f"rm -rf {file_path} exception: {str(e)}")
            return {"res": {"status_code": 500, "text": f"rm -rf {file_path} success"},
                    'param': f"{file_path}"}

    @ChineseDecorator("删除x86上的文件")
    def remove_x86_file(self, file_path):
        cmd = [
            'sshpass', '-p', '1',
            'ssh', f'agi@{self.x86_ip}',
            f'rm -rf {file_path}'
        ]
        try:
            result = subprocess.run(
                cmd,
                timeout=120,  # 总执行超时
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True
            )
            logger.info(f"{self.x86_ip} rm -rf {file_path} success")
            return {"res": {"status_code": 200, "text": f"{self.x86_ip} rm -rf {file_path} success"},
                    'param': f"{file_path}"}
        except Exception as e:
            logger.warning(f"{self.x86_ip} rm -rf {file_path} exception: {str(e)}")
            return {"res": {"status_code": 500, "text": f"{self.x86_ip} rm -rf {file_path} success"},
                    'param': f"{file_path}"}

    @ChineseDecorator("等待进程开启再break")
    def until_process_start_then_break(self, process_name):
        try:
            start_timestamp = time.time()
            # 启动 SSH 连接
            child = pexpect.spawn(f'ssh agi@{self.x86_ip}', encoding='utf-8', timeout=30)
            time.sleep(3)
            ssh_password_result = child.expect([f"agi@{self.x86_ip}'s", ".*password"])
            if ssh_password_result == 1 or ssh_password_result == 0:
                # 输入 SSH 密码
                child.sendline('1')
                # print('send ok')
            # 等待登录成功后的 shell 提示符（例如 $ 或 #）
            time.sleep(3)
            in_result = child.expect(['agi', '.*ubuntu'])
            if in_result == 0 or in_result == 1:
                # 发送 sudo 命令
                child.sendline(f'ssh agi@192.168.100.110')
            time.sleep(2)
            child.sendline('1')
            time.sleep(10)
            while True:
                cmd = f'ps -aux|grep {process_name}|grep -v grep|grep -v sudo'
                child.sendline(cmd)
                child.expect('\n')  # 跳过命令回显
                line = child.before
                logger.info(line)
                if process_name in line:
                    return {"res": {"status_code": 200, "text": f"{process_name} in line"}, 'param': f"{process_name}"}

                if time.time() - start_timestamp > 60:
                    logger.warning(f"orin until_process_start_then_break time out")
                    return {"res": {"status_code": 500, "text": "orin until_process_start_then_break time out"},
                            'param': f"{process_name}"}
        except Exception as e:
            logger.warning(f"until_process_start_then_break error: {str(e)}")
            return {"res": {"status_code": 500, "text": f"{process_name} error:{str(e)}"},
                    'param': f"{process_name}"}

    @ChineseDecorator("aima关闭进程")
    def aima_em_stop_app(self, process_name):
        try:
            # 启动 SSH 连接
            child = pexpect.spawn(f'ssh agi@{self.x86_ip}', encoding='utf-8', timeout=30)
            time.sleep(3)
            ssh_password_result = child.expect([f"agi@{self.x86_ip}'s", ".*password"])
            if ssh_password_result == 1 or ssh_password_result == 0:
                # 输入 SSH 密码
                child.sendline('1')
                # print('send ok')
            # 等待登录成功后的 shell 提示符（例如 $ 或 #）
            time.sleep(3)
            in_result = child.expect(['agi', '.*ubuntu'])
            if in_result == 0 or in_result == 1:
                # 发送 sudo 命令
                child.sendline(f'ssh agi@192.168.100.110')
            time.sleep(2)
            child.sendline('1')  # 输入密码
            child.expect("\n")
            time.sleep(5)
            cmd = f"aima em stop-app {process_name}"
            child.sendline(cmd)
            time.sleep(15)
            child.expect(f'\n')  # 跳过命令回显
            line = child.after
            logger.info(f"orin log: {line}")

            return {"res": {"status_code": 200, "text": f"orin_log {line}"}, 'param': f"{process_name}"}
        except Exception as e:
            logger.warning(f"orin aima_em_stop_app exception: {str(e)}")
            return {"res": {"status_code": 500, "text": f"{self.orin_ip} {process_name} error:{str(e)}"},
                    'param': f"{process_name}"}

    @ChineseDecorator("通过x86拷贝orin文件至本地")
    def download_orin_file_by_x86(self, orin_file, x86_path, local_path):
        try:
            # 启动 SSH 连接
            child = pexpect.spawn(f'ssh agi@{self.x86_ip}', encoding='utf-8', timeout=30)
            time.sleep(3)
            ssh_password_result = child.expect([f"agi@{self.x86_ip}'s", ".*password"])
            if ssh_password_result == 1 or ssh_password_result == 0:
                # 输入 SSH 密码
                child.sendline('1')
                # print('send ok')
            # 等待登录成功后的 shell 提示符（例如 $ 或 #）
            time.sleep(3)
            in_result = child.expect(['agi', '.*ubuntu'])
            if in_result == 0 or in_result == 1:
                # 发送 sudo 命令
                child.sendline(f'scp -r agi@192.168.100.110:{orin_file} /agibot/data')
                logger.info(f"orin file {orin_file} copy to x86 file {x86_path} success")
            time.sleep(5)

            cmd = [
                'sshpass', '-p', '1',
                'scp', '-r',
                f'agi@{self.x86_ip}:{x86_path}',
                local_path
            ]
            subprocess.run(cmd, check=True)
            time.sleep(3)

            return {"res": {"status_code": 200, "text": local_path}, 'param': f""}
        except Exception as e:
            return {"res": {"status_code": 500, "text": str(e)}, 'param': f""}


    @ChineseDecorator("执行Shell命令")
    def exec_shell_command(self, command):
        return self._basic_exec_shell_command(command)

    @ChineseDecorator("修改yaml文件")
    def modify_yaml_file(self, yaml_path, keyword, value):
        yaml_path = pathlib.Path(yaml_path)
        # 1) 读
        with yaml_path.open(encoding='utf-8') as f:
            data = yaml.safe_load(f)  # data 是 dict / list
        original_version = data['version']
        # 2) 改
        data[keyword] = value
        data.setdefault('debug', True)
        # 3) 写
        with yaml_path.open('w', encoding='utf-8') as f:
            yaml.safe_dump(data, f, sort_keys=False, allow_unicode=True)
        return {"res": {"status_code": 200, "text": f"{yaml_path} modify success"}, 'param': f"{keyword}: {original_version}"}

    @ChineseDecorator("copy文件至本地")
    def scp_yaml_to_local(self, ip, ssh_file_path, local_path):
        local_sm_yaml_path = os.path.join(local_path, 'sm.yaml')
        if os.path.exists(local_sm_yaml_path):
            return {"res": {"status_code": 200, "text": local_sm_yaml_path},'param': f""}
        try:
            cmd = [
                'sshpass', '-p', '1',
                'scp', f'agi@{ip}:{ssh_file_path}',
                local_path
            ]
            subprocess.run(cmd, check=True)
            time.sleep(5)
            return {"res": {"status_code": 200, "text": local_sm_yaml_path},'param': f""}
        except Exception as e:
            return {"res": {"status_code": 500, "text": str(e)}, 'param': f""}

    @ChineseDecorator("copy文件至远端")
    def scp_file_to_ssh(self, ip, ssh_file_path, local_path):
        local_sm_yaml_path = os.path.join(local_path, 'sm.yaml')
        if os.path.exists(local_sm_yaml_path):
            return {"res": {"status_code": 200, "text": local_sm_yaml_path}, 'param': f""}
        try:
            cmd = [
                'sshpass', '-p', '1',
                'scp', local_path,
                f'agi@{ip}:{ssh_file_path}'
            ]
            subprocess.run(cmd, check=True)
            time.sleep(5)
            return {"res": {"status_code": 200, "text": local_sm_yaml_path}, 'param': f""}
        except Exception as e:
            return {"res": {"status_code": 500, "text": str(e)}, 'param': f""}

    @ChineseDecorator("获取当前可转状态")
    def parse_sm_yaml(self, yaml_path, state):
        if os.path.exists(yaml_path):
            with open(yaml_path, 'r', encoding='utf-8') as f:
                sm_cfg = yaml.safe_load(f)
                print(sm_cfg)
            next_mode_list = sm_cfg['SystemManagerModule']['system_modes'][f'{state}']['next_mode_list']
            return {"res": {"status_code": 200, "text": next_mode_list}, 'param': yaml_path}
        else:
            return {"res": {"status_code": 500, "text": 'no file'}, 'param': yaml_path}

