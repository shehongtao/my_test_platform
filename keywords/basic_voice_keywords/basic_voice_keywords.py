import asyncio
import websockets
import json
import base64
import time
from datetime import datetime

AUDIO_CHUNK_SIZE = 1024
CHUNK_INTERVAL_MS = 40 / 1000  # Convert milliseconds to seconds
client_vad = True


async def send_initial_message(websocket, client_vad, device_sn, event_id):
    message = {
        "event_id": event_id,
        "type": "session.update",
        "session": {
            "modalities": ["text", "audio"],
            "input_audio_format": "pcm16",
            "input_audio_transcription": {
                "language": "zh"
            },
            "ext": {
                "device": {
                    "sn": device_sn,
                    "model": "A2_T3D1_FLAGSHIP",
                    "persona": "default",
                    "version": "0.8.0",
                    "app_id": "pipeline_develop",
                    "pid": "",
                    "location": "",
                    "timezone": ""
                }
            }
        }
    }
    if not client_vad:
        message["session"]["turn_detection"] = {
            "type": "server_vad",
            "create_response": True
        }

    json_str = json.dumps(message, indent=4)
    # print(f"===========>> 发送初始化消息: {json_str}")
    try:
        await asyncio.wait_for(websocket.send(json.dumps(message)), timeout=20)
    except asyncio.TimeoutError:
        print("Timeout error while sending initial message.")
        return False
    return True


async def send_start_message(websocket, event_id):
    message = {
        "event_id": event_id,
        "type": "input_audio_buffer.start",
        "wakeup": {
            "type": "wuw",
            "text": "远征远征",
            "doa": 0
        }
    }
    json_str = json.dumps(message, indent=4)
    # print(f"========>> Sending start message: {json_str}")
    try:
        await asyncio.wait_for(websocket.send(json.dumps(message)), timeout=20)
    except asyncio.TimeoutError:
        print("Timeout error while sending start message.")
        return False
    return True

async def send_audio_data(websocket, target_file, event_id):
    """
    发送音频数据到 WebSocket。
    :param websocket: WebSocket 连接对象
    :param target_file: PCM 文件路径
    :param event_id: 当前会话的事件 ID
    """
    try:
        with open(target_file, 'rb') as pcm_file:
            pcm_data = pcm_file.read()

        # 动态计算每个音频块的实际时长（秒）
        sample_rate = 16000  # 假设采样率为 16kHz
        sample_width = 2  # 假设采样宽度为 2 字节（16 位）
        channels = 1  # 假设单声道
        bytes_per_second = sample_rate * sample_width * channels
        chunk_duration = AUDIO_CHUNK_SIZE / bytes_per_second  # 每个 chunk 的实际时长

        for offset in range(0, len(pcm_data), AUDIO_CHUNK_SIZE):
            chunk = pcm_data[offset:offset + AUDIO_CHUNK_SIZE]
            message = {
                "event_id": event_id,
                "type": "input_audio_buffer.append",
                "audio": base64.b64encode(chunk).decode('utf-8'),
                "client_timestamp": int(datetime.now().timestamp() * 1000)
            }
            json_str = json.dumps(message)
            # print(f"========>> Sending event_id: {event_id}")
            # print(f"========>> Sending audio data packet (text.size): {len(json_str)}")
            try:
                await asyncio.wait_for(websocket.send(json.dumps(message)), timeout=20)
            except asyncio.TimeoutError:
                print("Timeout error while sending audio data.")
                return False

            # 等待音频块的实际时长
            await asyncio.sleep(chunk_duration)

        return True
    except Exception as e:
        print("Error sending audio data: %s", e)
        return False

async def send_commit_message(websocket, event_id):
    message = {
        "event_id": event_id,
        "type": "input_audio_buffer.commit"
    }
    json_str = json.dumps(message, indent=4)
    # print(f"=========>> Sending commit message: {json_str}")
    try:
        await asyncio.wait_for(websocket.send(json.dumps(message)), timeout=20)
    except asyncio.TimeoutError:
        print("Timeout error while sending commit message.")
        return False
    return True

async def receive_messages(websocket):
    messages = {"recv_msg": "", "sr_msg": "","action_type": "", "action_value": ""}
    need_times = {"start_time": 0, "upload_time": 0, "asr_time": 0, "resp_time": 0}
    first_delta = True
    elapsed_delta_time = 0
    elapsed_asr_time = 0
    need_times['start_time'] = time.time()
    try:
        async for message in websocket:
            json_message = json.loads(message)
            print(f"<<======== message: {message}")
            if "input_audio_buffer_committed" in str(message):
                need_times['upload_time'] = time.time()  # 记录发送音频数据的时间
            if "conversation.item.input_audio_transcription.completed" in str(message):
                need_times['asr_time'] = time.time()  # 记录发送音频数据的时间
                transcript = json_message.get("transcript")
                elapsed_asr_time = (need_times['upload_time'] - need_times['start_time']) * 1000  # Convert to milliseconds
                messages['sr_msg'] = transcript
                print(f"<<======== transcript: {transcript}")
                print(f"<<======== elapsed_asr_time: {elapsed_asr_time}")
            if json_message.get("type") == 'response.action':
                print(f"<<======== action: {json_message.get('action')}")
                messages['action_type'] = json_message.get("action")
                messages['action_value'] = json_message.get("action")
            if json_message.get("type") == "response.done":
                status = json_message.get('response')['status']
                print(f"<<======== Received message (other): {json_message}")
                if json_message.get('response')['status'] == 'discard':
                    websocket.close()
                    break
                websocket.close()
                break
            if json_message.get('type') == "response.text.delta" and need_times['resp_time'] == 0:
                need_times['resp_time'] = time.time()
            if json_message.get("type") == "response.text.done":
                print(f"<<======== Received message (other): {json_message}")
                if need_times['resp_time'] == 0:
                    need_times['resp_time'] = time.time()
                if 'text' in json_message.keys():
                    messages['recv_msg'] = json_message.get("text")
                    websocket.close()
                    break
                else:
                    messages['recv_msg'] = ''
                    websocket.close()
                    break
    except websockets.exceptions.ConnectionClosedError as s_e:
        print(s_e)
        print(messages)
        return messages, need_times
    except Exception as e:
        print(e.__class__.__name__)
        print(type(e))
    return messages, need_times

async def start_event(ws_url, pcm_file_path, device_sn, event_id):

    async with websockets.connect(ws_url) as wb_client:
        if not await send_initial_message(wb_client, True, device_sn, event_id):
            return []
        await asyncio.sleep(CHUNK_INTERVAL_MS)

        if not await send_start_message(wb_client, event_id):
            return []
        await  asyncio.sleep(CHUNK_INTERVAL_MS)

        wb_client.start_time = datetime.now().timestamp()

        if not await send_audio_data(wb_client, pcm_file_path, event_id):
            return []

        if not await send_commit_message(wb_client, event_id):
            return []

        start_time = time.time()
        messages, need_times = await receive_messages(wb_client)
        end_time = time.time()
        print(f"duration: {end_time - start_time}")
        return messages, need_times



