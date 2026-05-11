import asyncio
import time
import os.path
from common.util.method_helper import chinese_name, ChineseDecorator
from common.util.generator_workspace import VOICE_REQUEST_FILE_NAME
from keywords.basic_voice_keywords.basic_voice_runner_keywords import BasicVoice
from proto_out.voice.voice_request_pb2 import VoiceRequests
from common.util import proto_io

class VoiceRunner(BasicVoice):
    @chinese_name("VOICE_智能语音")
    def voice_requests(self):
        res_list = []
        voice_pb_file_path = os.path.join(self.data_path, VOICE_REQUEST_FILE_NAME)
        voice_objs = VoiceRequests()
        proto_io.get_pb_from_text_file(voice_pb_file_path, voice_objs)
        for voice_obj in voice_objs.voice_request:
            voice_name = voice_obj.voice_name
            voice_file_path = voice_obj.voice_file_path
            expect_action_type = voice_obj.expect_action_type
            expect_action_value = voice_obj.expect_action_value
            expect_asr_value = voice_obj.expect_asr_value
            expect_res_text = voice_obj.expect_res_text
            try:
                res = self.voice_request(voice_name, voice_file_path)
            except Exception as e:
                res = {"res": {'status_code': 0, 'text': str(e)}, 'param': voice_name}
            res_list.append(res)
        return res_list

