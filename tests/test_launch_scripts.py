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

    def test_local_launcher_uses_hidden_script_for_background_server(self):
        script = (ROOT / "start_server.cmd").read_text(encoding="utf-8")

        self.assertIn("wscript.exe", script)
        self.assertIn("start_server_hidden.vbs", script)
        self.assertNotIn("start \"gaokao-server\" /D \"%CD%\" /MIN cmd /c", script)

    def test_stop_launcher_targets_configured_server_port(self):
        script = (ROOT / "stop_server.cmd").read_text(encoding="utf-8")

        self.assertIn("GAOKAO_PORT", script)
        self.assertIn("GAOKAO_PORT=5000", script)
        self.assertIn("taskkill", script)

    def test_lan_launcher_binds_all_interfaces(self):
        script = (ROOT / "start_lan_server.cmd").read_text(encoding="utf-8")

        self.assertIn("GAOKAO_HOST=0.0.0.0", script)
        self.assertIn("start_server.cmd", script)
        self.assertIn("detect_lan_ip.ps1", script)
        self.assertIn("LAN_IP", script)

    def test_autostart_installs_local_watchdog_launcher_without_lan_exposure(self):
        script = (ROOT / "install_autostart.ps1").read_text(encoding="utf-8")

        self.assertIn("wscript.exe", script)
        self.assertIn("start_local_server_hidden.vbs", script)
        self.assertNotIn("start_lan_server_hidden.vbs", script)
        self.assertIn("AllowStartIfOnBatteries", script)
        self.assertIn("DontStopIfGoingOnBatteries", script)
        self.assertIn("RepetitionInterval", script)
        self.assertIn("Start-ScheduledTask", script)

    def test_hidden_local_watchdog_launcher_runs_local_batch_without_window(self):
        script = (ROOT / "start_local_server_hidden.vbs").read_text(encoding="utf-8")

        self.assertIn("start_server.cmd", script)
        self.assertIn(", 0, False", script)

    def test_hidden_lan_launcher_runs_batch_without_window(self):
        script = (ROOT / "start_lan_server_hidden.vbs").read_text(encoding="utf-8")

        self.assertIn("start_lan_server.cmd", script)
        self.assertIn(", 0, False", script)

    def test_hidden_server_launcher_preserves_logs_without_window(self):
        script = (ROOT / "start_server_hidden.vbs").read_text(encoding="utf-8")

        self.assertIn(".venv\\Scripts\\python.exe", script)
        self.assertIn("server.out.log", script)
        self.assertIn("server.err.log", script)
        self.assertIn(", 0, False", script)

    def test_render_blueprint_uses_free_python_web_service(self):
        config = (ROOT / "render.yaml").read_text(encoding="utf-8")
        gitignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
        docs = (ROOT / "DEPLOY_RENDER.md").read_text(encoding="utf-8")

        self.assertIn("type: web", config)
        self.assertIn("runtime: python", config)
        self.assertIn("plan: free", config)
        self.assertIn("pip install -r requirements.txt", config)
        self.assertIn("gunicorn backend.app:app --bind 0.0.0.0:$PORT", config)
        self.assertIn("healthCheckPath: /api/health", config)
        self.assertIn("!data/admissions.db", gitignore)
        self.assertIn("你的电脑不用开着", docs)
        self.assertIn("/api/health", docs)


if __name__ == "__main__":
    unittest.main()
