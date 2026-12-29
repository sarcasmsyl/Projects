from pathlib import Path
from string import Template
from PySide6.QtGui import QIcon, QPainter, QColor

THEMES = {
    "light": {
        "background": "#f4f5f7",
        "surface": "#ffffff",
        "text": "#303640",
        "muted": "#a7abb3",
        "border": "#d8dce3",
        "hover": "#e8edf4",
        "pressed": "#d5dfed",
        "selected": "#dce9fa",
        "accent": "#91b5e5",
        "disabled": "#f0f1f3",
    },

    "dark": {
        "background": "#20242c",
        "surface": "#2c323c",
        "text": "#dce1ea",
        "muted": "#8993a3",
        "border": "#3c4552",
        "hover": "#394351",
        "pressed": "#424f61",
        "selected": "#344b69",
        "accent": "#6795cc",
        "disabled": "#252a32",
    }
}

def apply_theme(app, theme_name="light"):
    theme = THEMES[theme_name]

    stylesheet_path =  (
        Path(__file__).resolve().parent
        / "styles"
        /"application.qss"
    )

    stylesheet = stylesheet_path.read_text(
        encoding="utf-8"
    )

    stylesheet = Template(stylesheet).substitute(theme)

    app.setStyleSheet(stylesheet)

def recolor_icon(icon, color):
    pixmap = icon.pixmap(32, 32)

    if pixmap.isNull():
        return icon

    painter = QPainter(pixmap)

    painter.setCompositionMode(
        QPainter.CompositionMode.CompositionMode_SourceIn
    )

    painter.fillRect(pixmap.rect(), QColor(color))

    painter.end()

    return QIcon(pixmap)