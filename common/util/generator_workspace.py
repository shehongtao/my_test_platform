BEHAVIOR_SPACE = 2
VOICE_REQUEST_FILE_NAME = 'voice_request.pb.txt'
FINGER_TRAJECTORIES_FILE_NAME = 'finger_trajectories.pb.txt'
HEAD_TRAJECTORIES_FILE_NAME = 'head_trajectories.pb.txt'
SCALAR_TRAJECTORIES_FILE_NAME= 'scalar_trajectories.pb.txt'
LOCOMOTION_VELOCITIES_FILE_NAME = 'locomotion_velocities.pb.txt'
WAIST_LIFT_TRAJECTORIES_FILE_NAME = 'waist_lift_trajectories.pb.txt'
WAIST_SIDEWAYS_TRAJECTORIES_FILE_NAME = 'waist_sideways_trajectories.pb.txt'
WAIST_PITCH_TRAJECTORIES_FILE_NAME = 'waist_pitch_trajectories.pb.txt'
WAIST_TWIST_TRAJECTORIES_FILE_NAME = 'waist_twist_trajectories.pb.txt'
BODY_STATE_TRAJECTORIES_FILE_NAME = 'body_state.pb.txt'
TOPIC_FRAME_RATE_FILE_NAME = 'topic_frame_rate.pb.txt'
FAULT_CODE_FILE_NAME = 'fault_code.pb.txt'
OTA_SERVICE_FILE_NAME = 'ota_service.pb.txt'
OTA_BY_OMP_FILE_NAME = 'ota_by_omp.pb.txt'
BEHAVIOR_FILE_NAME = 'behavior.pb.txt'
BEHAVIOR_TREE_FILE_NAME = 'behavior_tree.pb.txt'
ASR_MATCH_FILE_NAME = 'asr_info.pb.txt'

RPC_MOTION_CONTROL = {
    "设置Action": "/aimdk.protocol.McActionService/SetAction",
    "获取Action": "/aimdk.protocol.McActionService/GetAction",
    "获取可用Action列表": "/aimdk.protocol.McActionService/GetAvailableActions",
    "获取Action切换命令": "/aimdk.protocol.McActionService/GetAvailableCommands",
    "获取任务状态": "/aimdk.protocol.McDataService/GetTaskState",
    "获取关节状态": "/aimdk.protocol.McDataService/GetJointState",
    "获取关节角度": "/aimdk.protocol.McDataService/GetJointAngle",
    "上肢轨迹运动": "/aimdk.protocol.McMotionService/TrajectoryMove",
    "安全停止": "/aimdk.protocol.McMotionService/SafeStop",
    "站立": "/aimdk.protocol.McMotionService/Stand",
    "设置手部命令": "/aimdk.protocol.McMotionService/SetHandCommand",
    "获取灵巧手状态": "/aimdk.protocol.McDataService/GetHandState",
    "设置头部命令": "/aimdk.protocol.McMotionService/SetNeckCommand",
    "获取头部状态": "/aimdk.protocol.McDataService/GetNeckState",
    "设置步态": "/aimdk.protocol.McMotionService/SetLocomotionGait",
    "上肢轨迹运动08": "/aimdk.protocol.McMotionService/PlanningMove"
}

RPC_HEALTH_DIAGNOSIS = {
    "获取当前的告警列表": "/aimdk.protocol.HDSService/GetAlertList",
    "尝试清除当前的告警": "/aimdk.protocol.HDSService/ClearAlert",
    "获取系统中所有的告警": "/aimdk.protocol.HDSService/GetTotalAlertList",  # 包含历史
    "获取系统中当前存在的所有告警个数": "/aimdk.protocol.HDSService/GetAlertCount",
    "获取系统中的故障事件": "/aimdk.protocol.HDSService/GetExceptionEvent",
    "屏蔽某个等级及其之下的所有告警": "/aimdk.protocol.HDSService/SetShieldAlertLevel"
}

RPC_SYSTEM_MANAGEMENT = {
    "获取系统状态": "/aimdk.protocol.SystemService/GetSystemState",
    "设置系统状态": "/aimdk.protocol.SystemService/MigrateSystemState",
    "急停状态": "/aimdk.protocol.SystemService/TriggerEStop"
}

