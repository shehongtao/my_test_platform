from common.rpc_json_schema.CommonHeader import CommonHeader, TimeStamp


AlertState = {
    'type': 'string',
    'enum': ["AlertState_UNDEFINED", "AlertState_ACTIVE", "AlertState_CLEARED", "AlertState_ExceptionChanged", "AlertState_Recovering"]
}

ExceptionType = {
    'type': 'string',
    'enum': ['ExceptionType_Normal', 'ExceptionType_Trigger_Appear', 'ExceptionType_Trigger_Disappear']
}

ModuleException = {
    'type': 'object',
    'required': ['timestamp', 'type', 'module_id', 'code', 'info', 'module_name'],
    "additionalProperties": False,
    'properties': {
        'timestamp': TimeStamp,
        'type': ExceptionType,
        'module_id': {'type': 'integer'},
        'code': {'type': 'integer'},
        'info': {'type': 'string'},
        'module_name': {'type': 'string'}
    }
}

AlertLevel = {
    'type': 'string',
    'enum': ["AlertLevel_UNDEFINED", "AlertLevel_FATAL", "AlertLevel_SERIOUS", "AlertLevel_WARNING",
             "AlertLevel_HIDDEN_DANGERS", "AlertLevel_STATUS"]
}

AlertShowType = {
    'type': 'object',
    'enum': ['AlertShowType_Normal', 'AlertShowType_Toast']
}

AlertSolution = {
    'type': 'object',
    'required': ['type', 'content'],
    "additionalProperties": False,
    'properties': {
        'type': {
            'type': 'string'
        },
        'content': {
            'type': 'string'
        }
    }
}

Alert = {
    'type': 'object',
    'required': ['id', 'appeared_timestamp', 'disappeared_timestamp', 'alert_code', 'state', 'exception_list', 'description',
                 'level', 'manual_clear', 'show_type', 'solution_list'],
    "additionalProperties": False,
    "properties": {
        'id': {'type': 'string'},
        'appeared_timestamp': {'type': 'integer'},
        'disappeared_timestamp': {'type': 'integer'},
        'alert_code': {'type': 'string'},
        'state': AlertState,
        'exception_list': {
            'type': 'array',
            'items': ModuleException
        },
        'description': {'type': 'string'},
        'level': AlertLevel,
        'manual_clear': {'type': 'string'},
        'show_type': AlertShowType,
        'solution_list': {
            'type': 'array',
            'items': AlertSolution
        }
    }
}

AlertListResponseData = {
    'type': 'object',
    'required': ['alerts'],
    "additionalProperties": False,
    "properties": {
        'alerts': {
            'type': 'array',
            'items': Alert
        }
    }
}

AlertListResponse = {
    'type': 'object',
    "required": ["header", "data"],
    "additionalProperties": False,
    "properties": {
        'header': CommonHeader,
        'data': AlertListResponseData
    }
}