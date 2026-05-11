import os.path
import random
import threading
from keywords.all_keywords import AllKeyWords
from datetime import datetime
import time
from common.util.generator_workspace import OTA_SERVICE_FILE_NAME, OTA_BY_OMP_FILE_NAME
from common.util import proto_io
from proto_out.ota_service.ota_service_pb2 import OTAService, OTAByOMPService
import logging
logger = logging.getLogger(__name__)

class OTACase:
    def ota_update_case(self, config):
        runner = AllKeyWords(config)  # 创建runner对象
        print(f"data_path: {runner.data_path}")
        ota_obj = OTAService()
        ota_data_file_path = os.path.join(runner.data_path, OTA_SERVICE_FILE_NAME)
        proto_io.get_pb_from_text_file(ota_data_file_path, ota_obj)
        orin_wait_time = ota_obj.orin_wait_time
        x86_wait_time = ota_obj.x86_wait_time
        software_info = ota_obj.software_info
        orin_software_path = software_info.orin_software_path
        x86_software_path = software_info.x86_software_path
        version = software_info.version

        # 1、升级orin
        runner.update_OTA_orin(orin_software_path)
        # 3、升级x86
        runner.update_OTA_x86(x86_software_path)
        # 4、x86通过接口获取 升级状态,轮询升级状态至成功，再break
        # runner.until_ota_update_success_then_break_x86(x86_wait_time)
        # runner.reboot()
        runner.until_system_status_to_manual_then_break()
        # 5、检测orin版本号
        orin_res = runner.assert_ota_version_orin(version)
        print(f'orin_res:{orin_res}')
        # 6、检测x86 版本号
        x86_res = runner.assert_ota_version_x86(version)
        print(f'x86_res:{x86_res}')
        # 7、wifi检测
        wifi_res = runner.until_wifi_ping_baidu_pass_then_break()
        print(f'wifi_res: {wifi_res}')
        # 8、set action
        action_res = runner.smart_set_action()
        print(f"action_res: {action_res}")
        time.sleep(5)
        # 9、assert action
        action_assert_res = runner.assert_design_mc_action(0)
        print(f"action_assert_res: {action_assert_res}")
        # 10、检测joint state
        assert_body_state = runner.assert_design_body_state()
        print(f'body_assert_res:{assert_body_state}')


    def ota_update_by_omp_ultra(self, config):
        runner = AllKeyWords(config)
        ota_obj = OTAByOMPService()
        data_path = os.path.join(config.case_data.data_path, OTA_BY_OMP_FILE_NAME)
        proto_io.get_pb_from_text_file(data_path, ota_obj)

        app_id = ota_obj.update_bag_info.bag_id
        sn_code = ota_obj.update_bag_info.sn_code
        version = ota_obj.update_bag_info.version
        wait_time = ota_obj.wait_time

        result_dict = {'download_duration': '', 'orin_version': '', 'x86_version': '',
                       'download_res': '', 'upgrade_res': ''}
        result_csv_path = os.path.join(config.dataset_output_path, 'result.csv')
        net_monitor_csv_path = os.path.join(os.path.join(config.dataset_output_path, config.case_data.data_name), 'net_monitor.csv')

        local_metadata_path = os.path.join(config.dataset_output_path, 'metadata.yaml')
        # 远程复制yaml至本地
        metadata_yaml_path = '/agibot/software/v0/metadata.yaml'
        runner.scp_yaml_to_local(config.common_config.x86_ip, metadata_yaml_path, config.dataset_output_path)
        # 修改yaml
        runner.modify_yaml_file(local_metadata_path, 'version', 'A2_ULTRA-v1.0.0-0-g75ca7af7f-2509201645')
        # 将yaml文件推送至x86
        runner.scp_file_to_ssh(config.common_config.x86_ip, '/agibot/software/v0', local_metadata_path)
        # 创建omp升级请求
        base_url = 'https://aimomp.uat.agibot.com'
        token_res = runner.omp_login(base_url)
        token = token_res['res']['text']
        runner.create_release_note(base_url, token, app_id)
        release_res = runner.create_release(base_url, token, sn_code, app_id)
        release_id = release_res['res']['text']
        print(f"release_id: {release_id}")
        runner.check_list(base_url, token, release_id)

        # 要有一个 等待下载的状态，不知道在哪能看到
        stop_evt = threading.Event()
        net_monitor_thread = threading.Thread(target=runner.net_monitor, args=('wifi_x86', net_monitor_csv_path, stop_evt))
        net_monitor_thread.start()
        download_start_timestamp = time.time()

        # OTAStates_OTA_DOWNLOAD 从OMP下载完成、正在从x86下发给orin
        download_res = runner.until_ota_state_to_download()
        stop_evt.set()
        print("监控结束")
        net_monitor_thread.join()
        if download_res['res']['status_code'] == 200:
            result_dict['download_res'] = 'passed'
            time.sleep(5)
            runner.rpc_start_upgrade()
        else:
            result_dict['download_res'] = 'failed'
            while True:
                current_sys_state_res = runner._rpc_get_system_state()
                current_sys_state = current_sys_state_res['res']['text']['cur_state']
                if current_sys_state == "Manual":
                    runner.rpc_set_system_state("OTA")
                elif current_sys_state == "OTA":
                    runner.rpc_set_system_state("Reboot")
                    break
                time.sleep(1)

            time.sleep(60)
            runner.until_system_status_to_manual_then_break()  # 等待状态切换至Manual
            runner.append_to_csv(result_dict, result_csv_path)
            return


        download_end_timestamp = time.time()
        download_duration = download_end_timestamp - download_start_timestamp
        result_dict['download_duration'] = download_duration
        # OTAStates_OTA_UPGRADE_SOC  从x86下发给orin完成，正在升级orin
        upgrade_res = runner.until_ota_state_to_upgrade()
        if upgrade_res['res']['status_code'] == 200:
            pass
        else:
            result_dict['upgrade_res'] = 'failed'
            while True:
                current_sys_state_res = runner._rpc_get_system_state()
                current_sys_state = current_sys_state_res['res']['text']['cur_state']
                if current_sys_state == "Manual":
                    runner.rpc_set_system_state("OTA")
                elif current_sys_state == "OTA":
                    runner.rpc_set_system_state("Reboot")
                    break
                time.sleep(1)
            time.sleep(60)
            runner.until_system_status_to_manual_then_break()  # 等待状态切换至Manual
            runner.append_to_csv(result_dict, result_csv_path)
            return

        # OTAStates_OTA_DONE 升级成功
        success_res = runner.until_ota_state_to_success()
        if success_res['res']['status_code'] == 200:
            result_dict['upgrade_res'] = 'passed'
        else:
            result_dict['upgrade_res'] = 'failed'
            while True:
                current_sys_state_res = runner._rpc_get_system_state()
                current_sys_state = current_sys_state_res['res']['text']['cur_state']
                if current_sys_state == "Manual":
                    runner.rpc_set_system_state("OTA")
                elif current_sys_state == "OTA":
                    runner.rpc_set_system_state("Reboot")
                    break
                time.sleep(1)
            time.sleep(60)
            runner.until_system_status_to_manual_then_break()  # 等待状态切换至Manual
            runner.append_to_csv(result_dict, result_csv_path)
            return

        upgrade_end_timestamp = time.time()
        upgrade_end_duration = upgrade_end_timestamp - download_end_timestamp
        result_dict['upgrade_end_duration'] = upgrade_end_duration
        time.sleep(60)

        # 等待orin ping 通
        runner.until_ping_orin_to_pass_then_break()
        # 等待状态切换至Manual
        runner.until_system_status_to_manual_then_break()
        # 5、检测orin版本号
        orin_res = runner.assert_ota_version_orin(version)
        print(f'orin_res:{orin_res}')
        result_dict['orin_version'] = orin_res['res']['text']['text']
        # 6、检测x86 版本号
        x86_res = runner.assert_ota_version_x86(version)
        print(f'x86_res:{x86_res}')
        result_dict['x86_version'] = x86_res['res']['text']['text']
        # 7、wifi检测
        wifi_res = runner.until_wifi_ping_baidu_pass_then_break()
        print(f'wifi_res: {wifi_res}')
        # # 8、set action
        action_res = runner.smart_set_action()
        print(f"action_res: {action_res}")
        time.sleep(5)
        # 9、assert action
        action_assert_res = runner.assert_design_mc_action(-1)
        print(f"action_assert_res: {action_assert_res}")

        # 10、action 设置为default,方便下次测试
        default_action_res = runner.set_design_mc_action(0)
        print(f"default_action_res: {default_action_res}")

        # 将结果写入result.csv
        runner.append_to_csv(result_dict, result_csv_path)

    def ota_update_by_omp_lite(self, config):
        logger.info(f"start test {config.case_data.data_name}")
        runner = AllKeyWords(config)
        ota_obj = OTAByOMPService()
        data_path = os.path.join(config.case_data.data_path, OTA_BY_OMP_FILE_NAME)
        proto_io.get_pb_from_text_file(data_path, ota_obj)

        app_id = ota_obj.update_bag_info.bag_id
        sn_code = ota_obj.update_bag_info.sn_code
        version = ota_obj.update_bag_info.version
        logger.info(f"omp_bag_id: {app_id}, sn_code: {sn_code}, target_version: {version}")
        wait_time = ota_obj.wait_time

        result_dict = {'case_name': config.case_data.data_name, 'download_duration': '', 'orin_version': '',
                       'x86_version': '', 'download_res': '', 'upgrade_res': '', 'mc_res': ''}
        result_csv_path = os.path.join(config.dataset_output_path, 'result.csv')
        net_monitor_csv_path = os.path.join(os.path.join(config.dataset_output_path, config.case_data.data_name), 'net_monitor.csv')

        local_metadata_path = os.path.join(config.dataset_output_path, 'metadata.yaml')
        # 远程复制yaml至本地
        metadata_yaml_path = '/agibot/software/v0/metadata.yaml'
        runner.scp_yaml_to_local(config.common_config.x86_ip, metadata_yaml_path, config.dataset_output_path)
        # 修改yaml
        runner.modify_yaml_file(local_metadata_path, 'version', 'A2_LITE-v1.0.0-0-g75ca7af7f-2509201645')
        # 将yaml文件推送至x86
        runner.scp_file_to_ssh(config.common_config.x86_ip, '/agibot/software/v0', local_metadata_path)
        logger.info(f"scp yaml to x86 Passed")
        # 创建omp升级请求
        base_url = 'https://aimomp.uat.agibot.com'
        token_res = runner.omp_login(base_url)
        token = token_res['res']['text']
        runner.create_release_note(base_url, token, app_id)
        release_res = runner.create_release(base_url, token, sn_code, app_id)
        release_id = release_res['res']['text']
        logger.info(f"Create Release，id:{release_id}")
        print(f"release_id: {release_id}")
        runner.check_list(base_url, token, release_id)

        stop_evt = threading.Event()
        net_monitor_thread = threading.Thread(target=runner.net_monitor, args=('wifi_x86', net_monitor_csv_path, stop_evt))
        net_monitor_thread.start()
        download_start_timestamp = time.time()

        # OTAStates_OTA_DOWNLOAD 从OMP下载完成、正在从x86下发给orin
        download_res = runner.until_ota_state_to_download()
        stop_evt.set()
        print("监控结束")
        net_monitor_thread.join()
        if download_res['res']['status_code'] == 200:
            result_dict['download_res'] = 'passed'
            logger.info(f"OTA Download Done")
        else:
            result_dict['download_res'] = 'failed'
            logger.error(f"OTA Download Failed")
            while True:
                current_sys_state_res = runner._rpc_get_system_state()
                current_sys_state = current_sys_state_res['res']['text']['cur_state']
                if current_sys_state == "Manual":
                    runner.rpc_set_system_state("OTA")
                    logger.info("set system state to OTA")
                elif current_sys_state == "OTA":
                    runner.rpc_set_system_state("Reboot")
                    logger.info("set system state to Reboot")
                    break
                time.sleep(1)

            time.sleep(60)
            runner.until_system_status_to_manual_then_break()  # 等待状态切换至Manual
            runner.append_to_csv(result_dict, result_csv_path)
            return

        download_end_timestamp = time.time()
        download_duration = download_end_timestamp - download_start_timestamp
        result_dict['download_duration'] = download_duration
        # OTAStates_OTA_UPGRADE_SOC  从x86下发给orin完成，正在升级orin
        upgrade_res = runner.until_ota_state_to_upgrade()
        if upgrade_res['res']['status_code'] == 200:
            logger.info("OTA sync orin Done")
            pass
        else:
            result_dict['upgrade_res'] = 'failed'
            logger.error("OTA sync orin Failed")
            while True:
                current_sys_state_res = runner._rpc_get_system_state()
                current_sys_state = current_sys_state_res['res']['text']['cur_state']
                if current_sys_state == "Manual":
                    runner.rpc_set_system_state("OTA")
                    logger.info("set system state to OTA")
                elif current_sys_state == "OTA":
                    runner.rpc_set_system_state("Reboot")
                    logger.info("set system state to Reboot")
                    break
                time.sleep(1)
            time.sleep(60)
            runner.until_system_status_to_manual_then_break()  # 等待状态切换至Manual
            runner.append_to_csv(result_dict, result_csv_path)
            return

        # OTAStates_OTA_DONE 升级成功
        success_res = runner.until_ota_state_to_success()
        if success_res['res']['status_code'] == 200:
            result_dict['upgrade_res'] = 'passed'
            logger.info("OTA Upgrade Passed")
        else:
            result_dict['upgrade_res'] = 'failed'
            logger.info("OTA Upgrade Failed")
            while True:
                current_sys_state_res = runner._rpc_get_system_state()
                current_sys_state = current_sys_state_res['res']['text']['cur_state']
                if current_sys_state == "Manual":
                    runner.rpc_set_system_state("OTA")
                    logger.info("set system state to OTA")
                elif current_sys_state == "OTA":
                    runner.rpc_set_system_state("Reboot")
                    logger.info("set system state to Reboot")
                    break
                time.sleep(1)
            time.sleep(60)
            runner.until_system_status_to_manual_then_break()  # 等待状态切换至Manual
            runner.append_to_csv(result_dict, result_csv_path)
            return

        upgrade_end_timestamp = time.time()
        upgrade_end_duration = upgrade_end_timestamp - download_end_timestamp
        result_dict['upgrade_end_duration'] = upgrade_end_duration
        time.sleep(60)

        # 等待orin ping 通
        runner.until_ping_orin_to_pass_then_break()
        logger.info("dev ping 192.168.2.50 Passed")
        # 等待状态切换至Manual
        runner.until_system_status_to_manual_then_break()
        logger.info("System Status on Manual Done")
        # 5、检测orin版本号
        orin_res = runner.assert_ota_version_orin(version)
        print(f'orin_res:{orin_res}')
        result_dict['orin_version'] = orin_res['res']['text']['text']
        logger.info(f"orin_version: {orin_res['res']['text']['text']}")
        # 6、检测x86 版本号
        x86_res = runner.assert_ota_version_x86(version)
        print(f'x86_res:{x86_res}')
        result_dict['x86_version'] = x86_res['res']['text']['text']
        logger.info(f"x86_version: {x86_res['res']['text']['text']}")
        # 7、wifi检测
        wifi_res = runner.until_wifi_ping_baidu_pass_then_break()
        logger.info(f'orin ping baidu: {wifi_res}')
        print(f'orin ping baidu: {wifi_res}')
        # # 8、set action
        action_res = runner.smart_set_action()
        if action_res['res']['status_code'] != 200:
            logger.error(f"set action failed: {action_res}")
            result_dict['mc_res'] = 'failed'
            runner.append_to_csv(result_dict, result_csv_path)
            return
        print(f"action_res: {action_res}")
        time.sleep(5)
        # 9、assert action
        action_assert_res = runner.assert_design_mc_action(-1)
        if action_assert_res['res']['status_code'] != 200:
            logger.error(f"assert_design_mc_action failed: {action_assert_res}")
            result_dict['mc_res'] = 'failed'
            runner.append_to_csv(result_dict, result_csv_path)
            return
        print(f"action_assert_res: {action_assert_res}")

        # 10、action 设置为default,方便下次测试
        default_action_res = runner.set_design_mc_action(0)
        if default_action_res['res']['status_code'] != 200:
            logger.error(f"set default_action failed: {default_action_res}")
            result_dict['mc_res'] = 'failed'
            runner.append_to_csv(result_dict, result_csv_path)
            return
        print(f"default_action_res: {default_action_res}")
        result_dict['mc_res'] = 'passed'

        # 将结果写入result.csv
        runner.append_to_csv(result_dict, result_csv_path)


    def switch_sm_case(self, config):
        result_csv_path = os.path.join(config.dataset_output_path, 'result.csv')
        result_dict = {"current_timestamp": "", "current_state":"", "target_timestamp":"",
                       "target_state":"", "result":"", "current_datetime": "", "target_datetime": "",
                       "Robot": "", "IP": "", "Version": ""}
        no_set_list = ["Reset", 'Poweroff', 'Reboot']
        local_yaml_path = os.path.join(config.dataset_output_path, 'sm.yaml')
        runner = AllKeyWords(config)
        # 远程复制sm.yaml 到本地
        sm_yaml_path = '/agibot/data/ota/firmware/v0/entry/bin/cfg/sm.yaml'
        runner.scp_yaml_to_local(config.common_config.orin_ip, sm_yaml_path, config.dataset_output_path)
        # 1、获取当前状态
        current_state_time = time.time()
        current_datetime = datetime.fromtimestamp(current_state_time).strftime('%Y-%m-%d %H:%M:%S')
        result_dict['current_timestamp'] = current_state_time
        result_dict['current_datetime'] = current_datetime
        current_res = runner.rpc_get_system_state()
        if current_res['res']['status_code'] == 500:
            result_dict['result'] = "Failed"
            runner.append_to_csv(result_dict, result_csv_path)
            return
        current_state = current_res['res']['text']['cur_state']
        print(f'current_state: {current_state}')
        result_dict['current_state'] = current_state
        # 2、获取能够切换的状态
        state_list_res = runner.parse_sm_yaml(local_yaml_path, current_state)
        if state_list_res['res']['status_code'] != 200:
            result_dict['result'] = "Failed"
            runner.append_to_csv(result_dict, result_csv_path)
            return
        state_list = state_list_res['res']['text']
        # 3、随机切换一个状态
        while True:
            target_state = random.choice(state_list)
            if target_state in no_set_list:
                continue
            else:
                break
        print(f'target_state: {target_state}')
        result_dict['target_state'] = target_state
        runner.rpc_set_system_state(target_state)
        # 4、判断状态并等待
        wait_res = runner.until_system_state_to_target(current_state, target_state)
        target_state_time = time.time()
        print(f"switch_result:{wait_res}")
        result_dict['target_timestamp'] = target_state_time
        target_datetime = datetime.fromtimestamp(target_state_time).strftime('%Y-%m-%d %H:%M:%S')
        result_dict['target_datetime'] = target_datetime
        # 5、若状态不对，则关机重启
        if wait_res['res']['status_code'] != 200:
        #     restart_thread = threading.Thread(target=runner.restart_power_board)
        #     restart_thread.start()
        #     print("restart done")
        #     runner.until_ping_orin_to_failed_then_break()  # ping orin至失败，说明关机了
        #     # ============================ ping 192.168.2.50 start ==============================
        #     ping_orin_res = runner.until_ping_orin_to_pass_then_break()
        #     sys_res = runner.until_system_status_to_manual_then_break()  # 4、状态系统检查
        #     restart_thread.join(1)
            result_dict['result'] = "Failed"
        else:
            result_dict['result'] = "Passed"
        runner.append_to_csv(result_dict, result_csv_path)



