from common.rpc_json_schema.CommonHeader import CommonHeader
from common.rpc_json_schema.MotionControl.McJointStatesResponse import JointState

NeckStateResponse = {
    'type': 'object',
    'required': ['header', 'data'],
    'additionalProperties': False,
    'properties': {
        'header': CommonHeader,
        'data': {
            'type': 'object',
            'required': ['shake', 'nod'],
            'additionalProperties': False,
            'properties': {
                'shake': JointState,
                'nod': JointState
            }
        }
    }
}

