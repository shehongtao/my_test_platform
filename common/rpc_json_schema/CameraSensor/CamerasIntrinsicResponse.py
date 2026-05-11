from common.rpc_json_schema.CommonHeader import CommonHeader

CamerasIntrinsicResponse = {
    'type': 'object',
    'required': ['info'],
    "additionalProperties": False,
    'properties': {
        'info': {
            'type': 'object',
            'required': ['id', 'name', 'stream_type', 'width', 'height', 'ppx', 'ppy', 'fx', 'fy', 'model', 'coeffs'],
            "additionalProperties": False,
            'properties': {
                'id': {'type': 'string'},
                'name': {'type': 'string'},
                'stream_type': {
                    'type': 'string',
                    'enum': ['StreamType_UNDEFINED', 'StreamType_DEPTH', 'StreamType_COLOR', 'StreamType_IR']
                },
                'width': {'type': 'integer'},
                'height': {'type': 'integer'},
                'ppx': {'type': 'number'},
                'ppy': {'type': 'number'},
                'fx': {'type': 'number'},
                'model': {
                    'type': 'string',
                    'enum': ['DistortionType_UNDEFINED', 'DistortionType_MODIFIED_BROWN_CONRADY', 'DistortionType_INVERSE_BROWN_CONRADY',
                             'DistortionType_FTHETA', 'DistortionType_BROWN_CONRADY', 'DistortionType_KANNALA_BRANDT4', 'DistortionType_COUNT']
                },
                'coeffs': {
                    'type': 'array',
                    'items': {
                        'type': 'number'
                    }
                }
            }
        }
    }
}