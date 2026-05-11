from common.rpc_json_schema.CommonHeader import CommonHeader

SystemStateResponse = {
    "type": "object",
    "required": ["header", "cur_state", "cur_status"],
    "additionalProperties": False,
    "properties": {
        'header': CommonHeader,
        'cur_state': {
            'type': 'string'
        },
        'cur_status': {
            'type': 'string',
            'enum': ['SystemStatus_IN_INITIAL', 'SystemStatus_IN_READY', 'SystemStatus_IN_MOVE',
                     'SystemStatus_IN_ROLLBACK', 'SystemStatus_IN_RECOVERY']
        }
    }
}