import datetime
import json
import urllib.parse
import urllib.request

URL = "https://api.open-meteo.com/v1/forecast"
TIMEOUT = 5
MAX_DAYS_AHEAD = 15

# Open-Meteo weather codes
CODES = {
    0: "Clear",
    1: "Mostly clear",
    2: "Partly cloudy",
    3: "Cloudy",
    45: "Fog",
    48: "Fog",
    51: "Drizzle",
    53: "Drizzle",
    55: "Drizzle",
    61: "Rain",
    63: "Rain",
    65: "Heavy rain",
    71: "Snow",
    73: "Snow",
    75: "Heavy snow",
    80: "Showers",
    81: "Showers",
    82: "Heavy showers",
    95: "Thunderstorm",
    96: "Thunderstorm",
    99: "Thunderstorm",
}


def in_range(day: datetime.date) -> bool:
    """The free API only forecasts a couple of weeks ahead."""
    today = datetime.date.today()
    return today <= day <= today + datetime.timedelta(days=MAX_DAYS_AHEAD)


def get_forecast(day: datetime.date, latitude: float, longitude: float) -> str | None:
    """Return a short text like 'Rain, 3 to 7 C', or None if anything goes wrong."""
    if not in_range(day):
        return None

    query = urllib.parse.urlencode({
        "latitude": latitude,
        "longitude": longitude,
        "daily": "weather_code,temperature_2m_max,temperature_2m_min",
        "start_date": day.isoformat(),
        "end_date": day.isoformat(),
        "timezone": "auto",
    })

    try:
        with urllib.request.urlopen(f"{URL}?{query}", timeout=TIMEOUT) as response:
            daily = json.load(response)["daily"]

        description = CODES.get(int(daily["weather_code"][0]), "Unknown")
        low = round(daily["temperature_2m_min"][0])
        high = round(daily["temperature_2m_max"][0])
    except Exception:
        return None

    return f"{description}, {low} to {high} C"