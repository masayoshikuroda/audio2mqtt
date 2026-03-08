import socket
import numpy as np
import threading
import pyaudio

from soundbuffer import SoundBuffer

class UdpSoundSource:
    def __init__(self, port: int, sample_rate: int, buffer_size: int):
        self.port = port
        self.buffer = SoundBuffer(buffer_size)
        self.chunk = 4096
        self.timeout = 0.5
        
        self._stop_event = threading.Event()
        self._thread = None
        self._sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self._sock.bind(("0.0.0.0", self.port))

    def __enter__(self):
        self.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.stop()

    def _run(self):
        while not self._stop_event.is_set():
            try:
                self._sock.settimeout(self.timeout)
                data, _ = self._sock.recvfrom(self.chunk)
                self.buffer.add_pcm16(data)
            except socket.timeout:
                continue
            except Exception as e:
                if not self._stop_event.is_set():
                    print(f"Error: {e}")

    def start(self):
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()
        print(f"Start capture on port {self.port}")

    def stop(self):
        self._stop_event.set()
        if self._thread:
            self._thread.join()
            print(f"Stop capture")
        if self._sock:
            self._sock.close()
            self._sock = None

    def peek(self, len: int):
        return self.buffer.peek(len)
    
    def get(self, len: int):
        return self.buffer.get(len)
    
if __name__ == "__main__":
    p = pyaudio.PyAudio()
    stream = p.open(format=pyaudio.paFloat32, channels=1, rate=16000, output=True)

    with UdpSoundSource(18511, 16000) as source:
        while True:
            data = source.get(4096)
            if data is None:
                continue
            stream.write(data.tobytes())
            

