import os
import threading
import time
from keywords.all_keywords import AllKeyWords
from common.util import proto_io
from proto_out.fault_code_injection.fault_code_injection_pb2 import FaultCodeInjection


class FaultCodeInjectCase:
    def fault_code_inject_A2(self, config):
        runner = AllKeyWords(config)
        fault_code_obj = FaultCodeInjection()
        proto_io.get_pb_from_text_file(runner.data_path, fault_code_obj)
        fault_code_real = fault_code_obj.fault_code_info.fault_code
        fault_code_res = runner.split_by_zeros(fault_code_real)
        fault_code = fault_code_res['res']['text']
        print(fault_code)
        # 1、故障码注入
        print("fault_code inject start")
        inject_thread = threading.Thread(target=runner.fault_code_inject, args=(fault_code,))
        inject_thread.start()
        # 2、接口查询
        time.sleep(2)
        for x in range(120):
            hds_res = runner._rpc_get_exception_event()
            if fault_code_real == hds_res['res']['text']['data']['event_list'][0]['code']:
                print("预期与实际相同，break")
                break
            else:
                print(f"预期为{fault_code_real}，实际为:{hds_res['res']['text']['data']['event_list'][0]['code']}")
                time.sleep(1)
        hds_res = runner.rpc_get_exception_event()
        pred_hds = hds_res['res']['text']['data']['event_list'][0]
        warning_res = runner.rpc_get_total_alert_list_req()
        pred_warning = warning_res['res']['text']['data']['alerts'][0]
        print('pred_hds')
        print(pred_hds)
        print('pred_warning')
        print(pred_warning)

        # 3、杀注入的进程
        inject_thread.join(1)
        print("fault_code inject end")
        print("start kill elink")
        runner.kill_elink_process()
        time.sleep(2)
        print('start kill embedded')
        runner.kill_embedded_process()

        # 4、结果验证
        pred_fault_code = pred_hds['code']
        pred_fault_name = pred_hds['info']
        pred_warning_code = pred_warning['alert_code']
        pred_warning_level = pred_warning['level']
        pred_warning_type = pred_warning['show_type']

        real_fault_code = fault_code_obj.fault_code_info.fault_code
        real_fault_name = fault_code_obj.fault_code_info.fault_name
        real_warning_code = fault_code_obj.fault_code_assert.warning_code
        real_warning_level = fault_code_obj.fault_code_assert.warning_level
        real_warning_type = fault_code_obj.fault_code_assert.warning_type

        runner.assert_fault_code(real_fault_code, pred_fault_code)
        runner.assert_fault_name(real_fault_name, pred_fault_name)
        runner.assert_warning_level(real_warning_level, pred_warning_level)
        runner.assert_warning_code(real_warning_code, pred_warning_code)
        runner.assert_warning_type(real_warning_type, pred_warning_type)
