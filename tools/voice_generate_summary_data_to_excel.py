import os
import time

import pandas as pd
from openpyxl import load_workbook

"""
用于语音大模型跑完之后的数据分析
"""


def merge_and_append_sheets(file_path, combined_sheet_name="summary"):
    # 读取所有原始Sheet（保留原始格式）
    with pd.ExcelFile(file_path) as excel:
        all_sheets = {
            sheet_name: excel.parse(sheet_name, header=0)
            for sheet_name in excel.sheet_names
        }

    # 验证列名一致性
    base_columns = next(iter(all_sheets.values())).columns
    for name, df in all_sheets.items():
        if not df.columns.equals(base_columns):
            raise ValueError(f"Sheet [{name}] 列名不一致")

    # 合并数据（自动跳过各Sheet标题行）
    combined_df = pd.concat(all_sheets.values(), ignore_index=True)

    # 在原文件追加新Sheet（保留原始格式）
    with pd.ExcelWriter(
            file_path,
            engine="openpyxl",
            mode="a",  # 追加模式
            if_sheet_exists="replace"  # 如果汇总表已存在则替换
    ) as writer:
        combined_df.to_excel(
            writer,
            sheet_name=combined_sheet_name,
            index=False,
            header=True  # 保留合并后的标题行
        )

    # 调整汇总表位置到最前（可选）
    wb = load_workbook(file_path)
    wb.move_sheet(combined_sheet_name, offset=-len(wb.sheetnames))
    wb.save(file_path)

def deal_expect_real_res(data):
    del_expect = data.split("expect:")
    no_expect_data = del_expect[1]
    data_list = no_expect_data.split(", real_res:")
    expect_data = data_list[0]
    real_res = data_list[1]
    return expect_data, real_res

def get_case_excel_data(steps_excel_path):
    df = pd.read_excel(steps_excel_path, sheet_name='Sheet1')

    res_text_list = list(df['ResText'])
    case_param_list = list(df['Param'])
    if '1011' in res_text_list[0] or "Err" in res_text_list[0]:
        event_id = '中断'
        asr_result = '中断'
        resp_text_result = '中断'
        action_type_result = '中断'
        action_value_result = '中断'

        expect_asr_data = real_asr_res = expect_text_res = real_text_res = res_text_list[0]
        expect_action_type = real_action_type = 'None'
        expect_action_value = real_action_value = 'None'
        start_time = upload_time = asr_time = resp_time = float('nan')
        start_end_duration = upload_duration = asr_duration = resp_duration = float('nan')
    else:
        # print(len(re/home/zy/Downloads/test_proj/agibot_eval_ws/report/20250808181218s_text_list))
        # print(res_text_list)
        event_id = eval(res_text_list[0])['event_id']
        needs_times = eval(res_text_list[0])['need_times']
        start_time = needs_times['start_time']
        upload_time = needs_times['upload_time']
        asr_time = needs_times['asr_time']
        resp_time = needs_times['resp_time']

        upload_duration = round(upload_time - start_time, 3) if upload_time - start_time > 0 else float('nan')
        asr_duration = round(asr_time - upload_time, 3) if asr_time - upload_time > 0 else float('nan')
        resp_duration = round(resp_time - asr_time, 3) if resp_time - asr_time > 0 else float('nan')
        start_end_duration = round(resp_time - start_time, 3) if resp_time - start_time > 0 else float('nan')

        # print(res_text_list)
        asr_param = case_param_list[1]
        text_param = case_param_list[2]
        expect_asr_data, real_asr_res = deal_expect_real_res(asr_param)
        expect_text_res, real_text_res = deal_expect_real_res(text_param)

        asr_result = res_text_list[1]
        resp_text_result = res_text_list[2]

        if len(res_text_list) == 3:
            action_type_result = '不校验'
            action_value_result = '不校验'
            expect_action_type = real_action_type = '不校验'
            expect_action_value = real_action_value = '不校验'
        elif len(res_text_list) == 4:
            action_type_result = res_text_list[3]
            action_type_param = case_param_list[3]
            expect_action_type, real_action_type = deal_expect_real_res(action_type_param)
            expect_action_value = real_action_value = action_value_result = '不校验'
        else:
            action_type_result = res_text_list[3]
            action_value_result = res_text_list[4]
            action_type_param = case_param_list[3]
            expect_action_type, real_action_type = deal_expect_real_res(action_type_param)
            action_value_param = case_param_list[4]
            expect_action_value, real_action_value = deal_expect_real_res(action_value_param)

    return [expect_asr_data, real_asr_res, asr_result,
            expect_text_res, real_text_res, resp_text_result,
            expect_action_type, real_action_type, action_type_result,
            expect_action_value, real_action_value, action_value_result,
            start_time, upload_time, asr_time, resp_time,
            start_end_duration, upload_duration, asr_duration, resp_duration, event_id]

