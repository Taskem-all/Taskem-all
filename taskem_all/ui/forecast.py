import datetime

from PyQt6.QtCore import QObject, QRunnable, QThreadPool, pyqtSignal

from taskem_all import settings, weather

# Loaders stay in this set until they finish, so Python does not delete them too early.
running = set()


class Signals(QObject):
    loaded = pyqtSignal(object, str)


class ForecastLoader(QRunnable):
    """Fetches one forecast in the background so the window never freezes.

    Connect to loader.signals.loaded(day, text), then call start().
    The text is empty when the forecast is unavailable.
    """

    def __init__(self, day: datetime.date) -> None:
        super().__init__()
        self.day = day
        self.signals = Signals()

    def start(self) -> None:
        running.add(self)
        QThreadPool.globalInstance().start(self)

    def run(self) -> None:
        current = settings.load()
        text = None

        if current["weather_enabled"]:
            text = weather.get_forecast(self.day, current["latitude"], current["longitude"])

        self.signals.loaded.emit(self.day, text or "")
        running.discard(self)