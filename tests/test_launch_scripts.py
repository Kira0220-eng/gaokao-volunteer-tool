import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


class LaunchScriptTests(unittest.TestCase):
    def test_local_launcher_uses_fixed_port_and_log_files(self):
        script = (ROOT / "start_server.cmd").read_text(encoding="utf-8")

        self.assertIn("GAOKAO_PORT", script)
        self.assertIn("http://127.0.0.1:%GAOKAO_PORT%", script)
        self.assertIn("http://localhost:%GAOKAO_PORT%", script)
        self.assertIn("server.out.log", script)
        self.assertIn("server.err.log", script)

    def test_lan_launcher_binds_all_interfaces(self):
        script = (ROOT / "start_lan_server.cmd").read_text(encoding="utf-8")

        self.assertIn("GAOKAO_HOST=0.0.0.0", script)
        self.assertIn("start_server.cmd", script)
        self.assertIn("detect_lan_ip.ps1", script)
        self.assertIn("LAN_IP", script)

    def test_autostart_installs_lan_launcher_without_battery_stop(self):
        script = (ROOT / "install_autostart.ps1").read_text(encoding="utf-8")

        self.assertIn("start_lan_server.cmd", script)
        self.assertIn("AllowStartIfOnBatteries", script)
        self.assertIn("DontStopIfGoingOnBatteries", script)
        self.assertIn("RepetitionInterval", script)


if __name__ == "__main__":
    unittest.main()
