from common.rpc_json_schema.CommonHeader import CommonHeader

JointState = {
    'type': 'object',
    'required': ['name', 'sequence', 'position', 'velocity', 'effort'],
    'additionalProperties': False,
    'properties': {
        'name': {
            'type': 'string'
        },
        'sequence': {
            'type': 'integer'
        },
        'position': {
            'type': 'number'
        },
        'velocity': {
            'type': 'number'
        },
        'effort': {
            'type': 'number'
        }
    }
}

McJointStatesResponse = {
    'type': 'object',
    'required': ['header', 'states'],
    'additionalProperties': False,
    'properties': {
        'header': CommonHeader,
        'states': {
            'type': 'array',
            'items': JointState
        },
    }
}
