"""Small Qt conveniences shared by the UI modules."""

from PyQt6.QtWidgets import QLayout, QPushButton, QWidget


def set_style_property(widget: QWidget, name: str, value) -> None:
    """Set a dynamic property used by the stylesheet and refresh the style."""
    if widget.property(name) == value:
        return
    widget.setProperty(name, value)
    style = widget.style()
    style.unpolish(widget)
    style.polish(widget)
    for child in widget.findChildren(QWidget):
        style.unpolish(child)
        style.polish(child)
    widget.update()


def clear_layout(layout: QLayout) -> None:
    while layout.count():
        item = layout.takeAt(0)
        if item.widget() is not None:
            item.widget().hide()
            item.widget().deleteLater()
        elif item.layout() is not None:
            clear_layout(item.layout())


def breakable(text: str) -> str:
    """Let word-wrapped labels break long paths after '/' (zero-width space)."""
    return text.replace("/", "/\u200b")


def make_button(text: str, variant: str = "", tooltip: str = "") -> QPushButton:
    button = QPushButton(text)
    if variant:
        button.setProperty("variant", variant)
    if tooltip:
        button.setToolTip(tooltip)
    return button


def fit_to_screen(window: QWidget, width: int, height: int) -> None:
    """Resize to the preferred size, but never larger than the screen."""
    screen = window.screen()
    if screen is not None:
        area = screen.availableGeometry()
        width = min(width, int(area.width() * 0.92))
        height = min(height, int(area.height() * 0.92))
    window.resize(max(width, window.minimumWidth()), max(height, window.minimumHeight()))
