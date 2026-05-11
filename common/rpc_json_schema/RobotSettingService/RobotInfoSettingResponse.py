from common.rpc_json_schema.CommonHeader import CommonHeader


RobotInfoSettingResponseData = {
    # 设置机器人信息 RPC响应数据
    #
    # 本类型无字段
}

RobotInfoSettingResponse = {
    'type': 'object',
    "required": ['header', 'data'],
    "additionalProperties": False,
    "properties": {
        'header': CommonHeader,
        'data': RobotInfoSettingResponseData
    }
}