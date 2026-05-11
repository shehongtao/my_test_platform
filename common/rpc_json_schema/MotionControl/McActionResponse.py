from common.rpc_json_schema.CommonHeader import CommonHeader

McAction = [
    "McAction_DEFAULT", "McAction_PASSIVE_DEFAULT", "McAction_PASSIVE_UPPER_BODY_JOINT_SERVO",
    "McAction_JOINT_DEFAULT", "McAction_JOINT_FREEZE", "McAction_STAND_DEFAULT", "McAction_STAND_ARM_FREEZE",
    "McAction_STAND_ARM_EXT_JOINT_SERVO", "McAction_STAND_ARM_EXT_JOINT_TRAJ", "McAction_STAND_ARM_EXT_JOINT_ONLINE_TRAJ",
    "McAction_LOCOMOTION_DEFAULT", "McAction_LOCOMOTION_ARM_EXT_JOINT_SERVO", "McAction_NAVIGATION_DEFAULT",
    "McAction_RL_JOINT_DEFAULT", "McAction_RL_LOCOMOTION_DEFAULT", "McAction_RL_LOCOMOTION_ARM_EXT_JOINT_SERVO",
    "McAction_RL_NAVIGATION_DEFAULT"
]


McActionStatus = ['McActionStatus_UNKNOWN', 'McActionStatus_PREPARE', 'McActionStatus_RUNNING', 'McActionStatus_DONE']


McActionInfo = {
    'type': 'object',
    'required': ['current_action', 'ext_action', 'status'],
    'additionalProperties': False,
    'properties': {
        'current_action': {
            'enum': McAction
        },
        'ext_action': {
            'type': 'string'
        },
        'status': {
            'enum': McActionStatus
        }
    }
}

McActionResponse = {
    'type': 'object',
    'required': ['header', 'info'],
    'additionalProperties': False,
    'properties': {
        'header': CommonHeader,
        'info': McActionInfo,
    }
}