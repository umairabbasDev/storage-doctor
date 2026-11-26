"""The application stylesheet, filled in from the palette tokens."""

from string import Template

_QSS = Template("""
* { outline: none; }
QWidget { color: $text; font-size: 13px; }
QMainWindow, QWidget#root { background: $bg; }
QToolTip {
    background: $surface; color: $text; border: 1px solid $border_strong;
    border-radius: 6px; padding: 6px 8px;
}

/* ---------- header ---------- */
QFrame#headerBar { background: $surface; border-bottom: 1px solid $border; }
QLabel#appTitle { font-size: 17px; font-weight: 700; }
QLabel#proPill {
    background: $accent_soft; color: $accent_fg; border-radius: 8px;
    padding: 2px 8px; font-size: 11px; font-weight: 700;
}
QLabel#statusText { color: $text_muted; }

/* ---------- buttons ---------- */
QPushButton {
    background: $surface; border: 1px solid $border_strong; border-radius: 8px;
    padding: 7px 14px; font-weight: 600;
}
QPushButton:hover { background: $surface_hover; }
QPushButton:pressed { background: $border; }
QPushButton:disabled { color: $text_faint; border-color: $border; }
QPushButton:focus { border-color: $accent; }
QPushButton[variant="primary"] {
    background: $accent; color: $on_accent; border: 1px solid $accent;
}
QPushButton[variant="primary"]:hover { background: $accent_hover; }
QPushButton[variant="primary"]:pressed { background: $accent_pressed; }
QPushButton[variant="danger"] {
    background: $danger; color: $on_accent; border: 1px solid $danger;
}
QPushButton[variant="danger"]:hover { background: $danger_hover; }
QPushButton[variant="primary"]:disabled, QPushButton[variant="danger"]:disabled {
    background: $border; border-color: $border; color: $text_faint;
}
QPushButton[variant="ghost"] { background: transparent; border: 1px solid transparent; }
QPushButton[variant="ghost"]:hover { background: $surface_hover; }
QPushButton[variant="ghost"]:checked { background: $accent_soft; color: $accent_fg; }

/* ---------- device list ---------- */
QFrame#deviceList { background: $bg; }
QLabel#sectionTitle {
    color: $text_muted; font-size: 11px; font-weight: 700;
}
QLabel#sectionHint { color: $text_faint; font-size: 12px; }
QScrollArea, QScrollArea > QWidget > QWidget { background: transparent; border: none; }

QFrame#deviceCard {
    background: $surface; border: 1px solid $border; border-radius: 12px;
}
QFrame#deviceCard:hover { border-color: $border_strong; background: $surface_alt; }
QFrame#deviceCard[selected="true"] { border: 2px solid $accent; background: $surface; }
QFrame#deviceCard[locked="true"] QLabel#cardTitle { color: $text_muted; }
QLabel#cardTitle { font-size: 14px; font-weight: 600; }
QLabel#cardSubtitle { color: $text_muted; font-size: 12px; }

QFrame#waitingCard {
    background: $surface; border: 1px dashed $border_strong; border-radius: 12px;
}
QLabel#waitingTitle { font-size: 14px; font-weight: 600; }
QLabel#waitingText { color: $text_muted; font-size: 12px; }

/* ---------- badges ---------- */
QLabel[badge="true"] {
    border-radius: 7px; padding: 2px 7px; font-size: 11px; font-weight: 600;
}
QLabel[tone="neutral"] { background: $surface_hover; color: $text_muted; }
QLabel[tone="accent"]  { background: $accent_soft; color: $accent_fg; }
QLabel[tone="success"] { background: $success_soft; color: $success_fg; }
QLabel[tone="warning"] { background: $warning_soft; color: $warning_fg; }
QLabel[tone="danger"]  { background: $danger_soft; color: $danger_fg; }

/* ---------- details ---------- */
QFrame#detailsPanel { background: $surface; border-left: 1px solid $border; }
QFrame#detailsPanel[stacked="true"] { border-left: none; border-top: 1px solid $border; }
QLabel#detailsTitle { font-size: 21px; font-weight: 700; }
QLabel#detailsSubtitle { color: $text_muted; }
QLabel#emptyTitle { font-size: 16px; font-weight: 600; }
QLabel#emptyText { color: $text_muted; }
QLabel#panelHeading { font-size: 13px; font-weight: 700; }

QFrame#banner { border-radius: 10px; }
QFrame#banner[level="locked"] { background: $danger_soft; }
QFrame#banner[level="caution"] { background: $warning_soft; }
QLabel#bannerTitle { font-weight: 700; }
QFrame#banner[level="locked"] QLabel { color: $danger_fg; }
QFrame#banner[level="caution"] QLabel { color: $warning_fg; }

QFrame#partitionRow {
    background: $surface_alt; border: 1px solid $border; border-radius: 10px;
}
QLabel#partitionName { font-weight: 600; }
QLabel#partitionMeta { color: $text_muted; font-size: 12px; }

QPushButton#actionTile {
    text-align: left; padding: 14px 16px; border-radius: 12px;
    background: $surface_alt; border: 1px solid $border;
}
QPushButton#actionTile:hover { border-color: $accent; background: $surface; }
QPushButton#actionTile[danger="true"]:hover { border-color: $danger; }
QPushButton#actionTile:disabled { background: $surface_alt; border-color: $border; }
QLabel#tileTitle { font-weight: 700; font-size: 13px; background: transparent; }
QLabel#tileText { color: $text_muted; font-size: 12px; background: transparent; }
QLabel#tileTitle:disabled, QLabel#tileText:disabled { color: $text_faint; }

/* ---------- log ---------- */
QFrame#logPanel { background: $surface; border-top: 1px solid $border; }
QPlainTextEdit#logView {
    background: $log_bg; border: 1px solid $border; border-radius: 8px;
    font-family: "JetBrains Mono", "DejaVu Sans Mono", monospace; font-size: 12px;
    padding: 4px;
}

/* ---------- inputs ---------- */
QLineEdit, QComboBox {
    background: $surface; border: 1px solid $border_strong; border-radius: 8px;
    padding: 7px 10px; selection-background-color: $accent;
}
QLineEdit:focus, QComboBox:focus { border-color: $accent; }
QComboBox::drop-down { border: none; width: 24px; }
QComboBox QAbstractItemView {
    background: $surface; border: 1px solid $border_strong; border-radius: 6px;
    selection-background-color: $selection; selection-color: $text; padding: 4px;
}
QRadioButton { spacing: 8px; }

/* ---------- dialogs ---------- */
QDialog { background: $surface; }
QLabel#dialogTitle { font-size: 17px; font-weight: 700; }
QLabel#dialogText { color: $text_muted; }
QFrame#infoBox {
    background: $surface_alt; border: 1px solid $border; border-radius: 10px;
}
QFrame#fsOption {
    background: $surface_alt; border: 1px solid $border; border-radius: 10px;
}
QFrame#fsOption[checked="true"] { border: 2px solid $accent; background: $surface; }
QLabel#fsTitle { font-weight: 700; }
QLabel#fsText { color: $text_muted; font-size: 12px; }

QProgressBar {
    background: $surface_hover; border: none; border-radius: 4px;
    min-height: 8px; max-height: 8px; text-align: center; color: transparent;
}
QProgressBar::chunk { background: $accent; border-radius: 4px; }
QProgressBar[state="error"]::chunk { background: $danger; }
QProgressBar[state="success"]::chunk { background: $success; }

/* ---------- toast ---------- */
QFrame#toast {
    background: $surface; border: 1px solid $border_strong; border-radius: 12px;
}
QLabel#toastText { font-weight: 600; }

/* ---------- scrollbars ---------- */
QScrollBar:vertical { background: transparent; width: 10px; margin: 2px; }
QScrollBar::handle:vertical {
    background: $border_strong; border-radius: 3px; min-height: 30px;
}
QScrollBar::handle:vertical:hover { background: $text_faint; }
QScrollBar::add-line, QScrollBar::sub-line { height: 0; width: 0; }
QScrollBar::add-page, QScrollBar::sub-page { background: transparent; }
QSplitter::handle { background: transparent; }
""")


def build_stylesheet(tokens: dict) -> str:
    return _QSS.substitute(tokens)
