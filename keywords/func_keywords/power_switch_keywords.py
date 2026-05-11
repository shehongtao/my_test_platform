import datetime
import os
import re
import time
import pytz
import pexpect
import serial
import subprocess
import csv
from common.util.method_helper import ChineseDecorator
from common.util.parse_db3_helper import DualTimestampBagExporter, DualTimestampAnalyzer
from keywords.basic_rpc_keywords.rpc_system_management import RPCSystemManagement
from keywords.basic_rpc_keywords.rpc_motion_control import RPCMotionControl
from keywords.basic_power_keywords.basic_power_keywords import BasicPowerSwitch
# 需要安装 pyserial

class PowerSwitch(BasicPowerSwitch):

    def _ping_baidu(self):
        cmd = [
            'sshpass', '-p', '1',
            'ssh', '-o', 'ConnectTimeout=5',  # 连接阶段超时
            f'agi@{self.orin_ip}',
            'ping -c 3 www.baidu.com'
        ]
        try:
            result = subprocess.run(
                cmd,
                timeout=5,  # 总执行超时
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True
            )
            return {"res": {"status_code": 200, "text": {"text": result.stdout}}, 'param': self.orin_ip}
        except subprocess.TimeoutExpired:
            return {"res": {"status_code": 500, "text": {"text": ''}}, 'param': self.orin_ip}

    def _x86_ping_baidu(self):
        cmd = [
            'sshpass', '-p', '1',
            'ssh', '-o', 'ConnectTimeout=5',  # 连接阶段超时
            f'agi@{self.x86_ip}',
            'ping -c 3 www.baidu.com'
        ]
        try:
            result = subprocess.run(
                cmd,
                timeout=5,  # 总执行超时
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True
            )
            return {"res": {"status_code": 200, "text": {"text": result.stdout}}, 'param': self.x86_ip}
        except subprocess.TimeoutExpired:
            return {"res": {"status_code": 500, "text": {"text": ''}}, 'param': self.x86_ip}

    def _orin_ping_x86(self):
        cmd = [
            'sshpass', '-p', '1',
            'ssh', '-o', 'ConnectTimeout=5',  # 连接阶段超时
            f'agi@{self.orin_ip}',
            'ping -c 3 192.168.100.100'
        ]
        try:
            result = subprocess.run(
                cmd,
                timeout=5,  # 总执行超时
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True
            )
            return {"res": {"status_code": 200, "text": result.stdout}, 'param': self.orin_ip}
        except subprocess.TimeoutExpired:
            return {"res": {"status_code": 500, "text": ''}, 'param': self.orin_ip}

    def _ping_orin(self):
        cmd = f'ping -c 3 {self.orin_ip}'
        try:
            res = os.popen(cmd).read().strip()
            return {"res": {"status_code": 200, "text": {"text": res}}, 'param': self.orin_ip}
        except subprocess.TimeoutExpired:
            return {"res": {"status_code": 500, "text": {"text": ''}}, 'param': self.orin_ip}

    def _ping_eth1(self):
        try:
            cmd = 'ping -c 3 192.168.1.50'
            print(cmd)
            res = os.popen(cmd).read()
            return {"res": {"status_code": 200, "text": {"text": res}}, 'param': ""}
        except Exception as e:
            return {"res": {"status_code": 500, "text": {"text": str(e)}}, 'param': ""}

    def _reboot_cmd(self, ip):
        try:
            # 启动 SSH 连接
            child = pexpect.spawn(f'ssh agi@{ip}', encoding='utf-8', timeout=30)
            time.sleep(3)
            # print(child.after)
            ssh_password_result = child.expect([f"agi@{ip}'s", ".*password"])
            # print(f"ssh_password_result:{ssh_password_result}")
            if ssh_password_result == 1 or ssh_password_result == 0:
                # 输入 SSH 密码
                child.sendline('1')
                print('send ok')
            # 等待登录成功后的 shell 提示符（例如 $ 或 #）
            time.sleep(3)
            in_result = child.expect(['agi', '.*ubuntu'])
            if in_result == 0 or in_result == 1:
                # 发送 sudo 命令
                child.sendline('sudo reboot')
                time.sleep(3)
            reboot_result = child.expect([f"agi@{ip}'s", ".*password"])
            if reboot_result == 1 or reboot_result == 0:
                # 输入 SSH 密码
                child.sendline('1')
                time.sleep(2)
                print('send ok 2')
        except Exception as e:
            print(e)

    def threading_write_ifconfig(self, ip, text_path):
        cmd = [
            'sshpass', '-p', '1',
            'ssh', f'agi@{ip}',
            f'ifconfig'
        ]
        try:
            while True:
                start_datetime = datetime.datetime.now().strftime("%Y%m%dT%H%M%S")
                result = subprocess.run(
                    cmd,
                    timeout=30,  # 总执行超时
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    universal_newlines=True
                )
                text = result.stdout.strip()
                with open(text_path, 'a') as f:
                    f.write("=" * 60 + " " + start_datetime + " " + "=" * 60 + '\n')
                    f.write(text + "\n\n\n")
                time.sleep(60)
        except Exception as e:
            print(f"threading_write_ifconfig error: {str(e)}")

    def threading_write_netstat(self, ip, text_path):
        cmd = [
            'sshpass', '-p', '1',
            'ssh', f'agi@{ip}',
            f'netstat -s --ip'
        ]
        try:
            while True:
                start_datetime = datetime.datetime.now().strftime("%Y%m%dT%H%M%S")
                result = subprocess.run(
                    cmd,
                    timeout=30,  # 总执行超时
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    universal_newlines=True
                )
                text = result.stdout.strip()
                with open(text_path, 'a') as f:
                    f.write("=" * 60 + " " + start_datetime + " " + "=" * 60 + '\n')
                    f.write(text + "\n\n\n")
                time.sleep(60)
        except Exception as e:
            print(f"threading_write_netstat error: {str(e)}")

    def _get_robot_power_on_duration(self, ip):
        cmd = [
            'sshpass', '-p', '1',
            'ssh', f'agi@{ip}',
            f'systemd-analyze time'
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
            print(f"================> {text}")
            text_list = text.split("\n")
            res_text = text_list[0]
            return res_text
        except Exception as e:
            print(f"threading_write_netstat error: {str(e)}")
            return str(e)

    @ChineseDecorator("重启Orin")
    def restart_orin(self):
        try:
            self._reboot_cmd(self.orin_ip)
            return {"res": {"status_code": 200, "text": 'restart'}, 'param': f"{self.orin_ip}"}
        except Exception as e:
            return {"res": {"status_code": 500, "text": str(e)}, 'param': f"{self.orin_ip}"}


    @ChineseDecorator("获取整机开机时间")
    def get_robot_power_on_duration(self):
        power_on_duration = self._get_robot_power_on_duration(self.orin_ip)
        if 'Startup' in power_on_duration:
            return {"res": {"status_code": 200, "text": power_on_duration}, 'param': f"{self.orin_ip}"}
        else:
            return {"res": {"status_code": 500, "text": power_on_duration}, 'param': f"{self.orin_ip}"}

    @ChineseDecorator("关闭record进程")
    def kill_record_process(self):
        cmd = [
            'sshpass', '-p', '1',
            'ssh', f'agi@{self.orin_ip}',
            """ps -aux|grep "ros2 bag record"|awk '{print $2}'"""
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
            for pid in pid_list:
                cmd_kill = [
                    'sshpass', '-p', '1',
                    'ssh', f'agi@{self.orin_ip}',
                    f"""kill -2 {pid}"""
                ]
                result = subprocess.run(
                    cmd_kill,
                    timeout=30,  # 总执行超时
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    universal_newlines=True
                )
            return {"res": {"status_code": 200, "text": str(pid_list)}, 'param': f"{self.orin_ip}"}
        except Exception as e:
            print(f"threading_write_netstat error: {str(e)}")
            return {"res": {"status_code": 500, "text": str(e)}, 'param': f"{self.orin_ip}"}

    @ChineseDecorator("拷贝orin_bag包至本地")
    def scp_orin_bag_to_local(self, ssh_path, case_dir):
        try:
            cmd = [
                'sshpass', '-p', '1',
                'scp', '-r',
                f'agi@{self.orin_ip}:{ssh_path}',
                case_dir
            ]
            subprocess.run(cmd, check=True)
            time.sleep(3)
            return {"res": {"status_code": 200, "text": case_dir},'param': f""}
        except Exception as e:
            return {"res": {"status_code": 500, "text": str(e)}, 'param': f""}

    @ChineseDecorator("ssh删除文件")
    def delete_file_by_ssh(self, ssh_path):
        try:
            # 删除所有bag
            cmd = [
                'sshpass', '-p', '1',
                'ssh', f'agi@{self.orin_ip}',
                f'rm -rf {ssh_path}'
            ]
            subprocess.run(cmd, check=True)
            time.sleep(3)
            return {"res": {"status_code": 200, "text": ssh_path}, 'param': f""}
        except Exception as e:
            return {"res": {"status_code": 500, "text": str(e)}, 'param': f""}


    @ChineseDecorator("解析bag包至csv")
    def parse_bag_to_csv(self, case_dir, topic_name, csv_dir):
        # 定义要处理的rosbag文件
        os.mkdir(csv_dir)
        bag_path = os.path.join(case_dir, 'bag')
        bag_names = os.listdir(bag_path)

        bags_to_process = []
        for bag_name in bag_names:
            if bag_name.endswith('db3'):
                split_bag_name = bag_name.split(".")
                new_bag_name = split_bag_name[0]
                bag_obj = {
                    "path": bag_path,
                    "name": new_bag_name
                }
                bags_to_process.append(bag_obj)

        # 创建导出器
        exporter = DualTimestampBagExporter()

        # 处理每个bag文件
        for bag_info in bags_to_process:
            if os.path.exists(bag_info["path"]):
                success = exporter.process_bag(
                    bag_info["path"], bag_info["name"], topic_name
                )
                if not success:
                    print(f"处理 {bag_info['name']} 失败")
            else:
                print(f"警告: 文件路径不存在: {bag_info['path']}")

        # 导出数据
        dual_timestamp_analysis_path = os.path.join(csv_dir, 'dual_timestamp_analysis.csv')
        timestamp_duplicate_analysis_path = os.path.join(csv_dir, 'timestamp_duplicate_analysis.csv')
        timing_analysis_path = os.path.join(csv_dir, 'timing_analysis.csv')
        if exporter.data:
            exporter.export_to_csv(dual_timestamp_analysis_path)
            exporter.analyze_timestamp_duplicates(timestamp_duplicate_analysis_path)
            exporter.generate_timing_analysis(timing_analysis_path)

            print("\n导出完成:")
            print(f"  主数据文件: {dual_timestamp_analysis_path}")
            print(f"  时间戳重复分析: {timestamp_duplicate_analysis_path}")
            print(f"  时间差异分析: {timing_analysis_path}")
            return {"res": {"status_code": 200, "text": '导出完成'},
                            'param': f"case_dir:{case_dir}, topic_name:{topic_name}, csv_dir: {csv_dir}"}
        else:
            print("没有数据可以导出")
            return {"res": {"status_code": 500, "text": '没有数据可以导出'},
                            'param': f"case_dir:{case_dir}, topic_name:{topic_name}, csv_dir: {csv_dir}"}

    @ChineseDecorator("解析csv至结果内")
    def parse_csv_to_result(self, dual_timestamp_analysis_path, report_path):

        try:
            analyzer = DualTimestampAnalyzer(dual_timestamp_analysis_path)
            msg_dup_count, bag_dup_count, img_dup_count = analyzer.run_full_analysis(report_path)
            return {"res": {"status_code": 200, "text": {"msg_dup_count": msg_dup_count, "bag_dup_count": bag_dup_count, 'img_dup_count':img_dup_count}},
                    'param': f"report_path: {report_path}, dual_timestamp_analysis_path:{dual_timestamp_analysis_path}"}
        except Exception as e:
            return {"res": {"status_code": 500, "text": str(e)}, 'param': f"report_path: {report_path}, dual_timestamp_analysis_path:{dual_timestamp_analysis_path}"}

    @ChineseDecorator("删除本地文件")
    def delete_local_file(self, file_path):
        try:
            cmd = f"rm -rf {file_path}"
            os.popen(cmd).read().strip()
            time.sleep(1)
            return {"res": {"status_code": 200, "text": '删除成功'}, 'param': f"file_path: {file_path}"}
        except Exception as e:
            return {"res": {"status_code": 500, "text": str(e)}, 'param': f"file_path: {file_path}"}

    def start_voice_wake_up(self, wake_up_file_path):
        import pygame
        # 初始化pygame
        pygame.init()
        # 加载WAV文件
        pygame.mixer.music.load(wake_up_file_path)
        for x in range(20):
            # 播放音乐
            pygame.mixer.music.play()

            # 等待音乐播放完毕（可选）
            while pygame.mixer.music.get_busy():
                pygame.time.Clock().tick(10)
            time.sleep(5)

        # 退出pygame（如果你打算在脚本结束前不继续运行）
        pygame.quit()

    def start_record_ros2_bag(self):
        try:
            # 启动 SSH 连接
            child = pexpect.spawn(f'ssh agi@{self.orin_ip}', encoding='utf-8', timeout=30)
            time.sleep(3)
            # print(child.after)
            ssh_password_result = child.expect([f"agi@{self.orin_ip}'s", ".*password"])
            # print(f"ssh_password_result:{ssh_password_result}")
            if ssh_password_result == 1 or ssh_password_result == 0:
                # 输入 SSH 密码
                child.sendline('1')
                # print('send ok')
            # 等待登录成功后的 shell 提示符（例如 $ 或 #）
            time.sleep(3)
            in_result = child.expect(['agi', '.*ubuntu'])
            if in_result == 0 or in_result == 1:
                # 发送 sudo 命令
                child.sendline('aima em load-env')
                # print('send ok 2')
            time.sleep(6)
            cmd = """ros2 bag record -o /agibot/data/hongtao/bag /aima/hal/rgbd_camera/head_front/depth /aima/hal/rgbd_camera/head_front/color --qos-profile-overrides-path /agibot/data/hongtao/qos.yaml"""
            child.sendline(cmd)
            child.expect('\n')  # 跳过命令回显
            while True:
                time.sleep(10)
                cmd = [
                    'sshpass', '-p', '1',
                    'ssh', f'agi@{self.orin_ip}',
                    """ps -aux|grep "ros2 bag record"|awk '{print $2}'"""
                ]
                result = subprocess.run(
                    cmd,
                    timeout=30,  # 总执行超时
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    universal_newlines=True
                )
                text = result.stdout.strip()
                pid_list = text.split("\n")
                if len(pid_list) < 3:
                    break
        except Exception as e:
            print(e)

    @ChineseDecorator("查询远征唤醒日志")
    def get_welcome_success_log(self, power_on_datetime):
        power_on_timestamp = datetime.datetime.strptime(power_on_datetime, "%Y%m%dT%H%M%S")
        cmd = [
            'sshpass', '-p', '1',
            'ssh', f'agi@{self.orin_ip}',
            """cat /agibot/log/agent/agent.log|grep -a "welcome success"|awk -F"]" '{print $1}'|awk -F"[" '{print $2}'"""
        ]
        try:
            result = subprocess.run(
                cmd,
                timeout=120,  # 总执行超时
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True
            )
            res_text_list = result.stdout.strip().split('\n')
            for res_text in res_text_list:
                dt = datetime.datetime.strptime(res_text, "%Y-%m-%d %H:%M:%S.%f")
                if dt > power_on_timestamp:
                    return {"res": {"status_code": 200, "text": f'{res_text}'}, 'param': f"power_on_datetime: {power_on_datetime}"}
            return {"res": {"status_code": 500, "text": '没有唤醒'}, 'param': f"power_on_datetime: {power_on_datetime}"}
        except Exception as e:
            return {"res": {"status_code": 500, "text": str(e)}, 'param': f"power_on_datetime: {power_on_datetime}"}


    @ChineseDecorator("上传orin日志")
    def push_orin_log_to_platform(self, start_time, end_time):
        cmd = [
            'sshpass', '-p', '1',
            'ssh', f'agi@{self.orin_ip}',
            f'aima log export --since "{start_time}" --until "{end_time}" --push'
        ]
        try:
            result = subprocess.run(
                cmd,
                timeout=120,  # 总执行超时
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True
            )
            print(result.stdout.strip())
            final_res_text = ''
            res_text_list = result.stdout.strip().split("\n")
            for res_text in res_text_list:
                if 'arm.zip' in res_text:
                    final_res_text = res_text
            return {"res": {"status_code": 200, "text": f'start_time:{start_time}, end_time:{end_time}'},
                    'param': f"start_time:{start_time}, end_time:{end_time}"}
        except Exception as e:
            return {"res": {"status_code": 500, "text": f'error: {str(e)}'},
                    'param': f"start_time:{start_time}, end_time:{end_time}"}

    @ChineseDecorator("轮询ping_Orin至通过")
    def until_ping_orin_to_pass_then_break(self):
        range_count = 0
        start_time = datetime.datetime.now().strftime("%Y%m%dT%H%M%S")
        while True:  # 检查wifi
            range_count += 1
            res = self._ping_orin()
            status_code = res['res']['status_code']
            if range_count >= 120:
                error_time = datetime.datetime.now().strftime("%Y%m%dT%H%M%S")
                return {"res": {"status_code": 500, "text": f"{start_time}-{error_time}"}, "param": ""}
            if status_code == 200:
                res_text = res['res']['text']['text']
                if '64 bytes' in res_text:
                    print(res_text)
                    return res
                else:
                    time.sleep(1)
                    continue
            else:
                time.sleep(1)
                continue

    @ChineseDecorator("轮询ping_Orin至失败")
    def until_ping_orin_to_failed_then_break(self):
        start_time = datetime.datetime.now().strftime("%Y%m%dT%H%M%S")
        range_count = 0
        while True:  # 检查wifi
            range_count += 1
            res = self._ping_orin()
            status_code = res['res']['status_code']
            print(res['res']['text']['text'])
            time.sleep(1)
            if range_count >= 60:
                print("重启失败")
                return {"res": {"status_code": 500, "text": "restart failed"}, "param": ""}

            if status_code == 200:
                res_text = res['res']['text']['text']
                if '64 bytes' in res_text:
                    print("还未断开")
                    continue
                else:
                    print("已断开")
                    power_off_time = datetime.datetime.now().strftime("%Y%m%dT%H%M%S")
                    return {"res": {"status_code": 200, "text": f"{start_time}-{power_off_time}"}, "param": ""}
            else:
                print("已断开")
                power_off_time = datetime.datetime.now().strftime("%Y%m%dT%H%M%S")
                return {"res": {"status_code": 200, "text": f"{start_time}-{power_off_time}"}, "param": ""}


    @ChineseDecorator("轮询至orin_ping通x86")
    def until_orin_ping_x86_to_pass_then_break(self):
        range_count = 0
        start_time = datetime.datetime.now().strftime("%Y%m%dT%H%M%S")
        while True:  # 检查wifi
            range_count += 1
            res = self._orin_ping_x86()
            status_code = res['res']['status_code']
            if range_count >= 30:
                error_time = datetime.datetime.now().strftime("%Y%m%dT%H%M%S")
                return {"res": {"status_code": 500, "text": f"{start_time}-{error_time}"}, "param": res['res']['text']}
            if status_code == 200:
                res_text = res['res']['text']
                if '64 bytes' in res_text:
                    print(res_text)
                    return res
                else:
                    time.sleep(1)
                    continue
            else:
                time.sleep(1)
                continue

    @ChineseDecorator("轮询系统状态至Manual")
    def until_system_status_to_manual_then_break(self):
        sys_obj = RPCSystemManagement(self.config)
        start_time = datetime.datetime.now().strftime("%Y%m%d %H%M%S")
        start_timestamp = time.time()
        while True:  # 检查状态
            now_timestamp = time.time()
            res = sys_obj._rpc_get_system_state()  # 检查是否状态为 Manual
            status_code = res['res']['status_code']
            if now_timestamp - start_timestamp >= 300:
                error_time = datetime.datetime.now().strftime("%Y%m%d %H%M%S")
                return {"res": {"status_code": 500, "text": f"{start_time}-{error_time}"}, "param": res['res']['text']}
            if status_code == 200:
                res_text = res['res']['text']
                print(res_text)
                if res_text['cur_state'] == "Manual":
                    return res
                else:
                    time.sleep(1)
                    continue
            else:
                time.sleep(1)
                continue

    @ChineseDecorator("轮询action状态至RL_JOINT_DEFAULT")
    def until_action_status_to_rl_joint_default_then_break(self):
        # vim /agibot/software/v0/entry/bin/cfg/sm.yaml
        mc_obj = RPCMotionControl(self.config)
        range_count = 0
        start_time = datetime.datetime.now().strftime("%Y%m%dT%H%M%S")
        while True:  # 检查Action
            range_count += 1
            res = mc_obj._rpc_get_action()
            print(res)
            status_code = res['res']['status_code']
            if range_count >= 180:
                error_time = datetime.datetime.now().strftime("%Y%m%dT%H%M%S")
                return {"res": {"status_code": 500, "text": f"{start_time}-{error_time}"}, "param": res['res']['text']}
            if status_code == 200:
                res_text = res['res']['text']
                if res_text['info']['current_action'] == 'McAction_RL_JOINT_DEFAULT':  # McAction_RL_JOINT_DEFAULT
                    print(res_text)
                    return res
                else:
                    time.sleep(1)
                    continue
            else:
                time.sleep(1)
                continue

    @ChineseDecorator("轮询action状态至JOINT_DEFAULT")
    def until_action_status_to_joint_default_then_break(self):
        # vim /agibot/software/v0/entry/bin/cfg/sm.yaml
        mc_obj = RPCMotionControl(self.config)
        range_count = 0
        start_time = datetime.datetime.now().strftime("%Y%m%dT%H%M%S")
        while True:  # 检查Action
            range_count += 1
            res = mc_obj._rpc_get_action()
            print(res)
            status_code = res['res']['status_code']
            if range_count >= 180:
                error_time = datetime.datetime.now().strftime("%Y%m%dT%H%M%S")
                return {"res": {"status_code": 500, "text": f"{start_time}-{error_time}"}, "param": res['res']['text']}
            if status_code == 200:
                res_text = res['res']['text']
                if res_text['info']['current_action'] == 'McAction_JOINT_DEFAULT':  # McAction_RL_JOINT_DEFAULT
                    print(res_text)
                    return res
                else:
                    time.sleep(1)
                    continue
            else:
                time.sleep(1)
                continue

    @ChineseDecorator("orin_轮询ping百度至通过")
    def until_wifi_ping_baidu_pass_then_break(self):
        range_count = 0
        start_time = datetime.datetime.now().strftime("%Y%m%dT%H%M%S")
        while True:  # 检查wifi
            range_count += 1
            res = self._ping_baidu()
            status_code = res['res']['status_code']
            if range_count >= 30:
                error_time = datetime.datetime.now().strftime("%Y%m%dT%H%M%S")
                return {"res": {"status_code": 500, "text": f"{start_time}-{error_time}"}, "param": res['res']['text']}
            if status_code == 200:
                res_text = res['res']['text']['text']
                if '64 bytes' in res_text:
                    print(res_text)
                    return res
                else:
                    time.sleep(1)
                    continue
            else:
                time.sleep(1)
                continue

    @ChineseDecorator("x86_轮询ping百度至通过")
    def until_x86_wifi_ping_baidu_pass_then_break(self):
        range_count = 0
        start_time = datetime.datetime.now().strftime("%Y%m%dT%H%M%S")
        while True:  # 检查wifi
            range_count += 1
            res = self._x86_ping_baidu()
            status_code = res['res']['status_code']
            if range_count >= 30:
                error_time = datetime.datetime.now().strftime("%Y%m%dT%H%M%S")
                return {"res": {"status_code": 500, "text": f"{start_time}-{error_time}"}, "param": res['res']['text']}
            if status_code == 200:
                res_text = res['res']['text']['text']
                if '64 bytes' in res_text:
                    print(res_text)
                    return res
                else:
                    time.sleep(1)
                    continue
            else:
                time.sleep(1)
                continue

    @ChineseDecorator("检查是否有死亡进程")
    def check_em_dead_process(self, ip):
        cmd = [
            'sshpass', '-p', '1',
            'ssh', '-o', 'ConnectTimeout=10',  # 连接阶段超时
            f'agi@{ip}',
            'aima em doctor|grep 死亡'
        ]
        try:
            result = subprocess.run(
                cmd,
                timeout=10,  # 总执行超时
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True
            )
            return {"res": {"status_code": 200, "text": result.stdout}, 'param': self.orin_ip}
        except subprocess.TimeoutExpired:
            return {"res": {"status_code": 500, "text": ''}, 'param': self.orin_ip}

    @ChineseDecorator("关闭电源")
    def power_off(self):
        # sudo chmod 666 /dev/ttyUSB0
        Remote_control = "SYSTem:REMote\r\n"  # 远程控制命令
        Local_control = "SYSTem:LOCal\r\n"  # 本地控制命令
        OUTPut_control_ON = "OUTP 1 \r\n"  # 输出控制命令
        OUTPut_control_OFF = "OUTP 0 \r\n"  # 关闭控制命令
        CURRent_SET = "CURR 17 \r\n"  # 设置输出电流
        VOLTage_SET = "VOLT 50 \r\n"  # 设置输出电压
        OUTPut_SET = "APPLy 50,17 \r\n"  # 设置输出电压与电流

        # 远程控制设置电压电流
        ser_obj = serial.Serial('/dev/ttyUSB0', 9600)
        ser_obj.write(Remote_control.encode('utf-8'))

        ser_obj.write(OUTPut_SET.encode('utf-8'))
        # OUTPut_VOLTage_CURRent = ser_obj.read_all()
        ser_obj.write(VOLTage_SET.encode('utf-8'))
        time.sleep(1)
        ser_obj.write(CURRent_SET.encode('utf-8'))
        # print(f"OUTPut_VOLTage_CURRent: {OUTPut_VOLTage_CURRent}")
        time.sleep(1)
        ser_obj.write(OUTPut_control_OFF.encode('utf-8'))  # 关机

        return {"res": {"status_code": 200, "text": {"text": 'power_off'}}, 'param': ''}

    @ChineseDecorator("开启电源")
    def power_on(self):
        # sudo chmod 666 /dev/ttyUSB0
        Remote_control = "SYSTem:REMote\r\n"  # 远程控制命令
        Local_control = "SYSTem:LOCal\r\n"  # 本地控制命令
        OUTPut_control_ON = "OUTP 1 \r\n"  # 输出控制命令
        OUTPut_control_OFF = "OUTP 0 \r\n"  # 关闭控制命令
        CURRent_SET = "CURR 17 \r\n"  # 设置输出电流
        VOLTage_SET = "VOLT 48 \r\n"  # 设置输出电压
        OUTPut_SET = "APPLy 48,10 \r\n"  # 设置输出电压与电流

        # 远程控制设置电压电流
        ser_obj = serial.Serial('/dev/ttyUSB0', 9600)
        ser_obj.write(Remote_control.encode('utf-8'))
        ser_obj.write(OUTPut_control_ON.encode('utf-8'))
        return {"res": {"status_code": 200, "text": {"text": 'power_on'}}, 'param': ''}

    @ChineseDecorator("重启电源板")
    def restart_power_board(self):
        # sudo chmod 666 /dev/ttyUSB0
        cmd = [
            'sshpass', '-p', '1',
            'ssh', f'agi@{self.x86_ip}',
            f'aima em stop-app hal_ethercat'
        ]
        try:
            result = subprocess.run(
                cmd,
                timeout=120,  # 总执行超时
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True
            )
            print("stop hal_ethercat: " + result.stdout.strip())
            time.sleep(5)
            # restart_cmd = "python3 /agibot/data/ota/firmware/v0/migration/mcu_update/reboot/reboot.py"
            restart_cmd = "/agibot/software/v0/ota/bin//aima-ota-tools-mcu_update config minor_mcu_operation_mode eno1 1 1"
            cmd_2 = [
                'sshpass', '-p', '1',
                'ssh', f'agi@{self.x86_ip}',
                f"echo '1' | nohup sudo -S {restart_cmd} &"
            ]
            restart_result = subprocess.run(
                cmd_2,
                timeout=60,  # 总执行超时
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True
            )
            print("restart_result" + restart_result.stdout.strip())
            restart_time = datetime.datetime.now().strftime("%Y%m%dT%H%M%S")
            return {"res": {"status_code": 200, "text": restart_time}, 'param': self.x86_ip}
        except Exception as e:
            print(f"restart Error: {str(e)}")
            return {"res": {"status_code": 500, "text": f'error: {str(e)}'}, 'param': self.x86_ip}

    @ChineseDecorator("验证eth1已就绪")
    def assert_orin_eth1_is_ready(self):
        start_time = int(datetime.datetime.now().timestamp())
        end_time = start_time + 300
        while int(datetime.datetime.now().timestamp()) < end_time:
            res = self._ping_eth1()
            if res['res']['status_code'] == 200:
                res_text = res['res']['text']['text']
                if '64 bytes' in res_text:
                    print(res_text)
                    return res
                else:
                    continue
            else:
                continue
        return {"res": {"status_code": 500, "text": {"text": ''}}, 'param': ""}

    @ChineseDecorator("获取orin时间")
    def get_orin_datetime(self):
        res = os.popen(f"sshpass -p 1 ssh agi@{self.orin_ip} 'date'").read().strip()
        return {"res": {"status_code": 200, "text": res}, 'param': ''}


    @ChineseDecorator("获取x86时间")
    def get_x86_datetime(self):
        res = os.popen(f"sshpass -p 1 ssh agi@{self.x86_ip} 'date'").read().strip()
        return {"res": {"status_code": 200, "text": res}, 'param': ''}

    @ChineseDecorator("获取orin_x86时间差值")
    def get_orin_x86_timestamp_difference(self, orin_date, x86_date):
        try:
            if orin_date == "" or x86_date == "":
                return {"res": {"status_code": 500, "text": f"orin_date:{orin_date}, x86_date:{x86_date}"}, 'param': ''}
            # 解析 + 设置时区
            tz = pytz.timezone("Asia/Shanghai")  # CST ≡ Asia/Shanghai
            # orin时间戳
            orin_datetime = datetime.datetime.strptime(orin_date, "%a %b %d %I:%M:%S %p %Z %Y").replace(tzinfo=tz)
            orin_timestamp = orin_datetime.timestamp()
            # x86时间戳
            x86_datetime = datetime.datetime.strptime(x86_date, "%a %b %d %I:%M:%S %p %Z %Y").replace(tzinfo=tz)
            x86_timestamp = x86_datetime.timestamp()
            timestamp_difference = int(abs(orin_timestamp - x86_timestamp))
            return {"res": {"status_code": 200, "text": timestamp_difference}, 'param': f"orin_date:{orin_date},x86_date:{x86_date}"}
        except Exception as e:
            return {"res": {"status_code": 500, "text": str(e)}, 'param': f"orin_date:{orin_date}, x86_date:{x86_date}"}


    @ChineseDecorator("获取rgbd_head_color_topic帧率")
    def get_rgbd_head_color_frame_rate(self, topic_name):
        try:
            # 启动 SSH 连接
            child = pexpect.spawn(f'ssh agi@{self.orin_ip}', encoding='utf-8', timeout=30)
            time.sleep(3)
            # print(child.after)
            ssh_password_result = child.expect([f"agi@{self.orin_ip}'s", ".*password"])
            # print(f"ssh_password_result:{ssh_password_result}")
            if ssh_password_result == 1 or ssh_password_result == 0:
                # 输入 SSH 密码
                child.sendline('1')
                # print('send ok')
            # 等待登录成功后的 shell 提示符（例如 $ 或 #）
            time.sleep(3)
            # print('sleep 2')
            in_result = child.expect(['agi', '.*ubuntu'])
            # print(f"in_result: {in_result}")
            if in_result == 0 or in_result == 1:
                # 发送 进入ros2 命令
                child.sendline('aima em load-env')
                # print('send ok 2')
            time.sleep(6)
            cmd = f"aima topic hz {topic_name}"
            child.sendline(cmd)
            child.expect('\n')  # 跳过命令回显

            start_time = time.time()
            line_list = []
            pub_fps_data = []
            sub_fps_data = []
            time.sleep(30)
            try:
                while time.time() - start_time < 35:
                    child.expect('\n', timeout=0.5)
                    line = child.before
                    line_list.append(line)
            except Exception as e:
                pass
            time.sleep(1)
            try:
                for index in range(len(line_list)):
                    if 'Publishers' in line_list[index]:
                        if index + 2 >= len(line_list):
                            break
                        pub_hal_sensor_hz_text = line_list[index + 2]
                        text_match = re.search(r'Hz:\s*([0-9]+(?:\.[0-9]+)?)\s*min:', pub_hal_sensor_hz_text)
                        if text_match:
                            my_text = text_match.group(1).strip()
                            pub_fps_data.append(float(my_text))
                    if 'agent' in line_list[index]:
                        sub_hal_sensor_hz_text = line_list[index + 1]
                        text_match = re.search(r'Hz:\s*([0-9]+(?:\.[0-9]+)?)\s*min:', sub_hal_sensor_hz_text)
                        if text_match:
                            my_text = text_match.group(1).strip()
                            sub_fps_data.append(float(my_text) * 2)
                    elif 'perception' in line_list[index]:
                        sub_hal_sensor_hz_text = line_list[index + 1]
                        text_match = re.search(r'Hz:\s*([0-9]+(?:\.[0-9]+)?)\s*min:', sub_hal_sensor_hz_text)
                        if text_match:
                            my_text = text_match.group(1).strip()
                            sub_fps_data.append(float(my_text))
                    elif 'slam' in line_list[index]:
                        sub_hal_sensor_hz_text = line_list[index + 1]
                        text_match = re.search(r'Hz:\s*([0-9]+(?:\.[0-9]+)?)\s*min:', sub_hal_sensor_hz_text)
                        if text_match:
                            my_text = text_match.group(1).strip()
                            sub_fps_data.append(float(my_text))
                pub_avg_fps = sum(pub_fps_data) / len(pub_fps_data) if len(pub_fps_data) != 0 else -1
                sub_avg_fps = sum(sub_fps_data) / len(sub_fps_data) / 2 if len(sub_fps_data) != 0 else -1
                print(f"aima pub_{topic_name}: {pub_avg_fps}")
                print(f"aima sub_{topic_name}: {sub_avg_fps}")
                return {"res": {"status_code": 200,
                                "text": {'pub_avg_fps': round(pub_avg_fps, 2), 'sub_avg_fps': round(sub_avg_fps, 2)}},
                        'param': line_list}
            except Exception as e:
                print(f"get_rgbd_head_color_frame_rate first_exception: {e}, line_list: {line_list}")
                return {"res": {"status_code": 200,
                                "text": {'pub_avg_fps': round(-1, 2), 'sub_avg_fps': round(-1, 2)}},
                        'param': line_list}
        except Exception as e:
            print(f"get_rgbd_head_color_frame_rate scend_exception: {e}")
            return {"res": {"status_code": 500, "text": str(e)}, 'param': line_list}

    @ChineseDecorator("获取point_cloud_topic帧率")
    def get_point_cloud_frame_rate(self, topic_name):
        try:
            # 启动 SSH 连接
            child = pexpect.spawn(f'ssh agi@{self.orin_ip}', encoding='utf-8', timeout=30)
            time.sleep(3)
            # print(child.after)
            ssh_password_result = child.expect([f"agi@{self.orin_ip}'s", ".*password"])
            # print(f"ssh_password_result:{ssh_password_result}")
            if ssh_password_result == 1 or ssh_password_result == 0:
                # 输入 SSH 密码
                child.sendline('1')
                # print('send ok')
            # 等待登录成功后的 shell 提示符（例如 $ 或 #）
            time.sleep(3)
            # print('sleep 2')
            in_result = child.expect(['agi', '.*ubuntu'])
            # print(f"in_result: {in_result}")
            if in_result == 0 or in_result == 1:
                # 发送 sudo 命令
                child.sendline('aima em load-env')
                # print('send ok 2')
            time.sleep(6)
            cmd = f"aima topic hz {topic_name}"
            child.sendline(cmd)
            child.expect('\n')  # 跳过命令回显

            start_time = time.time()
            line_list = []
            pub_fps_data = []
            sub_fps_data = []
            time.sleep(30)
            try:
                while time.time() - start_time < 35:
                    child.expect('\n', timeout=0.5)
                    line = child.before
                    line_list.append(line)
            except Exception as e:
                pass
            time.sleep(1)
            for index in range(len(line_list)):
                if 'Publishers' in line_list[index]:
                    if index + 2 >= len(line_list):
                        break
                    pub_hal_sensor_hz_text = line_list[index + 2]
                    text_match = re.search(r'Hz:\s*([0-9]+(?:\.[0-9]+)?)\s*min:', pub_hal_sensor_hz_text)
                    if text_match:
                        my_text = text_match.group(1).strip()
                        pub_fps_data.append(float(my_text))
                if 'perception' in line_list[index]:
                    sub_hal_sensor_hz_text = line_list[index + 1]
                    text_match = re.search(r'Hz:\s*([0-9]+(?:\.[0-9]+)?)\s*min:', sub_hal_sensor_hz_text)
                    if text_match:
                        my_text = text_match.group(1).strip()
                        sub_fps_data.append(float(my_text)*3)
                elif 'slam' in line_list[index]:
                    sub_hal_sensor_hz_text = line_list[index + 1]
                    text_match = re.search(r'Hz:\s*([0-9]+(?:\.[0-9]+)?)\s*min:', sub_hal_sensor_hz_text)
                    if text_match:
                        my_text = text_match.group(1).strip()
                        sub_fps_data.append(float(my_text))
            pub_avg_fps = sum(pub_fps_data) / len(pub_fps_data) if len(pub_fps_data) != 0 else -1
            sub_avg_fps = sum(sub_fps_data) / len(sub_fps_data) / 3 if len(sub_fps_data) != 0 else -1
            print(f"aima pub_{topic_name}: {pub_avg_fps}")
            print(f"aima sub_{topic_name}: {sub_avg_fps}")
            return {"res": {"status_code": 200, "text": {'pub_avg_fps': round(pub_avg_fps, 2), 'sub_avg_fps': round(sub_avg_fps, 2)}}, 'param': line_list}
        except Exception as e:
            print(f"get_point_cloud_frame_rate exception: {e}, line_list: {line_list}")
            return {"res": {"status_code": 500, "text": {'pub_avg_fps': round(-1, 2), 'sub_avg_fps': round(-1, 2)}}, 'param': line_list}

    @ChineseDecorator("aima获取pub_sub帧率")
    def get_aima_pub_sub_frame_rate(self, topic_name):
        try:
            # 启动 SSH 连接
            child = pexpect.spawn(f'ssh agi@{self.orin_ip}', encoding='utf-8', timeout=30)
            time.sleep(3)
            # print(child.after)
            ssh_password_result = child.expect([f"agi@{self.orin_ip}'s", ".*password"])
            # print(f"ssh_password_result:{ssh_password_result}")
            if ssh_password_result == 1 or ssh_password_result == 0:
                # 输入 SSH 密码
                child.sendline('1')
                # print('send ok')
            # 等待登录成功后的 shell 提示符（例如 $ 或 #）
            time.sleep(3)
            # print('sleep 2')
            in_result = child.expect(['agi', '.*ubuntu'])
            # print(f"in_result: {in_result}")
            if in_result == 0 or in_result == 1:
                # 发送 sudo 命令
                child.sendline('aima em load-env')
                # print('send ok 2')
            time.sleep(6)
            cmd = f"aima topic hz {topic_name}"
            child.sendline(cmd)
            child.expect('\n')  # 跳过命令回显

            start_time = time.time()
            line_list = []
            pub_fps_data = []
            sub_fps_data = []
            time.sleep(30)
            try:
                while time.time() - start_time < 35:
                    child.expect('\n', timeout=0.5)
                    line = child.before
                    line_list.append(line)
            except Exception as e:
                pass
            time.sleep(1)
            try:
                for index in range(len(line_list)):
                    if 'Publishers' in line_list[index]:
                        if index + 2 >= len(line_list):
                            break
                        pub_hal_sensor_hz_text = line_list[index + 2]
                        text_match = re.search(r'Hz:\s*([0-9]+(?:\.[0-9]+)?)\s*min:', pub_hal_sensor_hz_text)
                        if text_match:
                            my_text = text_match.group(1).strip()
                            pub_fps_data.append(float(my_text))
                    elif 'Subscribers' in line_list[index]:
                        sub_hal_sensor_hz_text = line_list[index + 2]
                        text_match = re.search(r'Hz:\s*([0-9]+(?:\.[0-9]+)?)\s*min:', sub_hal_sensor_hz_text)
                        if text_match:
                            my_text = text_match.group(1).strip()
                            sub_fps_data.append(float(my_text))
                pub_avg_fps = sum(pub_fps_data) / len(pub_fps_data) if len(pub_fps_data) != 0 else -1
                sub_avg_fps = sum(sub_fps_data) / len(sub_fps_data) if len(sub_fps_data) != 0 else -1
                print(f"aima pub_{topic_name}: {pub_avg_fps}")
                print(f"aima sub_{topic_name}: {sub_avg_fps}")
                return {"res": {"status_code": 200,
                                "text": {'pub_avg_fps': round(pub_avg_fps, 2), 'sub_avg_fps': round(sub_avg_fps, 2)}},
                        'param': line_list}
            except Exception as e:
                print(f"get_aima_pub_sub_frame_rate first exception: {e}, line_list:{line_list}")
                return {"res": {"status_code": 200,  "text": {'pub_avg_fps': round(-1, 2), 'sub_avg_fps': round(-1, 2)}},
                        'param': line_list}
        except Exception as e:
            print(f"get_aima_pub_sub_frame_rate second exception: {e}")
            return {"res": {"status_code": 500, "text": {'pub_avg_fps': round(-1, 2), 'sub_avg_fps': round(-1, 2)}}, 'param': line_list}


    @ChineseDecorator("获取pub_topic帧率")
    def get_pub_topic_frame_rate(self, topic_name):
        try:
            # 启动 SSH 连接
            child = pexpect.spawn(f'ssh agi@{self.orin_ip}', encoding='utf-8', timeout=30)
            time.sleep(3)
            # print(child.after)
            ssh_password_result = child.expect([f"agi@{self.orin_ip}'s", ".*password"])
            # print(f"ssh_password_result:{ssh_password_result}")
            if ssh_password_result == 1 or ssh_password_result == 0:
                # 输入 SSH 密码
                child.sendline('1')
                # print('send ok')
            # 等待登录成功后的 shell 提示符（例如 $ 或 #）
            time.sleep(3)
            # print('sleep 2')
            in_result = child.expect(['agi', '.*ubuntu'])
            # print(f"in_result: {in_result}")
            if in_result == 0 or in_result == 1:
                # 发送 sudo 命令
                child.sendline('aima em load-env')
                # print('send ok 2')
            time.sleep(6)
            cmd = f"aima topic hz {topic_name}"
            child.sendline(cmd)
            child.expect('\n')  # 跳过命令回显

            start_time = time.time()
            line_list = []
            fps_data = []
            time.sleep(30)
            try:
                while time.time() - start_time < 35:
                    child.expect('\n', timeout=0.5)
                    line = child.before
                    line_list.append(line)
            except Exception as e:
                print(f"Error: {str(e)}")
                pass
            time.sleep(1)
            for index in range(len(line_list)):
                if 'Publishers' in line_list[index]:
                    if index + 2 >= len(line_list):
                        break
                    pub_hal_sensor_hz_text = line_list[index + 2]
                    text_match = re.search(r'Hz:\s*([0-9]+(?:\.[0-9]+)?)\s*min:', pub_hal_sensor_hz_text)
                    if text_match:
                        my_text = text_match.group(1).strip()
                        fps_data.append(float(my_text))
            avg_fps = sum(fps_data) / len(fps_data) if len(fps_data) != 0 else -1
            print(f"aima pub_{topic_name}: {avg_fps}")
            return {"res": {"status_code": 200, "text": round(avg_fps, 2)}, 'param': line_list}
        except Exception as e:
            print(f"get_pub_topic_frame_rate exception: {e}")
            return {"res": {"status_code": 500, "text": round(-1, 2)}, 'param': line_list}

    @ChineseDecorator("获取sub_topic帧率")
    def get_sub_topic_frame_rate(self, topic_name):
        try:
            # 启动 SSH 连接
            child = pexpect.spawn(f'ssh agi@{self.orin_ip}', encoding='utf-8', timeout=30)
            time.sleep(3)
            # print(child.after)
            ssh_password_result = child.expect([f"agi@{self.orin_ip}'s", ".*password"])
            # print(f"ssh_password_result:{ssh_password_result}")
            if ssh_password_result == 1 or ssh_password_result == 0:
                # 输入 SSH 密码
                child.sendline('1')
                # print('send ok')
            # 等待登录成功后的 shell 提示符（例如 $ 或 #）
            time.sleep(2)
            # print('sleep 2')
            in_result = child.expect(['agi', '.*ubuntu'])
            # print(f"in_result: {in_result}")
            if in_result == 0 or in_result == 1:
                # 发送 sudo 命令
                child.sendline('aima em load-env')
                # print('send ok 2')
            time.sleep(6)
            cmd = f"ros2 topic hz {topic_name}"
            child.sendline(cmd)
            child.expect('\n')  # 跳过命令回显

            start_time = time.time()
            fps_data = []
            line_list = []
            time.sleep(30)
            try:
                while time.time() - start_time < 35:
                    child.expect('\n', timeout=0.5)
                    line = child.before
                    line_list.append(line)
                    match = re.search(r'average rate: ([\d.]+)', line)
                    if match:
                        fps = float(match.group(1))
                        fps_data.append(fps)
            except Exception as e:
                pass
            avg_fps = sum(fps_data) / len(fps_data) if len(fps_data) != 0 else -1
            print(f"ros2 sub_{topic_name}: {avg_fps}")
            return {"res": {"status_code": 200, "text": round(avg_fps, 2)}, 'param': line_list}
        except Exception as e:
            return {"res": {"status_code": 500, "text": round(-1, 2)}, 'param': line_list}

    @ChineseDecorator("校验topic帧率")
    def assert_topic_rate(self, topic_name, frame_rate):
        return self._assert_frame_rate(topic_name, frame_rate)

    @ChineseDecorator("关闭进程")
    def stop_process(self, process_name):
        "aima em stop-app"
        try:
            # 启动 SSH 连接
            child = pexpect.spawn(f'ssh agi@{self.orin_ip}', encoding='utf-8', timeout=30)
            time.sleep(3)
            # print(child.after)
            ssh_password_result = child.expect([f"agi@{self.orin_ip}'s", ".*password"])
            # print(f"ssh_password_result:{ssh_password_result}")
            if ssh_password_result == 1 or ssh_password_result == 0:
                # 输入 SSH 密码
                child.sendline('1')
                # print('send ok')
            # 等待登录成功后的 shell 提示符（例如 $ 或 #）
            time.sleep(2)
            # print('sleep 2')
            in_result = child.expect(['agi', '.*ubuntu'])
            # print(f"in_result: {in_result}")
            if in_result == 0 or in_result == 1:
                # 发送 sudo 命令
                child.sendline(f'aima em stop-app {process_name}')
                # print('send ok 2')
            time.sleep(6)
            return {"res": {"status_code": 200, "text": 'stop succeed'}, 'param': process_name}
        except Exception as e:
            return {"res": {"status_code": 500, "text": str(e)}, 'param': process_name}

    @ChineseDecorator("打开进程")
    def start_process(self, process_name):
        try:
            # 启动 SSH 连接
            child = pexpect.spawn(f'ssh agi@{self.orin_ip}', encoding='utf-8', timeout=30)
            time.sleep(3)
            # print(child.after)
            ssh_password_result = child.expect([f"agi@{self.orin_ip}'s", ".*password"])
            # print(f"ssh_password_result:{ssh_password_result}")
            if ssh_password_result == 1 or ssh_password_result == 0:
                # 输入 SSH 密码
                child.sendline('1')
                # print('send ok')
            # 等待登录成功后的 shell 提示符（例如 $ 或 #）
            time.sleep(2)
            # print('sleep 2')
            in_result = child.expect(['agi', '.*ubuntu'])
            # print(f"in_result: {in_result}")
            if in_result == 0 or in_result == 1:
                # 发送 sudo 命令
                child.sendline(f'aima em start-app {process_name}')
                # print('send ok 2')
            time.sleep(6)
            return {"res": {"status_code": 200, "text": 'start succeed'}, 'param': process_name}
        except Exception as e:
            return {"res": {"status_code": 500, "text": str(e)}, 'param': process_name}

    @ChineseDecorator("创建虚拟网卡")
    def create_virtual_network_card(self):
        try:
            # 启动 SSH 连接
            child = pexpect.spawn(f'ssh agi@{self.orin_ip}', encoding='utf-8', timeout=30)
            time.sleep(3)
            # print(child.after)
            ssh_password_result = child.expect([f"agi@{self.orin_ip}'s", ".*password"])
            # print(f"ssh_password_result:{ssh_password_result}")
            if ssh_password_result == 1 or ssh_password_result == 0:
                # 输入 SSH 密码
                child.sendline('1')
            # 等待登录成功后的 shell 提示符（例如 $ 或 #）
            child.sendline('sudo su')
            time.sleep(2)
            sudo_su_res = child.expect(['[sudo] password for agi:', 'password for agi: '])
            print(f"sudo_su_res: {sudo_su_res}")
            if sudo_su_res == 1 or sudo_su_res == 0:
                # 输入 SSH 密码
                child.sendline('1')
            child.sendline('sudo modprobe dummy')
            time.sleep(2)
            print("create_1")
            child.sendline('sudo ip link add eth5 type dummy')
            time.sleep(2)
            print("create_2")
            child.sendline('sudo ip link set address 00:11:22:33:44:55 dev eth5')
            time.sleep(2)
            print("create_3")
            child.sendline('sudo ip link set dev eth5 up')
            time.sleep(2)
            print("create_4")
            child.sendline('sudo ip addr add 192.168.3.100/24 dev eth5')
            time.sleep(10)
            print("create_5")
            child.sendline("ip link show eth5")
            print("create_6")
            # time.sleep(2)
            print(f"child.before: {child.before}")
            print(f"child.after: {child.after}")

            cmd = [
                'sshpass', '-p', '1',
                'ssh', f'agi@{self.orin_ip}',
                'ip link show eth5'
            ]
            res = subprocess.run(
                cmd,
                timeout=30,  # 总执行超时
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True
            )
            text = res.stdout.strip()
            print(f"ip_link_show_eth5: {text}")
            return {"res": {"status_code": 200, "text": text}, 'param': ''}
        except Exception as e:
            print(f"ip_link_show_eth5 error: {str(e)}")
            return {"res": {"status_code": 500, "text": str(e)}, 'param': ''}


    def append_to_csv(self, data, file_path):
        """将字典数据追加到CSV文件，自动处理表头"""
        # 自动获取字段名（如果未指定则使用data的键）
        headers = data.keys()

        # 判断文件是否存在且非空
        file_exists = os.path.exists(file_path) and os.path.getsize(file_path) > 0

        # 根据文件状态选择写入模式
        mode = 'a' if file_exists else 'w'

        with open(file_path, mode, newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=headers)

            # 需要写表头的情况：
            # 1. 文件不存在
            # 2. 文件存在但为空
            # 3. 用户强制指定了字段名
            if not file_exists or (os.path.exists(file_path) and os.path.getsize(file_path) == 0):
                writer.writeheader()

            # 写入数据行
            writer.writerow(data)
