from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QCheckBox, QDoubleSpinBox, QFormLayout, QLabel, QWidget

from taskem_all import settings


class SettingsPage(QWidget):
    """Page with the weather on/off box and the location.

    Every change is saved to settings.json at once, and the changed
    signal tells the other pages to refresh.
    """

    changed = pyqtSignal()

    def __init__(self, parent=None) -> None:
        super().__init__(parent)

        self.weather = QCheckBox("Show weather forecast for due dates")
        self.latitude = QDoubleSpinBox()
        self.longitude = QDoubleSpinBox()
        self.latitude.setRange(-90, 90)
        self.longitude.setRange(-180, 180)
        self.latitude.setDecimals(4)
        self.longitude.setDecimals(4)

        layout = QFormLayout(self)
        layout.addRow(self.weather)
        layout.addRow("Latitude", self.latitude)
        layout.addRow("Longitude", self.longitude)
        layout.addRow(QLabel("Forecasts come from Open-Meteo and need an internet connection."))

        self.refresh()

        self.weather.toggled.connect(self.save)
        self.latitude.valueChanged.connect(self.save)
        self.longitude.valueChanged.connect(self.save)

    def refresh(self) -> None:
        """Load the saved settings into the controls, without saving again."""
        current = settings.load()
        for widget in (self.weather, self.latitude, self.longitude):
            widget.blockSignals(True)

        self.weather.setChecked(current["weather_enabled"])
        self.latitude.setValue(current["latitude"])
        self.longitude.setValue(current["longitude"])

        for widget in (self.weather, self.latitude, self.longitude):
            widget.blockSignals(False)

    # Qt passes the new value to the connected function,
    # so *_ is needed to ignore it
    def save(self, *_) -> None:
        """Write the current values to settings.json and emit changed."""
        settings.save({
            "weather_enabled": self.weather.isChecked(),
            "latitude": self.latitude.value(),
            "longitude": self.longitude.value(),
        })
        self.changed.emit()