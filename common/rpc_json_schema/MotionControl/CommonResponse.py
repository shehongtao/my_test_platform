from common.rpc_json_schema.CommonHeader import CommonHeader

CommonState = ['CommonState_UNKNOWN', 'CommonState_SUCCESS', 'CommonState_FAILURE','CommonState_ABORTED',
               'CommonState_TIMEOUT', 'CommonState_INVALID', 'CommonState_IN_MANUAL', 'CommonState_NOT_READY',
               'CommonState_PENDING', 'CommonState_CREATED', 'CommonState_RUNNING']


CommonResponse = {
    'type': 'object',
    'required': ['header', 'state'],
    'additionalProperties': False,
    'properties': {
        'header': CommonHeader,
        'state': {
            'type': 'string',
            'enum': CommonState
        }
    }
}