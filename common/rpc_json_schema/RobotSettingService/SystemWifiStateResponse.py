from common.rpc_json_schema.CommonHeader import CommonHeader
from common.rpc_json_schema.RobotSettingService.SystemWfifControlResponse import WifiInfo


SystemWifiStateResponse = {
    'type': 'object',
    'required': ['header', 'wifi_info', 'msg'],
    "additionalProperties": False,
    "properties": {
        'header': CommonHeader,
        'wifi_info': WifiInfo,
        'msg': {
            'type': 'string'
        }
    }
}