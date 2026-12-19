import datetime
import io
import json

from taskem_all import weather

TODAY = datetime.date.today()
YESTERDAY = TODAY - datetime.timedelta(days=1)
FAR_AWAY = TODAY + datetime.timedelta(days=60)


def test_today_is_in_range():
    assert weather.in_range(TODAY) is True


def test_yesterday_is_not_in_range():
    assert weather.in_range(YESTERDAY) is False


def test_far_date_is_not_in_range():
    assert weather.in_range(FAR_AWAY) is False


def test_date_out_of_range_gives_none():
    assert weather.get_forecast(FAR_AWAY, 44.4268, 26.1025) is None


def fake_urlopen_ok(*args, **kwargs):
    data = {
        "daily": {
            "weather_code": [61],
            "temperature_2m_max": [7.4],
            "temperature_2m_min": [2.6],
        }
    }
    return io.BytesIO(json.dumps(data).encode())


def fake_urlopen_down(*args, **kwargs):
    raise Exception("no internet")


def test_forecast_text(monkeypatch):
    monkeypatch.setattr(weather.urllib.request, "urlopen", fake_urlopen_ok)

    assert weather.get_forecast(TODAY, 44.4268, 26.1025) == "Rain, 3 to 7 C"


def test_no_answer_when_service_is_down(monkeypatch):
    monkeypatch.setattr(weather.urllib.request, "urlopen", fake_urlopen_down)

    assert weather.get_forecast(TODAY, 44.4268, 26.1025) is None