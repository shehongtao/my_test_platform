TimeStamp = {
            "type": "object",
            "required": ["seconds", "nanos", "ms_since_epoch"],
            "properties": {
                "seconds": {
                    "type": "string",
                    "pattern": "^\\d+$",
                    "description": "秒级时间戳（字符串形式）"
                },
                "nanos": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 999999999,
                    "description": "纳秒部分（0-999,999,999）"
                },
                "ms_since_epoch": {
                    "type": "string",
                    "pattern": "^\\d+$",
                    "description": "毫秒时间戳（字符串形式）"
                }
            }
        }

CommonHeader = {
    "type": "object",
    "required": ["code", "msg", "timestamp"],
    "additionalProperties": False,
    "properties": {
        "code": {
            "type": "string",
            "pattern": "^\\d+$",
            "description": "状态码（数字字符串）"
        },
        "msg": {
            "type": "string",
            "description": "消息内容，成功时为空"
        },
        "timestamp": TimeStamp
    }
}