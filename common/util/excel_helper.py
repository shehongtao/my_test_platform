import pandas as pd


def write_excel(data_dict, file_path):
    # 保持长度一致，才能写入excel
    max_len = max(len(v) for v in data_dict.values())
    for key in data_dict:
        data_dict[key] += [None] * (max_len - len(data_dict[key]))
    df = pd.DataFrame(data_dict)
    df.to_excel(file_path)