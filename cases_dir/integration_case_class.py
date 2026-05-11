from cases_dir.full_testcase.full_case import FullCase
from cases_dir.mojia.mojia_demo import MoJiaDemoCase
from cases_dir.voice_case.voice_demo import VoiceDemo
from cases_dir.power_on_off_case.power_switch import PowerCase
from cases_dir.ota_update_case.ota_update import OTACase
from cases_dir.fault_code_inject.fault_code_inject import FaultCodeInjectCase

class IntegrationCases(MoJiaDemoCase, FullCase, VoiceDemo, PowerCase, OTACase, FaultCodeInjectCase):
    # 集成所有的case，继承case的类即可。
    def nothing(self):
        pass