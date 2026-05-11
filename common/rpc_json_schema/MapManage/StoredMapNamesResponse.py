from common.rpc_json_schema.CommonHeader import CommonHeader


MapIdNameCombine = {
    'type': 'object',
    'required': ['map_id', 'map_name'],
    'additionalProperties': False,
    'properties': {
        'map_id': {'type': 'integer'},
        'map_name': {'type': 'string'}
    }
}

StoredMapNamesData = {
    'type': 'object',
    'required': ["map_list"],
    'additionalProperties': False,
    'properties': {
        'map_list': {
            'type': 'array',
            'items': MapIdNameCombine
        }
    }
}


StoredMapNamesResponse = {
    "type": "object",
    "required": ["header", "data"],
    "additionalProperties": False,
    "properties": {
        'header': CommonHeader,
        'data': StoredMapNamesData
    }
}