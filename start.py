"""Run Ripple on this laptop: the app and the website, with one command.

    python start.py          the demo: sample factory, date fixed at Thursday 14 January 2027, so the app and the website tell the same story
    python start.py --real   your own records, with today's date
    python start.py --check  set up, start both, check that they answer, and stop

The first run installs what is missing, which needs the internet. After that it works offline. Press Ctrl+C to stop.
"""
from __future__ import annotations

import functools
import http.server
import os
import shutil
import socket
import subprocess
import sys
import threading
import time
import urllib.request
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WEB = ROOT / "frontend"
SITE = ROOT / "site" / "web"
VENV = ROOT / ".venv"
PYTHON = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
STORY_DAY = "2027-01-14"


def say(text: str) -> None:
    print(text, flush=True)


def newest(folder: Path) -> float:
    return max((f.stat().st_mtime for f in folder.rglob("*") if f.is_file()), default=0)


def set_up() -> None:
    """Install and build only what is missing or out of date."""
    needs = ROOT / "requirements.txt"
    stamp = VENV / ".ripple-installed"
    if not PYTHON.exists():
        say("Setting up Python (first run only)...")
        subprocess.run([sys.executable, "-m", "venv", str(VENV)], check=True)
    if not stamp.exists() or stamp.stat().st_mtime < needs.stat().st_mtime:
        have = subprocess.run([str(PYTHON), "-c", "import fastapi, uvicorn, openpyxl"], capture_output=True).returncode == 0
        if not have or stamp.exists():
            say("Installing the Python packages...")
            subprocess.run([str(PYTHON), "-m", "pip", "install", "-q", "-r", str(needs)], check=True)
        stamp.touch()

    build(WEB, "screens", WEB / "index.html")
    build(SITE, "website", SITE / "astro.config.mjs")


def build(folder: Path, name: str, entry: Path) -> None:
    built = folder / "dist" / "index.html"
    if built.exists() and built.stat().st_mtime >= max(newest(folder / "src"), newest(folder / "public"), entry.stat().st_mtime):
        return
    npm = shutil.which("npm")
    if not npm:
        if built.exists():
            say(f"Node.js is not installed, so the last build of the {name} is used.")
            return
        sys.exit(f"Node.js is needed once, to build the {name}. Install it from https://nodejs.org and run this again.")
    if not (folder / "node_modules").exists():
        say(f"Installing the packages for the {name} (first run only)...")
        subprocess.run([npm, "ci", "--no-audit", "--no-fund"], cwd=folder, env=dict(os.environ, ASTRO_TELEMETRY_DISABLED="1"), check=True)
    say(f"Building the {name}...")
    # The website links to the app at /app on its own address, here and in the Docker image.
    subprocess.run([npm, "run", "build", "--silent"], cwd=folder, env=dict(os.environ, ASTRO_TELEMETRY_DISABLED="1", PUBLIC_APP_URL="/app"), check=True)


def free_port(first: int) -> int:
    for port in range(first, first + 40):
        with socket.socket() as probe:
            probe.settimeout(0.3)
            if probe.connect_ex(("127.0.0.1", port)):  # nobody answers there
                return port
    sys.exit(f"No free port between {first} and {first + 39}.")


class Site(http.server.ThreadingHTTPServer):
    allow_reuse_address = False  # on Windows, reuse would let two servers share one port
    request_queue_size = 128


class Quiet(http.server.SimpleHTTPRequestHandler):
    app_url = ""

    def do_GET(self) -> None:
        if self.app_url and self.path.split("?")[0].rstrip("/") == "/app":  # on a laptop the app has its own port
            self.send_response(302)
            self.send_header("Location", self.app_url)
            self.end_headers()
            return
        super().do_GET()

    def send_error(self, code, message=None, explain=None) -> None:
        page = SITE / "dist" / "404.html"
        if code != 404 or not page.is_file():
            return super().send_error(code, message, explain)
        body = page.read_bytes()
        self.send_response(404)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def log_message(self, *args) -> None:
        pass


def answers(url: str, seconds: float) -> bool:
    end = time.time() + seconds
    while time.time() < end:
        try:
            with urllib.request.urlopen(url, timeout=3) as reply:
                if reply.status == 200:
                    return True
        except OSError:
            time.sleep(0.4)
    return False


def main() -> int:
    real, check = "--real" in sys.argv, "--check" in sys.argv
    unknown = [a for a in sys.argv[1:] if a not in ("--real", "--check")]
    if unknown:
        say(__doc__ or "")
        return 2
    set_up()
    (ROOT / "data").mkdir(exist_ok=True)
    env = dict(os.environ, TRUST_PROXY="0")  # nothing sits in front of the app on a laptop, so forwarded addresses are not believed
    if not real:
        # The demo has its own database file, no settings file and no outside AI service, so it is the same every time.
        env.update(RIPPLE_TODAY=STORY_DAY, DATABASE_URL="sqlite:///data/demo.db", RIPPLE_ENV_FILE="", ASSISTANT_PROVIDER="none")

    port = free_port(8000)
    app = subprocess.Popen([str(PYTHON), "-m", "uvicorn", "backend.app.main:app", "--host", "127.0.0.1", "--port", str(port), "--log-level", "warning"], cwd=ROOT, env=env)
    site_port = free_port(port + 1)
    site = Site(("127.0.0.1", site_port), functools.partial(Quiet, directory=str(SITE / "dist")))
    app_url, site_url = f"http://localhost:{port}/app", f"http://localhost:{site_port}"
    Quiet.app_url = app_url
    threading.Thread(target=site.serve_forever, daemon=True).start()
    try:
        ready = answers(f"http://127.0.0.1:{port}/api/health", 60) and answers(f"http://127.0.0.1:{site_port}/", 10)
        if not ready:
            say("The app did not start. The lines above say why.")
            return 1
        say("")
        say(f"  Website  {site_url}")
        say(f"  App      {app_url}")
        say("           Press \"Open the sample factory\" on the sign-in page." if not real else "           Sign in, or make an account.")
        say(f"  Date     {'fixed at Thursday 14 January 2027 (demo)' if not real else 'today'}")
        say("")
        if check:
            return 0
        say("Press Ctrl+C to stop.")
        webbrowser.open(site_url)
        webbrowser.open(app_url)
        return app.wait()
    except KeyboardInterrupt:
        say("Stopping.")
        return 0
    finally:
        site.shutdown()
        app.terminate()
        try:
            app.wait(10)
        except subprocess.TimeoutExpired:
            app.kill()


if __name__ == "__main__":
    raise SystemExit(main())
