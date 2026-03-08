import os
import time
import logging

import platform
import random
from paho.mqtt import client as mqtt_client

from udpsoundsource import UdpSoundSource
from localsoundsource import LocalSoundSource
from audiodetector import AudioDetector

MQTT_BROKER     =       os.getenv("MQTT_BROKER",     'mqtt.local')
MQTT_PORT       =   int(os.getenv("MQTT_PORT",       '1883'))
MQTT_TOPIC      =       os.getenv('MQTT_TOPIC',      'audio2mqtt')
MQTT_DATA       =       os.getenv('MQTT_DATA',       '{"score": "$score", "name":"$name"}')
IP_MIC_PORT     =   int(os.getenv("IP_MIC_PORT",     '18511'))
IP_MIC_SPS      =   int(os.getenv("IP_MIC_SPS",      '16000'))
IP_MIC_BUFFER   = IP_MIC_SPS*10
DETECT_MODEL    =       os.getenv("DETECT_MODEL",    'classifier.tflite')
DETECT_LEVEL    = float(os.getenv("DETECT_LEVEL",    '0.5'))
DETECT_INTERVAL = float(os.getenv('DETECT_INTERVAL', '1.0'))
DETECT_AVERAGE  =   int(os.getenv("DETECT_AVERAGE",  '10'))

logging.basicConfig(level=logging.INFO, format='%(message)s')

def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("MQTT connected.")
    else:
        print(f"MQTT connect failed! reason_code: {reason_code}")

def on_disconnect(client, userdata, disconnect_flags, reason_code, properties):
    if reason_code == 0:
        print("MQTT disconnected.")
    else:
        print(f"MQTT disconnection failed! reason_code: {reason_code}")

client_id = 'AudioDatection-' + platform.node() + '-' + str(random.randint(0, 1000))
client = mqtt_client.Client(mqtt_client.CallbackAPIVersion.VERSION2, client_id)
client.on_connect = on_connect
client.on_disconnect = on_disconnect
client.connect(MQTT_BROKER, int(MQTT_PORT))
client.loop_start()

detector = AudioDetector(DETECT_MODEL)

biffer_size = IP_MIC_SPS*DETECT_AVERAGE
with UdpSoundSource(IP_MIC_PORT, IP_MIC_SPS, biffer_size) as source:
#with LocalSoundSource(IP_MIC_SPS, biffer_size) as source:
    while True:
        time.sleep(DETECT_INTERVAL)

        audio_data = source.peek(int(IP_MIC_SPS*0.975*DETECT_AVERAGE))
        if audio_data is None:
            continue

        name, score = detector.detect(audio_data, IP_MIC_SPS)
        data = MQTT_DATA.replace('$name', name).replace('$score', f"{score:.6f}")
        logging.info(data)

        #if name == 'Silence':
        #    continue
        if score > float(DETECT_LEVEL):    
            client.publish(MQTT_TOPIC, data)

