from common.rpc_json_schema.CommonHeader import CommonHeader
from common.rpc_json_schema.HealthDiagnosis.GetAlertListResponse import Alert


TotalAlertListResponse = {
    'type': 'object',
    "required": ['header', 'data'],
    "additionalProperties": False,
    "properties": {
        'header': CommonHeader,
        'data': {
            'type': 'array',
            'items': Alert
        }
    }
}