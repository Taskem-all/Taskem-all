from taskem_all import settings


def test_defaults_when_file_is_missing(tmp_path):
    assert settings.load(tmp_path / "settings.json") == settings.DEFAULTS


def test_save_and_load(tmp_path):
    path = tmp_path / "settings.json"

    settings.save({"weather_enabled": False, "latitude": 1.5, "longitude": 2.5}, path)

    loaded = settings.load(path)
    assert loaded["weather_enabled"] is False
    assert loaded["latitude"] == 1.5


def test_broken_file_gives_defaults(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text("not json")

    assert settings.load(path) == settings.DEFAULTS


def test_unknown_keys_are_ignored(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text('{"weather_enabled": false, "colour": "red"}')

    loaded = settings.load(path)
    assert loaded["weather_enabled"] is False
    assert "colour" not in loaded