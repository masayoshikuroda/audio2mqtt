# sound2mqtt

マイクから音を検出して、MQTTサーバに情報をpublishする。

## 設計

- 開発言語: python3
- 音声の取得: socket
- 音検出: mediapipe
- MQTT通信: paho

## シーケンス

1. マイクから送信されるUDPパケットを受信
2. MediaPipeを利用してストリーム中の音を検出
3. 検出結果 (スコア)をMQTTに通知

## モデル

YAMNet model, which is designed to classify audio in 0.975 second segments:
https://storage.googleapis.com/mediapipe-models/audio_classifier/yamnet/float32/1/yamnet.tflite

## マイク

PCM16データをUDPで送信するマイクをサポートしています。
esphomeのマイクからの音のUDP送信を想定しています。

## 受信確認

**ffplay**

```sh
$ ffplay -fflags nobuffer -flags low_delay -f s16le -ar 48000 -ch_layout mono -probesize 32 -analyzeduration 0 udp://0.0.0.0:1234
```

**mpv**

```sh
$ mpv udp://0.0.0.0:1234 -v --demuxer=rawaudio --demuxer-rawaudio-channels=1 --demuxer-rawaudio-rate=48000 --demuxer-rawaudio-format=s16le --untimed --cache=no
```

## 参考

Is there a way to stream audio from one ESPHome to another?
https://community.home-assistant.io/t/is-there-a-way-to-stream-audio-from-one-esphome-to-another/581786/27