def get_dataset_excel_data(dataset_dir):
    case_dir_name_list = sorted(os.listdir(dataset_dir))
    dataset_data_list = []
    for case_name in case_dir_name_list:
        case_dir = os.path.join(dataset_dir, case_name)
        if not os.path.isdir(case_dir):
            continue
        else:
            # print(case_dir)
            steps_excel_path = os.path.join(os.path.join(case_dir, 'steps.xlsx'))
            if not os.path.exists(steps_excel_path):
                continue
            case_data = get_case_excel_data(steps_excel_path)
            data_dict = {case_name: case_data}
            dataset_data_list.append(data_dict)
    return dataset_data_list

def get_task_excel_data(task_dir):
    dataset_dir_name_list = sorted(os.listdir(task_dir))
    task_data_list = []
    for dataset_name in dataset_dir_name_list:
        dataset_dir = os.path.join(task_dir, dataset_name)
        if not os.path.isdir(dataset_dir):
            continue
        else:
            dataset_data = get_dataset_excel_data(dataset_dir)

            data_dict = {dataset_name: dataset_data}
            task_data_list.append(data_dict)
    return task_data_list

def calculate_task_percent(task_dir):
    excel_path = os.path.join(task_dir, 'summary.xlsx')
    output_file = os.path.join(task_dir, '分析报告.xlsx')
    target_columns = ['asr_assert', 'resp_text_assert', 'action_type_assert', 'action_value_assert']  # 需要分析的列名

    # 执行分析
    analysis_results = multi_column_analysis(excel_path, target_columns)

    # 保存结果
    if 'error' in analysis_results:
        print(f"分析失败：{analysis_results['error']}")
    else:
        save_to_excel(analysis_results, output_file)
        print(f"分析报告已生成：{output_file}")


def generate_summary_excel_from_task_data(task_data, task_dir):
    excel_path = os.path.join(task_dir, 'summary.xlsx')
    with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
        for dataset_data in task_data:
            for dataset_name, case_result_list in dataset_data.items():
                k_v_dict = {'case_name': [],
                            'expect_asr_text':[], 'real_asr_text': [],'asr_assert': [],
                            'expect_resp_text':[], 'real_resp_text': [],'resp_text_assert': [],
                            'expect_action_type':[], 'real_action_type': [] ,'action_type_assert': [],
                            'expect_action_value':[], 'real_action_value': [] , 'action_value_assert': [],
                            'start_time':[], 'upload_time': [], 'asr_time': [], 'resp_time': [], 'start_end_duration': [],
                            'upload_duration': [], 'asr_duration': [], 'resp_duration': [], 'event_id': []
                }
                for case_result in case_result_list:

                    for case_k, case_v in case_result.items():
                        k_v_dict['case_name'].append(case_k)
                        k_v_dict['expect_asr_text'].append(case_v[0])
                        k_v_dict['real_asr_text'].append(case_v[1])
                        k_v_dict['asr_assert'].append(case_v[2])
                        k_v_dict['expect_resp_text'].append(case_v[3])
                        k_v_dict['real_resp_text'].append(case_v[4])
                        k_v_dict['resp_text_assert'].append(case_v[5])

                        k_v_dict['expect_action_type'].append(case_v[6])
                        k_v_dict['real_action_type'].append(case_v[7])
                        k_v_dict['action_type_assert'].append(case_v[8])

                        k_v_dict['expect_action_value'].append(case_v[9])
                        k_v_dict['real_action_value'].append(case_v[10])
                        k_v_dict['action_value_assert'].append(case_v[11])

                        k_v_dict['start_time'].append(case_v[12])
                        k_v_dict['upload_time'].append(case_v[13])
                        k_v_dict['asr_time'].append(case_v[14])
                        k_v_dict['resp_time'].append(case_v[15])

                        k_v_dict['start_end_duration'].append(case_v[16])
                        k_v_dict['upload_duration'].append(case_v[17])
                        k_v_dict['asr_duration'].append(case_v[18])
                        k_v_dict['resp_duration'].append(case_v[19])
                        k_v_dict['event_id'].append(case_v[20])

                df = pd.DataFrame(k_v_dict)
                df.to_excel(writer, sheet_name=dataset_name)


