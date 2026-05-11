from keywords.func_keywords.rpc_runner_keywords import RpcRunner
from keywords.func_keywords.channel_runner_keywords import ChannelRunner
from keywords.func_keywords.voice_runner_keywords import VoiceRunner
from keywords.func_keywords.shell_runner_keywords import ShellRunner
from keywords.func_keywords.power_switch_keywords import PowerSwitch
from keywords.func_keywords.ota_runner_keywords import OTAUpdate
from keywords.func_keywords.ros2_runner_keywords import Ros2Runner
from keywords.func_keywords.fault_code_keywords import FaultCodeInjectionRunner

class AllKeyWords(RpcRunner, ChannelRunner, VoiceRunner, ShellRunner, PowerSwitch, OTAUpdate, Ros2Runner, FaultCodeInjectionRunner):
    def run(self):
        pass