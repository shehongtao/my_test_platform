import os.path
import threading
from keywords.all_keywords import AllKeyWords
from keywords.basic_power_keywords.basic_power_keywords import BasicPowerSwitch
from datetime import datetime
import time


class PowerCase:

    def restart_orin(self, config):
        # orin板子 /agibot/data/ota/firmware/v0/entry/bin/cfg/sm.yaml  Manual复制 [activate rc] 为 [activate mc]
        # sudo chmod 666 /dev/ttyUSB0
        runner = AllKeyWords(config)  # 创建runner对象
        result_list = []
        csv_path = os.path.join(config.dataset_output_path, 'result.csv')
        print(config.case_data.data_name)
        result = {"case_name": config.case_data.data_name, "power_off_time": '', "power_on_time": '',
                  'ping_orin_result':'', 'orin_ping_x86_result': '',
                  'x86_restart_result': '','manual_result': '', "sys_pass_time": '',
                  'robot_power_on_duration': '', "orin_wifi_result": '',"orin_wifi_pass_time": '',
                  'x86_wifi_result': '', "x86_wifi_pass_time": '',
                  "action_result": '', "action_pass_time": '',
                  "ros_sub_lidar_frame_rate": '', "ros_sub_lidar_frame_assert_result": '',
                  "aima_sub_lidar_frame_rate": '', "aima_sub_lidar_frame_assert_result": '',
                  "sub_xunfei_camera_rate": '', "sub_xunfei_camera_assert_result": '',
                  "sub_fish_eye_chest_left_frame_rate": '', "sub_fish_eye_left_frame_assert_result": '',
                  "sub_fish_eye_chest_right_frame_rate": '', "sub_fish_eye_right_frame_assert_result": '',
                  "sub_camera_head_front_color_frame_rate": '', "sub_camera_head_frame_assert_result": '',
                  "sub_camera_waist_front_color_frame_rate": '', "sub_camera_waist_frame_assert_result": '',

                  "pub_lidar_frame_rate": '', "pub_lidar_frame_assert_result": '',
                  "pub_xunfei_camera_rate": '', "pub_xunfei_camera_assert_result": '',
                  "pub_fish_eye_chest_left_frame_rate": '', "pub_fish_eye_left_frame_assert_result": '',
                  "pub_fish_eye_chest_right_frame_rate": '', "pub_fish_eye_right_frame_assert_result": '',
                  "pub_camera_head_front_color_frame_rate": '', "pub_camera_head_frame_assert_result": '',
                  "pub_camera_waist_front_color_frame_rate": '', "pub_camera_waist_frame_assert_result": '',

                  "power_on_to_sys_pass_duration": '',
                  "power_on_to_action_pass_duration": '',
                  "orin_datetime": '', "x86_datetime": '', "timestamp_diff": '', "body_assert_result": ''}

        runner.restart_orin()
        power_off_time = datetime.now().strftime("%Y%m%dT%H%M%S")  # 记录关机时间
        result['power_off_time'] = power_off_time

        time.sleep(20)
        # runner.power_on()
        power_on_time = power_off_time  # 3、记录开机时间
        result['power_on_time'] = power_on_time
        power_on_timestamp = datetime.strptime(power_on_time, "%Y%m%dT%H%M%S").timestamp()

        # ============================ ping 192.168.2.50 start ==============================
        ping_orin_res = runner.until_ping_orin_to_pass_then_break()
        if ping_orin_res['res']['status_code'] == 200:
            result['ping_orin_result'] = 'Passed'
        else:
            result['ping_orin_result'] = 'Failed'
            result_list.append(result)
            runner.append_to_csv(result, csv_path)
            return
        # ============================ ping 192.168.2.50 end ==============================

        # ============================ orin ping x86 start ==============================
        orin_ping_x86_res = runner.until_orin_ping_x86_to_pass_then_break()
        if orin_ping_x86_res['res']['status_code'] == 200:
            result['orin_ping_x86_result'] = 'Passed'
        else:
            result['orin_ping_x86_result'] = 'Failed'
            result_list.append(result)
            runner.append_to_csv(result, csv_path)
            return
        # ============================ orin ping x86 end ==============================

        # ============================ manual start ==============================
        sys_res = runner.until_system_status_to_manual_then_break()  # 4、状态系统检查
        manual_result = "Passed"
        if sys_res['res']['status_code'] != 200:
            manual_result = "Failed"
        sys_res_second = runner.until_system_status_to_manual_then_break()  # 第二次系统检查

        result['manual_result'] = manual_result
        sys_pass_time = datetime.now().strftime("%Y%m%dT%H%M%S")  # 5、记录系统状态检查成功时间
        sys_pass_timestamp = datetime.strptime(sys_pass_time, "%Y%m%dT%H%M%S").timestamp()
        power_on_to_sys_pass_duration = sys_pass_timestamp - power_on_timestamp
        result['sys_pass_time'] = sys_pass_time
        result['power_on_to_sys_pass_duration'] = power_on_to_sys_pass_duration

        if sys_res_second['res']['status_code'] != 200:
            start_dt_object = datetime.fromtimestamp(power_on_timestamp)
            start_time = start_dt_object.strftime("%Y-%m-%d %H:%M:%S")
            end_dt_object = datetime.fromtimestamp(datetime.now().timestamp())
            end_time = end_dt_object.strftime("%Y-%m-%d %H:%M:%S")
            runner.push_orin_log_to_platform(start_time, end_time)  # 上传系统日志
        # ============================ manual end ==============================

        # ============================ ping x86 subprocess start ================================
        power_runner = BasicPowerSwitch(config)
        ping_x86 = threading.Thread(target=power_runner.threading_ping_x86, daemon=True)
        ping_x86.start()
        # ============================ ping x86 subprocess end ================================

        # ============================ wifi start ==============================
        wifi_res = runner.until_wifi_ping_baidu_pass_then_break()  # 6、检查wifi状态
        orin_wifi_result = "Passed"
        if wifi_res['res']['status_code'] != 200:
            orin_wifi_result = "Failed"
            result['orin_wifi_result'] = orin_wifi_result
            result_list.append(result)
            runner.append_to_csv(result, csv_path)
            return
        result['orin_wifi_result'] = orin_wifi_result
        orin_wifi_pass_time = datetime.now().strftime("%Y%m%dT%H%M%S")  # 7、记录wifi状态检查成功时间
        result['orin_wifi_pass_time'] = orin_wifi_pass_time

        x86_wifi_res = runner.until_x86_wifi_ping_baidu_pass_then_break()  # x86 Ping 百度
        x86_wifi_result = 'Passed'
        if x86_wifi_res['res']['status_code'] != 200:
            x86_wifi_result = "Failed"
            result['x86_wifi_result'] = x86_wifi_result
            result_list.append(result)
            runner.append_to_csv(result, csv_path)
            return
        result['x86_wifi_result'] = x86_wifi_result
        x86_wifi_pass_time = datetime.now().strftime("%Y%m%dT%H%M%S")  # 记录wifi状态检查成功时间
        result['x86_wifi_pass_time'] = x86_wifi_pass_time
        # ============================ wifi end ==============================

        # ============================ action start ==============================
        action_res = runner.until_action_status_to_rl_joint_default_then_break()  # 8、检查action状态
        action_result = "Passed"
        if action_res['res']['status_code'] != 200:
            action_result = "Failed"
            result['action_result'] = action_result
            result_list.append(result)
            runner.append_to_csv(result, csv_path)
            return
        result['action_result'] = action_result
        action_pass_time = datetime.now().strftime("%Y%m%dT%H%M%S")  # 9、记录action状态检查成功时间
        result['action_pass_time'] = action_pass_time
        action_pass_timestamp = datetime.strptime(action_pass_time, "%Y%m%dT%H%M%S").timestamp()
        power_on_to_action_pass_duration = action_pass_timestamp - power_on_timestamp
        result['power_on_to_action_pass_duration'] = power_on_to_action_pass_duration

        # ============================ action end ==============================

        # ============================ ROS SUB HAL frame rate start ==================================
        ros_sub_lidar_frame_result = runner.get_sub_topic_frame_rate('/aima/hal/lidar/neck/pointcloud')
        sub_fish_eye_chest_left_result = runner.get_sub_topic_frame_rate('/aima/hal/fish_eye_camera/chest_left/color')
        sub_fish_eye_chest_right_result = runner.get_sub_topic_frame_rate('/aima/hal/fish_eye_camera/chest_right/color')
        # sub_camera_head_front_color_result = runner.get_sub_topic_frame_rate('/aima/hal/rgbd_camera/head_front/color')
        sub_camera_waist_front_color_result = runner.get_sub_topic_frame_rate('/aima/hal/rgbd_camera/waist_front/color')

        ros_sub_lidar_frame_rate = ros_sub_lidar_frame_result['res']['text']
        sub_fish_eye_chest_left_frame_rate = sub_fish_eye_chest_left_result['res']['text']
        sub_fish_eye_chest_right_frame_rate = sub_fish_eye_chest_right_result['res']['text']
        # sub_camera_head_front_color_frame_rate = sub_camera_head_front_color_result['res']['text']
        sub_camera_waist_front_color_frame_rate = sub_camera_waist_front_color_result['res']['text']
        result['ros_sub_lidar_frame_rate'] = ros_sub_lidar_frame_rate
        result['sub_fish_eye_chest_left_frame_rate'] = sub_fish_eye_chest_left_frame_rate
        result['sub_fish_eye_chest_right_frame_rate'] = sub_fish_eye_chest_right_frame_rate
        # result['sub_camera_head_front_color_frame_rate'] = sub_camera_head_front_color_frame_rate
        result['sub_camera_waist_front_color_frame_rate'] = sub_camera_waist_front_color_frame_rate

        ros_sub_lidar_frame_assert_res = runner.assert_topic_rate('/aima/hal/lidar/neck/pointcloud', ros_sub_lidar_frame_rate)
        sub_chest_left_frame_assert_res = runner.assert_topic_rate('/aima/hal/fish_eye_camera/chest_left/color',
                                                                   sub_fish_eye_chest_left_frame_rate)
        sub_chest_right_frame_assert_res = runner.assert_topic_rate('/aima/hal/fish_eye_camera/chest_right/color',
                                                                    sub_fish_eye_chest_right_frame_rate)
        # sub_head_front_frame_assert_res = runner.assert_topic_rate('/aima/hal/rgbd_camera/head_front/color',
        #                                                            sub_camera_head_front_color_frame_rate)
        sub_waist_front_frame_assert_res = runner.assert_topic_rate('/aima/hal/rgbd_camera/waist_front/color',
                                                                    sub_camera_waist_front_color_frame_rate)
        ros_sub_lidar_frame_assert_pf = 'Passed'
        aima_sub_lidar_frame_assert_pf = 'Passed'
        sub_xunfei_frame_assert_pf = 'Passed'
        sub_chest_left_frame_assert_pf = 'Passed'
        sub_chest_right_frame_assert_pf = 'Passed'
        sub_head_front_frame_assert_pf = 'Passed'
        sub_waist_front_frame_assert_pf = 'Passed'
        if ros_sub_lidar_frame_assert_res['res']['status_code'] != 200:
            ros_sub_lidar_frame_assert_pf = 'Failed'
        if sub_chest_left_frame_assert_res['res']['status_code'] != 200:
            sub_chest_left_frame_assert_pf = 'Failed'
        if sub_chest_right_frame_assert_res['res']['status_code'] != 200:
            sub_chest_right_frame_assert_pf = 'Failed'
        # if sub_head_front_frame_assert_res['res']['status_code'] != 200:
        #     sub_head_front_frame_assert_pf = 'Failed'
        if sub_waist_front_frame_assert_res['res']['status_code'] != 200:
            sub_waist_front_frame_assert_pf = 'Failed'
        result["ros_sub_lidar_frame_assert_result"] = ros_sub_lidar_frame_assert_pf
        result["sub_fish_eye_left_frame_assert_result"] = sub_chest_left_frame_assert_pf
        result["sub_fish_eye_right_frame_assert_result"] = sub_chest_right_frame_assert_pf
        # result["sub_camera_head_frame_assert_result"] = sub_head_front_frame_assert_pf
        result["sub_camera_waist_frame_assert_result"] = sub_waist_front_frame_assert_pf
        # ============================ SUB HAL frame rate end ==================================

        # ============================ AIMA PUB HAL frame rate start ==================================
        lidar_frame_result = runner.get_point_cloud_frame_rate('/aima/hal/lidar/neck/pointcloud')
        xunfei_frame_result = runner.get_aima_pub_sub_frame_rate('/aima/hal/camera/interactive/color')
        pub_fish_eye_chest_left_result = runner.get_pub_topic_frame_rate(
            '/aima/hal/fish_eye_camera/chest_left/color')
        pub_fish_eye_chest_right_result = runner.get_pub_topic_frame_rate(
            '/aima/hal/fish_eye_camera/chest_right/color')
        camera_head_front_color_result = runner.get_rgbd_head_color_frame_rate(
            '/aima/hal/rgbd_camera/head_front/color')
        pub_camera_waist_front_color_result = runner.get_pub_topic_frame_rate(
            '/aima/hal/rgbd_camera/waist_front/color')

        pub_lidar_frame_rate = lidar_frame_result['res']['text']['pub_avg_fps']
        aima_sub_lidar_frame_rate = lidar_frame_result['res']['text']['sub_avg_fps']
        pub_xunfei_frame_rate = xunfei_frame_result['res']['text']['pub_avg_fps']
        sub_xunfei_frame_rate = xunfei_frame_result['res']['text']['sub_avg_fps']
        pub_fish_eye_chest_left_frame_rate = pub_fish_eye_chest_left_result['res']['text']
        pub_fish_eye_chest_right_frame_rate = pub_fish_eye_chest_right_result['res']['text']
        pub_camera_head_front_color_frame_rate = camera_head_front_color_result['res']['text']['pub_avg_fps']
        sub_camera_head_front_color_frame_rate = camera_head_front_color_result['res']['text']['sub_avg_fps']
        pub_camera_waist_front_color_frame_rate = pub_camera_waist_front_color_result['res']['text']
        result['pub_lidar_frame_rate'] = pub_lidar_frame_rate
        result['aima_sub_lidar_frame_rate'] = aima_sub_lidar_frame_rate
        result['pub_xunfei_camera_rate'] = pub_xunfei_frame_rate
        result['sub_xunfei_camera_rate'] = sub_xunfei_frame_rate
        result['pub_fish_eye_chest_left_frame_rate'] = pub_fish_eye_chest_left_frame_rate
        result['pub_fish_eye_chest_right_frame_rate'] = pub_fish_eye_chest_right_frame_rate
        result['pub_camera_head_front_color_frame_rate'] = pub_camera_head_front_color_frame_rate
        result['sub_camera_head_front_color_frame_rate'] = sub_camera_head_front_color_frame_rate
        result['pub_camera_waist_front_color_frame_rate'] = pub_camera_waist_front_color_frame_rate

        pub_lidar_frame_assert_res = runner.assert_topic_rate('/aima/hal/lidar/neck/pointcloud', pub_lidar_frame_rate)
        aima_sub_lidar_frame_assert_res = runner.assert_topic_rate('/aima/hal/lidar/neck/pointcloud', aima_sub_lidar_frame_rate)
        pub_xunfei_frame_assert_res = runner.assert_topic_rate('/aima/hal/camera/interactive/color', pub_xunfei_frame_rate)
        sub_xunfei_frame_assert_res = runner.assert_topic_rate('/aima/hal/camera/interactive/color', sub_xunfei_frame_rate)
        pub_chest_left_frame_assert_res = runner.assert_topic_rate('/aima/hal/fish_eye_camera/chest_left/color',
                                                                   pub_fish_eye_chest_left_frame_rate)
        pub_chest_right_frame_assert_res = runner.assert_topic_rate('/aima/hal/fish_eye_camera/chest_right/color',
                                                                    pub_fish_eye_chest_right_frame_rate)
        pub_head_front_frame_assert_res = runner.assert_topic_rate('/aima/hal/rgbd_camera/head_front/color',
                                                                   pub_camera_head_front_color_frame_rate)
        sub_head_front_frame_assert_res = runner.assert_topic_rate('/aima/hal/rgbd_camera/head_front/color',
                                                                   sub_camera_head_front_color_frame_rate)
        pub_waist_front_frame_assert_res = runner.assert_topic_rate('/aima/hal/rgbd_camera/waist_front/color',
                                                                    pub_camera_waist_front_color_frame_rate)

        if aima_sub_lidar_frame_assert_res['res']['status_code'] != 200:
            aima_sub_lidar_frame_assert_pf = 'Failed'
        if sub_head_front_frame_assert_res['res']['status_code'] != 200:
            sub_head_front_frame_assert_pf = 'Failed'
        if sub_xunfei_frame_assert_res['res']['status_code'] != 200:
            sub_xunfei_frame_assert_pf = 'Failed'
        result["aima_sub_lidar_frame_assert_result"] = aima_sub_lidar_frame_assert_pf
        result["sub_camera_head_frame_assert_result"] = sub_head_front_frame_assert_pf
        result["sub_xunfei_camera_assert_result"] = sub_xunfei_frame_assert_pf

        pub_lidar_frame_assert_pf = 'Passed'
        pub_xunfei_frame_assert_pf = 'Passed'
        pub_chest_left_frame_assert_pf = 'Passed'
        pub_chest_right_frame_assert_pf = 'Passed'
        pub_head_front_frame_assert_pf = 'Passed'
        pub_waist_front_frame_assert_pf = 'Passed'
        if pub_lidar_frame_assert_res['res']['status_code'] != 200:
            pub_lidar_frame_assert_pf = 'Failed'
        if pub_xunfei_frame_assert_res['res']['status_code'] != 200:
            pub_xunfei_frame_assert_pf = 'Failed'
        if pub_chest_left_frame_assert_res['res']['status_code'] != 200:
            pub_chest_left_frame_assert_pf = 'Failed'
        if pub_chest_right_frame_assert_res['res']['status_code'] != 200:
            pub_chest_right_frame_assert_pf = 'Failed'
        if pub_head_front_frame_assert_res['res']['status_code'] != 200:
            pub_head_front_frame_assert_pf = 'Failed'
        if pub_waist_front_frame_assert_res['res']['status_code'] != 200:
            pub_waist_front_frame_assert_pf = 'Failed'
        result["pub_lidar_frame_assert_result"] = pub_lidar_frame_assert_pf
        result["pub_xunfei_camera_assert_result"] = pub_xunfei_frame_assert_pf
        result["pub_fish_eye_left_frame_assert_result"] = pub_chest_left_frame_assert_pf
        result["pub_fish_eye_right_frame_assert_result"] = pub_chest_right_frame_assert_pf
        result["pub_camera_head_frame_assert_result"] = pub_head_front_frame_assert_pf
        result["pub_camera_waist_frame_assert_result"] = pub_waist_front_frame_assert_pf
        # ============================AIMA PUB HAL frame rate end ==================================

        # ============================ orin x86 time start ==============================
        orin_time_res = runner.get_orin_datetime()
        orin_datetime = orin_time_res['res']['text']
        result['orin_datetime'] = orin_datetime
        x86_time_res = runner.get_x86_datetime()
        x86_datetime = x86_time_res['res']['text']
        result['x86_datetime'] = x86_datetime
        time_difference_res = runner.get_orin_x86_timestamp_difference(orin_datetime, x86_datetime)
        if time_difference_res['res']['status_code'] != 500:
            result["timestamp_diff"] = -1
        time_difference = time_difference_res['res']['text']
        result["timestamp_diff"] = time_difference
        # ============================ orin x86 time end ==============================

        # ============================ 校验关节角 start ==============================
        body_assert_result = runner.assert_design_body_state()
        body_assert_result_ = "Passed"
        if body_assert_result['res']['status_code'] != 200:
            body_assert_result_ = "Failed"
        result['body_assert_result'] = body_assert_result_
        # ============================ 校验关节角 end ==============================

        # ============================ 查看x86是否关机 start ==============================
        ping_x86.join(1)
        print(f"remark_list: {power_runner.remark_list}")
        if 0 in power_runner.remark_list:
            result['x86_restart_result'] = 'Failed'
        else:
            result['x86_restart_result'] = 'Passed'
        # ============================ 查看x86是否关机 end ==============================

        # ============================ power on duration start =================================
        robot_power_on_duration_res = runner.get_robot_power_on_duration()
        if robot_power_on_duration_res['res']['status_code'] == 200:
            robot_power_on_duration_text = robot_power_on_duration_res['res']['text']
            power_on_duration_list = robot_power_on_duration_text.split('=')
            power_on_duration_str = power_on_duration_list[1].strip()
            power_on_time_list = power_on_duration_str.split('min')
            power_on_minute = int(power_on_time_list[0].strip())
            power_on_seconds = float(power_on_time_list[1].strip().replace("s", ""))
            robot_power_on_duration = power_on_minute * 60 + power_on_seconds
            result['robot_power_on_duration'] = robot_power_on_duration
        else:
            result['robot_power_on_duration'] = 0

        # ============================ power on duration end =================================

        result_list.append(result)
        runner.append_to_csv(result, csv_path)

    def power_switch_case(self, config):
        # orin板子 /agibot/data/ota/firmware/v0/entry/bin/cfg/sm.yaml  Manual复制 [activate rc] 为 [activate mc]
        # sudo chmod 666 /dev/ttyUSB0
        runner = AllKeyWords(config)  # 创建runner对象
        result_list = []
        csv_path = os.path.join(config.dataset_output_path, 'result.csv')
        print(config.case_data.data_name)
        result = {"case_name": config.case_data.data_name, "power_off_time": '', "power_on_time": '',
                  'ping_orin_result':'', 'orin_ping_x86_result': '',
                  'x86_restart_result': '','manual_result': '', "sys_pass_time": '',
                  'robot_power_on_duration': '', "orin_wifi_result": '',"orin_wifi_pass_time": '',
                  'x86_wifi_result': '', 'x86_wifi_pass_time': '',
                  "action_result": '', "action_pass_time": '',
                  "ros_sub_lidar_frame_rate": '', "ros_sub_lidar_frame_assert_result": '',
                  "aima_sub_lidar_frame_rate": '', "aima_sub_lidar_frame_assert_result": '',
                  "sub_xunfei_camera_rate": '', "sub_xunfei_camera_assert_result": '',
                  "sub_fish_eye_chest_left_frame_rate": '', "sub_fish_eye_left_frame_assert_result": '',
                  "sub_fish_eye_chest_right_frame_rate": '', "sub_fish_eye_right_frame_assert_result": '',
                  "sub_camera_head_front_color_frame_rate": '', "sub_camera_head_frame_assert_result": '',
                  "sub_camera_waist_front_color_frame_rate": '', "sub_camera_waist_frame_assert_result": '',

                  "pub_lidar_frame_rate": '', "pub_lidar_frame_assert_result": '',
                  "pub_xunfei_camera_rate": '', "pub_xunfei_camera_assert_result": '',
                  "pub_fish_eye_chest_left_frame_rate": '', "pub_fish_eye_left_frame_assert_result": '',
                  "pub_fish_eye_chest_right_frame_rate": '', "pub_fish_eye_right_frame_assert_result": '',
                  "pub_camera_head_front_color_frame_rate": '', "pub_camera_head_frame_assert_result": '',
                  "pub_camera_waist_front_color_frame_rate": '', "pub_camera_waist_frame_assert_result": '',

                  "power_on_to_sys_pass_duration": '',
                  "power_on_to_action_pass_duration": '',
                  "orin_datetime": '', "x86_datetime": '', "timestamp_diff": '', "body_assert_result": ''}

        runner.power_off()
        power_off_time = datetime.now().strftime("%Y%m%dT%H%M%S")  # 记录关机时间
        result['power_off_time'] = power_off_time

        time.sleep(20)
        runner.power_on()
        power_on_time = datetime.now().strftime("%Y%m%dT%H%M%S")  # 3、记录开机时间
        result['power_on_time'] = power_on_time
        power_on_timestamp = datetime.strptime(power_on_time, "%Y%m%dT%H%M%S").timestamp()

        # ============================ ping 192.168.2.50 start ==============================
        ping_orin_res = runner.until_ping_orin_to_pass_then_break()
        if ping_orin_res['res']['status_code'] == 200:
            result['ping_orin_result'] = 'Passed'
        else:
            result['ping_orin_result'] = 'Failed'
            result_list.append(result)
            runner.append_to_csv(result, csv_path)
            return
        # ============================ ping 192.168.2.50 end ==============================

        # ============================ orin ping x86 start ==============================
        orin_ping_x86_res = runner.until_orin_ping_x86_to_pass_then_break()
        if orin_ping_x86_res['res']['status_code'] == 200:
            result['orin_ping_x86_result'] = 'Passed'
        else:
            result['orin_ping_x86_result'] = 'Failed'
            result_list.append(result)
            runner.append_to_csv(result, csv_path)
            return
        # ============================ orin ping x86 end ==============================

        # ============================ manual start ==============================
        sys_res = runner.until_system_status_to_manual_then_break()  # 4、状态系统检查
        manual_result = "Passed"
        if sys_res['res']['status_code'] != 200:
            manual_result = "Failed"
        sys_res_second = runner.until_system_status_to_manual_then_break()  # 第二次系统检查

        result['manual_result'] = manual_result
        sys_pass_time = datetime.now().strftime("%Y%m%dT%H%M%S")  # 5、记录系统状态检查成功时间
        sys_pass_timestamp = datetime.strptime(sys_pass_time, "%Y%m%dT%H%M%S").timestamp()
        power_on_to_sys_pass_duration = sys_pass_timestamp - power_on_timestamp
        result['sys_pass_time'] = sys_pass_time
        result['power_on_to_sys_pass_duration'] = power_on_to_sys_pass_duration

        if sys_res_second['res']['status_code'] != 200:
            start_dt_object = datetime.fromtimestamp(power_on_timestamp)
            start_time = start_dt_object.strftime("%Y-%m-%d %H:%M:%S")
            end_dt_object = datetime.fromtimestamp(datetime.now().timestamp())
            end_time = end_dt_object.strftime("%Y-%m-%d %H:%M:%S")
            runner.push_orin_log_to_platform(start_time, end_time)  # 上传系统日志
        # ============================ manual end ==============================

        # ============================ ping x86 subprocess start ================================
        power_runner = BasicPowerSwitch(config)
        ping_x86 = threading.Thread(target=power_runner.threading_ping_x86, daemon=True)
        ping_x86.start()
        # ============================ ping x86 subprocess end ================================

        # ============================ wifi start ==============================
        wifi_res = runner.until_wifi_ping_baidu_pass_then_break()  # 6、检查wifi状态
        orin_wifi_result = "Passed"
        if wifi_res['res']['status_code'] != 200:
            orin_wifi_result = "Failed"
            result['orin_wifi_result'] = orin_wifi_result
            result_list.append(result)
            runner.append_to_csv(result, csv_path)
        result['orin_wifi_result'] = orin_wifi_result
        orin_wifi_pass_time = datetime.now().strftime("%Y%m%dT%H%M%S")  # 7、记录wifi状态检查成功时间
        result['orin_wifi_pass_time'] = orin_wifi_pass_time

        x86_wifi_res = runner.until_x86_wifi_ping_baidu_pass_then_break()  # x86 Ping 百度
        x86_wifi_result = 'Passed'
        if x86_wifi_res['res']['status_code'] != 200:
            x86_wifi_result = "Failed"
            result['x86_wifi_result'] = x86_wifi_result
            result_list.append(result)
            runner.append_to_csv(result, csv_path)
        result['x86_wifi_result'] = x86_wifi_result
        x86_wifi_pass_time = datetime.now().strftime("%Y%m%dT%H%M%S")  # 记录wifi状态检查成功时间
        result['x86_wifi_pass_time'] = x86_wifi_pass_time
        # ============================ wifi end ==============================

        # ============================ action start ==============================
        action_res = runner.until_action_status_to_rl_joint_default_then_break()  # 8、检查action状态
        action_result = "Passed"
        if action_res['res']['status_code'] != 200:
            action_result = "Failed"
            result['action_result'] = action_result
            result_list.append(result)
            runner.append_to_csv(result, csv_path)
            return
        result['action_result'] = action_result
        action_pass_time = datetime.now().strftime("%Y%m%dT%H%M%S")  # 9、记录action状态检查成功时间
        result['action_pass_time'] = action_pass_time
        action_pass_timestamp = datetime.strptime(action_pass_time, "%Y%m%dT%H%M%S").timestamp()
        power_on_to_action_pass_duration = action_pass_timestamp - power_on_timestamp
        result['power_on_to_action_pass_duration'] = power_on_to_action_pass_duration

        # ============================ action end ==============================

        # ============================ ROS SUB HAL frame rate start ==================================
        ros_sub_lidar_frame_result = runner.get_sub_topic_frame_rate('/aima/hal/lidar/neck/pointcloud')
        sub_fish_eye_chest_left_result = runner.get_sub_topic_frame_rate('/aima/hal/fish_eye_camera/chest_left/color')
        sub_fish_eye_chest_right_result = runner.get_sub_topic_frame_rate('/aima/hal/fish_eye_camera/chest_right/color')
        # sub_camera_head_front_color_result = runner.get_sub_topic_frame_rate('/aima/hal/rgbd_camera/head_front/color')
        sub_camera_waist_front_color_result = runner.get_sub_topic_frame_rate('/aima/hal/rgbd_camera/waist_front/color')

        ros_sub_lidar_frame_rate = ros_sub_lidar_frame_result['res']['text']
        sub_fish_eye_chest_left_frame_rate = sub_fish_eye_chest_left_result['res']['text']
        sub_fish_eye_chest_right_frame_rate = sub_fish_eye_chest_right_result['res']['text']
        # sub_camera_head_front_color_frame_rate = sub_camera_head_front_color_result['res']['text']
        sub_camera_waist_front_color_frame_rate = sub_camera_waist_front_color_result['res']['text']
        result['ros_sub_lidar_frame_rate'] = ros_sub_lidar_frame_rate
        result['sub_fish_eye_chest_left_frame_rate'] = sub_fish_eye_chest_left_frame_rate
        result['sub_fish_eye_chest_right_frame_rate'] = sub_fish_eye_chest_right_frame_rate
        # result['sub_camera_head_front_color_frame_rate'] = sub_camera_head_front_color_frame_rate
        result['sub_camera_waist_front_color_frame_rate'] = sub_camera_waist_front_color_frame_rate

        ros_sub_lidar_frame_assert_res = runner.assert_topic_rate('/aima/hal/lidar/neck/pointcloud', ros_sub_lidar_frame_rate)
        sub_chest_left_frame_assert_res = runner.assert_topic_rate('/aima/hal/fish_eye_camera/chest_left/color',
                                                                   sub_fish_eye_chest_left_frame_rate)
        sub_chest_right_frame_assert_res = runner.assert_topic_rate('/aima/hal/fish_eye_camera/chest_right/color',
                                                                    sub_fish_eye_chest_right_frame_rate)
        # sub_head_front_frame_assert_res = runner.assert_topic_rate('/aima/hal/rgbd_camera/head_front/color',
        #                                                            sub_camera_head_front_color_frame_rate)
        sub_waist_front_frame_assert_res = runner.assert_topic_rate('/aima/hal/rgbd_camera/waist_front/color',
                                                                    sub_camera_waist_front_color_frame_rate)
        ros_sub_lidar_frame_assert_pf = 'Passed'
        aima_sub_lidar_frame_assert_pf = 'Passed'
        sub_xunfei_frame_assert_pf = 'Passed'
        sub_chest_left_frame_assert_pf = 'Passed'
        sub_chest_right_frame_assert_pf = 'Passed'
        sub_head_front_frame_assert_pf = 'Passed'
        sub_waist_front_frame_assert_pf = 'Passed'
        if ros_sub_lidar_frame_assert_res['res']['status_code'] != 200:
            ros_sub_lidar_frame_assert_pf = 'Failed'
        if sub_chest_left_frame_assert_res['res']['status_code'] != 200:
            sub_chest_left_frame_assert_pf = 'Failed'
        if sub_chest_right_frame_assert_res['res']['status_code'] != 200:
            sub_chest_right_frame_assert_pf = 'Failed'
        # if sub_head_front_frame_assert_res['res']['status_code'] != 200:
        #     sub_head_front_frame_assert_pf = 'Failed'
        if sub_waist_front_frame_assert_res['res']['status_code'] != 200:
            sub_waist_front_frame_assert_pf = 'Failed'
        result["ros_sub_lidar_frame_assert_result"] = ros_sub_lidar_frame_assert_pf
        result["sub_fish_eye_left_frame_assert_result"] = sub_chest_left_frame_assert_pf
        result["sub_fish_eye_right_frame_assert_result"] = sub_chest_right_frame_assert_pf
        # result["sub_camera_head_frame_assert_result"] = sub_head_front_frame_assert_pf
        result["sub_camera_waist_frame_assert_result"] = sub_waist_front_frame_assert_pf
        # ============================ SUB HAL frame rate end ==================================

        # ============================ AIMA PUB HAL frame rate start ==================================
        lidar_frame_result = runner.get_point_cloud_frame_rate('/aima/hal/lidar/neck/pointcloud')
        xunfei_frame_result = runner.get_aima_pub_sub_frame_rate('/aima/hal/camera/interactive/color')
        pub_fish_eye_chest_left_result = runner.get_pub_topic_frame_rate(
            '/aima/hal/fish_eye_camera/chest_left/color')
        pub_fish_eye_chest_right_result = runner.get_pub_topic_frame_rate(
            '/aima/hal/fish_eye_camera/chest_right/color')
        camera_head_front_color_result = runner.get_rgbd_head_color_frame_rate(
            '/aima/hal/rgbd_camera/head_front/color')
        pub_camera_waist_front_color_result = runner.get_pub_topic_frame_rate(
            '/aima/hal/rgbd_camera/waist_front/color')

        pub_lidar_frame_rate = lidar_frame_result['res']['text']['pub_avg_fps']
        aima_sub_lidar_frame_rate = lidar_frame_result['res']['text']['sub_avg_fps']
        pub_xunfei_frame_rate = xunfei_frame_result['res']['text']['pub_avg_fps']
        sub_xunfei_frame_rate = xunfei_frame_result['res']['text']['sub_avg_fps']
        pub_fish_eye_chest_left_frame_rate = pub_fish_eye_chest_left_result['res']['text']
        pub_fish_eye_chest_right_frame_rate = pub_fish_eye_chest_right_result['res']['text']
        pub_camera_head_front_color_frame_rate = camera_head_front_color_result['res']['text']['pub_avg_fps']
        sub_camera_head_front_color_frame_rate = camera_head_front_color_result['res']['text']['sub_avg_fps']
        pub_camera_waist_front_color_frame_rate = pub_camera_waist_front_color_result['res']['text']
        result['pub_lidar_frame_rate'] = pub_lidar_frame_rate
        result['aima_sub_lidar_frame_rate'] = aima_sub_lidar_frame_rate
        result['pub_xunfei_camera_rate'] = pub_xunfei_frame_rate
        result['sub_xunfei_camera_rate'] = sub_xunfei_frame_rate
        result['pub_fish_eye_chest_left_frame_rate'] = pub_fish_eye_chest_left_frame_rate
        result['pub_fish_eye_chest_right_frame_rate'] = pub_fish_eye_chest_right_frame_rate
        result['pub_camera_head_front_color_frame_rate'] = pub_camera_head_front_color_frame_rate
        result['sub_camera_head_front_color_frame_rate'] = sub_camera_head_front_color_frame_rate
        result['pub_camera_waist_front_color_frame_rate'] = pub_camera_waist_front_color_frame_rate

        pub_lidar_frame_assert_res = runner.assert_topic_rate('/aima/hal/lidar/neck/pointcloud', pub_lidar_frame_rate)
        aima_sub_lidar_frame_assert_res = runner.assert_topic_rate('/aima/hal/lidar/neck/pointcloud', aima_sub_lidar_frame_rate)
        pub_xunfei_frame_assert_res = runner.assert_topic_rate('/aima/hal/camera/interactive/color', pub_xunfei_frame_rate)
        sub_xunfei_frame_assert_res = runner.assert_topic_rate('/aima/hal/camera/interactive/color', sub_xunfei_frame_rate)
        pub_chest_left_frame_assert_res = runner.assert_topic_rate('/aima/hal/fish_eye_camera/chest_left/color',
                                                                   pub_fish_eye_chest_left_frame_rate)
        pub_chest_right_frame_assert_res = runner.assert_topic_rate('/aima/hal/fish_eye_camera/chest_right/color',
                                                                    pub_fish_eye_chest_right_frame_rate)
        pub_head_front_frame_assert_res = runner.assert_topic_rate('/aima/hal/rgbd_camera/head_front/color',
                                                                   pub_camera_head_front_color_frame_rate)
        sub_head_front_frame_assert_res = runner.assert_topic_rate('/aima/hal/rgbd_camera/head_front/color',
                                                                   sub_camera_head_front_color_frame_rate)
        pub_waist_front_frame_assert_res = runner.assert_topic_rate('/aima/hal/rgbd_camera/waist_front/color',
                                                                    pub_camera_waist_front_color_frame_rate)

        if aima_sub_lidar_frame_assert_res['res']['status_code'] != 200:
            aima_sub_lidar_frame_assert_pf = 'Failed'
        if sub_head_front_frame_assert_res['res']['status_code'] != 200:
            sub_head_front_frame_assert_pf = 'Failed'
        if sub_xunfei_frame_assert_res['res']['status_code'] != 200:
            sub_xunfei_frame_assert_pf = 'Failed'
        result["aima_sub_lidar_frame_assert_result"] = aima_sub_lidar_frame_assert_pf
        result["sub_camera_head_frame_assert_result"] = sub_head_front_frame_assert_pf
        result["sub_xunfei_camera_assert_result"] = sub_xunfei_frame_assert_pf

        pub_lidar_frame_assert_pf = 'Passed'
        pub_xunfei_frame_assert_pf = 'Passed'
        pub_chest_left_frame_assert_pf = 'Passed'
        pub_chest_right_frame_assert_pf = 'Passed'
        pub_head_front_frame_assert_pf = 'Passed'
        pub_waist_front_frame_assert_pf = 'Passed'
        if pub_lidar_frame_assert_res['res']['status_code'] != 200:
            pub_lidar_frame_assert_pf = 'Failed'
        if pub_xunfei_frame_assert_res['res']['status_code'] != 200:
            pub_xunfei_frame_assert_pf = 'Failed'
        if pub_chest_left_frame_assert_res['res']['status_code'] != 200:
            pub_chest_left_frame_assert_pf = 'Failed'
        if pub_chest_right_frame_assert_res['res']['status_code'] != 200:
            pub_chest_right_frame_assert_pf = 'Failed'
        if pub_head_front_frame_assert_res['res']['status_code'] != 200:
            pub_head_front_frame_assert_pf = 'Failed'
        if pub_waist_front_frame_assert_res['res']['status_code'] != 200:
            pub_waist_front_frame_assert_pf = 'Failed'
        result["pub_lidar_frame_assert_result"] = pub_lidar_frame_assert_pf
        result["pub_xunfei_camera_assert_result"] = pub_xunfei_frame_assert_pf
        result["pub_fish_eye_left_frame_assert_result"] = pub_chest_left_frame_assert_pf
        result["pub_fish_eye_right_frame_assert_result"] = pub_chest_right_frame_assert_pf
        result["pub_camera_head_frame_assert_result"] = pub_head_front_frame_assert_pf
        result["pub_camera_waist_frame_assert_result"] = pub_waist_front_frame_assert_pf
        # ============================AIMA PUB HAL frame rate end ==================================

        # ============================ orin x86 time start ==============================
        orin_time_res = runner.get_orin_datetime()
        orin_datetime = orin_time_res['res']['text']
        result['orin_datetime'] = orin_datetime
        x86_time_res = runner.get_x86_datetime()
        x86_datetime = x86_time_res['res']['text']
        result['x86_datetime'] = x86_datetime
        time_difference_res = runner.get_orin_x86_timestamp_difference(orin_datetime, x86_datetime)
        if time_difference_res['res']['status_code'] != 500:
            result["timestamp_diff"] = -1
        time_difference = time_difference_res['res']['text']
        result["timestamp_diff"] = time_difference
        # ============================ orin x86 time end ==============================

        # ============================ 校验关节角 start ==============================
        body_assert_result = runner.assert_design_body_state()
        body_assert_result_ = "Passed"
        if body_assert_result['res']['status_code'] != 200:
            body_assert_result_ = "Failed"
        result['body_assert_result'] = body_assert_result_
        # ============================ 校验关节角 end ==============================

        # ============================ 查看x86是否关机 start ==============================
        ping_x86.join(1)
        print(f"remark_list: {power_runner.remark_list}")
        if 0 in power_runner.remark_list:
            result['x86_restart_result'] = 'Failed'
        else:
            result['x86_restart_result'] = 'Passed'
        # ============================ 查看x86是否关机 end ==============================

        # ============================ power on duration start =================================
        robot_power_on_duration_res = runner.get_robot_power_on_duration()
        if robot_power_on_duration_res['res']['status_code'] == 200:
            robot_power_on_duration_text = robot_power_on_duration_res['res']['text']
            power_on_duration_list = robot_power_on_duration_text.split('=')
            power_on_duration_str = power_on_duration_list[1].strip()
            power_on_time_list = power_on_duration_str.split('min')
            power_on_minute = int(power_on_time_list[0].strip())
            power_on_seconds = float(power_on_time_list[1].strip().replace("s", ""))
            robot_power_on_duration = power_on_minute * 60 + power_on_seconds
            result['robot_power_on_duration'] = robot_power_on_duration
        else:
            result['robot_power_on_duration'] = 0

        # ============================ power on duration end =================================

        result_list.append(result)
        runner.append_to_csv(result, csv_path)

    def power_switch_case_530(self, config):
        # orin板子 /agibot/data/ota/firmware/v0/entry/bin/cfg/sm.yaml  Manual复制 [activate rc] 为 [activate mc]
        # sudo chmod 666 /dev/ttyUSB0
        runner = AllKeyWords(config)  # 创建runner对象
        result_list = []
        csv_path = os.path.join(config.dataset_output_path, 'result.csv')
        print(config.case_data.data_name)
        result = {"case_name": config.case_data.data_name, "restart_time": '',
                  'ping_orin_result':'',
                  'manual_result': '', "sys_pass_time": '',
                  'robot_power_on_duration': '', "orin_wifi_result": '',"orin_wifi_pass_time": '',
                  "action_result": '', "action_pass_time": '',

                  "power_on_to_sys_pass_duration": '',
                  "power_on_to_action_pass_duration": '',
                  "orin_datetime": '', "x86_datetime": '', "timestamp_diff": '', "body_assert_result": ''}

        restart_thread = threading.Thread(target=runner.restart_power_board)
        restart_thread.start()
        print("restart done")
        ping_orin_res = runner.until_ping_orin_to_failed_then_break()  # ping orin至失败，说明关机了
        if ping_orin_res['res']['status_code'] != 200:
            return
        restart_time = datetime.now().strftime("%Y%m%dT%H%M%S")  # 记录关机时间
        restart_timestamp = datetime.strptime(restart_time, "%Y%m%dT%H%M%S").timestamp()
        result['restart_time'] = restart_time
        # ============================ ping 192.168.2.50 start ==============================
        ping_orin_res = runner.until_ping_orin_to_pass_then_break()
        if ping_orin_res['res']['status_code'] == 200:
            result['ping_orin_result'] = 'Passed'
        else:
            result['ping_orin_result'] = 'Failed'
            result_list.append(result)
            runner.append_to_csv(result, csv_path)
            return
        # ============================ ping 192.168.2.50 end ==============================

        # ============================ manual start ==============================
        sys_res = runner.until_system_status_to_manual_then_break()  # 4、状态系统检查
        manual_result = "Passed"
        if sys_res['res']['status_code'] != 200:
            manual_result = "Failed"
        sys_res_second = runner.until_system_status_to_manual_then_break()  # 第二次系统检查

        result['manual_result'] = manual_result
        sys_pass_time = datetime.now().strftime("%Y%m%dT%H%M%S")  # 5、记录系统状态检查成功时间
        sys_pass_timestamp = datetime.strptime(sys_pass_time, "%Y%m%dT%H%M%S").timestamp()
        power_on_to_sys_pass_duration = sys_pass_timestamp - restart_timestamp
        result['sys_pass_time'] = sys_pass_time
        result['power_on_to_sys_pass_duration'] = power_on_to_sys_pass_duration

        if sys_res_second['res']['status_code'] != 200:
            start_dt_object = datetime.fromtimestamp(restart_timestamp)
            start_time = start_dt_object.strftime("%Y-%m-%d %H:%M:%S")
            end_dt_object = datetime.fromtimestamp(datetime.now().timestamp())
            end_time = end_dt_object.strftime("%Y-%m-%d %H:%M:%S")
            runner.push_orin_log_to_platform(start_time, end_time)  # 上传系统日志
        # ============================ manual end ==============================

        # ============================ wifi start ==============================
        wifi_res = runner.until_wifi_ping_baidu_pass_then_break()  # 6、检查wifi状态
        orin_wifi_result = "Passed"
        if wifi_res['res']['status_code'] != 200:
            orin_wifi_result = "Failed"
            result['orin_wifi_result'] = orin_wifi_result
            result_list.append(result)
            runner.append_to_csv(result, csv_path)
            return
        result['orin_wifi_result'] = orin_wifi_result
        orin_wifi_pass_time = datetime.now().strftime("%Y%m%dT%H%M%S")  # 7、记录wifi状态检查成功时间
        result['orin_wifi_pass_time'] = orin_wifi_pass_time
        # ============================ wifi end ==============================

        # ============================ action start ==============================
        action_res = runner.until_action_status_to_joint_default_then_break()  # 8、检查action状态
        action_result = "Passed"
        if action_res['res']['status_code'] != 200:
            action_result = "Failed"
            result['action_result'] = action_result
            result_list.append(result)
            runner.append_to_csv(result, csv_path)
            return
        result['action_result'] = action_result
        action_pass_time = datetime.now().strftime("%Y%m%dT%H%M%S")  # 9、记录action状态检查成功时间
        result['action_pass_time'] = action_pass_time
        action_pass_timestamp = datetime.strptime(action_pass_time, "%Y%m%dT%H%M%S").timestamp()
        power_on_to_action_pass_duration = action_pass_timestamp - restart_timestamp
        result['power_on_to_action_pass_duration'] = power_on_to_action_pass_duration
        # ============================ action end ==============================

        # ============================ orin x86 time start ==============================
        orin_time_res = runner.get_orin_datetime()
        orin_datetime = orin_time_res['res']['text']
        result['orin_datetime'] = orin_datetime
        x86_time_res = runner.get_x86_datetime()
        x86_datetime = x86_time_res['res']['text']
        result['x86_datetime'] = x86_datetime
        time_difference_res = runner.get_orin_x86_timestamp_difference(orin_datetime, x86_datetime)
        if time_difference_res['res']['status_code'] != 500:
            result["timestamp_diff"] = -1
        time_difference = time_difference_res['res']['text']
        result["timestamp_diff"] = time_difference
        # ============================ orin x86 time end ==============================

        # ============================ 校验关节角 start ==============================
        body_assert_result = runner.assert_design_body_state()
        body_assert_result_ = "Passed"
        if body_assert_result['res']['status_code'] != 200:
            body_assert_result_ = "Failed"
        result['body_assert_result'] = body_assert_result_
        # ============================ 校验关节角 end ==============================

        # ============================ power on duration start =================================
        robot_power_on_duration_res = runner.get_robot_power_on_duration()
        if robot_power_on_duration_res['res']['status_code'] == 200:
            robot_power_on_duration_text = robot_power_on_duration_res['res']['text']
            power_on_duration_list = robot_power_on_duration_text.split('=')
            power_on_duration_str = power_on_duration_list[1].strip()
            result['robot_power_on_duration'] = power_on_duration_str
        else:
            result['robot_power_on_duration'] = 0

        # ============================ power on duration end =================================
        result_list.append(result)
        runner.append_to_csv(result, csv_path)

    def power_switch_case_by_restart_power_board(self, config):
        # orin板子 /agibot/data/ota/firmware/v0/entry/bin/cfg/sm.yaml  Manual复制 [activate rc] 为 [activate mc]
        # sudo chmod 666 /dev/ttyUSB0
        runner = AllKeyWords(config)  # 创建runner对象
        result_list = []
        csv_path = os.path.join(config.dataset_output_path, 'result.csv')
        print(config.case_data.data_name)
        result = {"case_name": config.case_data.data_name, "restart_time": '',
                  'ping_orin_result':'', 'orin_ping_x86_result': '',
                  'x86_restart_result': '','manual_result': '', "sys_pass_time": '',
                  'robot_power_on_duration': '', "orin_wifi_result": '',"orin_wifi_pass_time": '',
                  'x86_wifi_result': '', 'x86_wifi_pass_time': '',
                  'orin_em_result': '','orin_em_text': '', 'x86_em_result':'', 'x86_em_text': '',
                  "action_result": '', "action_pass_time": '',
                  "ros_sub_lidar_frame_rate": '', "ros_sub_lidar_frame_assert_result": '',
                  "aima_sub_lidar_frame_rate": '', "aima_sub_lidar_frame_assert_result": '',
                  "sub_xunfei_camera_rate": '', "sub_xunfei_camera_assert_result": '',
                  "sub_fish_eye_chest_left_frame_rate": '', "sub_fish_eye_left_frame_assert_result": '',
                  "sub_fish_eye_chest_right_frame_rate": '', "sub_fish_eye_right_frame_assert_result": '',
                  "sub_camera_head_front_color_frame_rate": '', "sub_camera_head_frame_assert_result": '',
                  "sub_camera_waist_front_color_frame_rate": '', "sub_camera_waist_frame_assert_result": '',

                  "pub_lidar_frame_rate": '', "pub_lidar_frame_assert_result": '',
                  "pub_xunfei_camera_rate": '', "pub_xunfei_camera_assert_result": '',
                  "pub_fish_eye_chest_left_frame_rate": '', "pub_fish_eye_left_frame_assert_result": '',
                  "pub_fish_eye_chest_right_frame_rate": '', "pub_fish_eye_right_frame_assert_result": '',
                  "pub_camera_head_front_color_frame_rate": '', "pub_camera_head_frame_assert_result": '',
                  "pub_camera_waist_front_color_frame_rate": '', "pub_camera_waist_frame_assert_result": '',

                  "power_on_to_sys_pass_duration": '',
                  "power_on_to_action_pass_duration": '',
                  "orin_datetime": '', "x86_datetime": '', "timestamp_diff": '',"body_assert_result": ''}

        restart_thread = threading.Thread(target=runner.restart_power_board)
        restart_thread.start()
        print("restart done")
        ping_orin_res = runner.until_ping_orin_to_failed_then_break()  # ping orin至失败，说明关机了
        if ping_orin_res['res']['status_code'] != 200:
            return
        restart_time = datetime.now().strftime("%Y%m%dT%H%M%S")  # 记录关机时间
        restart_timestamp = datetime.strptime(restart_time, "%Y%m%dT%H%M%S").timestamp()
        result['restart_time'] = restart_time
        # ============================ ping 192.168.2.50 start ==============================
        ping_orin_res = runner.until_ping_orin_to_pass_then_break()
        if ping_orin_res['res']['status_code'] == 200:
            result['ping_orin_result'] = 'Passed'
        else:
            result['ping_orin_result'] = 'Failed'
            result_list.append(result)
            runner.append_to_csv(result, csv_path)
            return
        # ============================ ping 192.168.2.50 end ==============================

        # ============================ orin ping x86 start ==============================
        orin_ping_x86_res = runner.until_orin_ping_x86_to_pass_then_break()
        if orin_ping_x86_res['res']['status_code'] == 200:
            result['orin_ping_x86_result'] = 'Passed'
        else:
            result['orin_ping_x86_result'] = 'Failed'
            result_list.append(result)
            runner.append_to_csv(result, csv_path)
            return
        # ============================ orin ping x86 end ==============================

        # ============================ manual start ==============================
        sys_res = runner.until_system_status_to_manual_then_break()  # 4、状态系统检查
        manual_result = "Passed"
        if sys_res['res']['status_code'] != 200:
            manual_result = "Failed"
        sys_res_second = runner.until_system_status_to_manual_then_break()  # 第二次系统检查

        result['manual_result'] = manual_result
        sys_pass_time = datetime.now().strftime("%Y%m%dT%H%M%S")  # 5、记录系统状态检查成功时间
        sys_pass_timestamp = datetime.strptime(sys_pass_time, "%Y%m%dT%H%M%S").timestamp()
        power_on_to_sys_pass_duration = sys_pass_timestamp - restart_timestamp
        result['sys_pass_time'] = sys_pass_time
        result['power_on_to_sys_pass_duration'] = power_on_to_sys_pass_duration

        if sys_res_second['res']['status_code'] != 200:
            start_dt_object = datetime.fromtimestamp(restart_timestamp)
            start_time = start_dt_object.strftime("%Y-%m-%d %H:%M:%S")
            end_dt_object = datetime.fromtimestamp(datetime.now().timestamp())
            end_time = end_dt_object.strftime("%Y-%m-%d %H:%M:%S")
            runner.push_orin_log_to_platform(start_time, end_time)  # 上传系统日志
        # ============================ manual end ==============================

        # ============================ ping x86 subprocess start ================================
        power_runner = BasicPowerSwitch(config)
        ping_x86 = threading.Thread(target=power_runner.threading_ping_x86, daemon=True)
        ping_x86.start()
        # ============================ ping x86 subprocess end ================================

        # ============================ wifi start ==============================
        orin_wifi_res = runner.until_wifi_ping_baidu_pass_then_break()  # 6、检查wifi状态
        orin_wifi_result = "Passed"
        if orin_wifi_res['res']['status_code'] != 200:
            orin_wifi_result = "Failed"
            result['orin_wifi_result'] = orin_wifi_result
            result_list.append(result)
            runner.append_to_csv(result, csv_path)
        result['orin_wifi_result'] = orin_wifi_result
        orin_wifi_pass_time = datetime.now().strftime("%Y%m%dT%H%M%S")  # 记录wifi状态检查成功时间
        result['orin_wifi_pass_time'] = orin_wifi_pass_time

        x86_wifi_res = runner.until_x86_wifi_ping_baidu_pass_then_break()  # x86 Ping 百度
        x86_wifi_result = 'Passed'
        if x86_wifi_res['res']['status_code'] != 200:
            x86_wifi_result = "Failed"
            result['x86_wifi_result'] = x86_wifi_result
            result_list.append(result)
            runner.append_to_csv(result, csv_path)
        result['x86_wifi_result'] = x86_wifi_result
        x86_wifi_pass_time = datetime.now().strftime("%Y%m%dT%H%M%S")  # 记录wifi状态检查成功时间
        result['x86_wifi_pass_time'] = x86_wifi_pass_time
        # ============================ wifi end ==============================

        # ============================ 查看em是否有死亡进程 ==========================
        orin_em_res = runner.check_em_dead_process(config.common_config.orin_ip)
        x86_em_res = runner.check_em_dead_process(config.common_config.x86_ip)
        orin_em_result = 'Passed'
        x86_em_result = 'Passed'

        if orin_em_res['res']['status_code'] == 200:
            if 'Running' in orin_em_res['res']['text']:
                orin_em_result = 'Failed'
        else:
            orin_em_result = 'Failed'
        if x86_em_res['res']['status_code'] == 200:
            if 'Running' in x86_em_res['res']['text']:
                x86_em_result = 'Failed'
        else:
            x86_em_result = 'Failed'
        result['orin_em_result'] = orin_em_result
        result['orin_em_text'] = orin_em_res['res']['text']
        result['x86_em_result'] = x86_em_result
        result['x86_em_text'] = x86_em_res['res']['text']

        # ============================ action start ==============================
        action_res = runner.until_action_status_to_rl_joint_default_then_break()  # 8、检查action状态
        action_result = "Passed"
        if action_res['res']['status_code'] != 200:
            action_result = "Failed"
            result['action_result'] = action_result
            result_list.append(result)
            runner.append_to_csv(result, csv_path)
            return
        result['action_result'] = action_result
        action_pass_time = datetime.now().strftime("%Y%m%dT%H%M%S")  # 9、记录action状态检查成功时间
        result['action_pass_time'] = action_pass_time
        action_pass_timestamp = datetime.strptime(action_pass_time, "%Y%m%dT%H%M%S").timestamp()
        power_on_to_action_pass_duration = action_pass_timestamp - restart_timestamp
        result['power_on_to_action_pass_duration'] = power_on_to_action_pass_duration

        # ============================ action end ==============================

        # ============================ ROS SUB HAL frame rate start ==================================
        ros_sub_lidar_frame_result = runner.get_sub_topic_frame_rate('/aima/hal/lidar/neck/pointcloud')
        sub_fish_eye_chest_left_result = runner.get_sub_topic_frame_rate('/aima/hal/fish_eye_camera/chest_left/color')
        sub_fish_eye_chest_right_result = runner.get_sub_topic_frame_rate('/aima/hal/fish_eye_camera/chest_right/color')
        # sub_camera_head_front_color_result = runner.get_sub_topic_frame_rate('/aima/hal/rgbd_camera/head_front/color')
        sub_camera_waist_front_color_result = runner.get_sub_topic_frame_rate('/aima/hal/rgbd_camera/waist_front/color')

        ros_sub_lidar_frame_rate = ros_sub_lidar_frame_result['res']['text']
        sub_fish_eye_chest_left_frame_rate = sub_fish_eye_chest_left_result['res']['text']
        sub_fish_eye_chest_right_frame_rate = sub_fish_eye_chest_right_result['res']['text']
        # sub_camera_head_front_color_frame_rate = sub_camera_head_front_color_result['res']['text']
        sub_camera_waist_front_color_frame_rate = sub_camera_waist_front_color_result['res']['text']
        result['ros_sub_lidar_frame_rate'] = ros_sub_lidar_frame_rate
        result['sub_fish_eye_chest_left_frame_rate'] = sub_fish_eye_chest_left_frame_rate
        result['sub_fish_eye_chest_right_frame_rate'] = sub_fish_eye_chest_right_frame_rate
        # result['sub_camera_head_front_color_frame_rate'] = sub_camera_head_front_color_frame_rate
        result['sub_camera_waist_front_color_frame_rate'] = sub_camera_waist_front_color_frame_rate

        ros_sub_lidar_frame_assert_res = runner.assert_topic_rate('/aima/hal/lidar/neck/pointcloud', ros_sub_lidar_frame_rate)
        sub_chest_left_frame_assert_res = runner.assert_topic_rate('/aima/hal/fish_eye_camera/chest_left/color',
                                                                   sub_fish_eye_chest_left_frame_rate)
        sub_chest_right_frame_assert_res = runner.assert_topic_rate('/aima/hal/fish_eye_camera/chest_right/color',
                                                                    sub_fish_eye_chest_right_frame_rate)
        # sub_head_front_frame_assert_res = runner.assert_topic_rate('/aima/hal/rgbd_camera/head_front/color',
        #                                                            sub_camera_head_front_color_frame_rate)
        sub_waist_front_frame_assert_res = runner.assert_topic_rate('/aima/hal/rgbd_camera/waist_front/color',
                                                                    sub_camera_waist_front_color_frame_rate)
        ros_sub_lidar_frame_assert_pf = 'Passed'
        aima_sub_lidar_frame_assert_pf = 'Passed'
        sub_xunfei_frame_assert_pf = 'Passed'
        sub_chest_left_frame_assert_pf = 'Passed'
        sub_chest_right_frame_assert_pf = 'Passed'
        sub_head_front_frame_assert_pf = 'Passed'
        sub_waist_front_frame_assert_pf = 'Passed'
        if ros_sub_lidar_frame_assert_res['res']['status_code'] != 200:
            ros_sub_lidar_frame_assert_pf = 'Failed'
        if sub_chest_left_frame_assert_res['res']['status_code'] != 200:
            sub_chest_left_frame_assert_pf = 'Failed'
        if sub_chest_right_frame_assert_res['res']['status_code'] != 200:
            sub_chest_right_frame_assert_pf = 'Failed'
        # if sub_head_front_frame_assert_res['res']['status_code'] != 200:
        #     sub_head_front_frame_assert_pf = 'Failed'
        if sub_waist_front_frame_assert_res['res']['status_code'] != 200:
            sub_waist_front_frame_assert_pf = 'Failed'
        result["ros_sub_lidar_frame_assert_result"] = ros_sub_lidar_frame_assert_pf
        result["sub_fish_eye_left_frame_assert_result"] = sub_chest_left_frame_assert_pf
        result["sub_fish_eye_right_frame_assert_result"] = sub_chest_right_frame_assert_pf
        # result["sub_camera_head_frame_assert_result"] = sub_head_front_frame_assert_pf
        result["sub_camera_waist_frame_assert_result"] = sub_waist_front_frame_assert_pf
        # ============================ SUB HAL frame rate end ==================================

        # ============================ AIMA PUB HAL frame rate start ==================================
        lidar_frame_result = runner.get_point_cloud_frame_rate('/aima/hal/lidar/neck/pointcloud')
        xunfei_frame_result = runner.get_aima_pub_sub_frame_rate('/aima/hal/camera/interactive/color')
        pub_fish_eye_chest_left_result = runner.get_pub_topic_frame_rate(
            '/aima/hal/fish_eye_camera/chest_left/color')
        pub_fish_eye_chest_right_result = runner.get_pub_topic_frame_rate(
            '/aima/hal/fish_eye_camera/chest_right/color')
        camera_head_front_color_result = runner.get_rgbd_head_color_frame_rate(
            '/aima/hal/rgbd_camera/head_front/color')
        pub_camera_waist_front_color_result = runner.get_pub_topic_frame_rate(
            '/aima/hal/rgbd_camera/waist_front/color')

        pub_lidar_frame_rate = lidar_frame_result['res']['text']['pub_avg_fps']
        aima_sub_lidar_frame_rate = lidar_frame_result['res']['text']['sub_avg_fps']
        pub_xunfei_frame_rate = xunfei_frame_result['res']['text']['pub_avg_fps']
        sub_xunfei_frame_rate = xunfei_frame_result['res']['text']['sub_avg_fps']
        pub_fish_eye_chest_left_frame_rate = pub_fish_eye_chest_left_result['res']['text']
        pub_fish_eye_chest_right_frame_rate = pub_fish_eye_chest_right_result['res']['text']
        pub_camera_head_front_color_frame_rate = camera_head_front_color_result['res']['text']['pub_avg_fps']
        sub_camera_head_front_color_frame_rate = camera_head_front_color_result['res']['text']['sub_avg_fps']
        pub_camera_waist_front_color_frame_rate = pub_camera_waist_front_color_result['res']['text']
        result['pub_lidar_frame_rate'] = pub_lidar_frame_rate
        result['aima_sub_lidar_frame_rate'] = aima_sub_lidar_frame_rate
        result['pub_xunfei_camera_rate'] = pub_xunfei_frame_rate
        result['sub_xunfei_camera_rate'] = sub_xunfei_frame_rate
        result['pub_fish_eye_chest_left_frame_rate'] = pub_fish_eye_chest_left_frame_rate
        result['pub_fish_eye_chest_right_frame_rate'] = pub_fish_eye_chest_right_frame_rate
        result['pub_camera_head_front_color_frame_rate'] = pub_camera_head_front_color_frame_rate
        result['sub_camera_head_front_color_frame_rate'] = sub_camera_head_front_color_frame_rate
        result['pub_camera_waist_front_color_frame_rate'] = pub_camera_waist_front_color_frame_rate

        pub_lidar_frame_assert_res = runner.assert_topic_rate('/aima/hal/lidar/neck/pointcloud', pub_lidar_frame_rate)
        aima_sub_lidar_frame_assert_res = runner.assert_topic_rate('/aima/hal/lidar/neck/pointcloud', aima_sub_lidar_frame_rate)
        pub_xunfei_frame_assert_res = runner.assert_topic_rate('/aima/hal/camera/interactive/color', pub_xunfei_frame_rate)
        sub_xunfei_frame_assert_res = runner.assert_topic_rate('/aima/hal/camera/interactive/color', sub_xunfei_frame_rate)
        pub_chest_left_frame_assert_res = runner.assert_topic_rate('/aima/hal/fish_eye_camera/chest_left/color',
                                                                   pub_fish_eye_chest_left_frame_rate)
        pub_chest_right_frame_assert_res = runner.assert_topic_rate('/aima/hal/fish_eye_camera/chest_right/color',
                                                                    pub_fish_eye_chest_right_frame_rate)
        pub_head_front_frame_assert_res = runner.assert_topic_rate('/aima/hal/rgbd_camera/head_front/color',
                                                                   pub_camera_head_front_color_frame_rate)
        sub_head_front_frame_assert_res = runner.assert_topic_rate('/aima/hal/rgbd_camera/head_front/color',
                                                                   sub_camera_head_front_color_frame_rate)
        pub_waist_front_frame_assert_res = runner.assert_topic_rate('/aima/hal/rgbd_camera/waist_front/color',
                                                                    pub_camera_waist_front_color_frame_rate)

        if aima_sub_lidar_frame_assert_res['res']['status_code'] != 200:
            aima_sub_lidar_frame_assert_pf = 'Failed'
        if sub_head_front_frame_assert_res['res']['status_code'] != 200:
            sub_head_front_frame_assert_pf = 'Failed'
        if sub_xunfei_frame_assert_res['res']['status_code'] != 200:
            sub_xunfei_frame_assert_pf = 'Failed'
        result["aima_sub_lidar_frame_assert_result"] = aima_sub_lidar_frame_assert_pf
        result["sub_camera_head_frame_assert_result"] = sub_head_front_frame_assert_pf
        result["sub_xunfei_camera_assert_result"] = sub_xunfei_frame_assert_pf

        pub_lidar_frame_assert_pf = 'Passed'
        pub_xunfei_frame_assert_pf = 'Passed'
        pub_chest_left_frame_assert_pf = 'Passed'
        pub_chest_right_frame_assert_pf = 'Passed'
        pub_head_front_frame_assert_pf = 'Passed'
        pub_waist_front_frame_assert_pf = 'Passed'
        if pub_lidar_frame_assert_res['res']['status_code'] != 200:
            pub_lidar_frame_assert_pf = 'Failed'
        if pub_xunfei_frame_assert_res['res']['status_code'] != 200:
            pub_xunfei_frame_assert_pf = 'Failed'
        if pub_chest_left_frame_assert_res['res']['status_code'] != 200:
            pub_chest_left_frame_assert_pf = 'Failed'
        if pub_chest_right_frame_assert_res['res']['status_code'] != 200:
            pub_chest_right_frame_assert_pf = 'Failed'
        if pub_head_front_frame_assert_res['res']['status_code'] != 200:
            pub_head_front_frame_assert_pf = 'Failed'
        if pub_waist_front_frame_assert_res['res']['status_code'] != 200:
            pub_waist_front_frame_assert_pf = 'Failed'
        result["pub_lidar_frame_assert_result"] = pub_lidar_frame_assert_pf
        result["pub_xunfei_camera_assert_result"] = pub_xunfei_frame_assert_pf
        result["pub_fish_eye_left_frame_assert_result"] = pub_chest_left_frame_assert_pf
        result["pub_fish_eye_right_frame_assert_result"] = pub_chest_right_frame_assert_pf
        result["pub_camera_head_frame_assert_result"] = pub_head_front_frame_assert_pf
        result["pub_camera_waist_frame_assert_result"] = pub_waist_front_frame_assert_pf
        # ============================AIMA PUB HAL frame rate end ==================================

        # ============================ orin x86 time start ==============================
        orin_time_res = runner.get_orin_datetime()
        orin_datetime = orin_time_res['res']['text']
        result['orin_datetime'] = orin_datetime
        x86_time_res = runner.get_x86_datetime()
        x86_datetime = x86_time_res['res']['text']
        result['x86_datetime'] = x86_datetime
        time_difference_res = runner.get_orin_x86_timestamp_difference(orin_datetime, x86_datetime)
        if time_difference_res['res']['status_code'] != 500:
            result["timestamp_diff"] = -1
        time_difference = time_difference_res['res']['text']
        result["timestamp_diff"] = time_difference
        # ============================ orin x86 time end ==============================

        # ============================ 校验关节角 start ==============================
        body_assert_result = runner.assert_design_body_state()
        body_assert_result_ = "Passed"
        if body_assert_result['res']['status_code'] != 200:
            body_assert_result_ = "Failed"
        result['body_assert_result'] = body_assert_result_
        # ============================ 校验关节角 end ==============================

        # ============================ 查看x86是否关机 start ==============================
        ping_x86.join(1)
        print(f"remark_list: {power_runner.remark_list}")
        if 0 in power_runner.remark_list:
            result['x86_restart_result'] = 'Failed'
        else:
            result['x86_restart_result'] = 'Passed'
        # ============================ 查看x86是否关机 end ==============================

        # ============================ power on duration start =================================
        robot_power_on_duration_res = runner.get_robot_power_on_duration()
        if robot_power_on_duration_res['res']['status_code'] == 200:
            robot_power_on_duration_text = robot_power_on_duration_res['res']['text']
            power_on_duration_list = robot_power_on_duration_text.split('=')
            power_on_duration_str = power_on_duration_list[1].strip()
            power_on_time_list = power_on_duration_str.split('min')
            power_on_minute = int(power_on_time_list[0].strip())
            power_on_seconds = float(power_on_time_list[1].strip().replace("s", ""))
            robot_power_on_duration = power_on_minute * 60 + power_on_seconds
            result['robot_power_on_duration'] = robot_power_on_duration
        else:
            result['robot_power_on_duration'] = 0

        # ============================ power on duration end =================================
        restart_thread.join(1)
        result_list.append(result)
        runner.append_to_csv(result, csv_path)


    def power_switch_case_record_bag(self, config):
        # orin板子 /agibot/data/ota/firmware/v0/entry/bin/cfg/sm.yaml  Manual复制 [activate rc] 为 [activate mc]
        # sudo chmod 666 /dev/ttyUSB0
        runner = AllKeyWords(config)  # 创建runner对象
        result_list = []
        csv_path = os.path.join(config.dataset_output_path, 'result.csv')
        print(config.case_data.data_name)
        result = {"case_name": config.case_data.data_name, "power_off_time": '', "power_on_time": '',
                  'ping_orin_result':'', 'orin_ping_x86_result': '',
                  'x86_restart_result': '','manual_result': '', "sys_pass_time": '',
                  'robot_power_on_duration': '', "orin_wifi_result": '',"orin_wifi_pass_time": '',
                  'x86_wifi_result': '', 'x86_wifi_pass_time': '',
                  "action_result": '', "action_pass_time": '',
                  "ros_sub_lidar_frame_rate": '', "ros_sub_lidar_frame_assert_result": '',
                  "aima_sub_lidar_frame_rate": '', "aima_sub_lidar_frame_assert_result": '',
                  "sub_xunfei_camera_rate": '', "sub_xunfei_camera_assert_result": '',
                  "sub_fish_eye_chest_left_frame_rate": '', "sub_fish_eye_left_frame_assert_result": '',
                  "sub_fish_eye_chest_right_frame_rate": '', "sub_fish_eye_right_frame_assert_result": '',
                  "sub_camera_head_front_color_frame_rate": '', "sub_camera_head_frame_assert_result": '',
                  "sub_camera_waist_front_color_frame_rate": '', "sub_camera_waist_frame_assert_result": '',

                  "pub_lidar_frame_rate": '', "pub_lidar_frame_assert_result": '',
                  "pub_xunfei_camera_rate": '', "pub_xunfei_camera_assert_result": '',
                  "pub_fish_eye_chest_left_frame_rate": '', "pub_fish_eye_left_frame_assert_result": '',
                  "pub_fish_eye_chest_right_frame_rate": '', "pub_fish_eye_right_frame_assert_result": '',
                  "pub_camera_head_front_color_frame_rate": '', "pub_camera_head_frame_assert_result": '',
                  "pub_camera_waist_front_color_frame_rate": '', "pub_camera_waist_frame_assert_result": '',

                  "wake_up_time": "", "wake_up_result": "",

                  "depth_msg_count": "", "depth_msg_result": "", "depth_msg_bag_dup_count": "", "depth_msg_bag_dup_result": "",
                  "depth_img_dup_count": "", "depth_img_dup_result": "",
                  "color_msg_count": "", "color_msg_result": "", "color_msg_bag_dup_count": "", "color_msg_bag_dup_result": "",
                  "color_img_dup_count": "", "color_img_dup_result": "",

                  "power_on_to_sys_pass_duration": '',
                  "power_on_to_action_pass_duration": '',
                  "orin_datetime": '', "x86_datetime": '', "timestamp_diff": '', "body_assert_result": ''}

        runner.power_off()
        power_off_time = datetime.now().strftime("%Y%m%dT%H%M%S")  # 记录关机时间
        result['power_off_time'] = power_off_time

        time.sleep(20)
        runner.power_on()
        power_on_time = datetime.now().strftime("%Y%m%dT%H%M%S")  # 3、记录开机时间
        result['power_on_time'] = power_on_time
        power_on_timestamp = datetime.strptime(power_on_time, "%Y%m%dT%H%M%S").timestamp()

        # ============================ ping 192.168.2.50 start ==============================
        ping_orin_res = runner.until_ping_orin_to_pass_then_break()
        if ping_orin_res['res']['status_code'] == 200:
            result['ping_orin_result'] = 'Passed'
        else:
            result['ping_orin_result'] = 'Failed'
            result_list.append(result)
            runner.append_to_csv(result, csv_path)
            return
        # ============================ ping 192.168.2.50 end ==============================

        # ============================ orin ping x86 start ==============================
        orin_ping_x86_res = runner.until_orin_ping_x86_to_pass_then_break()
        if orin_ping_x86_res['res']['status_code'] == 200:
            result['orin_ping_x86_result'] = 'Passed'
        else:
            result['orin_ping_x86_result'] = 'Failed'
            result_list.append(result)
            runner.append_to_csv(result, csv_path)
            return
        # ============================ orin ping x86 end ==============================

        # ============================ manual start ==============================
        sys_res = runner.until_system_status_to_manual_then_break()  # 4、状态系统检查
        manual_result = "Passed"
        if sys_res['res']['status_code'] != 200:
            manual_result = "Failed"
        sys_res_second = runner.until_system_status_to_manual_then_break()  # 第二次系统检查
        result['manual_result'] = manual_result
        sys_pass_time = datetime.now().strftime("%Y%m%dT%H%M%S")  # 5、记录系统状态检查成功时间
        sys_pass_timestamp = datetime.strptime(sys_pass_time, "%Y%m%dT%H%M%S").timestamp()
        power_on_to_sys_pass_duration = sys_pass_timestamp - power_on_timestamp
        result['sys_pass_time'] = sys_pass_time
        result['power_on_to_sys_pass_duration'] = power_on_to_sys_pass_duration
        if sys_res_second['res']['status_code'] != 200:
            start_dt_object = datetime.fromtimestamp(power_on_timestamp)
            start_time = start_dt_object.strftime("%Y-%m-%d %H:%M:%S")
            end_dt_object = datetime.fromtimestamp(datetime.now().timestamp())
            end_time = end_dt_object.strftime("%Y-%m-%d %H:%M:%S")
            runner.push_orin_log_to_platform(start_time, end_time)  # 上传系统日志
        # ============================ manual end ==============================

        # ============================ ping x86 subprocess start ================================
        power_runner = BasicPowerSwitch(config)
        ping_x86 = threading.Thread(target=power_runner.threading_ping_x86, daemon=True)
        ping_x86.start()
        # ============================ ping x86 subprocess end ================================

        # ============================ wifi start ==============================
        wifi_res = runner.until_wifi_ping_baidu_pass_then_break()  # 6、检查wifi状态
        orin_wifi_result = "Passed"
        if wifi_res['res']['status_code'] != 200:
            orin_wifi_result = "Failed"
            result['orin_wifi_result'] = orin_wifi_result
            result_list.append(result)
            runner.append_to_csv(result, csv_path)
            return
        result['orin_wifi_result'] = orin_wifi_result
        orin_wifi_pass_time = datetime.now().strftime("%Y%m%dT%H%M%S")  # 7、记录wifi状态检查成功时间
        result['orin_wifi_pass_time'] = orin_wifi_pass_time

        x86_wifi_res = runner.until_x86_wifi_ping_baidu_pass_then_break()  # x86 Ping 百度
        x86_wifi_result = 'Passed'
        if x86_wifi_res['res']['status_code'] != 200:
            x86_wifi_result = "Failed"
            result['x86_wifi_result'] = x86_wifi_result
            result_list.append(result)
            runner.append_to_csv(result, csv_path)
            return
        result['x86_wifi_result'] = x86_wifi_result
        x86_wifi_pass_time = datetime.now().strftime("%Y%m%dT%H%M%S")  # 记录wifi状态检查成功时间
        result['x86_wifi_pass_time'] = x86_wifi_pass_time
        # ============================ wifi end ==============================

        # ============================ action start ==============================
        action_res = runner.until_action_status_to_rl_joint_default_then_break()  # 8、检查action状态
        action_result = "Passed"
        if action_res['res']['status_code'] != 200:
            action_result = "Failed"
            result['action_result'] = action_result
            result_list.append(result)
            runner.append_to_csv(result, csv_path)
            return
        result['action_result'] = action_result
        action_pass_time = datetime.now().strftime("%Y%m%dT%H%M%S")  # 9、记录action状态检查成功时间
        result['action_pass_time'] = action_pass_time
        action_pass_timestamp = datetime.strptime(action_pass_time, "%Y%m%dT%H%M%S").timestamp()
        power_on_to_action_pass_duration = action_pass_timestamp - power_on_timestamp
        result['power_on_to_action_pass_duration'] = power_on_to_action_pass_duration
        # ============================ action end ==============================

        # ============================ wake_up start ==============================
        wake_up_file_path = '/home/zy/Downloads/wakeup.wav'
        wake_up_thread = threading.Thread(target=runner.start_voice_wake_up, args=(wake_up_file_path, ))
        wake_up_thread.start()
        # ============================  wake_up end  ==============================

        # ============================ record bag start ==============================
        ssh_path = '/agibot/data/hongtao/bag'
        case_dir = os.path.join(config.dataset_output_path, config.case_data.data_name)
        topic_name_depth = '/aima/hal/rgbd_camera/head_front/depth'
        topic_name_color = '/aima/hal/rgbd_camera/head_front/color'

        depth_csv_dir = os.path.join(case_dir, topic_name_depth.replace("/", "_"))
        depth_dual_timestamp_analysis_path = os.path.join(depth_csv_dir, 'dual_timestamp_analysis.csv')
        depth_report_path = os.path.join(depth_csv_dir, 'report.txt')

        color_csv_dir = os.path.join(case_dir, topic_name_color.replace("/", "_"))
        color_dual_timestamp_analysis_path = os.path.join(color_csv_dir, 'dual_timestamp_analysis.csv')
        color_report_path = os.path.join(color_csv_dir, 'report.txt')

        record_threading = threading.Thread(target=runner.start_record_ros2_bag)
        record_threading.start()
        # ============================ record bag end ==============================

        # ============================ ROS SUB HAL frame rate start ==================================
        ros_sub_lidar_frame_result = runner.get_sub_topic_frame_rate('/aima/hal/lidar/neck/pointcloud')
        sub_fish_eye_chest_left_result = runner.get_sub_topic_frame_rate('/aima/hal/fish_eye_camera/chest_left/color')
        sub_fish_eye_chest_right_result = runner.get_sub_topic_frame_rate('/aima/hal/fish_eye_camera/chest_right/color')
        # sub_camera_head_front_color_result = runner.get_sub_topic_frame_rate('/aima/hal/rgbd_camera/head_front/color')
        sub_camera_waist_front_color_result = runner.get_sub_topic_frame_rate('/aima/hal/rgbd_camera/waist_front/color')

        ros_sub_lidar_frame_rate = ros_sub_lidar_frame_result['res']['text']
        sub_fish_eye_chest_left_frame_rate = sub_fish_eye_chest_left_result['res']['text']
        sub_fish_eye_chest_right_frame_rate = sub_fish_eye_chest_right_result['res']['text']
        # sub_camera_head_front_color_frame_rate = sub_camera_head_front_color_result['res']['text']
        sub_camera_waist_front_color_frame_rate = sub_camera_waist_front_color_result['res']['text']
        result['ros_sub_lidar_frame_rate'] = ros_sub_lidar_frame_rate
        result['sub_fish_eye_chest_left_frame_rate'] = sub_fish_eye_chest_left_frame_rate
        result['sub_fish_eye_chest_right_frame_rate'] = sub_fish_eye_chest_right_frame_rate
        # result['sub_camera_head_front_color_frame_rate'] = sub_camera_head_front_color_frame_rate
        result['sub_camera_waist_front_color_frame_rate'] = sub_camera_waist_front_color_frame_rate

        ros_sub_lidar_frame_assert_res = runner.assert_topic_rate('/aima/hal/lidar/neck/pointcloud', ros_sub_lidar_frame_rate)
        sub_chest_left_frame_assert_res = runner.assert_topic_rate('/aima/hal/fish_eye_camera/chest_left/color',
                                                                   sub_fish_eye_chest_left_frame_rate)
        sub_chest_right_frame_assert_res = runner.assert_topic_rate('/aima/hal/fish_eye_camera/chest_right/color',
                                                                    sub_fish_eye_chest_right_frame_rate)
        # sub_head_front_frame_assert_res = runner.assert_topic_rate('/aima/hal/rgbd_camera/head_front/color',
        #                                                            sub_camera_head_front_color_frame_rate)
        sub_waist_front_frame_assert_res = runner.assert_topic_rate('/aima/hal/rgbd_camera/waist_front/color',
                                                                    sub_camera_waist_front_color_frame_rate)
        ros_sub_lidar_frame_assert_pf = 'Passed'
        aima_sub_lidar_frame_assert_pf = 'Passed'
        sub_xunfei_frame_assert_pf = 'Passed'
        sub_chest_left_frame_assert_pf = 'Passed'
        sub_chest_right_frame_assert_pf = 'Passed'
        sub_head_front_frame_assert_pf = 'Passed'
        sub_waist_front_frame_assert_pf = 'Passed'
        if ros_sub_lidar_frame_assert_res['res']['status_code'] != 200:
            ros_sub_lidar_frame_assert_pf = 'Failed'
        if sub_chest_left_frame_assert_res['res']['status_code'] != 200:
            sub_chest_left_frame_assert_pf = 'Failed'
        if sub_chest_right_frame_assert_res['res']['status_code'] != 200:
            sub_chest_right_frame_assert_pf = 'Failed'
        # if sub_head_front_frame_assert_res['res']['status_code'] != 200:
        #     sub_head_front_frame_assert_pf = 'Failed'
        if sub_waist_front_frame_assert_res['res']['status_code'] != 200:
            sub_waist_front_frame_assert_pf = 'Failed'
        result["ros_sub_lidar_frame_assert_result"] = ros_sub_lidar_frame_assert_pf
        result["sub_fish_eye_left_frame_assert_result"] = sub_chest_left_frame_assert_pf
        result["sub_fish_eye_right_frame_assert_result"] = sub_chest_right_frame_assert_pf
        # result["sub_camera_head_frame_assert_result"] = sub_head_front_frame_assert_pf
        result["sub_camera_waist_frame_assert_result"] = sub_waist_front_frame_assert_pf
        # ============================ SUB HAL frame rate end ==================================

        # ============================ AIMA PUB HAL frame rate start ==================================
        lidar_frame_result = runner.get_point_cloud_frame_rate('/aima/hal/lidar/neck/pointcloud')
        xunfei_frame_result = runner.get_aima_pub_sub_frame_rate('/aima/hal/camera/interactive/color')
        pub_fish_eye_chest_left_result = runner.get_pub_topic_frame_rate(
            '/aima/hal/fish_eye_camera/chest_left/color')
        pub_fish_eye_chest_right_result = runner.get_pub_topic_frame_rate(
            '/aima/hal/fish_eye_camera/chest_right/color')
        camera_head_front_color_result = runner.get_rgbd_head_color_frame_rate(
            '/aima/hal/rgbd_camera/head_front/color')
        pub_camera_waist_front_color_result = runner.get_pub_topic_frame_rate(
            '/aima/hal/rgbd_camera/waist_front/color')

        pub_lidar_frame_rate = lidar_frame_result['res']['text']['pub_avg_fps']
        aima_sub_lidar_frame_rate = lidar_frame_result['res']['text']['sub_avg_fps']
        pub_xunfei_frame_rate = xunfei_frame_result['res']['text']['pub_avg_fps']
        sub_xunfei_frame_rate = xunfei_frame_result['res']['text']['sub_avg_fps']
        pub_fish_eye_chest_left_frame_rate = pub_fish_eye_chest_left_result['res']['text']
        pub_fish_eye_chest_right_frame_rate = pub_fish_eye_chest_right_result['res']['text']
        pub_camera_head_front_color_frame_rate = camera_head_front_color_result['res']['text']['pub_avg_fps']
        sub_camera_head_front_color_frame_rate = camera_head_front_color_result['res']['text']['sub_avg_fps']
        pub_camera_waist_front_color_frame_rate = pub_camera_waist_front_color_result['res']['text']
        result['pub_lidar_frame_rate'] = pub_lidar_frame_rate
        result['aima_sub_lidar_frame_rate'] = aima_sub_lidar_frame_rate
        result['pub_xunfei_camera_rate'] = pub_xunfei_frame_rate
        result['sub_xunfei_camera_rate'] = sub_xunfei_frame_rate
        result['pub_fish_eye_chest_left_frame_rate'] = pub_fish_eye_chest_left_frame_rate
        result['pub_fish_eye_chest_right_frame_rate'] = pub_fish_eye_chest_right_frame_rate
        result['pub_camera_head_front_color_frame_rate'] = pub_camera_head_front_color_frame_rate
        result['sub_camera_head_front_color_frame_rate'] = sub_camera_head_front_color_frame_rate
        result['pub_camera_waist_front_color_frame_rate'] = pub_camera_waist_front_color_frame_rate

        pub_lidar_frame_assert_res = runner.assert_topic_rate('/aima/hal/lidar/neck/pointcloud', pub_lidar_frame_rate)
        aima_sub_lidar_frame_assert_res = runner.assert_topic_rate('/aima/hal/lidar/neck/pointcloud', aima_sub_lidar_frame_rate)
        pub_xunfei_frame_assert_res = runner.assert_topic_rate('/aima/hal/camera/interactive/color', pub_xunfei_frame_rate)
        sub_xunfei_frame_assert_res = runner.assert_topic_rate('/aima/hal/camera/interactive/color', sub_xunfei_frame_rate)
        pub_chest_left_frame_assert_res = runner.assert_topic_rate('/aima/hal/fish_eye_camera/chest_left/color',
                                                                   pub_fish_eye_chest_left_frame_rate)
        pub_chest_right_frame_assert_res = runner.assert_topic_rate('/aima/hal/fish_eye_camera/chest_right/color',
                                                                    pub_fish_eye_chest_right_frame_rate)
        pub_head_front_frame_assert_res = runner.assert_topic_rate('/aima/hal/rgbd_camera/head_front/color',
                                                                   pub_camera_head_front_color_frame_rate)
        sub_head_front_frame_assert_res = runner.assert_topic_rate('/aima/hal/rgbd_camera/head_front/color',
                                                                   sub_camera_head_front_color_frame_rate)
        pub_waist_front_frame_assert_res = runner.assert_topic_rate('/aima/hal/rgbd_camera/waist_front/color',
                                                                    pub_camera_waist_front_color_frame_rate)

        if aima_sub_lidar_frame_assert_res['res']['status_code'] != 200:
            aima_sub_lidar_frame_assert_pf = 'Failed'
        if sub_head_front_frame_assert_res['res']['status_code'] != 200:
            sub_head_front_frame_assert_pf = 'Failed'
        if sub_xunfei_frame_assert_res['res']['status_code'] != 200:
            sub_xunfei_frame_assert_pf = 'Failed'
        result["aima_sub_lidar_frame_assert_result"] = aima_sub_lidar_frame_assert_pf
        result["sub_camera_head_frame_assert_result"] = sub_head_front_frame_assert_pf
        result["sub_xunfei_camera_assert_result"] = sub_xunfei_frame_assert_pf

        pub_lidar_frame_assert_pf = 'Passed'
        pub_xunfei_frame_assert_pf = 'Passed'
        pub_chest_left_frame_assert_pf = 'Passed'
        pub_chest_right_frame_assert_pf = 'Passed'
        pub_head_front_frame_assert_pf = 'Passed'
        pub_waist_front_frame_assert_pf = 'Passed'
        if pub_lidar_frame_assert_res['res']['status_code'] != 200:
            pub_lidar_frame_assert_pf = 'Failed'
        if pub_xunfei_frame_assert_res['res']['status_code'] != 200:
            pub_xunfei_frame_assert_pf = 'Failed'
        if pub_chest_left_frame_assert_res['res']['status_code'] != 200:
            pub_chest_left_frame_assert_pf = 'Failed'
        if pub_chest_right_frame_assert_res['res']['status_code'] != 200:
            pub_chest_right_frame_assert_pf = 'Failed'
        if pub_head_front_frame_assert_res['res']['status_code'] != 200:
            pub_head_front_frame_assert_pf = 'Failed'
        if pub_waist_front_frame_assert_res['res']['status_code'] != 200:
            pub_waist_front_frame_assert_pf = 'Failed'
        result["pub_lidar_frame_assert_result"] = pub_lidar_frame_assert_pf
        result["pub_xunfei_camera_assert_result"] = pub_xunfei_frame_assert_pf
        result["pub_fish_eye_left_frame_assert_result"] = pub_chest_left_frame_assert_pf
        result["pub_fish_eye_right_frame_assert_result"] = pub_chest_right_frame_assert_pf
        result["pub_camera_head_frame_assert_result"] = pub_head_front_frame_assert_pf
        result["pub_camera_waist_frame_assert_result"] = pub_waist_front_frame_assert_pf
        # ============================AIMA PUB HAL frame rate end ==================================

        # ============================ orin x86 time start ==============================
        orin_time_res = runner.get_orin_datetime()
        orin_datetime = orin_time_res['res']['text']
        result['orin_datetime'] = orin_datetime
        x86_time_res = runner.get_x86_datetime()
        x86_datetime = x86_time_res['res']['text']
        result['x86_datetime'] = x86_datetime
        time_difference_res = runner.get_orin_x86_timestamp_difference(orin_datetime, x86_datetime)
        if time_difference_res['res']['status_code'] != 500:
            result["timestamp_diff"] = -1
        time_difference = time_difference_res['res']['text']
        result["timestamp_diff"] = time_difference
        # ============================ orin x86 time end ==============================

        # ============================ 校验关节角 start ==============================
        body_assert_result = runner.assert_design_body_state()
        body_assert_result_ = "Passed"
        if body_assert_result['res']['status_code'] != 200:
            body_assert_result_ = "Failed"
        result['body_assert_result'] = body_assert_result_
        # ============================ 校验关节角 end ==============================

        # ============================ 查看x86是否关机 start ==============================
        ping_x86.join(1)
        print(f"remark_list: {power_runner.remark_list}")
        if 0 in power_runner.remark_list:
            result['x86_restart_result'] = 'Failed'
        else:
            result['x86_restart_result'] = 'Passed'
        # ============================ 查看x86是否关机 end ==============================

        # ============================ power on duration start =================================
        robot_power_on_duration_res = runner.get_robot_power_on_duration()
        if robot_power_on_duration_res['res']['status_code'] == 200:
            robot_power_on_duration_text = robot_power_on_duration_res['res']['text']
            power_on_duration_list = robot_power_on_duration_text.split('=')
            power_on_duration_str = power_on_duration_list[1].strip()
            power_on_time_list = power_on_duration_str.split('min')
            power_on_minute = int(power_on_time_list[0].strip())
            power_on_seconds = float(power_on_time_list[1].strip().replace("s", ""))
            robot_power_on_duration = power_on_minute * 60 + power_on_seconds
            result['robot_power_on_duration'] = robot_power_on_duration
        else:
            result['robot_power_on_duration'] = 0

        # ============================ power on duration end =================================

        # ============================ 解析录制的bag start =================================
        record_threading.join(1)
        runner.kill_record_process()
        time.sleep(5)
        runner.scp_orin_bag_to_local(ssh_path, case_dir)
        runner.delete_file_by_ssh(ssh_path)
        runner.parse_bag_to_csv(case_dir, topic_name_depth, depth_csv_dir)
        depth_res = runner.parse_csv_to_result(depth_dual_timestamp_analysis_path, depth_report_path)
        if depth_res['res']['status_code'] == 200:
            depth_msg_count = depth_res['res']['text']['msg_dup_count']
            depth_msg_bag_dup_count = depth_res['res']['text']['bag_dup_count']
            depth_img_dup_count = depth_res['res']['text']['img_dup_count']
        else:
            depth_msg_count = -1
            depth_msg_bag_dup_count = -1
            depth_img_dup_count = -1
        result['depth_msg_count'] = depth_msg_count
        result['depth_msg_bag_dup_count'] = depth_msg_bag_dup_count
        result['depth_img_dup_count'] = depth_img_dup_count
        result['depth_msg_result'] = "Failed" if depth_msg_count > 0 else "Passed"
        result['depth_msg_bag_dup_result'] = "Failed" if depth_msg_bag_dup_count > 0 else "Passed"
        result['depth_img_dup_result'] = "Failed" if depth_img_dup_count > 0 else "Passed"

        runner.parse_bag_to_csv(case_dir, topic_name_color, color_csv_dir)
        color_res = runner.parse_csv_to_result(color_dual_timestamp_analysis_path, color_report_path)
        if color_res['res']['status_code'] == 200:
            color_msg_count = color_res['res']['text']['msg_dup_count']
            color_msg_bag_dup_count = color_res['res']['text']['bag_dup_count']
            color_img_dup_count = color_res['res']['text']['img_dup_count']
        else:
            color_msg_count = -1
            color_msg_bag_dup_count = -1
            color_img_dup_count = -1
        result['color_msg_count'] = color_msg_count
        result['color_msg_bag_dup_count'] = color_msg_bag_dup_count
        result['color_img_dup_count'] = color_img_dup_count
        result['color_msg_result'] = "Failed" if color_msg_count > 0 else "Passed"
        result['color_msg_bag_dup_result'] = "Failed" if color_msg_bag_dup_count > 0 else "Passed"
        result['color_img_dup_result'] = "Failed" if color_img_dup_count > 0 else "Passed"
        os.popen(f"rm -rf {os.path.join(case_dir, 'bag')}")
        time.sleep(2)
        # ============================ 解析录制的bag end =================================

        # ============================ 解析wake_up log start =================================
        # {"res": {"status_code": 200, "text": f'welcome_time: {res_text}'}, 'param': f"power_on_datetime: {power_on_datetime}"}
        wake_up_thread.join(1)
        wake_up_res = runner.get_welcome_success_log(power_on_time)
        if wake_up_res['res']['status_code'] == 200:
            result['wake_up_time'] = wake_up_res['res']['text']
            result['wake_up_result'] = 'Passed'
        else:
            result['wake_up_time'] = wake_up_res['res']['text']
            result['wake_up_result'] = 'Failed'
        # ============================ 解析wake_up log end =================================

        result_list.append(result)
        runner.append_to_csv(result, csv_path)

    def power_switch_restart_slam_create_virtual_network_card(self, config):
        # 该用例是重启后 重启slam 并且创建虚拟网卡
        # orin板子 /agibot/data/ota/firmware/v0/entry/bin/cfg/sm.yaml  Manual复制 [activate rc] 为 [activate mc]
        # sudo chmod 666 /dev/ttyUSB0
        runner = AllKeyWords(config)  # 创建runner对象
        result_list = []
        csv_path = os.path.join(config.dataset_output_path, 'result.csv')
        print(config.case_data.data_name)
        result = {"case_name": config.case_data.data_name, "power_off_time": '', "power_on_time": '',
                  'ping_orin_result':'', 'x86_restart_result': '','manual_result': '', "sys_pass_time": '',
                  "orin_wifi_result": '',"orin_wifi_pass_time": '',
                  "x86_wifi_result": '', "x86_wifi_pass_time": '',
                  "action_result": '', "action_pass_time": '',

                  "pre_sub_lidar_frame_rate": '', "pre_sub_lidar_frame_assert_result": '',
                  "pre_sub_xunfei_camera_rate": '', "pre_sub_xunfei_camera_assert_result": '',
                  "pre_sub_fish_eye_chest_left_frame_rate": '', "pre_sub_fish_eye_left_frame_assert_result": '',
                  "pre_sub_fish_eye_chest_right_frame_rate": '', "pre_sub_fish_eye_right_frame_assert_result": '',
                  "pre_sub_camera_head_front_color_frame_rate": '', "pre_sub_camera_head_frame_assert_result": '',
                  "pre_sub_camera_waist_front_color_frame_rate": '', "pre_sub_camera_waist_frame_assert_result": '',

                  "pre_pub_lidar_frame_rate": '', "pre_pub_lidar_frame_assert_result": '',
                  "pre_pub_xunfei_camera_rate": '', "pre_pub_xunfei_camera_assert_result": '',
                  "pre_pub_fish_eye_chest_left_frame_rate": '', "pre_pub_fish_eye_left_frame_assert_result": '',
                  "pre_pub_fish_eye_chest_right_frame_rate": '', "pre_pub_fish_eye_right_frame_assert_result": '',
                  "pre_pub_camera_head_front_color_frame_rate": '', "pre_pub_camera_head_frame_assert_result": '',
                  "pre_pub_camera_waist_front_color_frame_rate": '', "pre_pub_camera_waist_frame_assert_result": '',

                  "stop_slam_time": "", "create_virtual_network_time": "", "virtual_eth5_info": "", "start_slam_time": "",

                  "aft_sub_lidar_frame_rate": '', "aft_sub_lidar_frame_assert_result": '',
                  "aft_sub_xunfei_camera_rate": '', "aft_sub_xunfei_camera_assert_result": '',
                  "aft_sub_fish_eye_chest_left_frame_rate": '', "aft_sub_fish_eye_left_frame_assert_result": '',
                  "aft_sub_fish_eye_chest_right_frame_rate": '', "aft_sub_fish_eye_right_frame_assert_result": '',
                  "aft_sub_camera_head_front_color_frame_rate": '', "aft_sub_camera_head_frame_assert_result": '',
                  "aft_sub_camera_waist_front_color_frame_rate": '', "aft_sub_camera_waist_frame_assert_result": '',

                  "aft_pub_lidar_frame_rate": '', "aft_pub_lidar_frame_assert_result": '',
                  "aft_pub_xunfei_camera_rate": '', "aft_pub_xunfei_camera_assert_result": '',
                  "aft_pub_fish_eye_chest_left_frame_rate": '', "aft_pub_fish_eye_left_frame_assert_result": '',
                  "aft_pub_fish_eye_chest_right_frame_rate": '', "aft_pub_fish_eye_right_frame_assert_result": '',
                  "aft_pub_camera_head_front_color_frame_rate": '', "aft_pub_camera_head_frame_assert_result": '',
                  "aft_pub_camera_waist_front_color_frame_rate": '', "aft_pub_camera_waist_frame_assert_result": '',

                  "power_on_to_sys_pass_duration": '',
                  "power_on_to_action_pass_duration": '',
                  "orin_datetime": '', "x86_datetime": '', "timestamp_diff": '', "body_assert_result": ''}
        # pre帧率  关闭slam 增加虚拟网卡 拉起slam aft帧率

        runner.power_off()
        power_off_time = datetime.now().strftime("%Y%m%dT%H%M%S")  # 记录关机时间
        result['power_off_time'] = power_off_time

        time.sleep(30)
        runner.power_on()
        #runner.reboot()
        power_on_time = datetime.now().strftime("%Y%m%dT%H%M%S")  # 3、记录开机时间
        result['power_on_time'] = power_on_time
        power_on_timestamp = datetime.strptime(power_on_time, "%Y%m%dT%H%M%S").timestamp()

        # ============================ ping 192.168.2.50 start ==============================
        ping_orin_res = runner.until_ping_orin_to_pass_then_break()
        if ping_orin_res['res']['status_code'] == 200:
            result['ping_orin_result'] = 'Passed'
        else:
            result['ping_orin_result'] = 'Failed'
            result_list.append(result)
            runner.append_to_csv(result, csv_path)
            return
        # ============================ ping 192.168.2.50 end ==============================

        # ============================ manual start ==============================
        sys_res = runner.until_system_status_to_manual_then_break()  # 4、状态系统检查
        manual_result = "Passed"
        if sys_res['res']['status_code'] != 200:
            manual_result = "Failed"
        sys_res_second = runner.until_system_status_to_manual_then_break()  # 第二次系统检查
        if sys_res_second['res']['status_code'] != 200:
            start_dt_object = datetime.fromtimestamp(power_on_timestamp)
            start_time = start_dt_object.strftime("%Y-%m-%d %H:%M:%S")
            end_dt_object = datetime.fromtimestamp(datetime.now().timestamp())
            end_time = end_dt_object.strftime("%Y-%m-%d %H:%M:%S")
            runner.push_orin_log_to_platform(start_time, end_time)  # 上传系统日志
        result['manual_result'] = manual_result
        sys_pass_time = datetime.now().strftime("%Y%m%dT%H%M%S")  # 5、记录系统状态检查成功时间
        sys_pass_timestamp = datetime.strptime(sys_pass_time, "%Y%m%dT%H%M%S").timestamp()
        power_on_to_sys_pass_duration = sys_pass_timestamp - power_on_timestamp
        result['sys_pass_time'] = sys_pass_time
        result['power_on_to_sys_pass_duration'] = power_on_to_sys_pass_duration
        # ============================ manual end ==============================

        # ============================ ping x86 subprocess start ================================
        power_runner = BasicPowerSwitch(config)
        ping_x86 = threading.Thread(target=power_runner.threading_ping_x86, daemon=True)
        ping_x86.start()
        # ============================ ping x86 subprocess end ================================

        # ============================ wifi start ==============================
        wifi_res = runner.until_wifi_ping_baidu_pass_then_break()  # 6、检查wifi状态
        orin_wifi_result = "Passed"
        if wifi_res['res']['status_code'] != 200:
            orin_wifi_result = "Failed"
            result['orin_wifi_result'] = orin_wifi_result
            result_list.append(result)
            runner.append_to_csv(result, csv_path)
            return
        result['orin_wifi_result'] = orin_wifi_result
        orin_wifi_pass_time = datetime.now().strftime("%Y%m%dT%H%M%S")  # 7、记录wifi状态检查成功时间
        result['orin_wifi_pass_time'] = orin_wifi_pass_time

        x86_wifi_res = runner.until_x86_wifi_ping_baidu_pass_then_break()  # x86 Ping 百度
        x86_wifi_result = 'Passed'
        if x86_wifi_res['res']['status_code'] != 200:
            x86_wifi_result = "Failed"
            result['x86_wifi_result'] = x86_wifi_result
            result_list.append(result)
            runner.append_to_csv(result, csv_path)
            return
        result['x86_wifi_result'] = x86_wifi_result
        x86_wifi_pass_time = datetime.now().strftime("%Y%m%dT%H%M%S")  # 记录wifi状态检查成功时间
        result['x86_wifi_pass_time'] = x86_wifi_pass_time
        # ============================ wifi end ==============================

        # ============================ action start ==============================
        action_res = runner.until_action_status_to_rl_joint_default_then_break()  # 8、检查action状态
        action_result = "Passed"
        if action_res['res']['status_code'] != 200:
            action_result = "Failed"
            result['action_result'] = action_result
            result_list.append(result)
            runner.append_to_csv(result, csv_path)
            return
        result['action_result'] = action_result
        action_pass_time = datetime.now().strftime("%Y%m%dT%H%M%S")  # 9、记录action状态检查成功时间
        result['action_pass_time'] = action_pass_time
        action_pass_timestamp = datetime.strptime(action_pass_time, "%Y%m%dT%H%M%S").timestamp()
        power_on_to_action_pass_duration = action_pass_timestamp - power_on_timestamp
        result['power_on_to_action_pass_duration'] = power_on_to_action_pass_duration
        # ============================ action end ==============================

        # ============================PRE ROS SUB HAL frame rate start ==================================
        # sub_lidar_frame_result = runner.get_sub_topic_frame_rate('/aima/hal/lidar/neck/pointcloud')
        pre_sub_fish_eye_chest_left_result = runner.get_sub_topic_frame_rate('/aima/hal/fish_eye_camera/chest_left/color')
        pre_sub_fish_eye_chest_right_result = runner.get_sub_topic_frame_rate('/aima/hal/fish_eye_camera/chest_right/color')
        # sub_camera_head_front_color_result = runner.get_sub_topic_frame_rate('/aima/hal/rgbd_camera/head_front/color')
        pre_sub_camera_waist_front_color_result = runner.get_sub_topic_frame_rate('/aima/hal/rgbd_camera/waist_front/color')

        # sub_lidar_frame_rate = sub_lidar_frame_result['res']['text']
        pre_sub_fish_eye_chest_left_frame_rate = pre_sub_fish_eye_chest_left_result['res']['text']
        pre_sub_fish_eye_chest_right_frame_rate = pre_sub_fish_eye_chest_right_result['res']['text']
        # sub_camera_head_front_color_frame_rate = sub_camera_head_front_color_result['res']['text']
        pre_sub_camera_waist_front_color_frame_rate = pre_sub_camera_waist_front_color_result['res']['text']
        # result['sub_lidar_frame_rate'] = sub_lidar_frame_rate
        result['pre_sub_fish_eye_chest_left_frame_rate'] = pre_sub_fish_eye_chest_left_frame_rate
        result['pre_sub_fish_eye_chest_right_frame_rate'] = pre_sub_fish_eye_chest_right_frame_rate
        # result['sub_camera_head_front_color_frame_rate'] = sub_camera_head_front_color_frame_rate
        result['pre_sub_camera_waist_front_color_frame_rate'] = pre_sub_camera_waist_front_color_frame_rate

        # sub_lidar_frame_assert_res = runner.assert_topic_rate('/aima/hal/lidar/neck/pointcloud', sub_lidar_frame_rate)
        pre_sub_chest_left_frame_assert_res = runner.assert_topic_rate('/aima/hal/fish_eye_camera/chest_left/color',
                                                                   pre_sub_fish_eye_chest_left_frame_rate)
        pre_sub_chest_right_frame_assert_res = runner.assert_topic_rate('/aima/hal/fish_eye_camera/chest_right/color',
                                                                    pre_sub_fish_eye_chest_right_frame_rate)
        # sub_head_front_frame_assert_res = runner.assert_topic_rate('/aima/hal/rgbd_camera/head_front/color',
        #                                                            sub_camera_head_front_color_frame_rate)
        pre_sub_waist_front_frame_assert_res = runner.assert_topic_rate('/aima/hal/rgbd_camera/waist_front/color',
                                                                    pre_sub_camera_waist_front_color_frame_rate)

        pre_sub_lidar_frame_assert_pf = 'Passed'
        pre_sub_xunfei_frame_assert_pf = 'Passed'
        pre_sub_chest_left_frame_assert_pf = 'Passed'
        pre_sub_chest_right_frame_assert_pf = 'Passed'
        pre_sub_head_front_frame_assert_pf = 'Passed'
        pre_sub_waist_front_frame_assert_pf = 'Passed'
        # if sub_lidar_frame_assert_res['res']['status_code'] != 200:
        #     sub_lidar_frame_assert_pf = 'Failed'
        if pre_sub_chest_left_frame_assert_res['res']['status_code'] != 200:
            pre_sub_chest_left_frame_assert_pf = 'Failed'
        if pre_sub_chest_right_frame_assert_res['res']['status_code'] != 200:
            pre_sub_chest_right_frame_assert_pf = 'Failed'
        # if sub_head_front_frame_assert_res['res']['status_code'] != 200:
        #     sub_head_front_frame_assert_pf = 'Failed'
        if pre_sub_waist_front_frame_assert_res['res']['status_code'] != 200:
            pre_sub_waist_front_frame_assert_pf = 'Failed'
        # result["sub_lidar_frame_assert_result"] = sub_lidar_frame_assert_pf
        result["pre_sub_fish_eye_left_frame_assert_result"] = pre_sub_chest_left_frame_assert_pf
        result["pre_sub_fish_eye_right_frame_assert_result"] = pre_sub_chest_right_frame_assert_pf
        # result["sub_camera_head_frame_assert_result"] = sub_head_front_frame_assert_pf
        result["pre_sub_camera_waist_frame_assert_result"] = pre_sub_waist_front_frame_assert_pf
        # ============================PRE SUB HAL frame rate end ==================================

        # ============================PRE AIMA PUB HAL frame rate start ==================================
        pre_lidar_frame_result = runner.get_point_cloud_frame_rate('/aima/hal/lidar/neck/pointcloud')
        pre_xunfei_frame_result = runner.get_aima_pub_sub_frame_rate('/aima/hal/camera/interactive/color')
        pre_pub_fish_eye_chest_left_result = runner.get_pub_topic_frame_rate(
            '/aima/hal/fish_eye_camera/chest_left/color')
        pre_pub_fish_eye_chest_right_result = runner.get_pub_topic_frame_rate(
            '/aima/hal/fish_eye_camera/chest_right/color')
        pre_camera_head_front_color_result = runner.get_rgbd_head_color_frame_rate(
            '/aima/hal/rgbd_camera/head_front/color')
        pre_pub_camera_waist_front_color_result = runner.get_pub_topic_frame_rate(
            '/aima/hal/rgbd_camera/waist_front/color')

        pre_pub_lidar_frame_rate = pre_lidar_frame_result['res']['text']['pub_avg_fps']
        pre_sub_lidar_frame_rate = pre_lidar_frame_result['res']['text']['sub_avg_fps']
        pre_pub_xunfei_frame_rate = pre_xunfei_frame_result['res']['text']['pub_avg_fps']
        pre_sub_xunfei_frame_rate = pre_xunfei_frame_result['res']['text']['sub_avg_fps']
        pre_pub_fish_eye_chest_left_frame_rate = pre_pub_fish_eye_chest_left_result['res']['text']
        pre_pub_fish_eye_chest_right_frame_rate = pre_pub_fish_eye_chest_right_result['res']['text']
        pre_pub_camera_head_front_color_frame_rate = pre_camera_head_front_color_result['res']['text']['pub_avg_fps']
        pre_sub_camera_head_front_color_frame_rate = pre_camera_head_front_color_result['res']['text']['sub_avg_fps']
        pre_pub_camera_waist_front_color_frame_rate = pre_pub_camera_waist_front_color_result['res']['text']
        result['pre_pub_lidar_frame_rate'] = pre_pub_lidar_frame_rate
        result['pre_sub_lidar_frame_rate'] = pre_sub_lidar_frame_rate
        result['pre_pub_xunfei_camera_rate'] = pre_pub_xunfei_frame_rate
        result['pre_sub_xunfei_camera_rate'] = pre_sub_xunfei_frame_rate
        result['pre_pub_fish_eye_chest_left_frame_rate'] = pre_pub_fish_eye_chest_left_frame_rate
        result['pre_pub_fish_eye_chest_right_frame_rate'] = pre_pub_fish_eye_chest_right_frame_rate
        result['pre_pub_camera_head_front_color_frame_rate'] = pre_pub_camera_head_front_color_frame_rate
        result['pre_sub_camera_head_front_color_frame_rate'] = pre_sub_camera_head_front_color_frame_rate
        result['pre_pub_camera_waist_front_color_frame_rate'] = pre_pub_camera_waist_front_color_frame_rate

        pre_pub_lidar_frame_assert_res = runner.assert_topic_rate('/aima/hal/lidar/neck/pointcloud', pre_pub_lidar_frame_rate)
        pre_sub_lidar_frame_assert_res = runner.assert_topic_rate('/aima/hal/lidar/neck/pointcloud', pre_sub_lidar_frame_rate)
        pre_pub_xunfei_frame_assert_res = runner.assert_topic_rate('/aima/hal/camera/interactive/color', pre_pub_xunfei_frame_rate)
        pre_sub_xunfei_frame_assert_res = runner.assert_topic_rate('/aima/hal/camera/interactive/color', pre_sub_xunfei_frame_rate)
        pre_pub_chest_left_frame_assert_res = runner.assert_topic_rate('/aima/hal/fish_eye_camera/chest_left/color',
                                                                   pre_pub_fish_eye_chest_left_frame_rate)
        pre_pub_chest_right_frame_assert_res = runner.assert_topic_rate('/aima/hal/fish_eye_camera/chest_right/color',
                                                                    pre_pub_fish_eye_chest_right_frame_rate)
        pre_pub_head_front_frame_assert_res = runner.assert_topic_rate('/aima/hal/rgbd_camera/head_front/color',
                                                                   pre_pub_camera_head_front_color_frame_rate)
        pre_sub_head_front_frame_assert_res = runner.assert_topic_rate('/aima/hal/rgbd_camera/head_front/color',
                                                                   pre_sub_camera_head_front_color_frame_rate)
        pre_pub_waist_front_frame_assert_res = runner.assert_topic_rate('/aima/hal/rgbd_camera/waist_front/color',
                                                                    pre_pub_camera_waist_front_color_frame_rate)

        if pre_sub_lidar_frame_assert_res['res']['status_code'] != 200:
            pre_sub_lidar_frame_assert_pf = 'Failed'
        if pre_sub_head_front_frame_assert_res['res']['status_code'] != 200:
            pre_sub_head_front_frame_assert_pf = 'Failed'
        if pre_sub_xunfei_frame_assert_res['res']['status_code'] != 200:
            pre_sub_xunfei_frame_assert_pf = 'Failed'
        result["pre_sub_lidar_frame_assert_result"] = pre_sub_lidar_frame_assert_pf
        result["pre_sub_camera_head_frame_assert_result"] = pre_sub_head_front_frame_assert_pf
        result["pre_sub_xunfei_camera_assert_result"] = pre_sub_xunfei_frame_assert_pf

        pre_pub_lidar_frame_assert_pf = 'Passed'
        pre_pub_xunfei_frame_assert_pf = 'Passed'
        pre_pub_chest_left_frame_assert_pf = 'Passed'
        pre_pub_chest_right_frame_assert_pf = 'Passed'
        pre_pub_head_front_frame_assert_pf = 'Passed'
        pre_pub_waist_front_frame_assert_pf = 'Passed'
        if pre_pub_lidar_frame_assert_res['res']['status_code'] != 200:
            pre_pub_lidar_frame_assert_pf = 'Failed'
        if pre_pub_xunfei_frame_assert_res['res']['status_code'] != 200:
            pre_pub_xunfei_frame_assert_pf = 'Failed'
        if pre_pub_chest_left_frame_assert_res['res']['status_code'] != 200:
            pre_pub_chest_left_frame_assert_pf = 'Failed'
        if pre_pub_chest_right_frame_assert_res['res']['status_code'] != 200:
            pre_pub_chest_right_frame_assert_pf = 'Failed'
        if pre_pub_head_front_frame_assert_res['res']['status_code'] != 200:
            pre_pub_head_front_frame_assert_pf = 'Failed'
        if pre_pub_waist_front_frame_assert_res['res']['status_code'] != 200:
            pre_pub_waist_front_frame_assert_pf = 'Failed'
        result["pre_pub_lidar_frame_assert_result"] = pre_pub_lidar_frame_assert_pf
        result["pre_pub_xunfei_camera_assert_result"] = pre_pub_xunfei_frame_assert_pf
        result["pre_pub_fish_eye_left_frame_assert_result"] = pre_pub_chest_left_frame_assert_pf
        result["pre_pub_fish_eye_right_frame_assert_result"] = pre_pub_chest_right_frame_assert_pf
        result["pre_pub_camera_head_frame_assert_result"] = pre_pub_head_front_frame_assert_pf
        result["pre_pub_camera_waist_frame_assert_result"] = pre_pub_waist_front_frame_assert_pf
        # ============================PRE AIMA PUB HAL frame rate end ==================================

        # ===================== close slam /create virtual network card/ start slam start =====================
        stop_slam_time = datetime.now().strftime("%Y%m%dT%H%M%S")
        result['stop_slam_time'] = stop_slam_time
        runner.stop_process('slam')
        time.sleep(3)
        create_virtual_network_time = datetime.now().strftime("%Y%m%dT%H%M%S")
        result['create_virtual_network_time'] = create_virtual_network_time
        virtual_network_res = runner.create_virtual_network_card()
        ip_eth5 = virtual_network_res['res']['text']
        result['virtual_eth5_info'] = ip_eth5

        start_slam_time = datetime.now().strftime("%Y%m%dT%H%M%S")
        result['start_slam_time'] = start_slam_time
        runner.start_process('slam')
        time.sleep(10)
        # ===================== close slam /create virtual network card/ start slam end =====================

        # ============================AFTER ROS SUB HAL frame rate start ==================================
        # sub_lidar_frame_result = runner.get_sub_topic_frame_rate('/aima/hal/lidar/neck/pointcloud')
        aft_sub_fish_eye_chest_left_result = runner.get_sub_topic_frame_rate(
            '/aima/hal/fish_eye_camera/chest_left/color')
        aft_sub_fish_eye_chest_right_result = runner.get_sub_topic_frame_rate(
            '/aima/hal/fish_eye_camera/chest_right/color')
        # sub_camera_head_front_color_result = runner.get_sub_topic_frame_rate('/aima/hal/rgbd_camera/head_front/color')
        aft_sub_camera_waist_front_color_result = runner.get_sub_topic_frame_rate(
            '/aima/hal/rgbd_camera/waist_front/color')

        # sub_lidar_frame_rate = sub_lidar_frame_result['res']['text']
        aft_sub_fish_eye_chest_left_frame_rate = aft_sub_fish_eye_chest_left_result['res']['text']
        aft_sub_fish_eye_chest_right_frame_rate = aft_sub_fish_eye_chest_right_result['res']['text']
        # sub_camera_head_front_color_frame_rate = sub_camera_head_front_color_result['res']['text']
        aft_sub_camera_waist_front_color_frame_rate = aft_sub_camera_waist_front_color_result['res']['text']
        # result['sub_lidar_frame_rate'] = sub_lidar_frame_rate
        result['aft_sub_fish_eye_chest_left_frame_rate'] = aft_sub_fish_eye_chest_left_frame_rate
        result['aft_sub_fish_eye_chest_right_frame_rate'] = aft_sub_fish_eye_chest_right_frame_rate
        # result['sub_camera_head_front_color_frame_rate'] = sub_camera_head_front_color_frame_rate
        result['aft_sub_camera_waist_front_color_frame_rate'] = aft_sub_camera_waist_front_color_frame_rate

        # sub_lidar_frame_assert_res = runner.assert_topic_rate('/aima/hal/lidar/neck/pointcloud', sub_lidar_frame_rate)
        aft_sub_chest_left_frame_assert_res = runner.assert_topic_rate('/aima/hal/fish_eye_camera/chest_left/color',
                                                                       aft_sub_fish_eye_chest_left_frame_rate)
        aft_sub_chest_right_frame_assert_res = runner.assert_topic_rate('/aima/hal/fish_eye_camera/chest_right/color',
                                                                        aft_sub_fish_eye_chest_right_frame_rate)
        # sub_head_front_frame_assert_res = runner.assert_topic_rate('/aima/hal/rgbd_camera/head_front/color',
        #                                                            sub_camera_head_front_color_frame_rate)
        aft_sub_waist_front_frame_assert_res = runner.assert_topic_rate('/aima/hal/rgbd_camera/waist_front/color',
                                                                        aft_sub_camera_waist_front_color_frame_rate)

        aft_sub_lidar_frame_assert_pf = 'Passed'
        aft_sub_xunfei_frame_assert_pf = 'Passed'
        aft_sub_chest_left_frame_assert_pf = 'Passed'
        aft_sub_chest_right_frame_assert_pf = 'Passed'
        aft_sub_head_front_frame_assert_pf = 'Passed'
        aft_sub_waist_front_frame_assert_pf = 'Passed'
        # if sub_lidar_frame_assert_res['res']['status_code'] != 200:
        #     sub_lidar_frame_assert_pf = 'Failed'
        if aft_sub_chest_left_frame_assert_res['res']['status_code'] != 200:
            aft_sub_chest_left_frame_assert_pf = 'Failed'
        if aft_sub_chest_right_frame_assert_res['res']['status_code'] != 200:
            aft_sub_chest_right_frame_assert_pf = 'Failed'
        # if sub_head_front_frame_assert_res['res']['status_code'] != 200:
        #     sub_head_front_frame_assert_pf = 'Failed'
        if aft_sub_waist_front_frame_assert_res['res']['status_code'] != 200:
            aft_sub_waist_front_frame_assert_pf = 'Failed'
        # result["sub_lidar_frame_assert_result"] = sub_lidar_frame_assert_pf
        result["aft_sub_fish_eye_left_frame_assert_result"] = aft_sub_chest_left_frame_assert_pf
        result["aft_sub_fish_eye_right_frame_assert_result"] = aft_sub_chest_right_frame_assert_pf
        # result["sub_camera_head_frame_assert_result"] = sub_head_front_frame_assert_pf
        result["aft_sub_camera_waist_frame_assert_result"] = aft_sub_waist_front_frame_assert_pf
        # ============================AFTER SUB HAL frame rate end ==================================

        # ============================AFTER AIMA PUB HAL frame rate start ==================================
        aft_lidar_frame_result = runner.get_point_cloud_frame_rate('/aima/hal/lidar/neck/pointcloud')
        aft_xunfei_frame_result = runner.get_aima_pub_sub_frame_rate('/aima/hal/camera/interactive/color')
        aft_pub_fish_eye_chest_left_result = runner.get_pub_topic_frame_rate(
            '/aima/hal/fish_eye_camera/chest_left/color')
        aft_pub_fish_eye_chest_right_result = runner.get_pub_topic_frame_rate(
            '/aima/hal/fish_eye_camera/chest_right/color')
        aft_camera_head_front_color_result = runner.get_rgbd_head_color_frame_rate(
            '/aima/hal/rgbd_camera/head_front/color')
        aft_pub_camera_waist_front_color_result = runner.get_pub_topic_frame_rate(
            '/aima/hal/rgbd_camera/waist_front/color')

        aft_pub_lidar_frame_rate = aft_lidar_frame_result['res']['text']['pub_avg_fps']
        aft_sub_lidar_frame_rate = aft_lidar_frame_result['res']['text']['sub_avg_fps']
        aft_pub_xunfei_frame_rate = aft_xunfei_frame_result['res']['text']['pub_avg_fps']
        aft_sub_xunfei_frame_rate = aft_xunfei_frame_result['res']['text']['sub_avg_fps']
        aft_pub_fish_eye_chest_left_frame_rate = aft_pub_fish_eye_chest_left_result['res']['text']
        aft_pub_fish_eye_chest_right_frame_rate = aft_pub_fish_eye_chest_right_result['res']['text']
        aft_pub_camera_head_front_color_frame_rate = aft_camera_head_front_color_result['res']['text']['pub_avg_fps']
        aft_sub_camera_head_front_color_frame_rate = aft_camera_head_front_color_result['res']['text']['sub_avg_fps']
        aft_pub_camera_waist_front_color_frame_rate = aft_pub_camera_waist_front_color_result['res']['text']
        result['aft_pub_lidar_frame_rate'] = aft_pub_lidar_frame_rate
        result['aft_sub_lidar_frame_rate'] = aft_sub_lidar_frame_rate
        result['aft_pub_xunfei_camera_rate'] = aft_pub_xunfei_frame_rate
        result['aft_sub_xunfei_camera_rate'] = aft_sub_xunfei_frame_rate
        result['aft_pub_fish_eye_chest_left_frame_rate'] = aft_pub_fish_eye_chest_left_frame_rate
        result['aft_pub_fish_eye_chest_right_frame_rate'] = aft_pub_fish_eye_chest_right_frame_rate
        result['aft_pub_camera_head_front_color_frame_rate'] = aft_pub_camera_head_front_color_frame_rate
        result['aft_sub_camera_head_front_color_frame_rate'] = aft_sub_camera_head_front_color_frame_rate
        result['aft_pub_camera_waist_front_color_frame_rate'] = aft_pub_camera_waist_front_color_frame_rate

        aft_pub_lidar_frame_assert_res = runner.assert_topic_rate('/aima/hal/lidar/neck/pointcloud',
                                                                  aft_pub_lidar_frame_rate)
        aft_sub_lidar_frame_assert_res = runner.assert_topic_rate('/aima/hal/lidar/neck/pointcloud',
                                                                  aft_sub_lidar_frame_rate)
        aft_pub_xunfei_frame_assert_res = runner.assert_topic_rate('/aima/hal/camera/interactive/color',
                                                                   aft_pub_xunfei_frame_rate)
        aft_sub_xunfei_frame_assert_res = runner.assert_topic_rate('/aima/hal/camera/interactive/color',
                                                                   aft_sub_xunfei_frame_rate)
        aft_pub_chest_left_frame_assert_res = runner.assert_topic_rate('/aima/hal/fish_eye_camera/chest_left/color',
                                                                       aft_pub_fish_eye_chest_left_frame_rate)
        aft_pub_chest_right_frame_assert_res = runner.assert_topic_rate('/aima/hal/fish_eye_camera/chest_right/color',
                                                                        aft_pub_fish_eye_chest_right_frame_rate)
        aft_pub_head_front_frame_assert_res = runner.assert_topic_rate('/aima/hal/rgbd_camera/head_front/color',
                                                                       aft_pub_camera_head_front_color_frame_rate)
        aft_sub_head_front_frame_assert_res = runner.assert_topic_rate('/aima/hal/rgbd_camera/head_front/color',
                                                                       aft_sub_camera_head_front_color_frame_rate)
        aft_pub_waist_front_frame_assert_res = runner.assert_topic_rate('/aima/hal/rgbd_camera/waist_front/color',
                                                                        aft_pub_camera_waist_front_color_frame_rate)

        if aft_sub_lidar_frame_assert_res['res']['status_code'] != 200:
            aft_sub_lidar_frame_assert_pf = 'Failed'
        if aft_sub_head_front_frame_assert_res['res']['status_code'] != 200:
            aft_sub_head_front_frame_assert_pf = 'Failed'
        if aft_sub_xunfei_frame_assert_res['res']['status_code'] != 200:
            aft_sub_xunfei_frame_assert_pf = 'Failed'
        result["aft_sub_lidar_frame_assert_result"] = aft_sub_lidar_frame_assert_pf
        result["aft_sub_camera_head_frame_assert_result"] = aft_sub_head_front_frame_assert_pf
        result["aft_sub_xunfei_camera_assert_result"] = aft_sub_xunfei_frame_assert_pf

        aft_pub_lidar_frame_assert_pf = 'Passed'
        aft_pub_xunfei_frame_assert_pf = 'Passed'
        aft_pub_chest_left_frame_assert_pf = 'Passed'
        aft_pub_chest_right_frame_assert_pf = 'Passed'
        aft_pub_head_front_frame_assert_pf = 'Passed'
        aft_pub_waist_front_frame_assert_pf = 'Passed'
        if aft_pub_lidar_frame_assert_res['res']['status_code'] != 200:
            aft_pub_lidar_frame_assert_pf = 'Failed'
        if aft_pub_xunfei_frame_assert_res['res']['status_code'] != 200:
            aft_pub_xunfei_frame_assert_pf = 'Failed'
        if aft_pub_chest_left_frame_assert_res['res']['status_code'] != 200:
            aft_pub_chest_left_frame_assert_pf = 'Failed'
        if aft_pub_chest_right_frame_assert_res['res']['status_code'] != 200:
            aft_pub_chest_right_frame_assert_pf = 'Failed'
        if aft_pub_head_front_frame_assert_res['res']['status_code'] != 200:
            aft_pub_head_front_frame_assert_pf = 'Failed'
        if aft_pub_waist_front_frame_assert_res['res']['status_code'] != 200:
            aft_pub_waist_front_frame_assert_pf = 'Failed'
        result["aft_pub_lidar_frame_assert_result"] = aft_pub_lidar_frame_assert_pf
        result["aft_pub_xunfei_camera_assert_result"] = aft_pub_xunfei_frame_assert_pf
        result["aft_pub_fish_eye_left_frame_assert_result"] = aft_pub_chest_left_frame_assert_pf
        result["aft_pub_fish_eye_right_frame_assert_result"] = aft_pub_chest_right_frame_assert_pf
        result["aft_pub_camera_head_frame_assert_result"] = aft_pub_head_front_frame_assert_pf
        result["aft_pub_camera_waist_frame_assert_result"] = aft_pub_waist_front_frame_assert_pf
        # ============================AFTER AIMA PUB HAL frame rate end ==================================

        # ============================ orin x86 time start ==============================
        orin_time_res = runner.get_orin_datetime()
        orin_datetime = orin_time_res['res']['text']
        result['orin_datetime'] = orin_datetime
        x86_time_res = runner.get_x86_datetime()
        x86_datetime = x86_time_res['res']['text']
        result['x86_datetime'] = x86_datetime
        time_difference_res = runner.get_orin_x86_timestamp_difference(orin_datetime, x86_datetime)
        if time_difference_res['res']['status_code'] != 500:
            result["timestamp_diff"] = -1
        time_difference = time_difference_res['res']['text']
        result["timestamp_diff"] = time_difference
        # ============================ orin x86 time end ==============================

        # ============================ 校验关节角 start ==============================
        body_assert_result = runner.assert_design_body_state()
        body_assert_result_ = "Passed"
        if body_assert_result['res']['status_code'] != 200:
            body_assert_result_ = "Failed"
        result['body_assert_result'] = body_assert_result_
        # ============================ 校验关节角 end ==============================

        # ============================ 查看x86是否关机 start ==============================
        ping_x86.join(1)
        print(f"remark_list: {power_runner.remark_list}")
        if 0 in power_runner.remark_list:
            result['x86_restart_result'] = 'Failed'
        else:
            result['x86_restart_result'] = 'Passed'
        # ============================ 查看x86是否关机 end ==============================

        result_list.append(result)
        runner.append_to_csv(result, csv_path)

    def long_time_single_machine_pressure_testing(self, config):
        # orin板子 /agibot/data/ota/firmware/v0/entry/bin/cfg/sm.yaml  Manual复制 [activate rc] 为 [activate mc]
        runner = AllKeyWords(config)  # 创建runner对象
        result_list = []
        report_dir = os.path.join(config.common_config.agibot_eval_ws_path, 'report')
        date_report_dir_list = os.listdir(report_dir)
        current_date_report_dir_name = sorted(date_report_dir_list)[-1]
        current_date_report_dir = os.path.join(report_dir, current_date_report_dir_name)
        dataset_dir = os.path.join(current_date_report_dir, config.dataset_output_name)
        csv_path = os.path.join(dataset_dir, 'result.csv')
        ifconfig_txt_path = os.path.join(current_date_report_dir, 'ifconfig.txt')
        netstat_txt_path = os.path.join(current_date_report_dir, 'netstat.txt')
        print(config.case_data.data_name)
        result = {"case_name": config.case_data.data_name, "start_datetime": '', 'ping_orin_result':'',

                  "sub_lidar_frame_rate": '', "sub_lidar_frame_assert_result": '',
                  "sub_xunfei_camera_rate": '', "sub_xunfei_camera_assert_result": '',
                  "sub_fish_eye_chest_left_frame_rate": '', "sub_fish_eye_left_frame_assert_result": '',
                  "sub_fish_eye_chest_right_frame_rate": '', "sub_fish_eye_right_frame_assert_result": '',
                  "sub_camera_head_front_color_frame_rate": '', "sub_camera_head_frame_assert_result": '',
                  "sub_camera_waist_front_color_frame_rate": '', "sub_camera_waist_frame_assert_result": '',

                  "pub_lidar_frame_rate": '', "pub_lidar_frame_assert_result": '',
                  "pub_xunfei_camera_rate": '', "pub_xunfei_camera_assert_result": '',
                  "pub_fish_eye_chest_left_frame_rate": '', "pub_fish_eye_left_frame_assert_result": '',
                  "pub_fish_eye_chest_right_frame_rate": '', "pub_fish_eye_right_frame_assert_result": '',
                  "pub_camera_head_front_color_frame_rate": '', "pub_camera_head_frame_assert_result": '',
                  "pub_camera_waist_front_color_frame_rate": '', "pub_camera_waist_frame_assert_result": '',

                  "orin_datetime": '', "x86_datetime": '', "timestamp_diff": ''}

        start_datetime = datetime.now().strftime("%Y%m%dT%H%M%S")  # 3、记录开机时间
        result['start_datetime'] = start_datetime

        # ============================ get orin ifconfig netstat start =========================
        ifconfig_thread = threading.Thread(target=runner.threading_write_ifconfig, args=(config.common_config.orin_ip, ifconfig_txt_path))
        netstat_thread = threading.Thread(target=runner.threading_write_netstat, args=(config.common_config.orin_ip, netstat_txt_path))
        ifconfig_thread.start()
        netstat_thread.start()

        # ============================ get orin ifconfig netstat end =========================

        # ============================ ping 192.168.2.50 start ==============================
        ping_orin_res = runner.until_ping_orin_to_pass_then_break()
        if ping_orin_res['res']['status_code'] == 200:
            result['ping_orin_result'] = 'Passed'
        else:
            result['ping_orin_result'] = 'Failed'
            result_list.append(result)
            runner.append_to_csv(result, csv_path)
            return
        # ============================ ping 192.168.2.50 end ==============================

        # ============================ ROS SUB HAL frame rate start ==================================
        # sub_lidar_frame_result = runner.get_sub_topic_frame_rate('/aima/hal/lidar/neck/pointcloud')
        sub_fish_eye_chest_left_result = runner.get_sub_topic_frame_rate('/aima/hal/fish_eye_camera/chest_left/color')
        sub_fish_eye_chest_right_result = runner.get_sub_topic_frame_rate('/aima/hal/fish_eye_camera/chest_right/color')
        # sub_camera_head_front_color_result = runner.get_sub_topic_frame_rate('/aima/hal/rgbd_camera/head_front/color')
        sub_camera_waist_front_color_result = runner.get_sub_topic_frame_rate('/aima/hal/rgbd_camera/waist_front/color')

        # sub_lidar_frame_rate = sub_lidar_frame_result['res']['text']
        sub_fish_eye_chest_left_frame_rate = sub_fish_eye_chest_left_result['res']['text']
        sub_fish_eye_chest_right_frame_rate = sub_fish_eye_chest_right_result['res']['text']
        # sub_camera_head_front_color_frame_rate = sub_camera_head_front_color_result['res']['text']
        sub_camera_waist_front_color_frame_rate = sub_camera_waist_front_color_result['res']['text']
        # result['sub_lidar_frame_rate'] = sub_lidar_frame_rate
        result['sub_fish_eye_chest_left_frame_rate'] = sub_fish_eye_chest_left_frame_rate
        result['sub_fish_eye_chest_right_frame_rate'] = sub_fish_eye_chest_right_frame_rate
        # result['sub_camera_head_front_color_frame_rate'] = sub_camera_head_front_color_frame_rate
        result['sub_camera_waist_front_color_frame_rate'] = sub_camera_waist_front_color_frame_rate

        # sub_lidar_frame_assert_res = runner.assert_topic_rate('/aima/hal/lidar/neck/pointcloud', sub_lidar_frame_rate)
        sub_chest_left_frame_assert_res = runner.assert_topic_rate('/aima/hal/fish_eye_camera/chest_left/color',
                                                                   sub_fish_eye_chest_left_frame_rate)
        sub_chest_right_frame_assert_res = runner.assert_topic_rate('/aima/hal/fish_eye_camera/chest_right/color',
                                                                    sub_fish_eye_chest_right_frame_rate)
        # sub_head_front_frame_assert_res = runner.assert_topic_rate('/aima/hal/rgbd_camera/head_front/color',
        #                                                            sub_camera_head_front_color_frame_rate)
        sub_waist_front_frame_assert_res = runner.assert_topic_rate('/aima/hal/rgbd_camera/waist_front/color',
                                                                    sub_camera_waist_front_color_frame_rate)

        sub_lidar_frame_assert_pf = 'Passed'
        sub_xunfei_frame_assert_pf = 'Passed'
        sub_chest_left_frame_assert_pf = 'Passed'
        sub_chest_right_frame_assert_pf = 'Passed'
        sub_head_front_frame_assert_pf = 'Passed'
        sub_waist_front_frame_assert_pf = 'Passed'
        # if sub_lidar_frame_assert_res['res']['status_code'] != 200:
        #     sub_lidar_frame_assert_pf = 'Failed'
        if sub_chest_left_frame_assert_res['res']['status_code'] != 200:
            sub_chest_left_frame_assert_pf = 'Failed'
        if sub_chest_right_frame_assert_res['res']['status_code'] != 200:
            sub_chest_right_frame_assert_pf = 'Failed'
        # if sub_head_front_frame_assert_res['res']['status_code'] != 200:
        #     sub_head_front_frame_assert_pf = 'Failed'
        if sub_waist_front_frame_assert_res['res']['status_code'] != 200:
            sub_waist_front_frame_assert_pf = 'Failed'
        # result["sub_lidar_frame_assert_result"] = sub_lidar_frame_assert_pf
        result["sub_fish_eye_left_frame_assert_result"] = sub_chest_left_frame_assert_pf
        result["sub_fish_eye_right_frame_assert_result"] = sub_chest_right_frame_assert_pf
        # result["sub_camera_head_frame_assert_result"] = sub_head_front_frame_assert_pf
        result["sub_camera_waist_frame_assert_result"] = sub_waist_front_frame_assert_pf
        # ============================ SUB HAL frame rate end ==================================

        # ============================ AIMA PUB HAL frame rate start ==================================
        lidar_frame_result = runner.get_point_cloud_frame_rate('/aima/hal/lidar/neck/pointcloud')
        xunfei_frame_result = runner.get_aima_pub_sub_frame_rate('/aima/hal/camera/interactive/color')
        pub_fish_eye_chest_left_result = runner.get_pub_topic_frame_rate(
            '/aima/hal/fish_eye_camera/chest_left/color')
        pub_fish_eye_chest_right_result = runner.get_pub_topic_frame_rate(
            '/aima/hal/fish_eye_camera/chest_right/color')
        camera_head_front_color_result = runner.get_rgbd_head_color_frame_rate(
            '/aima/hal/rgbd_camera/head_front/color')
        pub_camera_waist_front_color_result = runner.get_pub_topic_frame_rate(
            '/aima/hal/rgbd_camera/waist_front/color')

        pub_lidar_frame_rate = lidar_frame_result['res']['text']['pub_avg_fps']
        sub_lidar_frame_rate = lidar_frame_result['res']['text']['sub_avg_fps']
        pub_xunfei_frame_rate = xunfei_frame_result['res']['text']['pub_avg_fps']
        sub_xunfei_frame_rate = xunfei_frame_result['res']['text']['sub_avg_fps']
        pub_fish_eye_chest_left_frame_rate = pub_fish_eye_chest_left_result['res']['text']
        pub_fish_eye_chest_right_frame_rate = pub_fish_eye_chest_right_result['res']['text']
        pub_camera_head_front_color_frame_rate = camera_head_front_color_result['res']['text']['pub_avg_fps']
        sub_camera_head_front_color_frame_rate = camera_head_front_color_result['res']['text']['sub_avg_fps']
        pub_camera_waist_front_color_frame_rate = pub_camera_waist_front_color_result['res']['text']
        result['pub_lidar_frame_rate'] = pub_lidar_frame_rate
        result['sub_lidar_frame_rate'] = sub_lidar_frame_rate
        result['pub_xunfei_camera_rate'] = pub_xunfei_frame_rate
        result['sub_xunfei_camera_rate'] = sub_xunfei_frame_rate
        result['pub_fish_eye_chest_left_frame_rate'] = pub_fish_eye_chest_left_frame_rate
        result['pub_fish_eye_chest_right_frame_rate'] = pub_fish_eye_chest_right_frame_rate
        result['pub_camera_head_front_color_frame_rate'] = pub_camera_head_front_color_frame_rate
        result['sub_camera_head_front_color_frame_rate'] = sub_camera_head_front_color_frame_rate
        result['pub_camera_waist_front_color_frame_rate'] = pub_camera_waist_front_color_frame_rate

        pub_lidar_frame_assert_res = runner.assert_topic_rate('/aima/hal/lidar/neck/pointcloud', pub_lidar_frame_rate)
        sub_lidar_frame_assert_res = runner.assert_topic_rate('/aima/hal/lidar/neck/pointcloud', sub_lidar_frame_rate)
        pub_xunfei_frame_assert_res = runner.assert_topic_rate('/aima/hal/camera/interactive/color', pub_xunfei_frame_rate)
        sub_xunfei_frame_assert_res = runner.assert_topic_rate('/aima/hal/camera/interactive/color', sub_xunfei_frame_rate)
        pub_chest_left_frame_assert_res = runner.assert_topic_rate('/aima/hal/fish_eye_camera/chest_left/color',
                                                                   pub_fish_eye_chest_left_frame_rate)
        pub_chest_right_frame_assert_res = runner.assert_topic_rate('/aima/hal/fish_eye_camera/chest_right/color',
                                                                    pub_fish_eye_chest_right_frame_rate)
        pub_head_front_frame_assert_res = runner.assert_topic_rate('/aima/hal/rgbd_camera/head_front/color',
                                                                   pub_camera_head_front_color_frame_rate)
        sub_head_front_frame_assert_res = runner.assert_topic_rate('/aima/hal/rgbd_camera/head_front/color',
                                                                   sub_camera_head_front_color_frame_rate)
        pub_waist_front_frame_assert_res = runner.assert_topic_rate('/aima/hal/rgbd_camera/waist_front/color',
                                                                    pub_camera_waist_front_color_frame_rate)

        if sub_lidar_frame_assert_res['res']['status_code'] != 200:
            sub_lidar_frame_assert_pf = 'Failed'
        if sub_head_front_frame_assert_res['res']['status_code'] != 200:
            sub_head_front_frame_assert_pf = 'Failed'
        if sub_xunfei_frame_assert_res['res']['status_code'] != 200:
            sub_xunfei_frame_assert_pf = 'Failed'
        result["sub_lidar_frame_assert_result"] = sub_lidar_frame_assert_pf
        result["sub_camera_head_frame_assert_result"] = sub_head_front_frame_assert_pf
        result["sub_xunfei_camera_assert_result"] = sub_xunfei_frame_assert_pf

        pub_lidar_frame_assert_pf = 'Passed'
        pub_xunfei_frame_assert_pf = 'Passed'
        pub_chest_left_frame_assert_pf = 'Passed'
        pub_chest_right_frame_assert_pf = 'Passed'
        pub_head_front_frame_assert_pf = 'Passed'
        pub_waist_front_frame_assert_pf = 'Passed'
        if pub_lidar_frame_assert_res['res']['status_code'] != 200:
            pub_lidar_frame_assert_pf = 'Failed'
        if pub_xunfei_frame_assert_res['res']['status_code'] != 200:
            pub_xunfei_frame_assert_pf = 'Failed'
        if pub_chest_left_frame_assert_res['res']['status_code'] != 200:
            pub_chest_left_frame_assert_pf = 'Failed'
        if pub_chest_right_frame_assert_res['res']['status_code'] != 200:
            pub_chest_right_frame_assert_pf = 'Failed'
        if pub_head_front_frame_assert_res['res']['status_code'] != 200:
            pub_head_front_frame_assert_pf = 'Failed'
        if pub_waist_front_frame_assert_res['res']['status_code'] != 200:
            pub_waist_front_frame_assert_pf = 'Failed'
        result["pub_lidar_frame_assert_result"] = pub_lidar_frame_assert_pf
        result["pub_xunfei_camera_assert_result"] = pub_xunfei_frame_assert_pf
        result["pub_fish_eye_left_frame_assert_result"] = pub_chest_left_frame_assert_pf
        result["pub_fish_eye_right_frame_assert_result"] = pub_chest_right_frame_assert_pf
        result["pub_camera_head_frame_assert_result"] = pub_head_front_frame_assert_pf
        result["pub_camera_waist_frame_assert_result"] = pub_waist_front_frame_assert_pf
        # ============================AIMA PUB HAL frame rate end ==================================

        # ============================ orin x86 time start ==============================
        orin_time_res = runner.get_orin_datetime()
        orin_datetime = orin_time_res['res']['text']
        result['orin_datetime'] = orin_datetime
        x86_time_res = runner.get_x86_datetime()
        x86_datetime = x86_time_res['res']['text']
        result['x86_datetime'] = x86_datetime
        time_difference_res = runner.get_orin_x86_timestamp_difference(orin_datetime, x86_datetime)
        if time_difference_res['res']['status_code'] != 500:
            result["timestamp_diff"] = -1
        time_difference = time_difference_res['res']['text']
        result["timestamp_diff"] = time_difference
        # ============================ orin x86 time end ==============================

        ifconfig_thread.join(1)  # 关闭线程
        netstat_thread.join(1)  # 关闭线程
        result_list.append(result)
        runner.append_to_csv(result, csv_path)


    def assert_eth1_ready_case(self, config):
        runner = AllKeyWords(config)  # 创建runner对象
        start_time = int(datetime.now().timestamp())
        hours = 11  # 需要跑的时间
        end_time = start_time + 3600 * hours
        result_list = []
        case_dir = os.path.join(config.dataset_output_path, config.case_data.data_name)
        csv_path = os.path.join(case_dir, 'result.csv')
        switch_count = 0
        # os.popen("echo 1|sudo chmod 666 /dev/ttyUSB0")
        while int(datetime.now().timestamp()) < end_time:
            switch_count += 1
            print(f"end_time: {end_time}")
            print(f"now: {datetime.now().timestamp()}")
            print(f"switch_count: {switch_count}")
            runner.power_off()
            power_off_time = datetime.now().strftime("%Y%m%dT%H%M%S")  # 记录关机时间
            time.sleep(3)
            runner.power_on()
            power_on_time = datetime.now().strftime("%Y%m%dT%H%M%S")  # 3、记录开机时间
            power_on_timestamp = datetime.strptime(power_on_time, "%Y%m%dT%H%M%S").timestamp()

            # 校验eth1 ready
            eth1_res = runner.assert_orin_eth1_is_ready()
            eth1_assert_end_time = datetime.now().strftime("%Y%m%dT%H%M%S")  # 4、记录eth1检验结束时间
            eth1_assert_end_time_timestamp = datetime.strptime(eth1_assert_end_time, "%Y%m%dT%H%M%S").timestamp()
            power_on_to_eth1_assert_end_duration = eth1_assert_end_time_timestamp - power_on_timestamp  # 时间差值

            if eth1_res['res']['status_code'] == 200:
                eth1_assert_result = "Passed"
            else:
                eth1_assert_result = "Failed"
                result = {"power_off_time": power_off_time, "power_on_time": power_on_time, "eth1_assert_end_time": eth1_assert_end_time,
                      "power_on_to_eth1_assert_end_duration": power_on_to_eth1_assert_end_duration, "eth1_assert_result": eth1_assert_result}
                result_list.append(result)
                runner.append_to_csv(result, csv_path)
                print(eth1_assert_result)
                print(eth1_res)
                break

            result = {"power_off_time": power_off_time, "power_on_time": power_on_time, "eth1_assert_end_time": eth1_assert_end_time,
                      "power_on_to_eth1_assert_end_duration": power_on_to_eth1_assert_end_duration, "eth1_assert_result": eth1_assert_result}
            result_list.append(result)
            runner.append_to_csv(result, csv_path)
        finally_result = {"power_off_time": "", "power_on_time": "", "eth1_assert_end_time": "",
                      "power_on_to_eth1_assert_end_duration": "", "eth1_assert_result": "",
                          "switch_count": f"count: {switch_count}"}
        runner.append_to_csv(finally_result, csv_path)
        print(f"finally switch_count: {switch_count}")


    def switch_action(self, config):
        runner = AllKeyWords(config)  # 创建runner对象
        report_dir = os.path.join(config.common_config.agibot_eval_ws_path, 'report')
        date_report_dir_list = os.listdir(report_dir)
        current_date_report_dir_name = sorted(date_report_dir_list)[-1]
        current_date_report_dir = os.path.join(report_dir, current_date_report_dir_name)
        dataset_dir = os.path.join(current_date_report_dir, config.dataset_output_name)
        csv_path = os.path.join(dataset_dir, 'result.csv')
        while True:
            rl_locomotion_arm_ext_joint_time = datetime.now().strftime("%Y%m%dT%H%M%S")
            runner.set_design_mc_action(0)
            assert_result_1 = runner.assert_design_mc_action(0)
            if assert_result_1['res']['status_code'] == 200:
                rl_locomotion_arm_ext_joint_result = "Passed"
            else:
                rl_locomotion_arm_ext_joint_result = "Failed"
            time.sleep(5)
            rl_locomotion_default_time = datetime.now().strftime("%Y%m%dT%H%M%S")
            runner.set_design_mc_action(1)
            assert_result_2 = runner.assert_design_mc_action(1)
            if assert_result_2['res']['status_code'] == 200:
                rl_locomotion_default_result = "Passed"
            else:
                rl_locomotion_default_result = "Failed"
            result = {"rl_locomotion_arm_ext_joint_time": rl_locomotion_arm_ext_joint_time,
                      "rl_locomotion_arm_ext_joint_result": rl_locomotion_arm_ext_joint_result,
                      "rl_locomotion_default_time": rl_locomotion_default_time,
                      "rl_locomotion_default_result": rl_locomotion_default_result}
            runner.append_to_csv(result, csv_path)
