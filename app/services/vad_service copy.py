import torch, torchaudio
import numpy as np
import io
from io import BytesIO
import soundfile as sf
from ten_vad import TenVad

import requests

SAMPLING_RATE = 16000
WINDOW_SIZE = 512
vad = TenVad(hop_size=256, threshold=0.5)

class SpeechDetector:
    def __init__(self, threshold=0.5):
        self.threshold = threshold
        self.audio_buffer = []
        self.in_speech = False

    @staticmethod
    def bytes_to_tensor(audio_bytes, dtype=np.int16):
        audio_np = np.frombuffer(audio_bytes, dtype=dtype).astype(np.float32) / 32768.0
        return torch.from_numpy(audio_np)

    def process_chunk(self, data):

        waveform, sample_rate = torchaudio.load(data)

        # Resample if needed
        if sample_rate != 16000:
            resampler = torchaudio.transforms.Resample(orig_freq=sample_rate, new_freq=16000)
            waveform = resampler(waveform)

        # Convert to numpy PCM16
        audio_np = (waveform[0].numpy() * 32768).astype(np.int16)

        hop_size = 256
        for i in range(0, len(audio_np) - hop_size, hop_size):
            frame = audio_np[i:i+hop_size]
            speech_probs, flag = vad.process(frame)
            is_speech = (speech_probs >= self.threshold)
            # print("Checking vad: ", speech_probs, is_speech, flag)

            if is_speech:
                if not self.in_speech:
                    self.in_speech = True
                self.audio_buffer.append(torch.from_numpy(frame.astype(np.float32) / 32768.0))
            else:
                if self.in_speech:
                    full_audio = torch.cat(self.audio_buffer)
                    self.audio_buffer = []
                    self.in_speech = False
                    try:
                        self.vad.reset()
                    except AttributeError:
                        pass
                    return is_speech
        return None
