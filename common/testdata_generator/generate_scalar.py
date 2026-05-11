"""
轴	| 肩 – J1	 |   肩 – J2   | 肩 – J3	    | 肩 – J4	   | 肩 – J5
左	| -2.93~2.93 | -0.489~1.62 | -2.93~2.93	| 0.017~2.02   | -2.97~2.97
右	| -2.93~2.93 | -1.62~0.489 | -2.93~2.93	| -2.02~-0.017 | -2.97~2.97
"""
import random
from common.util import proto_io
from common.util.generator_workspace import SCALAR_TRAJECTORIES_FILE_NAME
from proto_out.motion_control.scalar_trajectory_pb2 import BothScalarTrajectories

class ScalarTrajGenerator:
    def __init__(self):
        self.left_j1_limit = [-2.93, 2.93]
        self.left_j2_limit = [-0.489, 1.62]
        self.left_j3_limit = [-2.93, 2.93]
        self.left_j4_limit = [0.017, 2.02]
        self.left_j5_limit = [-2.97, 2.97]
        self.right_j1_limit = [-2.93, 2.93]
        self.right_j2_limit = [-1.62, 0.489]
        self.right_j3_limit = [-2.93, 2.93]
        self.right_j4_limit = [-2.02, -0.017]
        self.right_j5_limit = [-2.97, 2.97]
        self.arm_traj_obj = BothScalarTrajectories()

    def generate_random_float(self, limit):
        j1 = random.uniform(limit[0], limit[1])
        return j1

    def generate_left_scalar(self):
        left_j1 = self.generate_random_float(self.left_j1_limit)
        left_j2 = self.generate_random_float(self.left_j2_limit)
        left_j3 = self.generate_random_float(self.left_j3_limit)
        left_j4 = self.generate_random_float(self.left_j4_limit)
        left_j5 = self.generate_random_float(self.left_j5_limit)
        return [left_j1, left_j2, left_j3, left_j4, left_j5, 0, 0]

    def generate_right_scalar(self):
        right_j1 = self.generate_random_float(self.right_j1_limit)
        right_j2 = self.generate_random_float(self.right_j2_limit)
        right_j3 = self.generate_random_float(self.right_j3_limit)
        right_j4 = self.generate_random_float(self.right_j4_limit)
        right_j5 = self.generate_random_float(self.right_j5_limit)
        return [right_j1, right_j2, right_j3, right_j4, right_j5, 0, 0]

    def generate_data_in_proto(self, num):

        for x in range(num):
            both_scalar_trajectory = self.arm_traj_obj.both_scalar_trajectory.add()
            left_scalar_trajectory = both_scalar_trajectory.left_scalar_trajectory
            right_scalar_trajectory = both_scalar_trajectory.right_scalar_trajectory
            for left_arm_j in self.generate_left_scalar():
                left_scalar_trajectory.positions.append(left_arm_j)
                left_scalar_trajectory.velocities.append(0)
                left_scalar_trajectory.accelerations.append(0)

            for right_arm_j in self.generate_right_scalar():
                right_scalar_trajectory.positions.append(right_arm_j)
                right_scalar_trajectory.velocities.append(0)
                right_scalar_trajectory.accelerations.append(0)

        print(self.arm_traj_obj)


if __name__ == '__main__':
    scalar_obj = ScalarTrajGenerator()
    scalar_obj.generate_data_in_proto(50)
    file_path = f"/home/zy/Downloads/agibot_eval_ws/testdata/mojia_run_arm/mojia_run_arm_1/{SCALAR_TRAJECTORIES_FILE_NAME}"
    proto_io.write_pb_to_text_file(scalar_obj.arm_traj_obj, file_path)
