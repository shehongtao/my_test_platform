import asyncio
import copy
import datetime
import os.path
import random
import re
import string
import time
import pygame
import textgrid
from common.util.http_helper import basic_request
from common.util.method_helper import chinese_name, ChineseDecorator
from keywords.basic_voice_keywords.basic_voice_keywords import start_event
from proto_out.voice.wake_up_pb2 import WakeUp
from common.util.generator_workspace import VOICE_REQUEST_FILE_NAME, ASR_MATCH_FILE_NAME
from proto_out.voice.voice_request_pb2 import VoiceRequests
from proto_out.voice.match_voice_asr_pb2 import MatchInfo
from common.util import proto_io
import logging
logger = logging.getLogger(__name__)


def generate_event_id():
    return "event_" + ''.join(random.choices(string.ascii_letters + string.digits, k=21))

class BasicVoice:

    def __init__(self, config):
        self.config = config
        self.orin_ip = self.config.common_config.orin_ip
        self.x86_ip = self.config.common_config.x86_ip
        self.data_path = self.config.case_data.data_path

    def assert_gt_and_pred_text(self, gt_text, pred_text, asr_info_list):
        if pred_text == "":
            return "Failed"
        replace_gt = gt_text.replace("?", "")
        replace_gt = replace_gt.replace(",", "")
        replace_gt = replace_gt.replace(".", "")

        replace_pred = pred_text.replace("?", "")
        replace_pred = replace_pred.replace(",", "")
        replace_pred = replace_pred.replace(".", "")
        if replace_pred.strip() == replace_gt.strip():
            return "Passed"
        else:
            match_text_list = []
            for asr_info_obj in asr_info_list:
                if gt_text == asr_info_obj.asr_text:
                    match_text_list = list(asr_info_obj.match_text)
            print(f"match_text_list: {match_text_list}")
            if pred_text in match_text_list:
                return "Passed"
            return "Failed"



    @ChineseDecorator("voice_智能语音")
    def voice_request(self,voice_name, pcm_file_path):
        try:
            event_id = generate_event_id()
            messages, need_times = asyncio.run(start_event(self.x86_ip, pcm_file_path, self.config.common_config.device_sn, event_id))
            # messages = {"recv_msg": "", "sr_msg": "","action_type": "", "action_value": ""}
            recv_msg = messages['recv_msg']
            sr_msg = messages['sr_msg']
            if messages['action_type'] != '':
                action_type = messages['action_type']['type']
                action_value = messages['action_value']['value']
            else:
                action_type = ''
                action_value = ''
            print(f"action_type:{action_type}")
            print(f"action_value:{action_value}")
            # message = eval(messages[0])['text']
            res = {"status_code": 200, "text": {'recv_msg': recv_msg, 'sr_msg': sr_msg, 'action_type': action_type, 'action_value': action_value, 'event_id': event_id, 'need_times': need_times}}
        except Exception as e:
            print(f"voice_request error:{str(e)}")
            res = {"status_code": 500, "text": f"Error: {str(e)}, event_id: {event_id}"}
        return {"res": res, "param": voice_name}

    @ChineseDecorator("voice_判断asr识别文本")
    def voice_assert_asr_text(self, expect, real_res, assert_asr_value):
        expect_copy = copy.deepcopy(expect)
        real_res_copy = copy.deepcopy(real_res)
        real_res_copy = real_res_copy.replace(' ', '')
        real_res_copy = real_res_copy.replace('它', '')
        real_res_copy = real_res_copy.replace('他', '')
        real_res_copy = real_res_copy.replace('她', '')
        expect_copy = expect_copy.replace('-', '')
        expect_copy = expect_copy.replace('?', '')
        expect_copy = expect_copy.replace(' ', '')
        expect_copy = expect_copy.replace('（', '')
        expect_copy = expect_copy.replace('）', '')
        expect_copy = expect_copy.replace('它', '')
        expect_copy = expect_copy.replace('他', '')
        expect_copy = expect_copy.replace('她', '')
        real_res = real_res.replace(' ', '')
        if assert_asr_value:
            if expect_copy.lower() == real_res_copy.lower():
                res = {"status_code": 200, "text": '相同'}
            else:
                res = {"status_code": 500, "text": '不相同'}
        else:
            if real_res != '':
                res = {"status_code": 200, "text": '不为空'}
            else:
                res = {"status_code": 500, "text": '返回为空'}

        return {"res": res, "param": f'expect:{expect}, real_res:{real_res}'}


    @ChineseDecorator("voice_判断返回文本")
    def voice_assert_res_text(self, expect, real_res, assert_res_text):
        expect = expect.replace('-', '')
        if assert_res_text:
            if expect.lower() == real_res.lower():
                res = {"status_code": 200, "text": '相同'}
            else:
                res = {"status_code": 500, "text": '不相同'}
        else:
            if real_res != '':
                res = {"status_code": 200, "text": '不为空'}
            else:
                res = {"status_code": 500, "text": '返回为空'}
        return {"res": res, "param": f'expect:{expect}, real_res:{real_res}'}

    @ChineseDecorator("voice_判断action文本")
    def voice_assert_action_value(self, expect, real_res):
        if expect == real_res:
            res = {"status_code": 200, "text": '相同'}
        else:
            res = {"status_code": 500, "text": '不相同'}
        return {"res": res, "param": f'expect:{expect}, real_res:{real_res}'}

    @ChineseDecorator("voice_判断action类型")
    def voice_assert_action_type(self, expect, real_res):
        if expect == real_res:
            res = {"status_code": 200, "text": '相同'}
        else:
            res = {"status_code": 500, "text": '不相同'}
        return {"res": res, "param": f'expect:{expect}, real_res:{real_res}'}

    @ChineseDecorator("二开唤醒")
    def voice_wake_up(self):
        wakeup_obj = WakeUp()
        print(self.data_path)
        print(wakeup_obj.text)
        proto_io.get_pb_from_text_file(self.data_path, wakeup_obj)
        api = "rpc/aimdk.protocol/AgentControlService/WakeUpRequest"
        header = {'Content-Type': 'application/json'}
        url = f"http://{self.orin_ip}:59301/{api}"
        payload = {
            "text": wakeup_obj.text,
            "motion": wakeup_obj.motion_info.motion_id,
            "emotion": wakeup_obj.emotion_info.motion_id,
            "reason": wakeup_obj.reason,
            "domain": wakeup_obj.domain
        }
        res = basic_request(url, header, payload)
        return {"res": res, "param": f'motion:{wakeup_obj.motion_info.motion_des}, emotion:{wakeup_obj.emotion_info.motion_des}'}

    @ChineseDecorator("记录时间戳")
    def record_timestamp(self):
        current_timestamp = time.time()
        logger.info(f"current_timestamp: {current_timestamp}")
        return {"res": {"status_code":200, "text": current_timestamp}, "param": f'current_timestamp: {current_timestamp}'}

    @ChineseDecorator("语音播报")
    def play_wav(self):
        pygame.init()
        file_name_list = os.listdir(self.data_path)
        wav_name = ""
        for file_name in file_name_list:
            if file_name.endswith('.wav'):
                wav_name = file_name
        wav_file_path = os.path.join(self.data_path, wav_name)
        pygame.mixer.music.load(wav_file_path)

        # 播放音乐
        pygame.mixer.music.play()

        # 等待音乐播放完毕（可选）
        while pygame.mixer.music.get_busy():
            pygame.time.Clock().tick(10)

        # 退出pygame（如果你打算在脚本结束前不继续运行）
        pygame.quit()
        return {"res": {"status_code":200, "text": f"play {wav_file_path} done"}, "param": f''}

    @ChineseDecorator("匹配agent与interaction")
    def match_agent_and_interaction(self, agent_log_path, interaction_log_path, start_timestamp, end_timestamp):
        try:
            with open(interaction_log_path, 'r') as f:
                interaction_data_list = f.readlines()
            with open(agent_log_path, 'r') as f:
                agent_data_list = f.readlines()

            agent_pattern = re.compile(
                r'\[(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\.\d{6})\].*?'
                r'event_id:\s*(?P<event_id>\S+?),.*?'  # event_id
                r'final asr result:\s*(?P<asr>.+?)\s*, 距离'  # 到“距离”之前
            )

            interaction_pattern = re.compile(
                r'\[(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\.\d{6})\].*?'
                r'SetTTSStatus text:\s*(?P<text>.+?)Begin !!!!\s+trace_id:(?P<trace_id>\S+)'
            )
            event_id_dict = {}
            for agent_data in agent_data_list:
                m = agent_pattern.search(agent_data)
                if m:
                    asr_timestamp_str = m.group("timestamp").strip()  # 获取asr日志时间戳
                    dt = datetime.datetime.strptime(asr_timestamp_str, '%Y-%m-%d %H:%M:%S.%f')
                    asr_timestamp = dt.timestamp()
                    if start_timestamp < asr_timestamp < end_timestamp:
                        event_id_dict[m.group('event_id')] = {"asr_timestamp": m.group("timestamp").strip(),
                                                              "event_id": m.group("event_id").strip(),
                                                              "pred_asr": m.group("asr").strip().lower(),
                                                              "inter_timestamp_list": [],
                                                              "trace_id_list": [],
                                                              'tts_text': '',
                                                              'gt_asr': '',
                                                              'asr_assert': ''}
                    else:
                        continue

            interaction_dict = {}
            for interaction_data in interaction_data_list:
                m = interaction_pattern.search(interaction_data)
                if m:
                    inter_timestamp_str = m.group("timestamp").strip()  # 获取asr日志时间戳
                    dt = datetime.datetime.strptime(inter_timestamp_str, '%Y-%m-%d %H:%M:%S.%f')
                    inter_timestamp = dt.timestamp()
                    if start_timestamp < inter_timestamp < end_timestamp:
                        # print('timestamp :', m.group('timestamp'))
                        # print('start text:', m.group('text').strip())
                        # print('trace_id  :', m.group('trace_id'))
                        interaction_dict[m.group('trace_id')] = {"inter_timestamp": m.group("timestamp").strip(),
                                                                 "trace_id": m.group("trace_id").strip(),
                                                                 "tts_text": m.group("text").strip().lower()}

            for agent_k, agent_v in event_id_dict.items():
                for inter_k, inter_v in interaction_dict.items():
                    if agent_k in inter_k:
                        event_id_dict[agent_k]['inter_timestamp_list'].append(inter_v['inter_timestamp'])
                        event_id_dict[agent_k]['trace_id_list'].append(inter_v['trace_id'])
                        event_id_dict[agent_k]['tts_text'] += inter_v['tts_text']
            return {"res": {"status_code": 200, "text": event_id_dict}, "param": f''}
        except Exception as e:
            return {"res": {"status_code": 500, "text": str(e)}, "param": f''}

    @ChineseDecorator("解析textgrid文件")
    def parse_text_grid(self):
        try:
            case_file_list = os.listdir(self.data_path)
            textgrid_name = ""
            for case_name in case_file_list:
                if case_name.endswith('TextGrid'):
                    textgrid_name = case_name
                    break

            textgrid_file_path = os.path.join(self.data_path, textgrid_name)
            # 1) 读文件
            tg = textgrid.TextGrid.fromFile(textgrid_file_path)

            # 2) 遍历所有 tier，把 IntervalTier 抽出转 DataFrame
            records = []
            for tier in tg:
                if tier.__class__.__name__ == "IntervalTier":
                    for iv in tier:
                        if iv.mark.strip() == "":
                            continue
                        records.append({
                            "tier": tier.name,
                            "xmin": iv.minTime,
                            "xmax": iv.maxTime,
                            "text": iv.mark.lower()
                        })
            return {"res": {"status_code": 200, "text": records}, "param": f''}
        except Exception as e:
            return {"res": {"status_code": 500, "text": str(e)}, "param": f''}

    @ChineseDecorator("匹配textgrid与event")
    def match_textgrid_and_event(self, start_timestamp, records, event_res_dict):
        result_dict_demo = {'gt_asr': '',
                            "pred_asr": "",
                            'asr_assert': '',
                            'tts_text': '',
                            "event_id": "",
                            "asr_timestamp": "",
                            "inter_timestamp_list": [],
                            "trace_id_list": []
                            }
         # Unix 时间戳（秒，带微秒）
        result_list = []
        matched_event_id_list = []

        try:
            # 解析匹配数据  /home/zy/Downloads/play_wav_dataset/huangzuhui/case_001/
            testdata_path_list = self.data_path.split("/")
            if testdata_path_list[-1] == "":
                dataset_dir_list = testdata_path_list[:-3]
            else:
                dataset_dir_list = testdata_path_list[:-2]
            dataset_dir = "/".join(dataset_dir_list)
            asr_match_file_path = os.path.join(dataset_dir, ASR_MATCH_FILE_NAME)
            print(f"asr_match_file_path: {asr_match_file_path}")
            match_obj = MatchInfo()
            proto_io.get_pb_from_text_file(asr_match_file_path, match_obj)
            asr_info_list = list(match_obj.asr_info)
            print(f"asr_info_list: {asr_info_list}")

            for record in records:
                result_dict = copy.deepcopy(result_dict_demo)
                if record['text'].strip() == "":
                    continue
                xmax_time = record['xmax']
                real_text = record['text']
                result_dict['gt_asr'] = real_text
                for event_k, event_v in event_res_dict.items():
                    asr_datetime = event_v['asr_timestamp']
                    dt = datetime.datetime.strptime(asr_datetime, "%Y-%m-%d %H:%M:%S.%f")
                    asr_timestamp = dt.timestamp()  # Unix 时间戳（秒，带微秒）
                    asr_duration = asr_timestamp - start_timestamp  # asr的时间差
                    if abs(asr_duration - xmax_time) <= 3:
                        matched_event_id_list.append(event_k)
                        result_dict["pred_asr"] = event_v["pred_asr"]
                        asr_assert_result = self.assert_gt_and_pred_text(real_text, event_v["pred_asr"], asr_info_list)
                        result_dict["asr_assert"] = asr_assert_result
                        result_dict["tts_text"] = event_v["tts_text"]
                        result_dict["event_id"] = event_v["event_id"]
                        result_dict["asr_timestamp"] = event_v["asr_timestamp"]
                        result_dict["inter_timestamp_list"] = event_v["inter_timestamp_list"]
                        result_dict["trace_id_list"] = event_v["trace_id_list"]
                result_list.append(result_dict)

            for event_k, event_v in event_res_dict.items():
                if event_k not in matched_event_id_list:
                    result_dict = copy.deepcopy(result_dict_demo)
                    result_dict['gt_asr'] = "###"
                    result_dict["pred_asr"] = event_v["pred_asr"]
                    result_dict["asr_assert"] = "Failed"
                    result_dict["tts_text"] = event_v["tts_text"]
                    result_dict["event_id"] = event_v["event_id"]
                    result_dict["asr_timestamp"] = event_v["asr_timestamp"]
                    result_dict["inter_timestamp_list"] = event_v["inter_timestamp_list"]
                    result_dict["trace_id_list"] = event_v["trace_id_list"]
                    result_list.append(result_dict)
            return {"res": {"status_code": 200, "text": result_list}, "param": f''}
        except Exception as e:
            return {"res": {"status_code": 500, "text": str(e)}, "param": f''}
