from common.rpc_json_schema.CommonHeader import CommonHeader


McJointPosition = {
    'type': 'object',
    'required': ['name', 'position'],
    'additionalProperties': False,
    'properties': {
        'name': {
            'type': 'string'
        },
        'position': {
            'type': 'number'
        }
    }
}

McJointAnglesResponse = {
    'type': 'object',
    'required': ['header', 'joints'],
    'additionalProperties': False,
    'properties': {
        'header': CommonHeader,
        'joints': {
            'type': 'array',
            'items': McJointPosition
        },
    }
}