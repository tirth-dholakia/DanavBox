"""The web control panel behind "./danav panel".

It can only run the danav commands listed in command_for(). It listens on 127.0.0.1, and every
API call needs the token that is printed at start.
"""
import hmac
import json
import os
import re
import secrets
import signal
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parent.parent
PAGE = Path(__file__).with_name("panel.html")
PROFILES = (
    "mail cache tools logs dns storage search postgres mariadb10 mysql8 "
    "memcached mongo php83 php82 php81 php74"
).split()
OUTPUT_LIMIT = 200_000
DB_SERVERS = ("mysql", "mariadb10", "mysql8")
LOG_SERVICES = (
    "nginx php84 php83 php82 php81 php74 mysql mariadb10 mysql8 postgres mongo redis memcached "
    "mailpit adminer dozzle dns rustfs meilisearch"
).split()
TYPES = ("php", "laravel", "wordpress")
# What the page may run inside a project: the tool it needs, and the danav command.
PROJECT_TOOLS = {
    "composer-install": ("composer", ("composer", "install", "--no-interaction")),
    "npm-install": ("npm", ("npm", "install")),
    "pnpm-install": ("pnpm", ("pnpm", "install")),
    "migrate": ("artisan", ("artisan", "migrate", "--no-interaction")),
    "clear-cache": ("artisan", ("artisan", "optimize:clear")),
}
NODE_VERSIONS = ("lts", "24", "22", "20")
# The same rule as "danav new". A name can never start with "-", so it is never an option.
PROJECT_NAME = re.compile(r"[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?")
# The same rule as "danav db". It cannot start with "-" either.
DATABASE_NAME = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_-]{0,63}")
# The same rule as "danav share --allow-email".
EMAIL = re.compile(r"(\*|[A-Za-z0-9._%+-]+)@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+")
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


def output_of(*args, stderr=subprocess.PIPE):
    done = subprocess.run(
        danav(*args), stdout=subprocess.PIPE, stderr=stderr, text=True, errors="replace",
        timeout=60, stdin=subprocess.DEVNULL,
    )
    if done.returncode != 0:
        raise RuntimeError((done.stderr or done.stdout).strip() or "Could not run danav.")
    return done.stdout


def read_logs(service):
    if service not in LOG_SERVICES:
        raise ValueError("Unknown service.")
    # "danav logs" follows; the later --follow=false turns that off.
    # A container's error messages arrive on stderr, so both are read.
    text = output_of("logs", "--follow=false", "--tail=200", "--no-color", service, stderr=subprocess.STDOUT)
    return {"output": text[-OUTPUT_LIMIT:]}


def read_databases():
    running = read_state()["running"]
    return {"servers": [
        {"name": server, "databases": output_of("db", "list", f"--server={server}").split()}
        for server in DB_SERVERS if server in running
    ]}


def read_state():
    state = {"running": [], "projects": [], "php": [], "links": {}, "xdebug": {}, "shares": {}}
    for line in output_of("__panel-state").splitlines():
        kind, *fields = line.split("\t")
        if kind == "running":
            state["running"].append(fields[0])
        elif kind == "project":
            state["projects"].append(dict(zip(("name", "php", "url", "type", "tools", "node"), fields)))
        elif kind == "php":
            state["php"].append(fields[0])
        elif kind == "xdebug":
            state["xdebug"][fields[0]] = fields[1]
        elif kind == "share":
            state["shares"][fields[0]] = fields[1]
        elif kind == "link":
            state["links"][fields[0]] = fields[1]
    return state


def command_for(request):
    """Turns a request from the page into a danav command and its folder, or raises ValueError."""
    action = request.get("action")
    if action in ("tool", "node-use"):
        target = request.get("target")
        project = next((p for p in read_state()["projects"] if p["name"] == target), None)
        if project:
            # The name is one that danav listed, so this stays inside www.
            folder = ROOT / "www" / project["name"]
            tools = project["tools"].split()
            if action == "tool" and request.get("tool") in PROJECT_TOOLS:
                needed, command = PROJECT_TOOLS[request["tool"]]
                if needed in tools:
                    return danav(*command), folder
            version = request.get("version")
            if action == "node-use" and version in NODE_VERSIONS and ("npm" in tools or "pnpm" in tools):
                return danav("node-use", version), folder
        raise ValueError("That action is not allowed.")
    return plain_command(request), ROOT