def analyze_asr_text(file_path, keyword):
    """
    统计Excel所有Sheet页中 asr_text 列的分布
    :param file_path: Excel文件路径
    :return: 结果字典（按Sheet分类）
    """
    try:
        # 读取所有Sheet页
        sheets = pd.read_excel(file_path, sheet_name=None)

        results = {}

        for sheet_name, df in sheets.items():
            sheet_stats = {
                'total_rows': len(df),
                'same_count': 0,
                'different_count': 0,
                'interrupt_count': 0,
                'other_values': 0,
                'missing_values': 0
            }

            if keyword not in df.columns:
                sheet_stats['error'] = f"缺少 {keyword} 列"
                results[sheet_name] = sheet_stats
                continue

            # 统一转换为字符串类型（忽略大小写）
            series = df[keyword].astype(str).str.strip().str.lower()

            # 统计目标值
            sheet_stats['same_count'] = (series == '相同').sum()
            sheet_stats['different_count'] = (series == '不相同').sum()
            sheet_stats['interrupt_count'] = (series == '中断').sum()

            # 统计其他值和缺失值
            sheet_stats['missing_values'] = df[keyword].isna().sum()
            other_values = series[~series.isin(['相同', '不相同', '中断'])]
            sheet_stats['other_values'] = other_values.nunique()  # 其他唯一值数量

            results[sheet_name] = sheet_stats

        return results

    except Exception as e:
        return {"error": str(e)}

def multi_column_analysis(file_path, target_columns):
    """
    多列分析并生成Excel报告
    :param file_path: 原始Excel文件路径
    :param target_columns: 需要分析的列名列表
    :return: 包含所有统计结果的字典
    """
    # try:
    # 读取原始数据
    raw_sheets = pd.read_excel(file_path, sheet_name=None)

    # 结果存储结构
    results = {col: {'sheets': {}, 'total': {}} for col in target_columns}

    # 遍历每个Sheet页
    for sheet_name, df in raw_sheets.items():
        # 遍历每个目标列
        if sheet_name == 'summary':
            continue
        for col in target_columns:
            # 初始化列统计
            if col not in results:
                results[col] = {'sheets': {}, 'total': {}}

            # 列不存在处理
            if col not in df.columns:
                results[col]['sheets'][sheet_name] = {'error': '列不存在'}
                continue

            # 数据清洗
            series = df[col].astype(str).str.strip().str.lower()
            total = len(df)

            # 统计指标
            # print(series)
            stats = {
                '总行数': total,
                '通过': (series == '相同').sum() + (series == '不为空').sum() + (series == '不校验').sum(),
                '不通过': (series == '不相同').sum() + (series == '返回为空').sum(),
                '中断': (series == '中断').sum(),
                '缺失值': df[col].isna().sum(),
                '其他值': series[~series.isin(['相同', '不为空', '不校验', '不相同', '返回为空', '中断'])].nunique()
            }

            # 保存分Sheet结果
            results[col]['sheets'][sheet_name] = stats

            # 累加汇总统计
            for k, v in stats.items():
                results[col]['total'][k] = results[col]['total'].get(k, 0) + v

    return results

    # except Exception as e:
    #     return {"error": str(e)}


def save_to_excel(results, output_path):
    """将分析结果写入Excel"""
    with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
        # 生成每个列的Sheet页
        for col, data in results.items():
            if col == 'error':
                continue

            # 转换分Sheet数据
            sheet_df = pd.DataFrame(data['sheets']).T
            sheet_df.loc['汇总'] = data['total']

            # 写入Excel
            sheet_df.to_excel(writer, sheet_name=f"{col}统计")

        # 生成总览报表
        summary_data = []
        for col, data in results.items():
            if col == 'error':
                continue
            summary_data.append({
                '列名': col,
                **data['total']
            })

        summary_df = pd.DataFrame(summary_data)
        summary_df.to_excel(writer, sheet_name="总览", index=False)


if __name__ == '__main__':
    task_dir = '/home/zy/Downloads/test_proj/agibot_eval_ws/report/20251010185130/'
    task_data = get_task_excel_data(task_dir)
    print('start generate summary excel')
    generate_summary_excel_from_task_data(task_data, task_dir)
    print('generate summary excel succeed')
    time.sleep(2)
    merge_and_append_sheets(os.path.join(task_dir, 'summary.xlsx'))
    time.sleep(2)
    calculate_task_percent(task_dir)
