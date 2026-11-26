"""Start USB Doctor in the tray at login (XDG autostart entry)."""

import os
import shlex
import sys
from pathlib import Path

APP_DIR = Path(__file__).resolve().parents[1]
ENTRY_NAME = "usbdoctor-tray.desktop"


def autostart_file() -> Path:
    config = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
    return Path(config) / "autostart" / ENTRY_NAME


def is_enabled() -> bool:
    path = autostart_file()
    if not path.exists():
        return False
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return False
    return not any(line.strip().lower() in ("hidden=true", "x-gnome-autostart-enabled=false")
                   for line in lines)


def entry_text(python: str = "", app_dir: Path = APP_DIR) -> str:
    python = python or sys.executable or "python3"
    command = " ".join(shlex.quote(part) for part in (python, str(app_dir / "main.py"), "--tray"))
    return "\n".join([
        "[Desktop Entry]",
        "Type=Application",
        "Name=USB Doctor PRO (tray)",
        "Comment=Watch for USB drives and SD cards from the system tray",
        f"Exec={command}",
        f"Icon={app_dir / 'icon.png'}",
        "Terminal=false",
        "NoDisplay=true",
        "X-GNOME-Autostart-enabled=true",
        "X-KDE-autostart-after=panel",
        "",
    ])


def set_enabled(enabled: bool) -> None:
    path = autostart_file()
    if enabled:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(entry_text(), encoding="utf-8")
    elif path.exists():
        path.unlink()
