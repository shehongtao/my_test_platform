from common.rpc_json_schema.CommonHeader import CommonHeader


Pixel = {
    'type': 'object',
    'required': ['u', 'v'],
    'additionalProperties': False,
    'properties': {
        'u': {'type': 'integer'},
        'v': {'type': 'integer'}
    }
}

PixelPose = {
    'type': 'object',
    'required': ['position', 'angle'],
    'additionalProperties': False,
    'properties': {
        'position': Pixel,
        'angle': {
            'type': 'number'
        }
    }
}

PixelNaviPointDatatype = {
    'type': 'object',
    'required': ['point_id', 'name', 'point_type', 'pixel_pose'],
    'additionalProperties': False,
    'properties': {
        'point_id': {
            'type': 'integer'
        },
        'name': {
            'type': 'string'
        },
        'point_type': {
            # error aimdk::protocol::NaviPointType
        },
        'pixel_pose': PixelPose
    }
}

PixelPathDataType = {
    'type': 'object',
    'required': ['name', 'path_id', 'poses', 'is_recording'],
    'additionalProperties': False,
    'properties': {
        'name': {'type': 'string'},
        'path_id': {'type': 'integer'},
        'poses': {
            'type': 'array',
            'items': Pixel
        },
        'is_recording': {'type': 'bool'}
    }
}

RegionReqDataType = {
    'type': 'object',
    'required': ['name', 'type', 'drawing_type', 'region_id', 'vertices'],
    'additionalProperties': False,
    'properties': {
        'name': {'type': 'string'},
        'type': {
            'type': 'string',
            'enum': ["RegionType_UNDEFINED", "RegionType_WORKSPACE", "RegionType_WALL"]
        },
        'drawing_type': {
            'type': 'string',
            'enum': ["RegionDrawingType_UNDEFINED", "RegionDrawingType_CLOSURE", "RegionDrawingType_LINES"]
        },
        'region_id': {'type': 'bool'},
        'vertices': {
            'type': 'array',
            'items': Pixel
        }
    }
}

TopoMsgsResponse = {
    'type': 'object',
    'required': ['header', 'data'],
    'additionalProperties': False,
    'properties': {
        'header': CommonHeader,
        'data': {
            'type': 'object',
            'required': ['points', 'paths', 'regions'],
            'additionalProperties': False,
            'properties': {
                'points': PixelNaviPointDatatype,
                'paths': PixelPathDataType,
                'regions': RegionReqDataType
            }
        }
    }
}