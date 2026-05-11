from common.rpc_json_schema.CommonHeader import CommonHeader

ClearAlertResponse = {
    'type': 'object',
    "required": ['header', 'data'],
    "additionalProperties": False,
    "properties": {
        'header': CommonHeader,
        'data': {
            'type': 'object',
            'required': ['data'],
            "additionalProperties": False,
            "properties": {
                'data': {
                    'type': 'string'
                }
            }
        }
    }
}