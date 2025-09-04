import asyncio, json
from fastapi import APIRouter, WebSocket
from starlette.websockets import WebSocketState
from app.services import agents_service, SpeechDetector
from app.services.ai_services.agents.conversational_agent import ConversationalAgent

router = APIRouter()

# Audio format: raw 16-bit PCM
@router.websocket("/ws/audio")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    audio_buffer = bytearray()
    detect_speech = SpeechDetector()
    conv_agent = ConversationalAgent()
    pending_tasks = []
    try:
        while True:
            data = await websocket.receive()
            if data.get("text"):
                message = json.loads(data["text"])
                if message.get("type") == "ping":
                    print("Received ping, keeping connection alive")
                    continue
                elif message.get("type") == "stop":
                    print("Received stop signal")
                    break
            elif data.get("bytes"):
                audio_buffer.extend(data["bytes"])
                vad_outputs, new_speech_started = await agents_service.process_audio_buffer(audio_buffer, detect_speech)
                if new_speech_started:
                    await websocket.send_text(json.dumps({"type": "stop_playback"}))
                if vad_outputs:
                    for pcm_data in vad_outputs:
                        task = asyncio.create_task(conv_agent.handle_utterance(pcm_data, websocket))
                        pending_tasks.append(task)
                        task.add_done_callback(pending_tasks.remove)
    except Exception as e:
        print(f"WebSocket closed: {e}")
    finally:
        await asyncio.gather(*pending_tasks, return_exceptions=True)
        if websocket.client_state == WebSocketState.CONNECTED:
            await websocket.send_text(json.dumps({"type": "done"}))
            await websocket.close()