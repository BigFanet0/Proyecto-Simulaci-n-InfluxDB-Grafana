import time
import requests
from influxdb_client import InfluxDBClient, Point

COINGECKO_API_KEY = "CG-JR8Zn5pCPEfRPK4DzUcH3rAZ"

INFLUX_URL = "http://influxdb:8086"
INFLUX_TOKEN = "5HiYxizSOI80LIVrZ37LYDzjwMxkrWpi8jVFzOSRqoqShdYEeTFCuz0zsjOgwdKbQOh-xJRYj_-fIWibOTEECQ=="
INFLUX_ORG = "iot-org"
INFLUX_BUCKET = "iot-bucket"

CRYPTOS = ["bitcoin", "ethereum"]
CURRENCY = "usd"

client = InfluxDBClient(
    url=INFLUX_URL,
    token=INFLUX_TOKEN,
    org=INFLUX_ORG
)

write_api = client.write_api()

while True:
    try:
        url = "https://api.coingecko.com/api/v3/simple/price"
        params = {
            "ids": ",".join(CRYPTOS),
            "vs_currencies": CURRENCY,
            "include_24hr_vol": "true"
        }
        headers = {
            "x-cg-demo-api-key": COINGECKO_API_KEY
        }

        r = requests.get(url, params=params, headers=headers)
        data = r.json()

        for coin in CRYPTOS:
            price = data[coin][CURRENCY]
            volume = data[coin][f"{CURRENCY}_24h_vol"]

            point = (
                Point("crypto_price")
                .tag("coin", coin)
                .field("price_usd", float(price))
                .field("volume_24h", float(volume))
            )

            write_api.write(bucket=INFLUX_BUCKET, record=point)
            print(f"Dato insertado {coin}: {price}")

    except Exception as e:
        print("Error:", e)

    time.sleep(60)