RPC_MAP_MANAGEMENT = {
    "获取2D地图数据": "/aimdk.protocol.MappingService/Get2DWholeMap",
    "获取已存储的地图列表": "/aimdk.protocol.MappingService/GetStoredMapNames",
    "当前工作地图id": "/aimdk.protocol.MappingService/GetCurrentWorkingMap",
    "获取相关地图的所有拓扑数据": "/aimdk.protocol.LocalizationService/GetTopoMsgs"
}

RPC_MOTION_PLAYER = {
    "动作播放命令": "/aimdk.protocol.MotionCommandService/SendMotionCommand"
}

RPC_HARDWARE_ABSTRACTION_LAYER = {
    "获取电池状态数据": "/aimdk.protocol.HalBmsService/GetBmsState",
    "获取急停数据": "/aimdk.protocol.HalEmergencyService/GetEmergencyState"
}

RPC_SENSOR_DATA = {
    "获取相机的内参": "/aimdk.protocol.CamerasIntrinsicService/GetCamerasIntrinsic",
    "获取相机当前帧图像": "/aimdk.protocol.CameraSnapshotsService/GetCameraSnapshots"
}

RPC_ROBOT_SETTING = {
    "设置系统wifi状态": "/aimdk.protocol.RobotSettingService/SystemWifiControl",
    "获取连接的wifi状态": "/aimdk.protocol.RobotSettingService/GetSystemWifiState",
    "设置机器人信息": "/aimdk.protocol.RobotSettingService/RobotInfoSetting",
    "获取系统网络状态": "/aimdk.protocol.RobotSettingService/GetSystemNetworkState"
}

RPC_OTA = {
    "查询机器人模型信息和机器人版本信息": "/aimdk.protocol.OTAService/GetRobotOtaInfo",
    "查询机器人当前OTA升级进度": "/aimdk.protocol.OTAService/GetCurrentOtaProgress"
}

RPC_REMOTE_CONTROL = {
    "设置远程控制模式": "/aimdk.protocol.RemoteControlService/SetRemoteControlEnableMode",
    "获取远程控制模式": "/aimdk.protocol.RemoteControlService/GetRemoteControlEnableMode",
    "开始发送动作数据": "/aimdk.protocol.RcMotionPlayerService/BeginSendMotionStream",
    "结束发送动作数据": "/aimdk.protocol.RcMotionPlayerService/EndSendMotionStream",
    "发送动作数据": "/aimdk.protocol.RcMotionPlayerService/SendMotionStream",
    "获取动作列表": "/aimdk.protocol.RcMotionPlayerService/GetMotionList",
    "删除动作": "/aimdk.protocol.RcMotionPlayerService/DeleteMotion",
    "重命名动作": "/aimdk.protocol.RcMotionPlayerService/RenameMotion",
    "播放动作": "/aimdk.protocol.RcMotionPlayerService/PlayerMotion",
    "复位动作": "/aimdk.protocol.RcMotionPlayerService/ResetMotion",
    "开始发送表情数据": "/aimdk.protocol.RcEmoticonPlayerService/BeginSendEmoticonStream",
    "结束发送表情数据": "/aimdk.protocol.RcEmoticonPlayerService/EndSendEmoticonStream",
    "发送表情数据": "/aimdk.protocol.RcEmoticonPlayerService/SendEmoticonStream",
    "获取表情列表": "/aimdk.protocol.RcEmoticonPlayerService/GetEmoticonList",
    "删除表情": "/aimdk.protocol.RcEmoticonPlayerService/DeleteEmoticon",
    "重命名表情": "/aimdk.protocol.RcEmoticonPlayerService/RenameEmoticon",
    "播放表情": "/aimdk.protocol.RcEmoticonPlayerService/PlayerEmoticon"
}

