import numpy as np
import threading
import pyaudio

from soundbuffer import SoundBuffer

class LocalSoundSource:
    def __init__(self, sample_rate: int, buffer_size: int):
        self.sample_rate = sample_rate
        self.buffer = SoundBuffer(buffer_size)
        self.chunk = 4096

        self._p = pyaudio.PyAudio()
        self._stop_event = threading.Event()
        self._thread = None
        self._stream = self._p.open(format=pyaudio.paInt16,
                    channels=1,
                    rate=self.sample_rate,
                    input=True,
                    frames_per_buffer=self.sample_rate)

    def __enter__(self):
        self.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.stop()

    def _run(self):
        while not self._stop_event.is_set():
            try:
                data = self._stream.read(self.chunk, exception_on_overflow=False)
                self.buffer.add_pcm16(data)
            except Exception as e:
                if not self._stop_event.is_set():
                    print(f"Error: {e}")

    def start(self):
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()
        print(f"Start capture on local microphone")

    def stop(self):
        self._stop_event.set()
        if self._thread:
            self._thread.join()
            print(f"Stop capture")
        if self._stream:
            self._stream.close()
            self._stream = None
        if self._p:
            self._p.terminate()
            self._p = None

    def peek(self, len: int):
        return self.buffer.peek(len)
    
    def get(self, len: int):
        return self.buffer.get(len)
