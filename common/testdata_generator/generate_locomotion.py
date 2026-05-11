import random
from common.util import proto_io
from common.util.generator_workspace import LOCOMOTION_VELOCITIES_FILE_NAME
from proto_out.motion_control.locomotion_trajectory_pb2 import LocomotionTrajectories

class LocomotionTrajGenerator:
    def __init__(self):
        self.forward_v_limit = [-0.2, 0.8]  # 前进速度
        self.lateral_v_limit = [-0.2, 0.2]  # 横向速度
        self.angular_v_limit = [-0.8, 0.8]  # 旋转速度
        self.locomotion_obj = LocomotionTrajectories()

    def generate_random_float(self, limit):
        j1 = random.uniform(limit[0], limit[1])
        return j1

    def generate_locomotion_trajectories(self, range_count, duration, file_path):
        for x in range(range_count):
            locomotion_velocity = self.locomotion_obj.locomotion_velocity.add()
            locomotion_velocity.range_count = duration
            locomotion_velocity.forward_velocity = self.generate_random_float(self.forward_v_limit)
            locomotion_velocity.lateral_velocity = self.generate_random_float(self.lateral_v_limit)
            locomotion_velocity.angular_velocity = self.generate_random_float(self.angular_v_limit)
        proto_io.write_pb_to_text_file(self.locomotion_obj, file_path)


if __name__ == '__main__':
    locomotion_generator = LocomotionTrajGenerator()
    range_count = 3
    keep_count = 600  # 0.05秒一次，持续多少次
    file_path = f"/home/zy/Downloads/agibot_eval_ws/testdata/mojia_walk/mojia_walk_2/{LOCOMOTION_VELOCITIES_FILE_NAME}"
    locomotion_generator.generate_locomotion_trajectories(range_count, keep_count, file_path)