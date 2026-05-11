from common.rpc_json_schema.CommonHeader import CommonHeader


CurrentWorkingMapData = {
    'type': 'object',
    'required': ['map_id'],
    'additionalProperties': False,
    'properties': {
        'map_id': {'type': 'integer'}
    }
}

CurrentWorkingMapResponse = {
    'type': 'object',
    'required': ['header', 'data'],
    'additionalProperties': False,
    'properties': {
        'header': CommonHeader,
        'data': CurrentWorkingMapData
    }
}