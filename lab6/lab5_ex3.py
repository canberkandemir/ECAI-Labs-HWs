import argparse
import requests

parser = argparse.ArgumentParser()
parser.add_argument("--lat", type=float, required=True)
parser.add_argument("--lon", type=float, required=True)
args = parser.parse_args()

url = "https://api.open-meteo.com/v1/forecast"

params = {
    "latitude": args.lat,
    "longitude": args.lon,
    "current_weather": True,
    "daily": "temperature_2m_max,temperature_2m_min",
    "timezone": "auto",
}

response = requests.get(url, params=params, timeout=30)
response.raise_for_status()
data = response.json()

current = data["current_weather"]
daily = data["daily"]

print(f"Location: {args.lat}, {args.lon}")
print(f"Current temperature: {current['temperature']} °C")
print(f"Wind speed: {current['windspeed']} km/h")
print(f"Today's maximum temperature: {daily['temperature_2m_max'][0]} °C")
print(f"Today's minimum temperature: {daily['temperature_2m_min'][0]} °C")
