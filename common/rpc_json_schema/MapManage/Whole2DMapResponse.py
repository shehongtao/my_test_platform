from common.rpc_json_schema.CommonHeader import CommonHeader

Whole2DMapData = {
    'type': 'object',
    'required': ['map_id', 'map_name', 'map_width', 'map_height', 'map_resolution', 'origin_x', 'origin_y', 'map_data', 'rotate_angle'],
    "additionalProperties": False,
    "properties": {
        'map_id': {'type': 'string'},
        'map_name': {'type': 'string'},
        'map_width': {'type': 'integer'},
        'map_height': {'type': 'integer'},
        'map_resolution': {'type': 'number'},
        'origin_x': {'type': 'number'},
        'origin_y': {'type': 'number'},
        'map_data': {'type': 'bytes'},
        'rotate_angle': {'type': 'number'}
    }
}

Whole2DMapResponse = {
    "type": "object",
    "required": ["header", "data"],
    "additionalProperties": False,
    "properties": {
        "header": CommonHeader,
        "data": Whole2DMapData
    }
}