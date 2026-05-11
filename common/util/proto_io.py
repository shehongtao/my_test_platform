import os

from google.protobuf import text_format

def write_pb_to_text_file(topic_pb, file_path):
    try:
        with open(file_path, 'w') as f:
            f.write(text_format.MessageToString(topic_pb, as_utf8=True))
    except Exception:
        print("write pb to text file failed, path: {}".format(file_path))
        return False
    return True

def write_pb_to_bin_file(topic_pb, file_path):
    try:
        with open(file_path, 'wb') as f:
            f.write(topic_pb.SerializeToString())
    except Exception:
        print("write pb to bin file failed, path: {}".format(file_path))
        return False
    return True

def get_pb_from_text_file(file_path, pb_value):
    '''需要提前定义好 pb_value 的数据类型'''
    if os.path.exists(file_path):
        with open(file_path, "r") as f:
            return text_format.Merge(f.read(), pb_value)
    else:
        raise FileNotFoundError("No such file: {}".format(file_path))

def get_pb_from_text_data(data, pb_value):
    '''需要提前定义好 pb_value 的数据类型'''
    if isinstance(data, str):
        return text_format.Merge(data, pb_value)
    else:
        raise FileNotFoundError("data type Error: {}".format(data))
    
def get_pb_from_bin_file(file_path, pb_value):
    '''需要提前定义好 pb_value 的数据类型'''
    if os.path.exists(file_path):
        with open(file_path, 'rb') as f:
            return pb_value.ParseFromString(f.read())
    else:
        raise FileNotFoundError("No such file {}".format(file_path))

def get_pb_from_bin_data(bin_data, pb_value):
    return pb_value.ParseFromString(bin_data)
  
def get_pb_from_file(file_path, pb_value):
    try:
        return get_pb_from_bin_file(file_path, pb_value)
    except:
        try:
          return get_pb_from_text_file(file_path, pb_value)
        except:
            print("get pb failed: {}".format(file_path))
    return None