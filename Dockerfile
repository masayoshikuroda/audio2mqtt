FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:0.9.2 /uv /usr/local/bin/uv

RUN apt-get update && apt-get install -y --no-install-recommends \
libportaudio2 \
    libgl1 \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender1 \
    && rm -rf /var/lib/apt/lists/*

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    portaudio19-dev \
    gcc \
    && rm -rf /var/lib/apt/lists/*

RUN mkdir /opt/audio2mqtt
WORKDIR /opt/audio2mqtt
COPY pyproject.toml .
COPY uv.lock .
COPY main.py .
COPY audiodetector.py .
COPY udpsoundsource.py .
COPY localsoundsource.py .
COPY soundbuffer.py .
COPY yamnet.tflite .

RUN uv sync --frozen --no-cache

CMD ["uv", "run", "main.py"]