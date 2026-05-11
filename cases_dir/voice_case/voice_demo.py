import os.path
import time

import pandas as pd

from keywords.all_keywords import AllKeyWords
from proto_out.voice.voice_request_pb2 import VoiceRequest
from common.util.generator_workspace import VOICE_REQUEST_FILE_NAME
from common.util import proto_io

class VoiceDemo:
    def send_voice_request(self, config):
        print("")
        time.sleep(2)
        # wss://aiem-gw.agibot.com/v1/session?device=cc12345
        data_path = config.case_data.data_path
        runner = AllKeyWords(config)  # 创建runner对象
        voice_obj = VoiceRequest()
        voice_pb_file_path = os.path.join(data_path, VOICE_REQUEST_FILE_NAME)
        proto_io.get_pb_from_text_file(voice_pb_file_path, voice_obj)

        voice_name = voice_obj.voice_name
        voice_file_path = voice_obj.voice_file_path
        expect_action_type = voice_obj.expect_action_type
        expect_action_value = voice_obj.expect_action_value
        expect_asr_value = voice_obj.expect_asr_value
        expect_res_text = voice_obj.expect_res_text

        assert_res_text = voice_obj.assert_res_text
        assert_action_type = voice_obj.assert_action_type
        assert_action_value = voice_obj.assert_action_value
        assert_asr_value = voice_obj.assert_asr_value

        print(voice_name)
        res = runner.voice_request(voice_name, voice_file_path)  # 语音发送
        # res = {"status_code": 200, "text": {'recv_msg': recv_msg, 'sr_msg': sr_msg, 'action_type': action_type, 'action_value': action_value}}
        if res['res']['status_code'] == 200:
            recv_msg = res['res']['text']['recv_msg']
            sr_msg = res['res']['text']['sr_msg']
            action_type = res['res']['text']['action_type']
            action_value = res['res']['text']['action_value']

            runner.voice_assert_asr_text(expect_asr_value, sr_msg, assert_asr_value)
            runner.voice_assert_res_text(expect_res_text, recv_msg, assert_res_text)
            if assert_action_type:
                runner.voice_assert_action_type(expect_action_type, action_type)
            if assert_action_value:
                runner.voice_assert_action_value(expect_action_value, action_value)

    def play_wav_and_match_log(self, config):
        runner = AllKeyWords(config)
        print("start")
        time.sleep(20)

        # 删除 x86上 agent.log
        runner.remove_x86_file("/agibot/data/agent")

        # 删除 x86上 interaction.log
        runner.remove_x86_file("/agibot/data/interaction")

        # 记录开始时间戳
        start_timestamp_res = runner.record_timestamp()
        start_timestamp = start_timestamp_res['res']['text']
        # 开始播音
        runner.play_wav()

        # 记录结束时间戳
        end_timestamp_res = runner.record_timestamp()
        end_timestamp = end_timestamp_res['res']['text']
        # 将agent 和 interaction 的日志拉到case目录下
        case_result_dir = os.path.join(config.dataset_output_path, config.case_data.data_name)  # case保存路径
        runner.download_orin_file_by_x86("/agibot/data/log/agent", "/agibot/data/agent", case_result_dir)
        runner.download_orin_file_by_x86("/agibot/data/log/interaction", "/agibot/data/interaction", case_result_dir)

        # 开始grep
        orign_interaction_log = os.path.join(case_result_dir, 'interaction')
        new_interaction_log = os.path.join(case_result_dir, 'interaction_res.log')
        orign_agent_log = os.path.join(case_result_dir, 'agent')
        new_agent_log = os.path.join(case_result_dir, 'agent_res.log')
        runner.exec_shell_command(f"cat {orign_agent_log}/agent* |grep -a 'final asr result' > {new_agent_log}")
        runner.exec_shell_command(f"cat {orign_interaction_log}/interaction* |grep -a 'SetTTSStatus'|grep -a 'Begin \!\!\!\!' > {new_interaction_log}")

        # 匹配agent和interaction的日志
        event_matched_res = runner.match_agent_and_interaction(new_agent_log, new_interaction_log, start_timestamp, end_timestamp)
        if event_matched_res['res']['status_code'] != 200:
            return
        event_matched_dict = event_matched_res['res']['text']

        # 解析grid
        text_grid_res = runner.parse_text_grid()
        if text_grid_res['res']['status_code'] != 200:
            return
        record_list = text_grid_res['res']['text']

        # 匹配textgrid 和 event
        matched_res = runner.match_textgrid_and_event(start_timestamp, record_list, event_matched_dict)
        if matched_res['res']['status_code'] != 200:
            return
        matched_list = matched_res['res']['text']
        df = pd.DataFrame(matched_list)
        df.to_csv(os.path.join(case_result_dir, "output.csv"), index=False)
        for matched_dict in matched_list:
            runner.append_to_csv(matched_dict, os.path.join(config.dataset_output_path, 'dataset_output.csv'))

    def wake_up_second_dev(self, config):
        runner = AllKeyWords(config)
        runner.voice_wake_up()
        time.sleep(10)
        # 该如何验证？
