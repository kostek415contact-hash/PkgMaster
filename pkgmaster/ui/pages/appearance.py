"""Theme, own colours, contrast and text size. Changes show at once (as in Grafit)."""
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QSlider
from ...i18n import tr
from .. import theme
from ..rows import ColorRow, Combo, SettingRow, Switch
from ..store import settings

SWATCHES = {"accent": ("#6f8fb0", "#4f97d8", "#7fa86b", "#e0313f", "#d9822b", "#a583c6"),
            "bg": ("#1a1a1a", "#000000", "#0e141d", "#0c1a12", "#18121d", "#f7f7f5"),
            "fg": ("#e4e4e4", "#ffffff", "#f5efe2", "#cfd6de", "#1e2022", "#3a3f45")}

def build(column):
    now = theme.stored()
    name = Combo()
    for key in (*theme.PRESETS, theme.CUSTOM):
        name.addItem(tr("th_" + key), key)
    name.setCurrentIndex(name.findData(now["name"]))
    row = SettingRow(tr("theme"), name, tr("d_theme"))
    column.addWidget(row)
    colors = {}
    for key in ("accent", "bg", "fg"):
        colors[key] = ColorRow(SWATCHES[key])
        colors[key].show_value(now[key])
        column.addWidget(SettingRow(tr(key), colors[key], tr("d_" + key)))
    sliders = {}
    for key, low, high in (("contrast", 0, 100), ("font", 12, 19)):
        slider = sliders[key] = QSlider(Qt.Orientation.Horizontal)
        slider.setFixedWidth(250)
        slider.setRange(low, high)
        slider.setValue(now[key])
        line = SettingRow(tr(key), slider, tr("d_" + key))
        column.addWidget(line)

    def show():
        theme.save(name=name.currentData(), **{key: s.value() for key, s in sliders.items()})
        theme.apply()

    def preset(_):
        for key, value in theme.PRESETS.get(name.currentData(), {}).items():
            colors[key].show_value(value)
        if name.currentData() == theme.CUSTOM:
            theme.save(**{key: c.color for key, c in colors.items()})
        show()

    def own(_):
        name.blockSignals(True)
        name.setCurrentIndex(name.findData(theme.CUSTOM))
        name.blockSignals(False)
        theme.save(**{key: c.color for key, c in colors.items()})
        show()

    name.currentIndexChanged.connect(preset)
    for chooser in colors.values():
        chooser.picked.connect(own)
    for key, slider in sliders.items():
        slider.valueChanged.connect(lambda _: show())
    for index, (key, value) in enumerate((("contrast", 50), ("font", 14))):
        line = column.itemAt(column.count() - 2 + index).widget()
        line.default(sliders[key].value, sliders[key].setValue, value, sliders[key].valueChanged)
    row.default(name.currentIndex, name.setCurrentIndex, 0, name.currentIndexChanged)

    moving = Switch()
    moving.setChecked(settings().value("animations", True, type=bool))
    moving.toggled.connect(lambda on: settings().setValue("animations", on))
    column.addWidget(SettingRow(tr("animations"), moving))