def plain_command(request):
    """The commands that run from DanavBox's own folder."""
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
    if action == "xdebug" and request.get("value") in ("on", "off"):
        if target in read_state()["xdebug"]:
            return danav("xdebug", request["value"], target)
    if action == "db-backup-all":
        return danav("db", "backup-all")
    if action in ("db-create", "db-export"):
        server = request.get("server")
        if server in DB_SERVERS and isinstance(target, str) and DATABASE_NAME.fullmatch(target):
            if action == "db-create":
                return danav("db", "create", target, f"--server={server}")
            (ROOT / "data" / "backups").mkdir(parents=True, exist_ok=True)
            file = f"data/backups/{server}-{target}-{time.strftime('%Y%m%d-%H%M%S')}.sql.gz"
            return danav("db", "export", target, file, f"--server={server}")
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

    def start(self, command, folder):
        self.command = " ".join(["./danav", *command[1:]])
        if folder != ROOT:
            self.command = f"cd {folder.relative_to(ROOT)} && ../../danav {' '.join(command[1:])}"
        threading.Thread(target=self._run, args=(command, folder), daemon=True).start()

    def release(self):
        with self.lock:
            self.running = False

    def _run(self, command, folder):
        code = 1
        try:
            with subprocess.Popen(
                command, cwd=folder, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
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


class Share:
    """A "danav share" that the panel started. It lasts as long as that command runs."""

    def __init__(self, command):
        self.output = ""
        self.stopping = False
        self.process = subprocess.Popen(
            command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, text=True, errors="replace",
        )
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self):
        for line in self.process.stdout:
            self.output = (self.output + line)[-4000:]
        self.process.wait()

    def running(self):
        return self.process.poll() is None

    def stop(self):
        self.stopping = True
        if self.running():
            # danav removes its tunnel when it is told to end.
            self.process.terminate()
            try:
                self.process.wait(timeout=20)
            except subprocess.TimeoutExpired:
                self.process.kill()


SHARES = {}
SHARES_LOCK = threading.Lock()


def read_shares(urls):
    """The shares from the panel and the terminal; urls is what danav says is shared."""
    with SHARES_LOCK:
        # One that ended as asked needs no message. A failed one stays, to say why.
        for name, share in list(SHARES.items()):
            if not share.running() and (share.stopping or share.process.returncode == 0):
                del SHARES[name]
        shares = []
        for name in sorted({*urls, *SHARES}):
            share = SHARES.get(name)
            mine = share is not None
            failed = mine and not share.running()
            shares.append({
                "name": name,
                "url": "" if failed else urls.get(name, ""),
                # Only for the panel's own is it known whether the address is published yet.
                "ready": not mine or "The address works now" in share.output,
                "failed": failed,
                "output": share.output if mine else "",
            })
        return shares


def change_share(request):
    """Starts or stops a share, or raises ValueError."""
    target = request.get("target")
    state = read_state()
    if request.get("stop") is True:
        with SHARES_LOCK:
            share = SHARES.get(target)
        if share:
            share.stop()
        if target in read_state()["shares"]:
            output_of("share", "stop", target)
        elif not share:
            raise ValueError("That project is not shared.")
        return
    emails = request.get("emails")
    names = [p["name"] for p in state["projects"]]
    # "demo" shows details of this PC; danav refuses it too.
    if (target not in names or target == "demo" or not isinstance(emails, list) or len(emails) > 10
            or not all(isinstance(e, str) and EMAIL.fullmatch(e) for e in emails)):
        raise ValueError("That action is not allowed.")
    with SHARES_LOCK:
        if target in state["shares"] or (target in SHARES and SHARES[target].running()):
            raise ValueError("That project is already shared.")
        SHARES[target] = Share(danav("share", target, *[f"--allow-email={e}" for e in emails]))


def panel_state():
    state = read_state()
    return {**state, "shares": read_shares(state["shares"]), "outdated": outdated()}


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

    def read(self, get):
        """Replies with what get() returns, or with why it failed."""
        try:
            self.reply(200, get())
        except ValueError as error:
            self.reply(400, {"error": str(error)})
        except (RuntimeError, OSError, subprocess.TimeoutExpired) as error:
            self.reply(500, {"error": str(error)})

    def do_GET(self):
        url = urlsplit(self.path)
        readers = {
            "/api/state": panel_state,
            "/api/job": JOB.snapshot,
            "/api/databases": read_databases,
            "/api/logs": lambda: read_logs(parse_qs(url.query).get("service", [""])[0]),
        }
        if self.path == "/":
            if self.refused(needs_token=False):
                return
            nonce = secrets.token_urlsafe(16)
            page = STARTED_WITH[1].decode("utf-8").replace("__NONCE__", nonce)
            policy = (f"default-src 'none'; script-src 'nonce-{nonce}'; style-src 'nonce-{nonce}'; "
                      "connect-src 'self'; img-src data:; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
            self.reply(200, page.encode(), "text/html; charset=utf-8",
                       [("Content-Security-Policy", policy)])
        elif url.path in readers:
            if not self.refused():
                self.read(readers[url.path])
        else:
            self.reply(404, {"error": "Not found."})

    def do_POST(self):
        if self.path not in ("/api/run", "/api/share"):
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
        # A share runs on beside other commands, so it is not a job.
        if self.path == "/api/share":
            def change():
                change_share(request)
                return {}
            self.read(change)
            return
        if not JOB.claim():
            self.reply(409, {"error": "Another command is still running."})
            return
        try:
            command, folder = command_for(request)
        except (ValueError, TypeError, RuntimeError, OSError, subprocess.TimeoutExpired) as error:
            JOB.release()
            self.reply(400, {"error": str(error)})
            return
        JOB.start(command, folder)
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
    def end(*_):
        raise KeyboardInterrupt

    # So that shares also end when the panel is told to, or its terminal is closed.
    signal.signal(signal.SIGTERM, end)
    signal.signal(signal.SIGHUP, end)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nPanel stopped.")
    finally:
        server.server_close()
        for share in list(SHARES.values()):
            share.stop()


if __name__ == "__main__":
    os.chdir(ROOT)
    main()
