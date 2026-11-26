import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from core import autostart


class AutostartTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        patcher = mock.patch.dict(os.environ, {"XDG_CONFIG_HOME": self.tmp.name})
        patcher.start()
        self.addCleanup(patcher.stop)
        self.addCleanup(self.tmp.cleanup)

    def test_enable_disable_round_trip(self):
        self.assertFalse(autostart.is_enabled())
        autostart.set_enabled(True)
        path = Path(self.tmp.name) / "autostart" / autostart.ENTRY_NAME
        self.assertTrue(path.exists())
        self.assertTrue(autostart.is_enabled())
        autostart.set_enabled(False)
        self.assertFalse(path.exists())
        self.assertFalse(autostart.is_enabled())

    def test_entry_starts_hidden_in_tray_and_quotes_paths(self):
        text = autostart.entry_text("/usr/bin/python3", Path("/opt/usb doctor"))
        self.assertIn("Exec=/usr/bin/python3 '/opt/usb doctor/main.py' --tray", text)
        self.assertIn("Type=Application", text)

    def test_disabled_by_desktop_setting(self):
        path = autostart.autostart_file()
        path.parent.mkdir(parents=True)
        path.write_text(autostart.entry_text() + "Hidden=true\n", encoding="utf-8")
        self.assertFalse(autostart.is_enabled())


if __name__ == "__main__":
    unittest.main()
