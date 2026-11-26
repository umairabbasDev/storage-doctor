"""Generic, app-independent widgets."""

from .adaptive_splitter import AdaptiveSplitter
from .badge import Badge
from .elided_label import ElidedLabel
from .icon_widgets import DeviceIcon, StatusIcon
from .indicators import LiveDot, Spinner
from .radar import Radar
from .toast import ToastManager
from .usage_bar import UsageBar

__all__ = [
    "AdaptiveSplitter",
    "Badge",
    "DeviceIcon",
    "ElidedLabel",
    "LiveDot",
    "Radar",
    "Spinner",
    "StatusIcon",
    "ToastManager",
    "UsageBar",
]
