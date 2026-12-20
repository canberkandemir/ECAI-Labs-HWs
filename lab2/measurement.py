import adafruit_dht
import uuid
import time
import redis
from board import D4
from getpass import getpass

REDIS_HOST = "impulse-artisanal-magnetic-58409.db.redis.io"
REDIS_PORT = 19677
REDIS_USERNAME = "default"
REDIS_PASSWORD = getpass("Redis password: ").strip()

redis_client = redis.Redis(
    host=REDIS_HOST,
    port=REDIS_PORT,
    username=REDIS_USERNAME,
    password=REDIS_PASSWORD,
)

print("Redis Connected:", redis_client.ping())

mac = uuid.getnode()
mac_address = ':'.join(
    f'{(mac >> i) & 0xff:02x}'
    for i in range(40, -1, -8)
)

dht_device = adafruit_dht.DHT11(D4)

try:
    while True:
        try:
            temperature = dht_device.temperature
            humidity = dht_device.humidity

        except RuntimeError as error:
            print(error)
            dht_device.exit()
            dht_device = adafruit_dht.DHT11(D4)
            time.sleep(2)
            continue

        timestamp_ms = int(time.time() * 1000)

        redis_client.ts().add(
            f"{mac_address}:temperature",
            timestamp_ms,
            temperature
        )

        redis_client.ts().add(
            f"{mac_address}:humidity",
            timestamp_ms,
            humidity
        )

        time.sleep(2)

finally:
    dht_device.exit()
    redis_client.close()