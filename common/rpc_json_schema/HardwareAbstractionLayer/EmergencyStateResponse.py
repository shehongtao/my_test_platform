from common.rpc_json_schema.CommonHeader import CommonHeader


EmergencyState = {
    'type': 'object',
    'required': ['active', 'reason', 'left_front_sensor_alarm', 'right_front_sensor_alarm', 'left_sensor_alarm', 'right_sensor_alarm',
                 'left_back_sensor_alarm', 'right_back_sensor_alarm', 'lift_upper_limit_alarm', 'lift_lower_limit_alarm',
                 'tray_limit_alarm', 'front_left_tof_alarm', 'front_right_tof_alarm', 'right_front_tof_alarm',
                 'right_back_tof_alarm', 'back_tof_alarm', 'left_back_tof_alarm', 'left_front_tof_alarm', 'wired_emergency_stop',
                 'wireless_emergency_stop', 'software_emergency_stop'],
    "additionalProperties": False,
    'properties': {
        'active': {'type': 'bool'},
        'reason': {
            'type': 'string',
            'enum': ['Reason_UNDEFINED', 'Reason_ESTOP', 'Reason_WIRELESS_ESTOP', 'Reason_LEFT_FRONT_SENSOR_ALARM',
                     'Reason_RIGHT_FRONT_SENSOR_ALARM', 'Reason_LEFT_SENSOR_ALARM', 'Reason_RIGHT_SENSOR_ALARM',
                     'Reason_LEFT_BACK_SENSOR_ALARM', 'Reason_RIGHT_BACK_SENSOR_ALARM', 'Reason_LIFT_UPPER_LIMIT_ALARM',
                     'Reason_LIFT_LOWER_LIMIT_ALARM', 'Reason_TRAY_LIMIT_ALARM', 'Reason_FRONT_LEFT_TOF_ALARM', 'Reason_FRONT_RIGHT_TOF_ALARM',
                     'Reason_RIGHT_FRONT_TOF_ALARM', 'Reason_RIGHT_BACK_TOF_ALARM', 'Reason_BACK_TOF_ALARM', 'Reason_LEFT_BACK_TOF_ALARM',
                     'Reason_LEFT_FRONT_TOF_ALARM', 'Reason_SOFTWARE_ESTOP', 'Reason_UNKNOWN']
        },
        'left_front_sensor_alarm': {'type': 'bool'},
        'right_front_sensor_alarm': {'type': 'bool'},
        'left_sensor_alarm': {'type': 'bool'},
        'right_sensor_alarm': {'type': 'bool'},
        'left_back_sensor_alarm': {'type': 'bool'},
        'right_back_sensor_alarm': {'type': 'bool'},
        'lift_upper_limit_alarm': {'type': 'bool'},
        'lift_lower_limit_alarm': {'type': 'bool'},
        'tray_limit_alarm': {'type': 'bool'},
        'front_left_tof_alarm': {'type': 'bool'},
        'front_right_tof_alarm': {'type': 'bool'},
        'right_front_tof_alarm': {'type': 'bool'},
        'right_back_tof_alarm': {'type': 'bool'},
        'back_tof_alarm': {'type': 'bool'},
        'left_back_tof_alarm': {'type': 'bool'},
        'left_front_tof_alarm': {'type': 'bool'},
        'wired_emergency_stop': {'type': 'bool'},
        'wireless_emergency_stop': {'type': 'bool'},
        'software_emergency_stop': {'type': 'bool'}
    }
}


EmergencyStateResponse = {
    'type': 'object',
    "required": ["header", "data"],
    "additionalProperties": False,
    "properties": {
        'header': CommonHeader,
        'data': EmergencyState
    }
}