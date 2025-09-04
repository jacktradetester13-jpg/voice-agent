import asyncio
import io
import time
import wave
from fastapi import WebSocket
from starlette.websockets import WebSocketState
from openai import AsyncOpenAI
import numpy as np
from asyncio import Semaphore

class ConversationalAgent:
    def __init__(self):
        self.client = AsyncOpenAI()
        self.min_samples = int(16000 * 0.05)
        self.tts_semaphore = Semaphore(3)

    async def handle_utterance(self, pcm_data, websocket):
        print(f"Received PCM chunk, size={len(pcm_data)} bytes, time={time.time()}")
        start = time.time()
        try:
            samples = len(pcm_data) // 2
            if samples < self.min_samples:
                print(f"Short utterance, samples={samples}/{self.min_samples}, skipping")
                return

            wav_buffer = io.BytesIO()
            with wave.open(wav_buffer, 'wb') as wav_file:
                wav_file.setnchannels(1)
                wav_file.setsampwidth(2)
                wav_file.setframerate(16000)
                wav_file.writeframes(pcm_data)
            wav_buffer.seek(0)
            wav_buffer.name = "audio.wav"
            transcription = await self.client.audio.transcriptions.create(
                model="gpt-4o-mini-transcribe",
                file=wav_buffer,
                response_format="text",
                language="en"
            )
            print(f"Transcription: {transcription}, took {time.time() - start:.3f}s")

            if not transcription.strip():
                print("Empty transcription, skipping response generation")
                return

            if websocket.client_state == WebSocketState.CONNECTED:
                await self.generate_response(transcription, websocket)
            else:
                print("WebSocket closed, skipping response generation")

        except Exception as e:
            print(f"Error in handle_utterance: {e}")
            if websocket.client_state == WebSocketState.CONNECTED:
                await websocket.send_json({"type": "error", "message": str(e)})

    async def generate_response(self, text, websocket):
        print("Generating response")
        start = time.time()
        partial_response = ""
        chunk_id = 0
        stream = await self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": text}],
            stream=True
        )
        
        async for chunk in stream:
            if chunk.choices:
                delta = chunk.choices[0].delta
                if delta.content is not None and delta.content:
                    partial_response += delta.content
                    if len(partial_response) >= 10 or (partial_response and partial_response[-1] in '.!?'):
                        if websocket.client_state == WebSocketState.CONNECTED:
                            print(f"Streaming partial response: '{partial_response}', time={time.time()}")
                            await self.start_tts(partial_response.strip(), websocket, chunk_id)
                            chunk_id += 1
                            partial_response = ""
                        else:
                            print(f"WebSocket closed, skipping TTS for partial response: '{partial_response}'")
                            break
        if partial_response and len(partial_response) >= 5 and websocket.client_state == WebSocketState.CONNECTED:
            print(f"Streaming final response chunk: '{partial_response}', time={time.time()}")
            await self.start_tts(partial_response.strip(), websocket, chunk_id)
        else:
            print(f"No final response text, too short, or WebSocket closed, skipping TTS")
        print(f"LLM response completed, took {time.time() - start:.3f}s")

    async def start_tts(self, text, websocket, chunk_id, max_retries=1):
        # if len(text.strip()) < 3:
        #     print(f"Skipping TTS for short input: '{text}' (chunk_id={chunk_id})")
        #     return
        async with self.tts_semaphore:
            print(f"Start TTS: {time.time()}, input_text='{text}', chunk_id={chunk_id}")
            for attempt in range(max_retries + 1):
                try:
                    async with self.client.audio.speech.with_streaming_response.create(
                        model="tts-1-hd",
                        voice="shimmer",
                        input=text,
                        response_format="pcm",
                        speed=1.0,
                    ) as response:
                        pcm_buffer = io.BytesIO()
                        batch_buffer = bytearray()
                        batch_size = 1920
                        chunk_count = 0
                        samples_accumulated = 0
                        samples_per_chunk = int(24000 * 0.01)

                        async for pcm_chunk in response.iter_bytes(chunk_size=1024):
                            # if not pcm_chunk or len(pcm_chunk) < 4:
                            #     print(f"Skipping PCM chunk {chunk_count} (chunk_id={chunk_id}): Invalid size {len(pcm_chunk)}")
                            #     continue
                            # if len(pcm_chunk) > 10000:
                            #     print(f"Skipping oversized PCM chunk {chunk_count} (chunk_id={chunk_id}): Size {len(pcm_chunk)}")
                            #     continue
                            if websocket.client_state != WebSocketState.CONNECTED:
                                print(f"Skipping PCM chunk {chunk_count} (chunk_id={chunk_id}): WebSocket closed")
                                break

                            pcm_buffer.write(pcm_chunk)
                            samples_accumulated += len(pcm_chunk) // 2

                            while samples_accumulated >= samples_per_chunk:
                                pcm_buffer.seek(0)
                                pcm_data = pcm_buffer.read(samples_per_chunk * 2)
                                try:
                                    pcm_data_np = np.frombuffer(pcm_data, dtype=np.int16).astype(np.float32) / 32768.0
                                    max_amplitude = np.max(np.abs(pcm_data_np))
                                    if max_amplitude < 0.001:
                                        print(f"Skipping PCM chunk {chunk_count} (chunk_id={chunk_id}): Near-silent (max_amplitude={max_amplitude})")
                                        pcm_buffer.seek(samples_per_chunk * 2)
                                        pcm_buffer = io.BytesIO(pcm_buffer.read())
                                        samples_accumulated -= samples_per_chunk
                                        chunk_count += 1
                                        continue
                                    pcm_chunk_out = pcm_data
                                    if pcm_chunk_out and len(pcm_chunk_out) >= 480:
                                        batch_buffer.extend(pcm_chunk_out)
                                        if len(batch_buffer) >= batch_size:
                                            if websocket.client_state == WebSocketState.CONNECTED:
                                                await websocket.send_bytes(batch_buffer)
                                                print(f"Sent batched PCM chunks (chunk_id={chunk_id}), size={len(batch_buffer)} bytes, time={time.time()}")
                                            batch_buffer = bytearray()
                                        pcm_buffer.seek(samples_per_chunk * 2)
                                        pcm_buffer = io.BytesIO(pcm_buffer.read())
                                        samples_accumulated -= samples_per_chunk
                                        chunk_count += 1
                                    else:
                                        print(f"Invalid PCM data for chunk {chunk_count} (chunk_id={chunk_id}), size={len(pcm_chunk_out)}")
                                        pcm_buffer.seek(samples_per_chunk * 2)
                                        pcm_buffer = io.BytesIO(pcm_buffer.read())
                                        samples_accumulated -= samples_per_chunk
                                        chunk_count += 1
                                except Exception as e:
                                    print(f"Error processing PCM chunk {chunk_count} (chunk_id={chunk_id}): {e}")
                                    pcm_buffer.seek(samples_per_chunk * 2)
                                    pcm_buffer = io.BytesIO(pcm_buffer.read())
                                    samples_accumulated -= samples_per_chunk
                                    chunk_count += 1

                        if samples_accumulated > 0 and websocket.client_state == WebSocketState.CONNECTED:
                            pcm_buffer.seek(0)
                            pcm_data = pcm_buffer.read()
                            if len(pcm_data) == 0:
                                print(f"Skipping final PCM chunk {chunk_count} (chunk_id={chunk_id}): Empty buffer")
                            else:
                                try:
                                    pcm_data_np = np.frombuffer(pcm_data, dtype=np.int16).astype(np.float32) / 32768.0
                                    max_amplitude = np.max(np.abs(pcm_data_np))
                                    if max_amplitude < 0.001:
                                        print(f"Skipping final PCM chunk {chunk_count} (chunk_id={chunk_id}): Near-silent (max_amplitude={max_amplitude})")
                                    else:
                                        pcm_chunk_out = pcm_data
                                        if pcm_chunk_out and len(pcm_chunk_out) % 2 == 0:
                                            batch_buffer.extend(pcm_chunk_out)
                                            if len(batch_buffer) > 0:
                                                await websocket.send_bytes(batch_buffer)
                                                print(f"Sent final batched PCM chunks (chunk_id={chunk_id}), size={len(batch_buffer)} bytes, time={time.time()}")
                                except Exception as e:
                                    print(f"Error processing final PCM chunk (chunk_id={chunk_id}): {e}")
                        return
                except Exception as e:
                    print(f"TTS error on attempt {attempt + 1} (chunk_id={chunk_id}): {e}")
                    if attempt < max_retries:
                        print(f"Retrying TTS (attempt {attempt + 2}/{max_retries + 1}, chunk_id={chunk_id})")
                        await asyncio.sleep(0.02)
                    else:
                        print(f"TTS failed after all retries (chunk_id={chunk_id})")
