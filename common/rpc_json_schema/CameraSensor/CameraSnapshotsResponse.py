from common.rpc_json_schema.CommonHeader import CommonHeader, TimeStamp


CameraSnapshotsResult = {
    'type': 'string',
    'enum': ['SUCCESS', 'FAILED']
}

CameraSnapshotImageType = {
    'type': 'string',
    'enum': ['COLOR', 'DEPTH', 'IR', 'UNDEFINED']
}


CameraSnapshotsImage = {
    'type': 'object',
    'required': ['data', 'format', 'width', 'height', 'type', 'timestamp', 'error_msg', 'result'],
    "additionalProperties": False,
    'properties': {
        'data': {'type': 'bytes'},
        'format': {'type': 'string'},
        'width': {'type': 'integer'},
        'height': {'type': 'integer'},
        'type': CameraSnapshotImageType,
        'timestamp': TimeStamp,
        'error_msg': {'type': 'string'},
        'result': CameraSnapshotsResult
    }
}

CameraSnapshotsResponse = {
    'type': 'object',
    'required': ['location', 'camera_type', 'camera_id', 'camera_topics', 'images', 'name'],
    "additionalProperties": False,
    'properties': {
        'location': {'type': 'string'},
        'camera_type': {'type': 'string'},
        'camera_id': {'type': 'string'},
        'camera_topics': {
            'type': 'array',
            'items': 'string'
        },
        'images': {
            'type': 'array',
            'items': CameraSnapshotsImage
        },
        'name': 'string'
    }
}

CameraSnapshotsResponses = {
    'type': 'object',
    'required': ['result', 'error_msg', 'responses'],
    "additionalProperties": False,
    'properties': {
        'result': CameraSnapshotsResult,
        'error_msg':{
            'type': 'string'
        },
        'responses': {
            'type': 'array',
            'items': CameraSnapshotsResponse
        }
    }
}