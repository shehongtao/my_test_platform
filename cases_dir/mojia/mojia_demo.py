from keywords.all_keywords import AllKeyWords


class MoJiaDemoCase:
    # 墨甲的case，能够全覆盖，并且返回数据给CaseRunner
    def mojia_run_arm(self, config):
        # 墨甲的case，覆盖上半身的case，并且返回数据给CaseRunner
        runner = AllKeyWords(config)
        runner.smart_set_action()  # 13、set_action  设置行为
        runner.check_action()  # 校验状态
        runner.set_arm_scalar()  # 1、手臂运动
        runner.rpc_send_motion_command()  # 12、动作播放指令
        runner.set_finger()  # 14、set_hand_command  手指运动
        runner.set_neck()  # 16、set_neck_command
        runner.rpc_get_alert_list()  # 2、获取报警信息
        runner.rpc_get_bms_state()  # 3、获取电池状态
        runner.rpc_get_joint_state()  # 4、获取关节角度
        runner.rpc_get_joint_angle()  # 5、获取关节状态
        runner.rpc_get_neck_state()  # 6、获取头部状态
        runner.rpc_get_system_state()  # 7、获取系统状态
        safe_stop_result = runner.rpc_safe_stop()  # 11、停止
        runner.rpc_get_task_state(safe_stop_result['res']["text"]["task_id"])

    def mojia_run_walk(self, config):
        # 墨甲的 行走 case
        runner =AllKeyWords(config)
        data_path = config.case_data.data_path
        runner.smart_set_action(data_path)  # 13、set_action  设置行为
        runner.check_action(data_path)  # 校验状态
        runner.run_trajectory_walk(data_path)  # 9、下肢行动指令
        runner.set_gait_type(data_path)  # 设置步态
        runner.set_stand(data_path)


    def mojia_run_waist(self, config):
        # 墨甲的 腰部 case
        runner = AllKeyWords(config)
        data_path = config.case_data.data_path

        runner.smart_set_action(data_path)  # 13、set_action  设置行为
        runner.check_action(data_path)  # 校验状态
        runner.run_move_waist_lift(data_path)  # 10、下蹲指令
        runner.run_move_waist_sideways(data_path)  # 侧身
        runner.run_move_waist_pitch(data_path)  # 俯仰
        runner.run_move_waist_twist(data_path)  # 转身
        runner.rpc_get_joint_state()  # 4、获取关节角度
        runner.rpc_get_joint_angle()  # 5、获取关节状态
        runner.rpc_safe_stop()  # 11、停止
