import os
import time
import datetime
import logging
from common.util import report_helper
from lib.dataset_runner.dataset_runner import DatasetRunner
from common.util.common_log import init_logger


class TaskRunner:
    def __init__(self, config):
        self.task_config = config
        self.common_config = config.common_config
        self.dataset_runner_configs = config.dataset_runner_config
        self.agibot_eval_workspace = self.common_config.agibot_eval_ws_path
        self.output_dir = os.path.join(config.task_output_dir, datetime.datetime.now().strftime("%Y%m%d%H%M%S"))
        self.total_dataset_count = 0
        self.total_case_count = 0
        self.total_time = 0
        self.eval_result_dict = {}
        self.task_summary_result = {"total_dataset_count": 0, "total_case_count": 0, "total_time": 0.0, "passed_count": 0, "failed_count": 0,
                                    "crashed_count": 0, "dataset_result_list": []}

    def run_task(self):
        task_begin_time = time.perf_counter()
        dataset_runners = []

        for dataset_runner_config in self.dataset_runner_configs:
            dataset_runner_config.common_config.CopyFrom(self.common_config)
            dataset_runners.append(DatasetRunner(dataset_runner_config, output_dir=self.output_dir))

        self.pre_process(dataset_runners)
        init_logger(self.output_dir, level=logging.INFO)  # 全局生效
        for runner in dataset_runners:
            runner.run_dataset_cases()  # 2.1 执行测试
            self.total_dataset_count += 1
            self.total_case_count += runner.case_count
            self.task_summary_result["dataset_result_list"].append(runner.dataset_result)
        task_end_time = time.perf_counter()
        self.total_time = task_end_time - task_begin_time
        self.generate_task_report()


    def pre_process(self, dateset_runners):
        # step-1: 分配各个数据集的生成目录
        if not os.path.exists(self.output_dir):
            os.mkdir(self.output_dir)
        for runner in dateset_runners:
            os.mkdir(os.path.join(self.output_dir, runner.name()))
        return True

    def generate_task_report(self):
        # 生成任务报告
        for dataset_result in self.task_summary_result["dataset_result_list"]:
            if dataset_result["verify_result"] == "Passed":
                self.task_summary_result["passed_count"] += 1
            else:
                self.task_summary_result["failed_count"] += 1
        self.task_summary_result["total_dataset_count"] = self.total_dataset_count
        self.task_summary_result["total_case_count"] = self.total_case_count
        self.task_summary_result["total_time"] = self.total_time

        report_helper.generate_summary_html(self.task_summary_result, self.output_dir, self.agibot_eval_workspace)