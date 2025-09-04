from langgraph.graph import StateGraph, START, END
from ..state import VoiceAgentState
from langchain_core.messages import HumanMessage, AIMessage
from ..models import GetLLMModel
from elevenlabs.client import ElevenLabs
import os
import io
import wave
from openai import OpenAI
from langgraph.prebuilt import create_react_agent
from scipy.io import wavfile
import numpy as np
import time
import soundfile as sf
from pydub import AudioSegment
from openai import AsyncOpenAI

openai = AsyncOpenAI()
client = OpenAI()

elevenlabs = ElevenLabs(
    api_key=os.getenv("ELEVENLABS_API_KEY"),
)

class VoiceAgent:
    @staticmethod
    def raw_pcm_to_wav_bytesio(state: VoiceAgentState) -> VoiceAgentState:
        print("processing")
        wav_buffer = io.BytesIO()
        sample_rate = 16000
        sample_width = 2
        channels = 1
        with wave.open(wav_buffer, 'wb') as wav_file:
            wav_file.setnchannels(channels)
            wav_file.setsampwidth(sample_width)
            wav_file.setframerate(sample_rate)
            wav_file.writeframes(state["audio_data"])
        wav_buffer.seek(0)
        state["audio_data"] = wav_buffer
        return state
    
    @staticmethod
    async def listen(state: VoiceAgentState) -> VoiceAgentState:
        print("transcription")
        transcription = elevenlabs.speech_to_text.convert(
            file=state["audio_data"],
            model_id="scribe_v1",
            tag_audio_events=True,
            language_code="eng",
            diarize=True,
        )
        print(transcription.text)
        state["transcription"]=transcription.text
        return state

    @staticmethod
    async def process_audio(state: VoiceAgentState) -> VoiceAgentState:
        llm = GetLLMModel.get_llm_model("1001")
        agent = create_react_agent(
            model=llm,
            tools=[],
            state_modifier="Generate content based on the given user prompt"
        )
        state_msg = {"messages": [HumanMessage(content=state["transcription"])]}
        response = agent.invoke(state_msg)
        messages = response.get("messages")
        ai_messages = [message.content for message in messages if isinstance(message, AIMessage)]
        state["agent_response"] = ai_messages[-1]
        return state

    @staticmethod
    async def respond(state: VoiceAgentState) -> VoiceAgentState:
        print("Responding with input:", state["agent_response"])
        if not state["agent_response"]:
            print("Respond: Skipping due to no response")
            return state
        try:
            tts_response = client.audio.speech.create(
                model="tts-1",
                voice="alloy",
                input=state["agent_response"]
            )
            # Convert to raw 16-bit, 16kHz, mono PCM
            mp3_buffer = io.BytesIO(tts_response.content)
            audio = AudioSegment.from_mp3(mp3_buffer)
            pcm_buffer = io.BytesIO()
            audio.export(pcm_buffer, format="wav", parameters=["-ac", "1", "-ar", "16000", "-f", "s16le"])
            state["agent_audio"] = pcm_buffer.getvalue()
            print(f"Respond: PCM generated, audio_size={len(state['agent_audio'])} bytes, first_bytes={state['agent_audio'][:10].hex()}")
            # with open(f"tts_output_{int(time.time())}.bin", "wb") as f:
            #     f.write(state["agent_audio"])
        except Exception as e:
            print(f"Respond: TTS error: {e}")
            state["agent_audio"] = b""
        return state