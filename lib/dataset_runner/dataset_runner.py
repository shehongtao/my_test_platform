import os
import time

from common.util import proto_io, report_helper
from lib.case_runner.case_runner import CaseRunner
from proto_out.scenario_data_pb2 import ScenarioDataset
from proto_out.task_config_pb2 import CaseRunnerConfig


class DatasetRunner:
    def __init__(self, dataset_runner_config, output_dir):
        self.common_config = dataset_runner_config.common_config
        self.dataset_runner_config = dataset_runner_config
        self.case_count = 0
        self.total_time = 0
        self.dataset_file_path = self.dataset_runner_config.dataset_path
        self.dataset_output_dir = os.path.join(output_dir, self.dataset_runner_config.dataset_output_name)
        self.dataset_result = {"verify_result": "", "eval_result": "", "dataset_name": "", "dataset_desc": "",
                                "case_count": 0, "passed_count": 0, "failed_count": 0,
                                "crashed_count": 0, "total_time": 0.0, "case_result_list": []}


    def run_dataset_cases(self):
        dataset_begin_time = time.perf_counter()
        scenario_dataset_obj = ScenarioDataset()
        proto_io.get_pb_from_text_file(self.dataset_file_path, scenario_dataset_obj)
        self.dataset_result["dataset_desc"] = scenario_dataset_obj.description
        case_data_list = scenario_dataset_obj.case_data
        self.case_count = len(case_data_list)
        for case_data in case_data_list:
            os.mkdir(os.path.join(self.dataset_output_dir, case_data.data_name))
            case_conf_obj = CaseRunnerConfig()
            case_conf_obj.common_config.CopyFrom(self.dataset_runner_config.common_config)
            case_conf_obj.dataset_output_path = self.dataset_output_dir
            case_conf_obj.case_data.CopyFrom(case_data)
            case_runner = CaseRunner(case_conf_obj)
            case_runner.run_case()
            self.dataset_result["case_result_list"].append(case_runner.case_summary_result)

        dataset_end_time = time.perf_counter()
        self.total_time = dataset_end_time - dataset_begin_time
        self.generate_dataset_report()
        return True


    def pre_run(self):
        scenario_dataset_obj = ScenarioDataset()
        proto_io.get_pb_from_text_file(self.dataset_file_path, scenario_dataset_obj)
        self.dataset_result["dataset_desc"] = scenario_dataset_obj.description
        case_data_list = scenario_dataset_obj.case_data
        for case_data in case_data_list:
            os.mkdir(os.path.join(self.dataset_output_dir, case_data.data_name))


    def generate_dataset_report(self):
        # 生成数据集报告
        dataset_verify_result = "Passed"  # 1、此处判断一个数据集中 所有的case的验证结果
        for case_result in self.dataset_result['case_result_list']:
            if case_result["step_verify_result"] == "Passed":
                # 若case中的step的验证结果为true，则整个case为true，dataset这边则不变
                self.dataset_result["passed_count"] += 1
            else:
                # 若其中一个case的verify结果为False，则将整个dataset置为Failed
                dataset_verify_result = "Failed"
                self.dataset_result["failed_count"] += 1
        self.dataset_result["dataset_name"] = self.name()
        self.dataset_result["verify_result"] = dataset_verify_result
        self.dataset_result["case_count"] = self.case_count
        self.dataset_result["total_time"] = self.total_time
        self.dataset_result["dataset_report_path"] = os.path.join(self.name(), "dataset_result.html")
        report_helper.generate_dataset_html(self.dataset_result, self.dataset_output_dir,
                                            self.common_config.agibot_eval_ws_path)

    def name(self):
        return self.dataset_runner_config.dataset_output_name

