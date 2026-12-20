import time
from datetime import datetime
import paho.mqtt.client as mqtt

BROKER = "broker.emqx.io"
PORT = 1883
STUDENT_ID = "s364106"

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.connect(BROKER, PORT)
client.loop_start()

try:
    counter = 0

    while True:
        time.sleep(1)
        counter += 1

        if counter % 5 == 0:
            topic = f"{STUDENT_ID}/datetime"
            payload = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
            client.publish(topic, payload)
            print(f"Published '{payload}' to '{topic}'")

        if counter % 10 == 0:
            topic = f"{STUDENT_ID}/timestamp"
            payload = str(int(time.time()))
            client.publish(topic, payload)
            print(f"Published '{payload}' to '{topic}'")

except KeyboardInterrupt:
    pass

finally:
    client.loop_stop()
    client.disconnect()