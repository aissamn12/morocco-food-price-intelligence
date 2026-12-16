import requests

url = "https://archive-api.open-meteo.com/v1/archive"

params = {
    "latitude": 33.5731,
    "longitude": -7.5898,
    "start_date": "2025-01-01",
    "end_date": "2025-01-31",
    "daily": [
        "temperature_2m_mean",
        "temperature_2m_max",
        "temperature_2m_min",
        "precipitation_sum"
    ],
    "timezone": "Africa/Casablanca"
}

response = requests.get(url, params=params, timeout=30)

response.raise_for_status()

weather_data = response.json()
print(weather_data["daily"]["time"][:5])
print(weather_data["daily"]["temperature_2m_mean"][:5])
print(weather_data["daily"]["precipitation_sum"][:5])