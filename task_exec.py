import os
import sys

from common.util import proto_io
from lib.task_runner.task_runner import TaskRunner
from proto_out.task_config_pb2 import TaskRunnerConfig


def run():
    pwd_path = os.getcwd().split('agibot_eval_ws')[0]
    task_config_path = os.path.join(pwd_path, 'agibot_eval_ws/configs/task_config.pb.txt')
    task_config = TaskRunnerConfig()
    proto_io.get_pb_from_text_file(task_config_path, task_config)
    task_runner = TaskRunner(task_config)
    task_runner.run_task()

if __name__ == '__main__':
    run()