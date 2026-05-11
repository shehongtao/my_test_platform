from common.rpc_json_schema.CommonHeader import CommonHeader

AlertCountResponse = {
    'type': 'object',
    'required': ['header', 'total_count', 'active_count', 'cleared_count'],
    "additionalProperties": False,
    'properties': {
        'header': CommonHeader,
        'total_count': {'type': 'integer'},
        'active_count': {'type': 'integer'},
        'cleared_count': {'type': 'integer'}
    }
}