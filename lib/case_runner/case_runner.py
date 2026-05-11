import copy
import os
import time
import traceback
from common.util import report_helper, excel_helper
from common.util.method_helper import MethodDispatcher, ChineseDecorator
from cases_dir.integration_case_class import IntegrationCases
from lib.verifier.depend_verifier import DependVerifier
from lib.verifier.step_verifier import StepVerifier


class CaseRunner:
    def __init__(self, config):
        self.config = config
        self.common_config = self.config.common_config
        self.x86_ip = self.common_config.x86_ip
        self.orin_ip = self.common_config.orin_ip
        self.case_data = self.config.case_data
        self.depend_case = self.case_data.depend_case
        self.data_name = self.case_data.data_name
        self.data_path = self.case_data.data_path
        self.do_infer = self.config.common_config.do_infer
        self.do_eval = self.config.common_config.do_eval
        self.do_verify = self.config.common_config.do_verify
        self.step_count = 0
        self.passed_count = 0
        self.failed_count = 0
        self.crashed_count = 0
        self.cost_time = 0
        self.case_output_dir = os.path.join(self.config.dataset_output_path, self.data_name)
        self.case_eval_result = {"eval_index_1": "", "eval_index_2": "", "eval_index_3": "", "eval_index_4": "",
                                 "eval_index_5": "", "eval_index_6": ""}
        self.infer_step_result_list = []
        self.case_summary_result = {"total_step_count": 0, "total_time": 0, "case_name": self.data_name, "case_desc": self.case_data.description,
                                    "case_verify_result": "", "step_verify_result": "", "case_report_path": "",
                                    "case_eval_result": "", "step_result_list": []}


    def run_case(self):
        case_begin_time = time.perf_counter()

        if self.do_infer:
            self.infer()
        if self.do_eval:
            self.eval()
        if self.do_verify:
            # self.depend_verify()
            pass
        self.step_verify()
        self.generate_case_steps_csv()

        case_end_time = time.perf_counter()
        self.cost_time = case_end_time - case_begin_time
        self.generate_case_report()

    def infer(self):
        try:
            integrate_obj = IntegrationCases()
            dispatcher = MethodDispatcher(integrate_obj)
            dispatcher.call(self.depend_case, self.config)
            self.infer_step_result_list = copy.deepcopy(ChineseDecorator.return_values)
            ChineseDecorator.clear_records()
        except Exception as e:
            self.infer_step_result_list = [{'function': 'error', 'chinese_name': '错误', 'result': {'res': {'status_code': 0, 'text': str(traceback.format_exc())}, 'param': self.data_path}}]


    def eval(self):
        # 仅做动捕 的结果评测
        pass

    def step_verify(self):
        step_verifier = StepVerifier()
        step_verifier.verify(self.infer_step_result_list)
        self.step_count = step_verifier.step_count
        self.passed_count = step_verifier.passed_count
        self.failed_count = step_verifier.failed_count
        self.crashed_count = step_verifier.crashed_count
        self.case_summary_result["step_result_list"] = step_verifier.step_result_list
        self.case_summary_result["step_verify_result"] = step_verifier.steps_verify_result

    def generate_case_report(self):
        self.case_summary_result["total_step_count"] = self.step_count
        self.case_summary_result["passed_count"] = self.passed_count
        self.case_summary_result["failed_count"] = self.failed_count
        self.case_summary_result["crashed_count"] = self.crashed_count
        self.case_summary_result["total_time"] = self.cost_time
        self.case_summary_result["case_report_path"] = os.path.join(self.data_name, 'case_result.html')
        report_helper.generate_case_html(self.case_summary_result, self.case_output_dir, self.common_config.agibot_eval_ws_path)

    def generate_case_steps_csv(self):
        file_path = os.path.join(self.case_output_dir, 'steps.xlsx')
        data_dict = {
            "StepNum": [],
            "StepName": [],
            "Param": [],
            "ResText": [],
            "数据名称": [self.data_name],
            "依赖Case": [self.depend_case],
            "数据路径": [self.data_path],
            "数据描述": [self.case_data.description]
        }
        step_result_list = self.case_summary_result['step_result_list']
        for step_result in step_result_list:
            data_dict['StepNum'].append(step_result['step'])
            data_dict['StepName'].append(step_result['name'])
            data_dict['Param'].append(step_result['param'])
            data_dict['ResText'].append(step_result['step_response'])
        excel_helper.write_excel(data_dict, file_path)


    def name(self):
        return self.data_name

