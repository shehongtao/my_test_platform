import os
import sys
import argparse

sys.path.append("../")
sys.path.append("../proto_out")
from common.util import proto_io
from proto_out.task_config_pb2 import TaskRunnerConfig
from proto_out.scenario_data_pb2 import ScenarioDataset
from lib.task_runner.task_runner import TaskRunner


current_path = os.path.abspath(__file__)
proj_list = current_path.split("agibot_eval_ws")
proj_dir = os.path.join(proj_list[0], 'agibot_eval_ws')

def generate_task_config(dataset_file_path, x86_ip):
    dataset_file_split_list = dataset_file_path.split("/")
    dataset_file_name_split_list = dataset_file_split_list[-1].split(".")
    task_config_file_path = os.path.join(proj_dir, 'configs/task_config.pb.txt')
    task_conf_obj = TaskRunnerConfig()
    proto_io.get_pb_from_text_file(task_config_file_path, task_conf_obj)
    if x86_ip != "":
        task_conf_obj.common_config.x86_ip = x86_ip
    task_conf_obj.ClearField("dataset_runner_config")

    dataset_obj = task_conf_obj.dataset_runner_config.add()
    dataset_obj.dataset_output_name = dataset_file_name_split_list[0]
    dataset_obj.dataset_path = dataset_file_path
    print(task_conf_obj)
    return task_conf_obj

def generate_dataset_file(dataset_dir):
    if not os.path.exists(dataset_dir):
        print(f"{dataset_dir} is not exists")
        return
    dataset_name_split_list = dataset_dir.split("/")
    if dataset_name_split_list[-1] == "":
        dataset_output_name = dataset_name_split_list[-2]
    else:
        dataset_output_name = dataset_name_split_list[-1]

    testdata_dir = os.path.join(proj_dir, "testdata")
    dataset_output_file_path = os.path.join(testdata_dir, f"{dataset_output_name}.pb.txt")

    scenario_obj = ScenarioDataset()
    scenario_obj.name = dataset_output_name
    scenario_obj.description = "play_wav dataset"
    depend_case = description = "play_wav_and_match_log"

    case_name_list = os.listdir(dataset_dir)
    for case_name in case_name_list:
        case_dir = os.path.join(dataset_dir, case_name)
        if not os.path.isdir(case_dir):
            print(f"{case_dir} is not dir")
            continue

        case_data_obj = scenario_obj.case_data.add()
        case_data_obj.depend_case = depend_case
        case_data_obj.description = description
        case_data_obj.data_name = case_name
        case_data_obj.data_path = case_dir
    proto_io.write_pb_to_text_file(scenario_obj, dataset_output_file_path)
    return dataset_output_file_path


if __name__ == '__main__':
    # python wav_task_exec.py --path /home/zy/xxx --x86_ip x.x.x.x
    parser = argparse.ArgumentParser()
    parser.add_argument('--path', required=True, type=str, default="", help='your dataset dir path')
    parser.add_argument('--x86_ip', required=True, type=str, default="", help='your x86 ip')

    args = parser.parse_args()
    print(f"dataset path is {args.path}, x86 ip is {args.x86_ip}")
    dataset_output_path = generate_dataset_file(args.path)
    task_config = generate_task_config(dataset_output_path, args.x86_ip)
    task_runner = TaskRunner(task_config)
    task_runner.run_task()
