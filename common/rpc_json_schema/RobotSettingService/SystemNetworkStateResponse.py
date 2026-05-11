from common.rpc_json_schema.CommonHeader import CommonHeader


NetInterfaceState = {
    'type': 'object',
    "required": ['is_open', 'name', 'ipv4', 'mac'],
    "additionalProperties": False,
    "properties": {
        'is_open': {'type': 'bool'},
        'name': {'type': 'string'},
        'ipv4': {'type': 'string'},
        'mac': {'type': 'string'}
    }
}

SystemNetworkStateResponse = {
    'type': 'object',
    "required": ['header', 'interface_list'],
    "additionalProperties": False,
    "properties": {
        'header': CommonHeader,
        'interface_list': {
            'type': 'array',
            'items': NetInterfaceState
        }
    }
}