from common.rpc_json_schema.CommonHeader import CommonHeader

FingerPos = {
    'type': 'object',
    'required': ['thumb_pos_0', 'thumb_pos_1', 'index_pos', 'middle_pos', 'ring_pos', 'pinky_pos'],
    'additionalProperties': False,
    'properties': {
        'thumb_pos_0': {
            'type': 'integer'
        },
        'thumb_pos_1': {
            'type': 'integer'
        },
        'index_pos': {
            'type': 'integer'
        },
        'middle_pos': {
            'type': 'integer'
        },
        'ring_pos': {
            'type': 'integer'
        },
        'pinky_pos': {
            'type': 'integer'
        }
    }
}

FingerToq = {
    'type': 'object',
    'required': ['thumb_toq_0', 'thumb_toq_1', 'index_toq', 'middle_toq', 'ring_toq', 'pinky_toq'],
    'additionalProperties': False,
    'properties': {
        'thumb_toq_0': {
            'type': 'integer'
        },
        'thumb_toq_1': {
            'type': 'integer'
        },
        'index_toq': {
            'type': 'integer'
        },
        'middle_toq': {
            'type': 'integer'
        },
        'ring_toq': {
            'type': 'integer'
        },
        'pinky_toq': {
            'type': 'integer'
        }
    }
}


SingleHandState = {
    'type': 'object',
    'required': ['finger'],
    'additionalProperties': False,
    'properties': {
        'finger': {
            'type': 'object',
            'required': ['pos', 'toq'],
            'additionalProperties': False,
            'properties': {
                'pos': FingerPos,
                'toq': FingerToq
            }
        }
    }
}


HandState = {
    'type': 'object',
    'required': ['left', 'right'],
    'additionalProperties': False,
    'properties': {
        'left': SingleHandState,
        'right': SingleHandState
    }
}

HandStateResponse = {
    'type': 'object',
    'required': ['header', 'data'],
    'additionalProperties': False,
    'properties': {
        'header': CommonHeader,
        'data': {
            'type': 'array',
            'items': {
                'type': 'object',
                'enum': SingleHandState
            }
        },
    }
}