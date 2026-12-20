import redis
import time
from getpass import getpass

REDIS_HOST = "impulse-artisanal-magnetic-58409.db.redis.io"
REDIS_PORT = 19677
REDIS_USERNAME = "default"
REDIS_PASSWORD = getpass("Redis password: ")

redis_client = redis.Redis(
    host=REDIS_HOST,
    port=REDIS_PORT,
    username=REDIS_USERNAME,
    password=REDIS_PASSWORD,
)

is_connected = redis_client.ping()
print("Redis Connected:", is_connected)

mac_address = "e4:5f:01:d8:f4:2e"

temperature = 26.1
humidity = 15

timestamp_ms = int(time.time() * 1000)

redis_client.ts().add(
    f"{mac_address}:temperature", timestamp_ms, temperature
)

redis_client.ts().add(
    f"{mac_address}:humidity", timestamp_ms, humidity
)

print("Data stored successfully")

temperature_data = redis_client.ts().range(
    f"{mac_address}:temperature", "-", "+"
)

humidity_data = redis_client.ts().range(
    f"{mac_address}:humidity", "-", "+"
)

print("Temperature data:", temperature_data)
print("Humidity data:", humidity_data)