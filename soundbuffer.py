import numpy as np
import threading

class SoundBuffer:
    def __init__(self, max_samples=16000 * 10):
        self._buffer = np.array([], dtype=np.float32)
        self._max_samples = max_samples
        self._lock = threading.Lock()
        
    def add_pcm16(self, data: bytes):
        audio_float = np.frombuffer(data, dtype=np.int16).astype(np.float32) / 32768.0
        
        with self._lock:
            self._buffer = np.concatenate([self._buffer, audio_float])
            
            # 上限を超えていたら古いデータを捨てる
            if len(self._buffer) > self._max_samples:
                excess = len(self._buffer) - self._max_samples
                self._buffer = self._buffer[excess:]
        
    def peek(self, num_samples: int):
        with self._lock:
            if len(self._buffer) < num_samples:
                return None
            return self._buffer[:num_samples].copy()

    def get(self, num_samples: int):
        with self._lock:
            if len(self._buffer) < num_samples:
                return None
            
            chunk = self._buffer[:num_samples].copy()
            self._buffer = self._buffer[num_samples:]
            return chunk

    def __len__(self):
        with self._lock:
            return len(self._buffer)