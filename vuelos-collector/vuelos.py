import time
import requests
from influxdb_client import InfluxDBClient, Point

INFLUX_URL = "http://influxdb:8086"
INFLUX_TOKEN = "5HiYxizSOI80LIVrZ37LYDzjwMxkrWpi8jVFzOSRqoqShdYEeTFCuz0zsjOgwdKbQOh-xJRYj_-fIWibOTEECQ=="
INFLUX_ORG = "iot-org"
INFLUX_BUCKET = "iot-bucket"

client = InfluxDBClient(
    url=INFLUX_URL,
    token=INFLUX_TOKEN,
    org=INFLUX_ORG
)

write_api = client.write_api()

while True:
    try:
        url = "https://opensky-network.org/api/states/all"
        r = requests.get(url, timeout=20)
        data = r.json()

        states = data.get("states", [])

        for s in states:
            icao24 = s[0]
            callsign = s[1]
            country = s[2]
            longitude = s[5]
            latitude = s[6]
            altitude = s[7]
            velocity = s[9]

            if latitude is None or longitude is None:
                continue

            point = (
                Point("flights")
                .tag("icao24", icao24)
                .tag("country", country)
                .field("altitude", float(altitude) if altitude else 0)
                .field("velocity", float(velocity) if velocity else 0)
                .field("latitude", float(latitude))
                .field("longitude", float(longitude))
            )

            write_api.write(bucket=INFLUX_BUCKET, record=point)

        print(f"Insertados {len(states)} vuelos")

    except Exception as e:
        print("Error:", e)

    time.sleep(30)
