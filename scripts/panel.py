"""The web control panel behind "./danav panel".

It can only run the danav commands listed in command_for(). It listens on 127.0.0.1, and every
API call needs the token that is printed at start.
"""
import hmac
import json
import os
import re
import secrets
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGE = Path(__file__).with_name("panel.html")
PROFILES = (
    "mail cache tools logs dns storage search postgres mariadb10 mysql8 "
    "memcached mongo php83 php82 php81 php74"
).split()
OUTPUT_LIMIT = 200_000
TYPES = ("php", "laravel", "wordpress")
# The same rule as "danav new". A name can never start with "-", so it is never an option.
PROJECT_NAME = re.compile(r"[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?")
TOKEN = secrets.token_urlsafe(32)


def panel_files():
    """The server's code and the page, as they are on disk now."""
    return Path(__file__).read_bytes(), PAGE.read_bytes()


# An update can change both while this runs. The page is served as it was at the start, so that
# it always matches the server, and the difference is reported.
STARTED_WITH = panel_files()


def outdated():
    try:
        return panel_files() != STARTED_WITH
    except OSError:
        return True


def danav(*args):
    return [str(ROOT / "danav"), *args]


def read_state():
    done = subprocess.run(
        danav("__panel-state"), capture_output=True, text=True, timeout=60,
        stdin=subprocess.DEVNULL,
    )
    if done.returncode != 0:
        raise RuntimeError(done.stderr.strip() or "Could not read the state.")
    state = {"running": [], "projects": [], "php": [], "links": {}}
    for line in done.stdout.splitlines():
        kind, *fields = line.split("\t")
        if kind == "running":
            state["running"].append(fields[0])
        elif kind == "project":
            state["projects"].append(dict(zip(("name", "php", "url", "type"), fields)))
        elif kind == "php":
            state["php"].append(fields[0])
        elif kind == "link":
            state["links"][fields[0]] = fields[1]
    return state


def command_for(request):
    """Turns a request from the page into a danav command, or raises ValueError."""
    action = request.get("action")
    target = request.get("target")
    if action in ("restart", "down", "doctor") or (action == "up" and target is None):
        return danav(action)
    if action in ("up", "stop") and target in PROFILES:
        return danav(action, target)
    if action == "new":
        kind = request.get("type")
        version = request.get("version")
        database = request.get("database")
        if (isinstance(target, str) and PROJECT_NAME.fullmatch(target) and kind in TYPES
                and version in read_state()["php"] and isinstance(database, bool)):
            # Never --force: the panel does not replace an existing project.
            return danav("new", target, f"--type={kind}", f"--php={version}",
                         "--db" if database else "--no-db")
    if action == "php-use":
        state = read_state()
        version = request.get("version")
        if target in [p["name"] for p in state["projects"]] and version in state["php"]:
            return danav("php-use", target, version)
    raise ValueError("That action is not allowed.")


class Job:
    """One command at a time, with its output so far."""

    def __init__(self):
        self.lock = threading.Lock()
        self.command = ""
        self.output = ""
        self.running = False
        self.code = None

    def claim(self):
        with self.lock:
            if self.running:
                return False
            self.running, self.command, self.output, self.code = True, "", "", None
            return True

    def start(self, command):
        self.command = " ".join(["./danav", *command[1:]])
        threading.Thread(target=self._run, args=(command,), daemon=True).start()

    def release(self):
        with self.lock:
            self.running = False

    def _run(self, command):
        code = 1
        try:
            with subprocess.Popen(
                command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT, text=True, errors="replace",
            ) as process:
                for line in process.stdout:
                    with self.lock:
                        self.output = (self.output + line)[-OUTPUT_LIMIT:]
            code = process.returncode
        except OSError as error:
            self.output += f"{error}\n"
        finally:
            with self.lock:
                self.code, self.running = code, False

    def snapshot(self):
        with self.lock:
            return {"command": self.command, "output": self.output,
                    "running": self.running, "code": self.code}


JOB = Job()


class Handler(BaseHTTPRequestHandler):
    server_version = "danav-panel"

    def log_message(self, *args):
        pass

    def reply(self, status, body, kind="application/json", headers=()):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        for name, value in headers:
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(data)

    def hosts(self):
        port = self.server.server_address[1]
        return (f"127.0.0.1:{port}", f"localhost:{port}")

    def refused(self, needs_token=True):
        """Replies and returns True for requests that must not be served."""
        # Another site can point its own domain at 127.0.0.1, so the name is checked.
        if self.headers.get("Host") not in self.hosts():
            self.reply(403, {"error": "Unknown host name."})
            return True
        origin = self.headers.get("Origin")
        if origin is not None and origin not in [f"http://{h}" for h in self.hosts()]:
            self.reply(403, {"error": "Requests from other sites are not allowed."})
            return True
        given = (self.headers.get("X-Danav-Token") or "").encode()
        if needs_token and not hmac.compare_digest(given, TOKEN.encode()):
            self.reply(401, {"error": "Open the address that ./danav panel printed."})
            return True
        return False

    def do_GET(self):
        if self.path == "/":
            if self.refused(needs_token=False):
                return
            nonce = secrets.token_urlsafe(16)
            page = STARTED_WITH[1].decode("utf-8").replace("__NONCE__", nonce)
            policy = (f"default-src 'none'; script-src 'nonce-{nonce}'; style-src 'nonce-{nonce}'; "
                      "connect-src 'self'; img-src data:; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
            self.reply(200, page.encode(), "text/html; charset=utf-8",
                       [("Content-Security-Policy", policy)])
        elif self.path in ("/api/state", "/api/job"):
            if self.refused():
                return
            if self.path == "/api/job":
                self.reply(200, JOB.snapshot())
                return
            try:
                self.reply(200, {**read_state(), "outdated": outdated()})
            except (RuntimeError, OSError, subprocess.TimeoutExpired) as error:
                self.reply(500, {"error": str(error)})
        else:
            self.reply(404, {"error": "Not found."})

    def do_POST(self):
        if self.path != "/api/run":
            self.reply(404, {"error": "Not found."})
            return
        if self.refused():
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 4096 or self.headers.get("Content-Type") != "application/json":
                raise ValueError("Bad request.")
            request = json.loads(self.rfile.read(length))
            if not isinstance(request, dict):
                raise ValueError("Bad request.")
        except ValueError as error:
            self.reply(400, {"error": str(error)})
            return
        if not JOB.claim():
            self.reply(409, {"error": "Another command is still running."})
            return
        try:
            command = command_for(request)
        except (ValueError, TypeError, RuntimeError, OSError, subprocess.TimeoutExpired) as error:
            JOB.release()
            self.reply(400, {"error": str(error)})
            return
        JOB.start(command)
        self.reply(202, JOB.snapshot())


def main():
    port = int(sys.argv[1])
    try:
        server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    except OSError as error:
        sys.exit(f"Could not use port {port}: {error.strerror}. Set DANAV_PANEL_PORT in .env.")
    print("DanavBox control panel. Open this address in your browser:\n")
    print(f"  http://127.0.0.1:{server.server_address[1]}/#{TOKEN}\n")
    print("Anyone with this address can control DanavBox. Press Ctrl+C to stop.", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nPanel stopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    os.chdir(ROOT)
    main()
