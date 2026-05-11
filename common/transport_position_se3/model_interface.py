import numpy as np
from scipy.spatial.transform import Rotation as R

class ModelInterface:
    def __init__(self, urdf_path, srdf_path):
        import pinocchio as pin
        self.full_model = pin.buildModelFromUrdf(urdf_path)
        self.full_geom_model = pin.buildGeomFromUrdf(self.full_model, urdf_path, pin.GeometryType.COLLISION)
        with open(srdf_path, 'r') as f:
            srdf_xml = f.read()
        pin.removeCollisionPairsFromXML(self.full_model, self.full_geom_model, srdf_xml)
        self.full_data = self.full_model.createData()
        self.full_geom_data = self.full_geom_model.createData()
        self.model = self.full_model
        self.data = self.full_data
        self.geom_model = self.full_geom_model
        self.geom_data = self.full_geom_data

    def build_reduced_models(self, free_joint_names):
        import pinocchio as pin
        locked_ids = []
        q0 = pin.neutral(self.full_model)
        for jname in self.full_model.names[1:]:
            # print(f"id  of {jname} is {original_model.getJointId(jname)}")
            if jname not in free_joint_names:
                locked_ids.append(self.full_model.getJointId(jname))
        self.model, self.geom_model= pin.buildReducedModel(self.full_model, self.full_geom_model, locked_ids, q0)
        self.data = self.model.createData()
        self.geom_data = self.geom_model.createData()

    def check_collision(self, jnt_pos, min_dist):
        import pinocchio as pin
        pin.forwardKinematics(self.model, self.data, jnt_pos)
        pin.updateGeometryPlacements(self.model, self.data, self.geom_model, self.geom_data)
        pin.computeDistances(self.geom_model, self.geom_data)
        for i, cp in enumerate(self.geom_model.collisionPairs):
            res = self.geom_data.collisionResults[i]
            if res.min_distance < min_dist:
                return False  # 有碰撞或接近碰撞
        return True  # 安全

    @classmethod
    def pose_array_to_se3(cls, pose_array, w_first=True):
        import pinocchio as pin
        trl = pose_array[:3]
        quat = np.array([pose_array[4], pose_array[5], pose_array[6], pose_array[3]]) if w_first else pose_array[3:]
        return pin.SE3(R.from_quat(quat).as_matrix(), trl)

    @classmethod
    def se3_to_pose_array(cls, se3, w_first=True):
        rot = R.from_matrix(se3.rotation)  # 转为 scipy Rotation
        quat_xyzw = rot.as_quat()  # 四元数：[x, y, z, w]

        if w_first:
            quat = np.array([quat_xyzw[3], quat_xyzw[0], quat_xyzw[1], quat_xyzw[2]])  # 转为 [w, x, y, z]
        else:
            quat = quat_xyzw  # 保持 [x, y, z, w]

        return np.concatenate([se3.translation, quat])  

#
# if __name__ == "__main__":
#     urdf_path = "./raise_a2_t2d0_flagship/model.urdf"
#     srdf_path = "./raise_a2_t2d0_flagship/model.srdf"
#     left_arm_joint_names = ['idx13_left_arm_joint1',
#                         'idx14_left_arm_joint2',
#                         'idx15_left_arm_joint3',
#                         'idx16_left_arm_joint4',
#                         'idx17_left_arm_joint5',
#                         'idx18_left_arm_joint6',
#                         'idx19_left_arm_joint7']
#
#     right_arm_joint_names =['idx20_right_arm_joint1',
#                             'idx21_right_arm_joint2',
#                             'idx22_right_arm_joint3',
#                             'idx23_right_arm_joint4',
#                             'idx24_right_arm_joint5',
#                             'idx25_right_arm_joint6',
#                             'idx26_right_arm_joint7']
#
#     arm_joint_names = left_arm_joint_names + right_arm_joint_names
#     model_interface = ModelInterface(urdf_path, srdf_path)
#     model_interface.build_reduced_models(arm_joint_names)