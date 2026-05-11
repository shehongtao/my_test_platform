from common.rpc_json_schema.CommonHeader import CommonHeader, TimeStamp


ExceptionEvent = {
    'type': 'object',
    "required": ['timestamp', 'type', 'code', 'module_id', 'sub_code', 'module_name', 'id', 'enum_name',
                 'info', 'alert_list', 'is_blocked'],
    "additionalProperties": False,
    "properties": {
        'timestamp': TimeStamp,
        'type': {
            'type': 'string',
            'enum': ["UNKNOWN", "Appear", "Disappear"]
        },
        'code': {'type': 'string'},
        'module_id': {'type': 'string'},
        'sub_code': {'type': 'string'},
        'module_name': {'type': 'string'},
        'id': {'type': 'string'},
        'enum_name': {'type': 'string'},
        'info': {'type': 'string'},
        'alert_list': {'type': 'string'},
        'is_blocked': {'type': 'bool'}
    }
}

ExceptionEventResponseData = {
    'type': 'object',
    'required': ['event_list'],
    "additionalProperties": False,
    "properties": {
        'event_list': {
            'type': 'array',
            'items': ExceptionEvent
        }
    }
}

ExceptionEventResponse = {
    'type': 'object',
    "required": ['header', 'data'],
    "additionalProperties": False,
    "properties": {
        'header': CommonHeader,
        'data': ExceptionEventResponseData
    }
}