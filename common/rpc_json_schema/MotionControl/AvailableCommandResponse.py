from common.rpc_json_schema.MotionControl.McActionResponse import McAction
from common.rpc_json_schema.CommonHeader import CommonHeader

AvailableCommandResponse = {
    'type': 'object',
    'required': ['header', 'commands'],
    'additionalProperties': False,
    'properties': {
        'header': CommonHeader,
        'commands': {
            'type': 'array',
            'items': {
                'type': 'string',
                'enum': McAction
            }
        }
    }
}