RPC_PLANNING_AND_CONTROL = {
    "下发给定目标点ID的规划导航任务": '/aimdk.protocol.PncService/PlanningNaviToGoal',
    "下发给定目标点位姿的规划导航任务": '/aimdk.protocol.PncService/PlanningNaviToPose2D',
    "下发给定相对目标点位姿的直线导航任务": '/aimdk.protocol.PncService/LinearNaviToRelative',
    "下发给定目标点ID的直线导航任务": '/aimdk.protocol.PncService/LinearNaviToGoal',
    "下发给定目标点位姿的直线导航任务": '/aimdk.protocol.PncService/LinearNaviToPose2D',
    "下发给定目标点ID的直接移动任务": '/aimdk.protocol.PncService/DirectNaviToRelativeGoal',
    "下发给定相对目标点位姿的直接移动任务": '/aimdk.protocol.PncService/DirectNaviToRelative',
    "下发给原地旋转_直线前进任务_会先执行原地旋转_再执行直线前进": '/aimdk.protocol.PncService/SpinTurnAndMoveForward',
    "下发原地旋转任务": '/aimdk.protocol.PncService/SpinTurn',
    "下发直线平移任务": '/aimdk.protocol.PncService/MoveForward',
    "下发给定目标点ID的高精度导航任务": '/aimdk.protocol.PncService/PreciseNaviToGoal',
    "下发取消任务指令": '/aimdk.protocol.PncService/ActionCancel',
    "下发暂停任务指令": '/aimdk.protocol.PncService/ActionPause',
    "下发恢复暂停中的任务指令": '/aimdk.protocol.PncService/ActionResume',
    "获取导航任务状态": '/aimdk.protocol.PncService/ActionGetState'
}

RPC_INTERACTION = {
    "设置交互状态": "/aimdk.protocol.InteractionStatusService/SetStatus",
    "获取当前交互状态": "/aimdk.protocol.InteractionStatusService/GetStatus",
    "获取当前交互任务状态": "/aimdk.protocol.InteractionService/GetInteractionStatus",
    "开始进行tts播放任务": "/aimdk.protocol.InteractionTaskService/StartInteractionTask",
    "开始音频播放": "/aimdk.protocol.InteractionTaskService/StartSpeceialInteractionTask",
}

CHANNEL_MOTION_CONTROL = {
    "下肢控制指令": "/%2Fmotion%2Fcontrol%2Flocomotion_velocity/pb%3Aaimdk.protocol.McLocomotionVelocityChannel",
    "下蹲指令": "/%2Fmotion%2Fcontrol%2Fmove_waist_lift/pb%3Aaimdk.protocol.McMoveWaistLiftChannel",
    "侧身指令": "/%2Fmotion%2Fcontrol%2Fmove_waist_sideways/pb%3Aaimdk.protocol.McMoveWaistSidewaysChannel",
    "弯腰指令": "/%2Fmotion%2Fcontrol%2Fmove_waist_pitch/pb%3Aaimdk.protocol.McMoveWaistPitchChannel",
    "转身指令": "/%2Fmotion%2Fcontrol%2Fmove_waist_twist/pb%3Aaimdk.protocol.McMoveWaistTwistChannel",
    "控制手臂指令": "/motion/control/joint_arm_control",
    "透传手臂控制指令": "/motion/control/arm_joint_command",
    "透传头部控制指令": "/motion/control/neck_joint_command",
    "透传手指控制指令": "/motion/control/hand_joint_command",
    "手臂关节状态": "/motion/control/arm_joint_state",
    "头部关节状态": "/motion/control/neck_joint_state",
    "手部关节状态": "/motion/control/hand_joint_state"
}

McActionDict = {
    "默认模式": "McAction_DEFAULT",
    "被动模式": "McAction_PASSIVE_DEFAULT",
    "下肢被动上肢伺服模式": "McAction_PASSIVE_UPPER_BODY_JOINT_SERVO",
    "位控站立模式": "McAction_JOINT_DEFAULT",
    "位控关节锁定模式": "McAction_JOINT_FREEZE",
    "力控站立模式": "McAction_STAND_DEFAULT",
    "力控站立上肢锁定模式": "McAction_STAND_ARM_FREEZE",
    "力控站立上肢伺服模式": "McAction_STAND_ARM_EXT_JOINT_SERVO",
    "力控站立上肢规划模式": "McAction_STAND_ARM_EXT_JOINT_TRAJ",
    "力控站立上肢规划在线模式": "McAction_STAND_ARM_EXT_JOINT_ONLINE_TRAJ",
    "行走模式": "McAction_LOCOMOTION_DEFAULT",
    "下肢行走上肢伺服模式": "McAction_LOCOMOTION_ARM_EXT_JOINT_SERVO",
    "导航模式": "McAction_NAVIGATION_DEFAULT",
    "强化位控站立模式": "McAction_RL_JOINT_DEFAULT",
    "强化行走模式": "McAction_RL_LOCOMOTION_DEFAULT",
    "强化行走上肢伺服模式": "McAction_RL_LOCOMOTION_ARM_EXT_JOINT_SERVO",
    "强化导航模式": "McAction_RL_NAVIGATION_DEFAULT"
}