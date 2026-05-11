from common.rpc_json_schema.CommonHeader import CommonHeader


WifiSecurity = {
    'type': 'string',
    'enum': ['WifiSecurity_Undefined', 'WifiSecurity_None', 'WifiSecurity_WEP',
             'WifiSecurity_WPA', 'WifiSecurity_WPA2', 'WifiSecurity_WPA_WPA2']
}

WifiConnectState = {
    'type': 'string',
    'enum': ['WifiConnectState_Undefined', 'WifiConnectState_Disconnected', 'WifiConnectState_Connected',
             'WifiConnectState_Closed', 'WifiConnectState_Connecting']
}

WifiInfo = {
    'type': 'object',
    'required': ['ssid', 'pwd', 'signal_strength', 'is_connected', 'is_hidden', 'security', 'connect_state'],
    "additionalProperties": False,
    'properties': {
        'ssid': {'type': 'string'},
        'pwd': {'type': 'string'},
        'signal_strength': {'type': 'integer'},
        'is_connected': {'type': 'bool'},
        'is_hidden': {'type': 'bool'},
        'security': WifiSecurity,
        'connect_state': WifiConnectState
    }
}

SystemWifiControlResponseData = {
    'type': 'object',
    "required": ['wifi_list'],
    "additionalProperties": False,
    "properties": {
        'wifi_list': {
            'type': 'array',
            'items': WifiInfo
        }
    }
}



SystemWifiControlResponse = {
    'type': 'object',
    "required": ['header', 'data'],
    "additionalProperties": False,
    "properties": {
        'header': CommonHeader,
        'data': SystemWifiControlResponseData
    }
}