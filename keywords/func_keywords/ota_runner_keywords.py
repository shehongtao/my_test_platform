import csv
import subprocess
import pexpect
import requests
import psutil, time, signal, sys
from pathlib import Path

from numpy.ma.extras import average

from keywords.basic_rpc_keywords.rpc_ota import RPCOta
import datetime
import os
from common.util.method_helper import ChineseDecorator
# from proto_out.ota_service.ota_service_pb2 import OtaService
from common.util.generator_workspace import OTA_SERVICE_FILE_NAME
from common.util import proto_io

class OTAUpdate(RPCOta):

    def _get_version(self, ip):
        cmd = [
            'sshpass', '-p', '1',
            'ssh', f'agi@{ip}',
            "cat /agibot/software/v0/metadata.yaml|grep version|awk '{print $2}'"
        ]
        try:
            result = subprocess.run(
                cmd,
                timeout=5,  # 总执行超时
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True
            )
            result_list = result.stdout.strip().split("\n")
            text = result_list[-1].strip()
            return {"res": {"status_code": 200, "text": {"text": text}}, 'param': ip}
        except Exception as e:
            return {"res": {"status_code": 500, "text": {"text": str(e)}}, 'param': ip}

    def _assert_ota_pause(self):
        try:
            cmd = [
                'sshpass', '-p', '1',
                'ssh', f'agi@{self.x86_ip}',
                "cat /agibot/data/log/ota_gateway/ota_gateway.log|tail -1"
            ]
            result = subprocess.run(
                cmd,
                timeout=10,  # 总执行超时
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True
            )
            if '请求暂停下载' in result.stdout.strip():
                return {"res": {"status_code": 500, "text": {"text": result.stdout.strip()}}, 'param': '暂停下载'}
            else:
                return {"res": {"status_code": 200, "text": {"text": result.stdout.strip()}}, 'param': ''}
        except Exception as e:
            return {"res": {"status_code": 200, "text": {"text": str(e)}}, 'param': ''}

    @ChineseDecorator("等待OTA状态至下载完成")
    def until_ota_state_to_download(self):
        while True:
            current_res = self._rpc_get_current_ota_progress_x86()
            ota_pause_res = self._assert_ota_pause()
            if ota_pause_res['res']['status_code'] == 500:
                return ota_pause_res
            if current_res['res']['status_code'] == 200:
                current_state = current_res['res']['text']['progress']['current_states']
                if current_state == 'OTAStates_OTA_DOWNLOAD':
                    return {"res": {"status_code": 200, "text": current_state}, 'param': current_res['res']['text']}
                elif current_state == 'OTAStates_OTA_ROLLBACK':
                    return {"res": {"status_code": 500, "text": current_state}, 'param': current_res['res']['text']}
                elif current_state == "OTAStates_OTA_FAILURE":
                    return {"res": {"status_code": 500, "text": current_state}, 'param': current_res['res']['text']}
                else:
                    print(f"until_ota_state_to_download, current_state:{current_state}")
                    time.sleep(1)
            else:
                return current_res

    @ChineseDecorator("等待OTA状态至升级中")
    def until_ota_state_to_upgrade(self):
        while True:
            current_res = self._rpc_get_current_ota_progress_x86()
            if current_res['res']['status_code'] == 200:
                current_state = current_res['res']['text']['progress']['current_states']
                if current_state == 'OTAStates_OTA_UPGRADE_SOC':
                    return {"res": {"status_code": 200, "text": current_state}, 'param': current_res['res']['text']}
                elif current_state == "OTAStates_OTA_ROLLBACK":
                    return {"res": {"status_code": 500, "text": current_state}, 'param': current_res['res']['text']}
                elif current_state == "OTAStates_OTA_FAILURE":
                    return {"res": {"status_code": 500, "text": current_state}, 'param': current_res['res']['text']}
                else:
                    print(f"until_ota_state_to_upgrade, current_state:{current_state}")
                    time.sleep(1)
            else:
                return current_res

    @ChineseDecorator("等待OTA状态至升级完成")
    def until_ota_state_to_success(self):
        while True:
            current_res = self._rpc_get_current_ota_progress_x86()
            if current_res['res']['status_code'] == 200:
                current_state = current_res['res']['text']['progress']['current_states']
                if current_state == 'OTAStates_OTA_DONE':
                    return {"res": {"status_code": 200, "text": current_state}, 'param': current_res['res']['text']}
                elif current_state == "OTAStates_OTA_ROLLBACK":
                    return {"res": {"status_code": 500, "text": current_state}, 'param': current_res['res']['text']}
                elif current_state == "OTAStates_OTA_FAILURE":
                    return {"res": {"status_code": 500, "text": current_state}, 'param': current_res['res']['text']}
                else:
                    print(f"until_ota_state_to_success, current_state:{current_state}")
                    time.sleep(1)
            else:
                return current_res

    @ChineseDecorator("OTA升级_orin")
    def update_OTA_orin(self, file_path):
        try:
            # 启动 SSH 连接
            child = pexpect.spawn(f'ssh agi@{self.orin_ip}', encoding='utf-8', timeout=30)
            time.sleep(2)
            ssh_password_result = child.expect([f"agi@{self.orin_ip}'s", "password:"])
            if ssh_password_result == 1 or ssh_password_result == 0:
                # 输入 SSH 密码
                child.sendline('1')
            # 等待登录成功后的 shell 提示符（例如 $ 或 #）
            in_result = child.expect(r'[$#] ')
            # print(f"in_result: {in_result}")
            if in_result == 0 or in_result == 1:
                # 发送 sudo 命令
                child.sendline(
                    f'aima deploy all-on-local --path {file_path}')
                time.sleep(10)

            # 处理 sudo 密码提示
            sudo_result = child.expect(['[sudo] password for agi:', 'password for agi: '])

            if sudo_result == 0 or sudo_result == 1:
                print(f'sudo_result: {sudo_result}')
                print(sudo_result)
                child.sendline('1')

            count = 0
            current_version = self._get_version(self.orin_ip)['res']['text']['text']
            while True:
                count += 1
                get_version = self._get_version(self.orin_ip)['res']['text']['text']
                if get_version != current_version:
                    print(
                        f'ip:{self.orin_ip}, current_version:{current_version}, get_version:{get_version}, count: {count}')
                    time.sleep(30)
                    break
                elif count > 900:
                    return {"res": {"status_code": 500, "text": f'ip:{self.orin_ip}, current_version:{current_version}, get_version:{get_version}, count: {count}'},
                            'param': ''}
                else:
                    print(
                        f'ip:{self.orin_ip}, current_version:{current_version}, get_version:{get_version}, count: {count}')
                    time.sleep(1)
            return {"res": {"status_code": 200, "text": ''}, 'param': ''}
        except subprocess.TimeoutExpired:
            return {"res": {"status_code": 500, "text": ''}, 'param': ''}

    @ChineseDecorator("OTA升级_x86")
    def update_OTA_x86(self, file_path):
        try:
            child = pexpect.spawn(f'ssh agi@{self.x86_ip}', encoding='utf-8', timeout=30)
            time.sleep(2)
            ssh_password_result = child.expect([f"agi@{self.x86_ip}'s", "password:"])
            if ssh_password_result == 1 or ssh_password_result == 0:
                child.sendline('1')
            in_result = child.expect(r'[$#] ')
            # print(f"in_result: {in_result}")
            if in_result == 0 or in_result == 1:
                # aima deploy all-on-local --path ./xxxxx --migration --is-update-mcu --net-card eno1
                child.sendline(f'aima deploy all-on-local --path {file_path} --migration --is-update-mcu --net-card eth_ecat')
                time.sleep(10)

            # 处理 sudo 密码提示
            sudo_result = child.expect(['[sudo] password for agi:', 'password for agi: '])

            if sudo_result == 0 or sudo_result == 1:
                print(f'sudo_result: {sudo_result}')
                print(sudo_result)
                child.sendline('1')
            current_version = self._get_version(self.x86_ip)['res']['text']['text']
            count = 0
            while True:
                count += 1
                get_version = self._get_version(self.x86_ip)['res']['text']['text']
                if get_version != current_version:
                    print(
                        f'ip:{self.x86_ip}, current_version:{current_version}, get_version:{get_version}, count: {count}')
                    time.sleep(30)
                    break
                elif count > 900:
                    print(f'ip:{self.x86_ip}, current_version:{current_version}, get_version:{get_version}, count: {count}, out of time')
                    return {"res": {"status_code": 500,
                                    "text": f'ip:{self.x86_ip}, current_version:{current_version}, get_version:{get_version}, count: {count}'},
                            'param': ''}
                else:
                    print(f'ip:{self.x86_ip}, current_version:{current_version}, get_version:{get_version}, count: {count}')
                    time.sleep(1)
            return {"res": {"status_code": 200, "text": ''}, 'param': ''}
        except subprocess.TimeoutExpired:
            return {"res": {"status_code": 500, "text": ''}, 'param': ''}

    def _reboot(self, ip):
        try:
            child = pexpect.spawn(f'ssh agi@{ip}', encoding='utf-8', timeout=30)
            time.sleep(2)
            ssh_password_result = child.expect([f"agi@{ip}'s", "password:"])
            print(ssh_password_result)
            if ssh_password_result == 1 or ssh_password_result == 0:
                child.sendline('1')

            time.sleep(3)
            in_result = child.expect(r'[$#] ')
            print(f"in_result: {in_result}")
            if in_result == 0 or in_result == 1:
                child.sendline(f'sudo /agibot/software/v0/hal_ethercat/ota/firm_ota/firm_ota config minor_mcu_operation_mode eth_ecat eth_ecat2 1 1')
                print('reboot')
                time.sleep(3)

            sudo_result = child.expect(['[sudo] password for agi:', 'password for agi: '])

            if sudo_result == 0 or sudo_result == 1:
                print(f'sudo_result: {sudo_result}')
                print(sudo_result)
                child.sendline('1')
                time.sleep(1)
            return {"res": {"status_code": 200, "text": {"text": 'reboot success'}}, 'param': ''}
        except subprocess.TimeoutExpired:
            print("reboot error")
            return {"res": {"status_code": 500, "text": {"text": 'reboot error'}}, 'param': ''}

    @ChineseDecorator("检测OTA版本号_x86")
    def assert_ota_version_x86(self, version):
        # result = self._rpc_get_robot_ota_info_x86()  # 查询机器人模型信息和机器人版本信息
        # apk_version = result['res']['text']['current_apk_info']['apk_version']
        result = self._get_version(self.orin_ip)
        x86_version = result['res']['text']['text']
        if x86_version.strip() == version.strip():
            return result
        else:
            return {"res": {"status_code": 500, "text": f'x86_version: {x86_version}'}, "param": version}

    @ChineseDecorator("检测OTA版本号_orin")
    def assert_ota_version_orin(self, version):
        result = self._get_version(self.orin_ip)
        orin_version = result['res']['text']['text']
        if orin_version.strip() == version:
            return result
        else:
            return {"res": {"status_code": 500, "text": {"text": orin_version}}, "param": version}

    @ChineseDecorator("重启")
    def reboot(self):
        # self._reboot(self.orin_ip)
        # time.sleep(2)
        self._reboot(self.x86_ip)
        return {"res": {"status_code": 200, "text": 'reboot'}, "param": f"x86_ip: {self.x86_ip}, orin_ip: {self.orin_ip}"}

    @ChineseDecorator("omp_login")
    def omp_login(self, base_url):
        payload = {
            "password": "BUg0BsVZKFnUCY68cKx0Iw==",
            "username": "cicd"
        }
        login_url = base_url + '/admin/site/accountLogin'
        try:
            res = requests.post(url=login_url, json=payload)

            token = res.json()['data']['token']
            return {"res": {"status_code": 200, "text": token}, "param": f"base_url:{base_url}"}
        except Exception as e:
            token = None
            return {"res": {"status_code": 500, "text": token}, "param": str(e)}

    @ChineseDecorator("编辑releaseNote")
    def create_release_note(self, base_url, token, app_id):
        url = "/admin/app/note/edit/v2"
        headers = {}
        headers["Authorization"] = token
        payload = {"id": app_id, "langFeatures": [
            {"langCode": "zh-CN", "features": [{"name": "1-999", "desc": "test", "attachments": []}]},
            {"langCode": "zh-CN", "features": [{"name": "2333", "desc": "test2", "attachments": []}]}]}
        try:
            res = requests.post(url=base_url + url, headers=headers, json=payload)
            if res.status_code == 200:
                return {"res": {"status_code": 200, "text": res.json()}, "param": f"base_url:{base_url}"}
            else:
                return {"res": {"status_code": 500, "text": res.json()}, "param": f"base_url:{base_url}"}
        except Exception as e:
            return {"res": {"status_code": 500, "text": str(e)}, "param": f"base_url:{base_url}"}

    @ChineseDecorator("创建发版规则")
    def create_release(self, base_url, token, sn, app_id):
        payload = {"appId": app_id, "isForce": True, "showNode": True, "ruleName": "test_for_auto_create",
                   "isUpdateStatetion": False, "rule": {
                "includeRules": [{"property": "device_sn", "conditions": [{"operator": "eq", "value": sn}]}],
                "excludeRules": []}}
        url = "/admin/app/release/create"
        headers = {}
        headers["Authorization"] = token
        try:
            res = requests.post(url=base_url + url, json=payload, headers=headers)
            release_id = res.json()["data"]["id"]
            return {"res": {"status_code": 200, "text": release_id}, "param": f"base_url:{base_url}"}
        except Exception as e:
            return {"res": {"status_code": 500, "text": str(e)}, "param": f"base_url:{base_url}"}

    @ChineseDecorator("检查发版状态")
    def check_list(self, base_url, token, release_id):
        url = "/admin/app/device/release/list"
        headers = {}
        headers["Authorization"] = token
        payload = {"releaseId": release_id}
        try:
            res = requests.get(url=base_url + url, headers=headers, params=payload)
            return {"res": {"status_code": res.status_code, "text": res.json()}, "param": f"token:{token}, release_id:{release_id}"}
        except Exception as e:
            return {"res": {"status_code": 500, "text": str(e)}, "param": f"token:{token}, release_id:{release_id}"}

    @ChineseDecorator("网络监听")
    def net_monitor(self, net_name, csv_path, stop_event):
        download_list = []
        upload_list = []
        rx_last = tx_last = None
        CSV_PATH = Path(csv_path)
        ssh_cmd = [
            'sshpass', '-p', '1',
            "ssh", f"agi@{self.x86_ip}",
            # 让远端每 1 秒打印一次 /proc/net/dev 中 eth0 这一行
            f"awk '/^{net_name}:/' /proc/net/dev"
            ]
        with CSV_PATH.open("a", newline="") as f:
            w = csv.writer(f)
            if CSV_PATH.stat().st_size == 0:
                w.writerow(["epoch", "rx_bytes", "tx_bytes"])

            while not stop_event.wait(1):  # 每 interval 秒检查一次
                proc = subprocess.Popen(ssh_cmd, stdout=subprocess.PIPE,
                                        text=True, bufsize=1)
                for line in proc.stdout:
                    line = line.strip()
                    if not line.startswith(net_name):
                        continue
                    pairs = line.split()
                    rx_now, tx_now = int(pairs[1]), int(pairs[9])
                    download_list.append(rx_now)
                    upload_list.append(tx_now)
                    if rx_last is None:  # 第一行只记录基数
                        rx_last, tx_last = rx_now, tx_now
                        continue
                    w.writerow([time.time(), rx_now - rx_last, tx_now - tx_last])
                    f.flush()
                    rx_last, tx_last = rx_now, tx_now

        avg_download = round(average(download_list) / 1024, 2) if len(download_list) > 0 else 0
        max_download = round(max(download_list) / 1024, 2) if len(download_list) > 0 else 0
        min_download = round(min(download_list) / 1024, 2) if len(download_list) > 0 else 0
        avg_upload = round(average(upload_list) / 1024, 2) if len(upload_list) > 0 else 0
        max_upload = round(max(upload_list), 2) if len(upload_list) > 0 else 0
        min_upload = round(min(upload_list), 2) if len(upload_list) > 0 else 0
        return {"res": {"status_code": 200, "text": f"avg_down:{avg_download}, max_down:{max_download}, min_down:{min_download},"
                                                    f" avg_up:{avg_upload}, max_up:{max_upload}, min_up:{min_upload}"},
                "param": f"csv_path: {csv_path}"}
