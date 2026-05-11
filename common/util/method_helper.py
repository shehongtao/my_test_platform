import inspect
import functools
from functools import lru_cache
from datetime import datetime
from functools import wraps
from typing import Any, Callable, Dict, List
import inspect
from types import FunctionType, MethodDescriptorType, WrapperDescriptorType
from typing import List, Union

from typing import Any, Callable


class ChineseDecorator:
    """
    带中文名和返回值记录的装饰器类

    类属性：
    return_values (list): 保存所有被装饰函数的返回值
    """
    return_values = []

    def __init__(self, name: str):
        """
        初始化装饰器
        :param name: 函数的中文名称
        """
        self.chinese_name = name

    def __call__(self, func: Callable) -> Callable:
        """
        装饰器调用入口
        :param func: 被装饰的函数
        :return: 包装后的函数
        """
        # 设置中文名属性
        func.chinese_name = self.chinese_name

        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            """zh_name
            包装函数，记录返回值
            """
            result = func(*args, **kwargs)
            ChineseDecorator.return_values.append({
                'function': func.__name__,
                'chinese_name': self.chinese_name,
                'result': result
            })
            return result

        return wrapper

    @classmethod
    def clear_records(cls):
        """
        清空记录
        """
        cls.return_values.clear()

    @classmethod
    def show_records(cls):
        """
        显示所有记录
        """
        for record in cls.return_values:
            print(f"[{record['function']}]{record['chinese_name']} => {record['result']}")
        return cls.return_values



def get_class_methods(cls: type,
                      include_inherited: bool = True,
                      include_private: bool = False) -> List[Union[FunctionType, MethodDescriptorType]]:
    """
    获取类及其继承体系中的所有方法

    :param cls: 目标类
    :param include_inherited: 是否包含继承的方法
    :param include_private: 是否包含私有方法（以双下划线开头）
    :return: 方法对象列表
    """
    method_types = (FunctionType, MethodDescriptorType, WrapperDescriptorType)
    collected = set()

    def _is_valid(name: str) -> bool:
        return include_private or not name.startswith("__")

    # 遍历方法解析顺序(MRO)
    for base_class in inspect.getmro(cls):
        # 获取类字典中的成员
        members = inspect.getmembers(base_class, predicate=lambda x: isinstance(x, method_types))

        for name, method in members:
            # 过滤条件检查
            if not _is_valid(name):
                continue

            # 获取底层函数对象
            raw_method = method
            if isinstance(method, (classmethod, staticmethod)):
                raw_method = method.__func__

            # 通过内存地址去重
            identifier = id(raw_method)
            if identifier not in collected:
                collected.add(identifier)
                yield raw_method


class MethodDispatcher:

    def __init__(self, obj):
        self.obj = obj


    @lru_cache(maxsize=100)
    def get_method(self, method_name):
        method = getattr(self.obj, method_name)
        if not callable(method):
            raise TypeError
        else:
            return method


    def call(self, method_name, *args):
        return self.get_method(method_name)(*args)

def chinese_name(name):
    def decorator(func):
        func.chinese_name = name  # 绑定到新属性
        return func

    return decorator





def log_returns(log_list=None):
    """
    记录函数返回值的装饰器，可选指定存储列表
    """

    def decorator(func):
        # 使用函数属性存储返回值
        storage = log_list if log_list is not None else []
        @wraps(func)
        def wrapper(*args, **kwargs):
            result = func(*args, **kwargs)
            storage.append(result)
            if log_list is None:  # 非共享列表时更新函数属性
                wrapper.return_values = storage
            return result
        # 初始化返回值存储列表
        if log_list is None:
            wrapper.return_values = storage
        return wrapper
    return decorator


def capture_arguments(func):
    """自动捕获函数调用参数的装饰器"""

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        # 获取函数签名并绑定参数
        sig = inspect.signature(func)
        bound_args = sig.bind(*args, **kwargs)
        bound_args.apply_defaults()

        # 将参数存入函数对象的属性中
        wrapper.call_args = bound_args.arguments
        return func(*args, **kwargs)

    return wrapper

def chinese_decorator(name: str) -> Callable[[Callable], Callable]:
    """
    增强版函数装饰器
    :param name: 函数中文名称
    :return: 装饰器
    """

    def decorator(func: Callable) -> Callable:
        # 添加中文名称属性
        func.chinese_name = name

        # 初始化调用记录存储
        func.call_history: List[Dict] = []

        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            # 记录调用时间戳
            timestamp = datetime.now().timestamp()

            # 解析参数签名
            sig = inspect.signature(func)
            bound_args = sig.bind(*args, **kwargs)
            bound_args.apply_defaults()  # 应用默认参数值

            # 执行目标函数
            result = func(*args, **kwargs)

            # 生成调用记录
            call_record = {
                "timestamp": timestamp,
                "parameters": bound_args.arguments,
                "result": result,
                "cn_name": name
            }

            # 保存记录
            func.call_history.append(call_record)

            return result

        return wrapper

    return decorator
