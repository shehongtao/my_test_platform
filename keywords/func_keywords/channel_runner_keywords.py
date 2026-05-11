import os
import time
from common.util import proto_io
from common.util.method_helper import chinese_name
from common.util.generator_workspace import (LOCOMOTION_VELOCITIES_FILE_NAME, WAIST_LIFT_TRAJECTORIES_FILE_NAME,
                                             WAIST_PITCH_TRAJECTORIES_FILE_NAME, WAIST_SIDEWAYS_TRAJECTORIES_FILE_NAME,
                                             WAIST_TWIST_TRAJECTORIES_FILE_NAME)
from keywords.basic_channel_keywords.channel_motion_control import ChannelMotionControl
from proto_out.motion_control.locomotion_trajectory_pb2 import LocomotionTrajectories
from proto_out.motion_control.waist_trajectory_pb2 import (WaistLiftTrajectories, WaistPitchTrajectories,
                                                           WaistSidewaysTrajectories, WaistTwistTrajectories)


class ChannelRunner(ChannelMotionControl):

    @chinese_name("CHANNEL_行走")
    def run_trajectory_walk(self):
        walk_result_list = []
        locomotion_obj = LocomotionTrajectories()
        locomotion_velocities_file_path = os.path.join(self.data_path, LOCOMOTION_VELOCITIES_FILE_NAME)
        proto_io.get_pb_from_text_file(locomotion_velocities_file_path, locomotion_obj)
        for locomotion_velocity in locomotion_obj.locomotion_velocity:
            res = self.channel_locomotion_velocity(locomotion_velocity)
            walk_result_list.append(res)
        return walk_result_list

    @chinese_name("CHANNEL_腰部垂直运动")
    def run_move_waist_lift(self):
        waist_res_list = []
        waist_lift_obj = WaistLiftTrajectories()
        waist_file_path = os.path.join(self.data_path, WAIST_LIFT_TRAJECTORIES_FILE_NAME)
        proto_io.get_pb_from_text_file(waist_file_path, waist_lift_obj)
        for waist_lift_trajectory in waist_lift_obj.waist_lift_trajectory:
            res = self.channel_move_waist_lift(waist_lift_trajectory)
            waist_res_list.append(res)
        return waist_res_list

    @chinese_name("CHANNEL_腰部侧身运动")
    def run_move_waist_sideways(self):
        waist_res_list = []
        waist_sideways_obj = WaistSidewaysTrajectories()
        waist_file_path = os.path.join(self.data_path, WAIST_SIDEWAYS_TRAJECTORIES_FILE_NAME)
        proto_io.get_pb_from_text_file(waist_file_path, waist_sideways_obj)
        for waist_sideways_trajectory in waist_sideways_obj.waist_sideways_trajectory:
            res = self.channel_move_waist_sideways(waist_sideways_trajectory)
            waist_res_list.append(res)
        return waist_res_list

    @chinese_name("CHANNEL_腰部俯仰运动")
    def run_move_waist_pitch(self):
        waist_res_list = []
        waist_pitch_obj = WaistPitchTrajectories()
        waist_file_path = os.path.join(self.data_path, WAIST_PITCH_TRAJECTORIES_FILE_NAME)
        proto_io.get_pb_from_text_file(waist_file_path, waist_pitch_obj)
        for waist_pitch_trajectory in waist_pitch_obj.waist_pitch_trajectory:
            res = self.channel_move_waist_pitch(waist_pitch_trajectory)
            waist_res_list.append(res)
        return waist_res_list

    @chinese_name("CHANNEL_腰部转身运动")
    def run_move_waist_twist(self):
        waist_res_list = []
        waist_twist_obj = WaistTwistTrajectories()
        waist_file_path = os.path.join(self.data_path, WAIST_TWIST_TRAJECTORIES_FILE_NAME)
        proto_io.get_pb_from_text_file(waist_file_path, waist_twist_obj)
        for waist_twist_trajectory in waist_twist_obj.waist_twist_trajectory:
            res = self.channel_move_waist_twist(waist_twist_trajectory)
            waist_res_list.append(res)
        return waist_res_list

