#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
导出ROS2 bag的双时间戳和图像哈希值到CSV文件
包含消息内部时间戳(msg.header.stamp)和录包时间戳(bag timestamp)
"""
"""
双时间戳CSV文件分析工具
专门分析包含消息时间戳和录包时间戳的CSV数据
"""

import csv
import cv2
import hashlib
from rosbags.rosbag2 import Reader
from rosbags.serde import deserialize_cdr
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import argparse
import os
from datetime import datetime
import warnings

warnings.filterwarnings('ignore')

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False


class DualTimestampAnalyzer:
    def __init__(self, csv_file):
        """初始化分析器"""
        self.csv_file = csv_file
        self.df = None
        self.duplicate_df = None
        self.load_data()

    def load_data(self):
        """加载CSV数据"""
        try:
            print(f"正在加载数据文件: {self.csv_file}")

            # 检查文件是否存在
            if not os.path.exists(self.csv_file):
                raise FileNotFoundError(f"文件不存在: {self.csv_file}")

            # 加载主数据文件
            self.df = pd.read_csv(self.csv_file)
            print(f"成功加载 {len(self.df)} 条记录")

            # 尝试加载重复分析文件
            duplicate_file = "timestamp_duplicate_analysis.csv"
            if os.path.exists(duplicate_file):
                self.duplicate_df = pd.read_csv(duplicate_file)
                print(f"成功加载重复分析数据: {len(self.duplicate_df)} 条记录")
            else:
                print("重复分析文件不存在，将使用主数据文件进行分析")
                self.duplicate_df = self.df.copy()

            # 数据预处理
            self._preprocess_data()

        except Exception as e:
            print(f"加载数据时出错: {e}")
            raise

    def _preprocess_data(self):
        """数据预处理"""
        # 转换时间戳为datetime
        self.df['bag_timestamp_dt'] = pd.to_datetime(self.df['bag_timestamp_ns'], unit='ns')
        self.df['msg_timestamp_dt'] = pd.to_datetime(self.df['msg_timestamp_ns'], unit='ns')

        if self.duplicate_df is not None and 'msg_timestamp_duplicate' in self.duplicate_df.columns:
            # 如果有重复分析数据，合并到主数据框
            duplicate_cols = ['msg_timestamp_duplicate', 'bag_timestamp_duplicate',
                              'image_content_duplicate', 'msg_timestamp_group_size',
                              'bag_timestamp_group_size', 'image_duplicate_group_size']

            for col in duplicate_cols:
                if col in self.duplicate_df.columns:
                    self.df[col] = self.duplicate_df[col]
        else:
            # 如果没有重复分析数据，自己计算
            self._calculate_duplicates()

        # 计算时间间隔
        for bag in self.df['bag_name'].unique():
            bag_mask = self.df['bag_name'] == bag
            bag_data = self.df[bag_mask].copy().sort_values('bag_timestamp_ns')

            # 计算录包时间间隔
            bag_intervals = bag_data['bag_timestamp_ns'].diff() / 1e6  # 转换为毫秒
            self.df.loc[bag_mask, 'bag_interval_ms'] = bag_intervals

            # 计算消息时间间隔
            msg_intervals = bag_data['msg_timestamp_ns'].diff() / 1e6  # 转换为毫秒
            self.df.loc[bag_mask, 'msg_interval_ms'] = msg_intervals

    def _calculate_duplicates(self):
        """计算重复情况"""
        print("正在计算重复情况...")

        # 消息时间戳重复
        msg_counts = self.df.groupby('msg_timestamp_ns').size()
        msg_duplicates = msg_counts[msg_counts > 1].index
        self.df['msg_timestamp_duplicate'] = self.df['msg_timestamp_ns'].isin(msg_duplicates)

        # 录包时间戳重复
        bag_counts = self.df.groupby('bag_timestamp_ns').size()
        bag_duplicates = bag_counts[bag_counts > 1].index
        self.df['bag_timestamp_duplicate'] = self.df['bag_timestamp_ns'].isin(bag_duplicates)

        # 图像内容重复
        img_counts = self.df.groupby('md5_hash').size()
        img_duplicates = img_counts[img_counts > 1].index
        self.df['image_content_duplicate'] = self.df['md5_hash'].isin(img_duplicates)

    def print_basic_stats(self):
        """打印基本统计信息"""
        print("\n" + "=" * 60)
        print("基本统计信息")
        print("=" * 60)

        total_frames = len(self.df)
        print(f"总帧数: {total_frames}")

        # 按bag分组统计
        for bag in self.df['bag_name'].unique():
            bag_data = self.df[self.df['bag_name'] == bag]
            print(f"\n{bag}:")
            print(f"  帧数: {len(bag_data)}")

            # 录制时长
            duration = (bag_data['bag_timestamp_ns'].max() - bag_data['bag_timestamp_ns'].min()) / 1e9
            print(f"  录制时长: {duration:.2f}秒")
            print(f"  平均帧率: {len(bag_data) / duration:.2f} fps")

            # 时间偏移
            if 'timestamp_diff_ms' in bag_data.columns:
                avg_diff = bag_data['timestamp_diff_ms'].mean()
                print(f"  平均时间偏移: {avg_diff / 1000:.2f}秒")

    def print_duplicate_stats(self):
        """打印重复帧统计"""
        print("\n" + "=" * 60)
        print("重复帧统计")
        print("=" * 60)

        total_frames = len(self.df)
        msg_dup_count = 0
        bag_dup_count = 0
        img_dup_count = 0
        # 消息时间戳重复
        if 'msg_timestamp_duplicate' in self.df.columns:
            msg_dup_count = self.df['msg_timestamp_duplicate'].sum()
            print(f"消息时间戳重复: {msg_dup_count} 帧 ({msg_dup_count / total_frames * 100:.2f}%)")

        # 录包时间戳重复
        if 'bag_timestamp_duplicate' in self.df.columns:
            bag_dup_count = self.df['bag_timestamp_duplicate'].sum()
            print(f"录包时间戳重复: {bag_dup_count} 帧 ({bag_dup_count / total_frames * 100:.2f}%)")

        # 图像内容重复
        if 'image_content_duplicate' in self.df.columns:
            img_dup_count = self.df['image_content_duplicate'].sum()
            print(f"图像内容重复: {img_dup_count} 帧 ({img_dup_count / total_frames * 100:.2f}%)")

        # 按bag分组统计
        for bag in self.df['bag_name'].unique():
            bag_data = self.df[self.df['bag_name'] == bag]
            print(f"\n{bag}:")

            if 'msg_timestamp_duplicate' in bag_data.columns:
                msg_dup = bag_data['msg_timestamp_duplicate'].sum()
                print(f"  消息时间戳重复: {msg_dup} / {len(bag_data)} ({msg_dup / len(bag_data) * 100:.2f}%)")

            if 'image_content_duplicate' in bag_data.columns:
                img_dup = bag_data['image_content_duplicate'].sum()
                print(f"  图像内容重复: {img_dup} / {len(bag_data)} ({img_dup / len(bag_data) * 100:.2f}%)")
        return msg_dup_count, bag_dup_count, img_dup_count

    def analyze_time_intervals(self):
        """分析时间间隔"""
        print("\n" + "=" * 60)
        print("时间间隔分析")
        print("=" * 60)

        for bag in self.df['bag_name'].unique():
            bag_data = self.df[self.df['bag_name'] == bag].copy()
            print(f"\n{bag}:")

            # 录包时间间隔分析
            if 'bag_interval_ms' in bag_data.columns:
                bag_intervals = bag_data['bag_interval_ms'].dropna()
                if len(bag_intervals) > 0:
                    print(f"  录包时间间隔:")
                    print(f"    平均: {bag_intervals.mean():.3f}ms")
                    print(f"    最小: {bag_intervals.min():.3f}ms")
                    print(f"    最大: {bag_intervals.max():.3f}ms")
                    print(f"    标准差: {bag_intervals.std():.3f}ms")

                    # 检测异常短间隔
                    short_intervals = bag_intervals[bag_intervals < 10]
                    if len(short_intervals) > 0:
                        print(f"    短间隔(<10ms): {len(short_intervals)} 个")

            # 消息时间间隔分析
            if 'msg_interval_ms' in bag_data.columns:
                msg_intervals = bag_data['msg_interval_ms'].dropna()
                if len(msg_intervals) > 0:
                    print(f"  消息时间间隔:")
                    print(f"    平均: {msg_intervals.mean():.3f}ms")
                    print(f"    最小: {msg_intervals.min():.3f}ms")
                    print(f"    最大: {msg_intervals.max():.3f}ms")
                    print(f"    标准差: {msg_intervals.std():.3f}ms")

                    # 检测零间隔
                    zero_intervals = msg_intervals[msg_intervals == 0]
                    if len(zero_intervals) > 0:
                        print(f"    零间隔: {len(zero_intervals)} 个")

    def plot_timestamp_comparison(self, save_path="timestamp_comparison.png"):
        """绘制时间戳对比图"""
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        fig.suptitle('双时间戳对比分析', fontsize=16)

        colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728']

        for i, bag in enumerate(self.df['bag_name'].unique()):
            bag_data = self.df[self.df['bag_name'] == bag].copy()
            color = colors[i % len(colors)]

            # 时间戳序列对比
            ax1 = axes[0, 0]
            bag_times = (bag_data['bag_timestamp_ns'] - bag_data['bag_timestamp_ns'].min()) / 1e9
            msg_times = (bag_data['msg_timestamp_ns'] - bag_data['msg_timestamp_ns'].min()) / 1e9

            ax1.plot(range(len(bag_data)), bag_times, 'o-', label=f'{bag} - bag_timestamp',
                     color=color, alpha=0.7, markersize=3)
            ax1.plot(range(len(bag_data)), msg_times, 's-', label=f'{bag} - msg_timestamp',
                     color=color, alpha=0.7, markersize=3, linestyle='--')

            ax1.set_xlabel('帧索引')
            ax1.set_ylabel('相对时间 (秒)')
            ax1.set_title('时间戳序列对比')
            ax1.legend()
            ax1.grid(True, alpha=0.3)

        # 时间差异分布
        ax2 = axes[0, 1]
        if 'timestamp_diff_ms' in self.df.columns:
            for i, bag in enumerate(self.df['bag_name'].unique()):
                bag_data = self.df[self.df['bag_name'] == bag]
                ax2.hist(bag_data['timestamp_diff_ms'], bins=30, alpha=0.7,
                         label=bag, color=colors[i % len(colors)])

            ax2.set_xlabel('时间差异 (毫秒)')
            ax2.set_ylabel('频次')
            ax2.set_title('录包时间戳与消息时间戳差异分布')
            ax2.legend()
            ax2.grid(True, alpha=0.3)

        # 时间间隔对比
        ax3 = axes[1, 0]
        if 'bag_interval_ms' in self.df.columns and 'msg_interval_ms' in self.df.columns:
            for i, bag in enumerate(self.df['bag_name'].unique()):
                bag_data = self.df[self.df['bag_name'] == bag]

                bag_intervals = bag_data['bag_interval_ms'].dropna()
                msg_intervals = bag_data['msg_interval_ms'].dropna()

                if len(bag_intervals) > 0:
                    ax3.plot(range(len(bag_intervals)), bag_intervals, 'o-',
                             label=f'{bag} - bag间隔', color=colors[i % len(colors)], alpha=0.7, markersize=2)
                if len(msg_intervals) > 0:
                    ax3.plot(range(len(msg_intervals)), msg_intervals, 's-',
                             label=f'{bag} - msg间隔', color=colors[i % len(colors)], alpha=0.7, markersize=2,
                             linestyle='--')

            ax3.set_xlabel('帧索引')
            ax3.set_ylabel('时间间隔 (毫秒)')
            ax3.set_title('时间间隔序列对比')
            ax3.legend()
            ax3.grid(True, alpha=0.3)

        # 重复帧分布
        ax4 = axes[1, 1]
        if 'msg_timestamp_duplicate' in self.df.columns:
            duplicate_stats = []
            labels = []

            for bag in self.df['bag_name'].unique():
                bag_data = self.df[self.df['bag_name'] == bag]
                msg_dup = bag_data['msg_timestamp_duplicate'].sum()
                bag_dup = bag_data.get('bag_timestamp_duplicate', pd.Series([0])).sum()
                img_dup = bag_data.get('image_content_duplicate', pd.Series([0])).sum()

                duplicate_stats.append([msg_dup, bag_dup, img_dup])
                labels.append(bag)

            x = np.arange(len(labels))
            width = 0.25

            ax4.bar(x - width, [s[0] for s in duplicate_stats], width, label='消息时间戳重复', alpha=0.8)
            ax4.bar(x, [s[1] for s in duplicate_stats], width, label='录包时间戳重复', alpha=0.8)
            ax4.bar(x + width, [s[2] for s in duplicate_stats], width, label='图像内容重复', alpha=0.8)

            ax4.set_xlabel('rosbag文件')
            ax4.set_ylabel('重复帧数')
            ax4.set_title('重复帧类型分布')
            ax4.set_xticks(x)
            ax4.set_xticklabels(labels)
            ax4.legend()
            ax4.grid(True, alpha=0.3)

        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"\n图表已保存到: {save_path}")
        # plt.show()

    def plot_duplicate_timeline(self, save_path="duplicate_timeline.png"):
        """绘制重复帧时间线"""
        if 'msg_timestamp_duplicate' not in self.df.columns:
            print("没有重复帧数据可以绘制")
            return

        fig, axes = plt.subplots(len(self.df['bag_name'].unique()), 1,
                                 figsize=(15, 6 * len(self.df['bag_name'].unique())))

        if len(self.df['bag_name'].unique()) == 1:
            axes = [axes]

        for i, bag in enumerate(self.df['bag_name'].unique()):
            bag_data = self.df[self.df['bag_name'] == bag].copy()
            ax = axes[i]

            # 获取相对时间
            rel_time = (bag_data['bag_timestamp_ns'] - bag_data['bag_timestamp_ns'].min()) / 1e9

            # 绘制所有帧
            ax.scatter(rel_time, [1] * len(rel_time), alpha=0.5, s=20, label='正常帧', color='lightblue')

            # 高亮重复帧
            duplicates = bag_data[bag_data['msg_timestamp_duplicate']]
            if len(duplicates) > 0:
                dup_rel_time = (duplicates['bag_timestamp_ns'] - bag_data['bag_timestamp_ns'].min()) / 1e9
                ax.scatter(dup_rel_time, [1] * len(duplicates), s=50, label='重复帧', color='red', marker='x')

            ax.set_xlabel('相对时间 (秒)')
            ax.set_ylabel('')
            ax.set_title(f'{bag} - 重复帧时间线分布')
            ax.set_yticks([])
            ax.legend()
            ax.grid(True, alpha=0.3)

        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"\n重复帧时间线图已保存到: {save_path}")
        # plt.show()

    def export_analysis_report(self, report_path="dual_timestamp_analysis_report.txt"):
        """导出分析报告"""
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write("双时间戳CSV分析报告\n")
            f.write("=" * 50 + "\n\n")
            f.write(f"分析时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"数据文件: {self.csv_file}\n\n")

            # 基本统计
            f.write("基本统计信息:\n")
            f.write("-" * 30 + "\n")
            f.write(f"总帧数: {len(self.df)}\n")

            for bag in self.df['bag_name'].unique():
                bag_data = self.df[self.df['bag_name'] == bag]
                duration = (bag_data['bag_timestamp_ns'].max() - bag_data['bag_timestamp_ns'].min()) / 1e9
                f.write(f"\n{bag}:\n")
                f.write(f"  帧数: {len(bag_data)}\n")
                f.write(f"  录制时长: {duration:.2f}秒\n")
                f.write(f"  平均帧率: {len(bag_data) / duration:.2f} fps\n")

                if 'timestamp_diff_ms' in bag_data.columns:
                    avg_diff = bag_data['timestamp_diff_ms'].mean()
                    f.write(f"  平均时间偏移: {avg_diff / 1000:.2f}秒\n")

            # 重复帧统计
            f.write("\n\n重复帧统计:\n")
            f.write("-" * 30 + "\n")

            if 'msg_timestamp_duplicate' in self.df.columns:
                msg_dup_count = self.df['msg_timestamp_duplicate'].sum()
                f.write(f"消息时间戳重复: {msg_dup_count} 帧 ({msg_dup_count / len(self.df) * 100:.2f}%)\n")

            if 'bag_timestamp_duplicate' in self.df.columns:
                bag_dup_count = self.df['bag_timestamp_duplicate'].sum()
                f.write(f"录包时间戳重复: {bag_dup_count} 帧 ({bag_dup_count / len(self.df) * 100:.2f}%)\n")

            if 'image_content_duplicate' in self.df.columns:
                img_dup_count = self.df['image_content_duplicate'].sum()
                f.write(f"图像内容重复: {img_dup_count} 帧 ({img_dup_count / len(self.df) * 100:.2f}%)\n")

        print(f"\n分析报告已导出到: {report_path}")

    def find_duplicate_groups(self):
        """查找并分析重复组"""
        if 'msg_timestamp_duplicate' not in self.df.columns:
            print("没有重复帧数据可以分析")
            return

        print("\n" + "=" * 60)
        print("重复组详细分析")
        print("=" * 60)

        # 按消息时间戳分组
        msg_groups = self.df.groupby('msg_timestamp_ns')
        duplicate_groups = {}

        group_id = 0
        for timestamp, group in msg_groups:
            if len(group) > 1:
                duplicate_groups[f"group_{group_id}"] = group
                group_id += 1

        print(f"发现 {len(duplicate_groups)} 个重复组:")

        for group_name, group_data in list(duplicate_groups.items())[:10]:  # 只显示前10组
            print(f"\n{group_name}:")
            print(f"  包含帧数: {len(group_data)}")
            print(f"  消息时间戳: {group_data.iloc[0]['msg_timestamp_readable']}")
            print(
                f"  录包时间戳范围: {group_data['bag_timestamp_readable'].min()} ~ {group_data['bag_timestamp_readable'].max()}")

            if 'md5_hash' in group_data.columns:
                unique_hashes = group_data['md5_hash'].nunique()
                print(f"  唯一图像内容: {unique_hashes}")
                if unique_hashes == 1:
                    print("  ✓ 图像内容完全相同")
                else:
                    print("  ⚠ 图像内容不同!")

        if len(duplicate_groups) > 10:
            print(f"\n... 还有 {len(duplicate_groups) - 10} 个重复组")

    def run_full_analysis(self, report_path):
        """运行完整分析"""
        print("开始双时间戳CSV文件完整分析...")

        # 基本统计
        self.print_basic_stats()

        # 重复帧统计
        msg_dup_count, bag_dup_count, img_dup_count = self.print_duplicate_stats()

        # 时间间隔分析
        self.analyze_time_intervals()

        # 重复组分析
        self.find_duplicate_groups()

        # 生成图表
        # self.plot_timestamp_comparison()
        # self.plot_duplicate_timeline()

        # 导出报告
        self.export_analysis_report(report_path)

        print("\n分析完成!")
        return msg_dup_count, bag_dup_count, img_dup_count


def parse_db3_csv_to_result(dual_timestamp_analysis_path):
    parser = argparse.ArgumentParser(description="双时间戳CSV文件分析工具")
    parser.add_argument("--basic", action="store_true", help="只显示基本统计信息")
    parser.add_argument("--duplicates", action="store_true", help="只分析重复帧")
    parser.add_argument("--intervals", action="store_true", help="只分析时间间隔")
    parser.add_argument("--groups", action="store_true", help="只分析重复组")
    parser.add_argument("--plots", action="store_true", help="只生成图表")
    parser.add_argument("--no-plots", action="store_true", help="不生成图表")

    args = parser.parse_args()

    try:
        analyzer = DualTimestampAnalyzer(dual_timestamp_analysis_path)

        if args.basic:
            analyzer.print_basic_stats()
        elif args.duplicates:
            analyzer.print_duplicate_stats()
        elif args.intervals:
            analyzer.analyze_time_intervals()
        elif args.groups:
            analyzer.find_duplicate_groups()
        elif args.plots:

            analyzer.plot_timestamp_comparison()
            analyzer.plot_duplicate_timeline()
        else:
            # 运行完整分析
            analyzer.run_full_analysis()

            if args.no_plots:
                print("跳过图表生成")

    except Exception as e:
        print(f"分析失败: {e}")


class DualTimestampBagExporter:
    def __init__(self):
        self.data = []

    def convert_ros_image_to_cv2(self, ros_image) -> np.ndarray:
        """将ROS图像消息转换为OpenCV格式"""
        try:
            height = ros_image.height
            width = ros_image.width
            encoding = ros_image.encoding

            if encoding == "16UC1":
                dtype = np.uint16
                channels = 1
            elif encoding == "8UC1":
                dtype = np.uint8
                channels = 1
            elif encoding == "8UC3" or encoding == "rgb8":
                dtype = np.uint8
                channels = 3
            elif encoding == "bgr8":
                dtype = np.uint8
                channels = 3
            else:
                print(f"不支持的编码格式: {encoding}")
                return None

            img_array = np.frombuffer(ros_image.data, dtype=dtype)
            if channels == 1:
                img = img_array.reshape((height, width))
            else:
                img = img_array.reshape((height, width, channels))

            return img

        except Exception as e:
            print(f"转换图像时出错: {e}")
            return None

    def compute_frame_hash(self, frame: np.ndarray, encoding: str = None) -> str:
        """计算帧的哈希值"""
        if len(frame.shape) == 3:
            if encoding == "rgb8":
                gray = cv2.cvtColor(frame,cv2.COLOR_RGB2GRAY)
            elif encoding == "bgr8" or encoding == "8UC3":
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            else:
                # 默认按BGR处理
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        else:
            gray = frame

        small = cv2.resize(gray, (64, 64))
        return hashlib.md5(small.tobytes()).hexdigest()

    def compute_detailed_hash(self, frame: np.ndarray) -> str:
        """计算更详细的哈希值（用于精确比较）"""
        return hashlib.sha256(frame.tobytes()).hexdigest()

    def ns_to_readable(self, timestamp_ns: int) -> str:
        """将纳秒时间戳转换为可读格式"""
        timestamp_sec = timestamp_ns / 1e9
        return datetime.fromtimestamp(timestamp_sec).strftime("%Y-%m-%d %H:%M:%S.%f")[
            :-3
        ]

    def process_bag(
        self,
        bag_path: str,
        bag_name: str,
        topic_name: str = "/aima/hal/rgbd_camera/head_front/depth",
    ):
        """处理单个rosbag文件"""
        print(f"正在处理 {bag_name}: {bag_path}")

        try:
            with Reader(bag_path) as reader:
                connections = [x for x in reader.connections if x.topic == topic_name]
                if not connections:
                    print(f"错误: 在包中找不到topic '{topic_name}'")
                    available_topics = [x.topic for x in reader.connections]
                    print(f"可用的topics: {available_topics}")
                    return False

                connection = connections[0]
                print(f"找到topic: {connection.topic}, 消息类型: {connection.msgtype}")

                frame_count = 0
                for connection, bag_timestamp, rawdata in reader.messages(
                    connections=[connection]
                ):
                    # 反序列化消息
                    msg = deserialize_cdr(rawdata, connection.msgtype)

                    # 提取消息内部时间戳
                    msg_timestamp_ns = (
                        msg.header.stamp.sec * 1_000_000_000 + msg.header.stamp.nanosec
                    )

                    # 转换图像数据
                    frame = self.convert_ros_image_to_cv2(msg)
                    if frame is not None:
                        # 计算哈希值
                        md5_hash = self.compute_frame_hash(frame, msg.encoding)
                        sha256_hash = self.compute_detailed_hash(frame)

                        # 转换时间戳为可读格式
                        bag_timestamp_readable = self.ns_to_readable(bag_timestamp)
                        msg_timestamp_readable = self.ns_to_readable(msg_timestamp_ns)

                        # 计算时间戳差异
                        timestamp_diff_ns = bag_timestamp - msg_timestamp_ns
                        timestamp_diff_ms = timestamp_diff_ns / 1e6

                        # 获取图像基本信息
                        height, width = frame.shape[:2]
                        channels = frame.shape[2] if len(frame.shape) == 3 else 1

                        # 添加到数据列表
                        self.data.append(
                            {
                                "bag_name": bag_name,
                                "frame_index": frame_count,
                                "bag_timestamp_ns": bag_timestamp,
                                "bag_timestamp_readable": bag_timestamp_readable,
                                "msg_timestamp_ns": msg_timestamp_ns,
                                "msg_timestamp_readable": msg_timestamp_readable,
                                "timestamp_diff_ms": round(timestamp_diff_ms, 3),
                                "md5_hash": md5_hash,
                                "sha256_hash": sha256_hash,
                                "image_width": width,
                                "image_height": height,
                                "image_channels": channels,
                                "encoding": msg.encoding,
                            }
                        )

                        frame_count += 1
                        if frame_count % 50 == 0:
                            print(f"已处理 {frame_count} 帧")

                print(f"完成处理 {bag_name}: 总共 {frame_count} 帧")
                return True

        except Exception as e:
            print(f"处理rosbag时出错: {e}")
            return False

    def export_to_csv(self, output_file: str = "dual_timestamp_analysis.csv"):
        """导出数据到CSV文件"""
        if not self.data:
            print("没有数据可以导出")
            return

        print(f"正在导出数据到 {output_file}...")

        fieldnames = [
            "bag_name",
            "frame_index",
            "bag_timestamp_ns",
            "bag_timestamp_readable",
            "msg_timestamp_ns",
            "msg_timestamp_readable",
            "timestamp_diff_ms",
            "md5_hash",
            "sha256_hash",
            "image_width",
            "image_height",
            "image_channels",
            "encoding",
        ]

        with open(output_file, "w", newline="", encoding="utf-8") as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()

            for row in self.data:
                writer.writerow(row)

        print(f"成功导出 {len(self.data)} 条记录到 {output_file}")

    def analyze_timestamp_duplicates(
        self, output_file: str = "timestamp_duplicate_analysis.csv"
    ):
        """分析两种时间戳的重复情况"""
        if not self.data:
            return

        print("正在分析时间戳重复情况...")

        # 分析消息时间戳重复
        msg_timestamp_groups = {}
        bag_timestamp_groups = {}

        for item in self.data:
            msg_ts = item["msg_timestamp_ns"]
            bag_ts = item["bag_timestamp_ns"]

            if msg_ts not in msg_timestamp_groups:
                msg_timestamp_groups[msg_ts] = []
            msg_timestamp_groups[msg_ts].append(item)

            if bag_ts not in bag_timestamp_groups:
                bag_timestamp_groups[bag_ts] = []
            bag_timestamp_groups[bag_ts].append(item)

        # 找出重复的时间戳
        msg_duplicates = {
            ts: items for ts, items in msg_timestamp_groups.items() if len(items) > 1
        }
        bag_duplicates = {
            ts: items for ts, items in bag_timestamp_groups.items() if len(items) > 1
        }

        # 图像内容重复分析
        hash_groups = {}
        for item in self.data:
            md5_hash = item["md5_hash"]
            if md5_hash not in hash_groups:
                hash_groups[md5_hash] = []
            hash_groups[md5_hash].append(item)

        image_duplicates = {
            hash_val: items for hash_val, items in hash_groups.items() if len(items) > 1
        }

        # 生成分析数据
        analysis_data = []

        for item in self.data:
            analysis_item = item.copy()

            # 标记消息时间戳重复
            msg_ts = item["msg_timestamp_ns"]
            analysis_item["msg_timestamp_duplicate"] = msg_ts in msg_duplicates
            analysis_item["msg_timestamp_group_size"] = len(
                msg_timestamp_groups[msg_ts]
            )

            # 标记录包时间戳重复
            bag_ts = item["bag_timestamp_ns"]
            analysis_item["bag_timestamp_duplicate"] = bag_ts in bag_duplicates
            analysis_item["bag_timestamp_group_size"] = len(
                bag_timestamp_groups[bag_ts]
            )

            # 标记图像内容重复
            md5_hash = item["md5_hash"]
            analysis_item["image_content_duplicate"] = md5_hash in image_duplicates
            analysis_item["image_duplicate_group_size"] = len(hash_groups[md5_hash])

            analysis_data.append(analysis_item)

        # 导出分析结果
        fieldnames = [
            "bag_name",
            "frame_index",
            "bag_timestamp_ns",
            "bag_timestamp_readable",
            "bag_timestamp_duplicate",
            "bag_timestamp_group_size",
            "msg_timestamp_ns",
            "msg_timestamp_readable",
            "msg_timestamp_duplicate",
            "msg_timestamp_group_size",
            "timestamp_diff_ms",
            "md5_hash",
            "sha256_hash",
            "image_content_duplicate",
            "image_duplicate_group_size",
            "image_width",
            "image_height",
            "image_channels",
            "encoding",
        ]

        with open(output_file, "w", newline="", encoding="utf-8") as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()

            for row in analysis_data:
                writer.writerow(row)

        # 统计信息
        total_frames = len(self.data)
        msg_dup_frames = sum(
            1 for item in analysis_data if item["msg_timestamp_duplicate"]
        )
        bag_dup_frames = sum(
            1 for item in analysis_data if item["bag_timestamp_duplicate"]
        )
        img_dup_frames = sum(
            1 for item in analysis_data if item["image_content_duplicate"]
        )

        print("\n时间戳重复分析完成:")
        print(f"  总帧数: {total_frames}")
        print(
            f"  消息时间戳重复: {msg_dup_frames} 帧 ({msg_dup_frames / total_frames * 100:.2f}%)"
        )
        print(
            f"  录包时间戳重复: {bag_dup_frames} 帧 ({bag_dup_frames / total_frames * 100:.2f}%)"
        )
        print(
            f"  图像内容重复: {img_dup_frames} 帧 ({img_dup_frames / total_frames * 100:.2f}%)"
        )
        print(f"  消息时间戳重复组数: {len(msg_duplicates)}")
        print(f"  录包时间戳重复组数: {len(bag_duplicates)}")
        print(f"  图像内容重复组数: {len(image_duplicates)}")
        print(f"结果已导出到 {output_file}")

    def generate_timing_analysis(self, output_file: str = "timing_analysis.csv"):
        """生成时间差异分析"""
        if not self.data:
            return

        print("正在生成时间差异分析...")

        # 按bag分组分析
        bag_stats = {}

        for item in self.data:
            bag_name = item["bag_name"]
            if bag_name not in bag_stats:
                bag_stats[bag_name] = {
                    "total_frames": 0,
                    "timestamp_diffs": [],
                    "msg_timestamps": [],
                    "bag_timestamps": [],
                }

            stats = bag_stats[bag_name]
            stats["total_frames"] += 1
            stats["timestamp_diffs"].append(item["timestamp_diff_ms"])
            stats["msg_timestamps"].append(item["msg_timestamp_ns"])
            stats["bag_timestamps"].append(item["bag_timestamp_ns"])

        # 计算统计数据
        timing_data = []
        for bag_name, stats in bag_stats.items():
            timestamp_diffs = np.array(stats["timestamp_diffs"])
            msg_timestamps = np.array(stats["msg_timestamps"])
            bag_timestamps = np.array(stats["bag_timestamps"])

            # 计算间隔
            msg_intervals = np.diff(msg_timestamps) / 1e9  # 秒
            bag_intervals = np.diff(bag_timestamps) / 1e9  # 秒

            timing_data.append(
                {
                    "bag_name": bag_name,
                    "total_frames": stats["total_frames"],
                    "avg_timestamp_diff_ms": round(np.mean(timestamp_diffs), 3),
                    "min_timestamp_diff_ms": round(np.min(timestamp_diffs), 3),
                    "max_timestamp_diff_ms": round(np.max(timestamp_diffs), 3),
                    "std_timestamp_diff_ms": round(np.std(timestamp_diffs), 3),
                    "msg_avg_interval_ms": round(np.mean(msg_intervals) * 1000, 3)
                    if len(msg_intervals) > 0
                    else 0,
                    "bag_avg_interval_ms": round(np.mean(bag_intervals) * 1000, 3)
                    if len(bag_intervals) > 0
                    else 0,
                    "msg_min_interval_ms": round(np.min(msg_intervals) * 1000, 3)
                    if len(msg_intervals) > 0
                    else 0,
                    "bag_min_interval_ms": round(np.min(bag_intervals) * 1000, 3)
                    if len(bag_intervals) > 0
                    else 0,
                }
            )

        # 导出时间分析
        fieldnames = [
            "bag_name",
            "total_frames",
            "avg_timestamp_diff_ms",
            "min_timestamp_diff_ms",
            "max_timestamp_diff_ms",
            "std_timestamp_diff_ms",
            "msg_avg_interval_ms",
            "bag_avg_interval_ms",
            "msg_min_interval_ms",
            "bag_min_interval_ms",
        ]

        with open(output_file, "w", newline="", encoding="utf-8") as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()

            for row in timing_data:
                writer.writerow(row)

        print(f"时间差异分析已导出到 {output_file}")


def parse_db3_to_csv(case_dir, topic_name, bag_to_process):

    # 定义要处理的rosbag文件
    bags_to_process = [
        {
            "path": "/home/zy/Downloads/zhangyi/rosbag2_2025_07_30-17_30_19",
            "name": "reliable_no_config",
        }
    ]

    # 创建导出器
    exporter = DualTimestampBagExporter()

    # 处理每个bag文件
    for bag_info in bags_to_process:
        if os.path.exists(bag_info["path"]):
            success = exporter.process_bag(
                bag_info["path"], bag_info["name"], topic_name
            )
            if not success:
                print(f"处理 {bag_info['name']} 失败")
        else:
            print(f"警告: 文件路径不存在: {bag_info['path']}")

    # 导出数据
    dual_timestamp_analysis_path = os.path.join(case_dir, 'dual_timestamp_analysis.csv')
    timestamp_duplicate_analysis_path = os.path.join(case_dir, 'timestamp_duplicate_analysis.csv')
    timing_analysis_path = os.path.join(case_dir, 'timing_analysis.csv')
    if exporter.data:
        exporter.export_to_csv(dual_timestamp_analysis_path)
        exporter.analyze_timestamp_duplicates(timestamp_duplicate_analysis_path)
        exporter.generate_timing_analysis(timing_analysis_path)

        print("\n导出完成:")
        print(f"  主数据文件: {dual_timestamp_analysis_path}")
        print(f"  时间戳重复分析: {timestamp_duplicate_analysis_path}")
        print(f"  时间差异分析: {timing_analysis_path}")
    else:
        print("没有数据可以导出")

