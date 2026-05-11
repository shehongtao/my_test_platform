from common.rpc_json_schema.CommonHeader import CommonHeader

Version = {
    'type': 'object',
    "required": ['hardware_major', 'hardware_minor', 'hardware_revision', 'software_major', 'software_minor', 'software_revision'],
    "additionalProperties": False,
    "properties": {
        'hardware_major': {'type': 'integer'},
        'hardware_minor': {'type': 'integer'},
        'hardware_revision': {'type': 'integer'},
        'software_major': {'type': 'integer'},
        'software_minor': {'type': 'integer'},
        'software_revision': {'type': 'integer'}
    }
}

BmsState = {
    'type': 'object',
    "required": ["ver", "voltage", "current", "power", "temperature", "capacity", "charge", "power_supply_health",
                 "power_supply_status", "cycles_num", "cycles_capacity", "abnormal_state"],
    "additionalProperties": False,
    "properties": {
        'ver': Version,
        'voltage': {'type': 'number'},
        'current': {'type': 'number'},
        'power': {'type': 'number'},
        'temperature': {'type': 'number'},
        'capacity': {'type': 'number'},
        'charge': {'type': 'number'},
        'power_supply_health': {},  # 电池健康状态（暂时不开放）
        'power_supply_status': {},  # 充电状态 - error
        'cycles_num': {'type': 'integer'},
        'cycles_capacity': {'type': 'number'},
        'abnormal_state': {}  # 异常状态 - error
    }
}

BmsStateResponse = {
    'type': 'object',
    "required": ["header", "data"],
    "additionalProperties": False,
    "properties": {
        'header': CommonHeader,
        'data': BmsState
    }
}