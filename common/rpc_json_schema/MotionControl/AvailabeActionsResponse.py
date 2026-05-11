from common.rpc_json_schema.CommonHeader import CommonHeader

ACTIONS = ['DEFAULT', 'JOINT_DEFAULT', 'JOINT_FREEZE', 'LOCOMOTION_ARM_EXT_JOINT_SERVO',
           'LOCOMOTION_DEFAULT', 'NAVIGATION_DEFAULT', 'PASSIVE_DEFAULT', 'PASSIVE_UPPER_BODY_JOINT_SERVO',
           'RL_JOINT_DEFAULT', 'RL_LOCOMOTION_ARM_EXT_JOINT_ONLINE_TRAJ',
           'RL_LOCOMOTION_ARM_EXT_JOINT_SERVO', 'RL_LOCOMOTION_DEFAULT', 'RL_NAVIGATION_DEFAULT',
           'SIT_DOWN', 'STAND_ARM_EXT_JOINT_ONLINE_TRAJ', 'STAND_ARM_EXT_JOINT_SERVO',
           'STAND_ARM_EXT_JOINT_TRAJ', 'STAND_ARM_FREEZE', 'STAND_DEFAULT', 'STAND_UP']

AvailableActionsResponse = {
    'type': 'object',
    'required': ['header', 'actions'],
    'additionalProperties': False,
    'properties': {
        'header': CommonHeader,
        'actions': {
            'type': 'array',
            'items': {
                'type': 'string',
                'enum': ACTIONS
            }
        }
    }
}