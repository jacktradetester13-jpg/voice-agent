from typing import TypedDict
from fastapi import WebSocket

class VoiceAgentState(TypedDict):
    audio_buffer: bytearray
    webm_buffer: bytearray
    is_speaking: bool
    utterance_ended: bool
    transcription: str
    agent_response: str
    agent_audio: bytes
    websocket: WebSocket
    new_audio_chunk: bytes
    last_chunk_time: float
    timeout_triggered: bool
    audio_data: bytes
    audio_file: any