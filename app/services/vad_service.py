from typing import List, Tuple
import numpy as np
from torch.hub import load as torch_hub_load

SAMPLE_RATE = 16000
FRAME_MS = 32 # frame size in milliseconds
FRAME_SAMPLES = int(SAMPLE_RATE * FRAME_MS / 1000) # No. of samples in each frame
THRESHOLD = 0.60
MIN_SILENCE_MS = 100
SPEECH_PAD_MS = 120
MAX_SPEECH_MS = 4000

class SpeechDetector:
    """
    Feed successive PCM frames (16 kHz, int16 mono).
    """

    def __init__(self):
        vad_model, vad_utils = torch_hub_load("snakers4/silero-vad", "silero_vad")
        (_, _, _, VADIterator, _) = vad_utils

        self.vad = VADIterator(
            vad_model,
            sampling_rate=SAMPLE_RATE,
            threshold=THRESHOLD,
            min_silence_duration_ms=MIN_SILENCE_MS,
            speech_pad_ms=SPEECH_PAD_MS,
        )

        self.buffer = bytearray()
        self.audio_accum: List[float] = []
        self.speech_ms = 0
        self.speech_started = False

    def _flush(self) -> List[bytes]:
        if not self.buffer:
            return []
        pcm_data = self.buffer.copy()
        self.buffer.clear()
        self.audio_accum.clear()
        self.speech_ms = 0
        self.vad.reset_states()
        return [pcm_data]

    def feed(self, frame_bytes: bytes) -> Tuple[List[bytes], List[np.ndarray], bool]:
        vad_outputs: List[bytes] = []
        vad_chunks: List[np.ndarray] = []
        new_speech_started = False

        if len(frame_bytes) % 2 != 0:
            frame_bytes = frame_bytes[:-1]

        pcm_f32 = np.frombuffer(frame_bytes, dtype=np.int16).astype("float32") / 32768

        consumed = 0
        while len(pcm_f32) - consumed >= FRAME_SAMPLES:
            frame_f32 = pcm_f32[consumed:consumed + FRAME_SAMPLES]
            frame_pcm = frame_bytes[consumed * 2:(consumed + FRAME_SAMPLES) * 2]
            consumed += FRAME_SAMPLES

            voice_event = self.vad(frame_f32, return_seconds=False)
            # print("frame max amplitude:", np.max(np.abs(frame_f32)))
            # print("voice: ", voice_event)

            if voice_event and voice_event.get("start"):
                if not self.speech_started:
                    new_speech_started = True
                self.speech_started = True

            if self.speech_started:
                self.audio_accum.extend(frame_f32)
                vad_chunks.append(np.copy(frame_f32))
                self.buffer.extend(frame_pcm)
                self.speech_ms += FRAME_MS

                if voice_event and voice_event.get("end"):
                    vad_outputs.extend(self._flush())
                    self.speech_started = False
                elif self.speech_ms >= MAX_SPEECH_MS:
                    vad_outputs.extend(self._flush())

        return vad_outputs, vad_chunks, new_speech_started