from typing import Tuple

from openai import AsyncOpenAI, OpenAI
from .ai_services.workflow import Workflow, ConversationalAIWorkflow
from .vad_service import SpeechDetector
import time, io
import asyncio
from .vad_service import FRAME_SAMPLES
from fastapi import WebSocket
from starlette.websockets import WebSocketState
import ffmpeg

openai = AsyncOpenAI()
client = OpenAI()

def generate_content(prompt):
    initial_state = prompt["payload"]
    workflow_instance = Workflow()
    graph = workflow_instance.init_graph()
    result = graph.invoke(initial_state)
    return result

async def process_audio_buffer(audio_buffer: bytearray, detect_speech: SpeechDetector) -> Tuple[list[bytes], bool]:
    vad_outputs = []
    new_speech_started = False
    while len(audio_buffer) >= FRAME_SAMPLES * 2:
        frame_bytes = audio_buffer[:FRAME_SAMPLES * 2]
        audio_buffer[:] = audio_buffer[FRAME_SAMPLES * 2:]
        outputs, _, started = detect_speech.feed(frame_bytes)
        vad_outputs.extend(outputs)
        if started:
            new_speech_started = True
    return vad_outputs, new_speech_started

async def handle_utterance(pcm_data: bytes, websocket: WebSocket):
    workflow_instance = ConversationalAIWorkflow()
    graph = workflow_instance.init_graph()
    result = await graph.ainvoke({"audio_data": pcm_data})
    audio_reply = result.get("agent_response")
    if audio_reply and websocket.client_state == WebSocketState.CONNECTED:
        with client.audio.speech.with_streaming_response.create(
            model="gpt-4o-mini-tts",
            voice="coral",
            input=audio_reply,
            instructions="Speak in a professional and positive tone.",
            speed=1.0,
            response_format="wav"
        ) as response:
            wav_buffer = io.BytesIO()
            def iter_chunks():
                return [chunk for chunk in response.iter_bytes(chunk_size=2048)]
            
            chunks = await asyncio.to_thread(iter_chunks)
            for i, chunk in enumerate(chunks):
                if chunk:
                    wav_buffer.write(chunk)
                    print(f"Received WAV chunk {i}, size={len(chunk)} bytes, time={time.time()}")
            
            # Convert complete WAV to PCM
            wav_buffer.seek(0)
            try:
                # Use ffmpeg-python to convert WAV to 16kHz, mono, 16-bit PCM
                stream = ffmpeg.input('pipe:', format='wav').output(
                    'pipe:',
                    format='s16le',
                    ac=1,  # Mono
                    ar=16000,  # 16kHz
                ).run_async(pipe_stdin=True, pipe_stdout=True)
                pcm_data, _ = stream.communicate(input=wav_buffer.getvalue())
                
                # Split PCM data into chunks for streaming
                chunk_size = 4096  # ~128ms at 16kHz
                for i in range(0, len(pcm_data), chunk_size):
                    pcm_chunk = pcm_data[i:i + chunk_size]
                    if pcm_chunk and websocket.client_state == WebSocketState.CONNECTED:
                        async with asyncio.Lock():
                            await websocket.send_bytes(pcm_chunk)
                            print(f"Sent PCM chunk {i//chunk_size}, size={len(pcm_chunk)} bytes, time={time.time()}")
                    else:
                        print("Skipping PCM chunk: WebSocket closed or empty chunk")
                        break
            except Exception as e:
                print(f"Error converting WAV to PCM: {e}")
    else:
        print("Skipping send: WebSocket closed or no audio reply")

