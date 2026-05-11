from common.rpc_json_schema.CommonHeader import CommonHeader

TaskState = ["CommonState_UNKNOWN", "CommonState_SUCCESS", "CommonState_FAILURE",
             "CommonState_ABORTED", "CommonState_TIMEOUT", "CommonState_INVALID",
             "CommonState_IN_MANUAL", "CommonState_NOT_READY", "CommonState_PENDING",
             "CommonState_CREATED", "CommonState_RUNNING"]

CommonTaskResponse = {
    'type': 'object',
    'required': ['header', 'task_id', 'state'],
    'additionalProperties': False,
    'properties': {
        'header': CommonHeader,
        'task_id': 'number',
        'state': {
            'type': 'string',
            'enum': TaskState
            }
        }
    }
