"""Serve only the film, its source, and the local cover picker on loopback."""

import http.server as http
import io
import json
import mimetypes
import re
import subprocess
import threading
import urllib.parse as url
import zipfile
from pathlib import Path

from film.build import engine_bundle
from order import titles

ROOT = Path(__file__).resolve().parent
WEB = ROOT / "web"
OUTPUT = ROOT / "release" / "life"
HOST = "127.0.0.1:8765"
cover_state = OUTPUT / "cover.txt"
cover_lock = threading.Lock()
programs = {str(p.relative_to(ROOT)) for p in (ROOT / "studies").glob("*.glsl")}


def media_path(name):
    if name.endswith(".mp4"):
        return (ROOT / "cut" if name.startswith("shot-") else OUTPUT) / name
    return WEB / name


def cover_id():
    with cover_lock:
        selected = cover_state.read_text().strip() if cover_state.exists() else "21"
    return selected if re.fullmatch(r"(?:[01][0-9]|2[01])", selected) else "21"


def series():
    cues = []
    for shot in json.loads((ROOT / "reel.json").read_text()):
        name = shot["name"]
        key = shot["key"].replace("shot/", "life/")
        if shot["kind"] == 3:
            name = ["Cell walls", "Vesicles", "Interference film"][shot["seed"] % 3]
            key = None
        cues.append([shot["start"] / 24, name, key])
    slugs = ["reverse-engineering-life", "reverse-engineering-life-10min"]
    slugs.extend(f"shot-{i:02d}" for i in range(1, 8))
    ready = [slug for slug in slugs if media_path(slug + ".mp4").is_file()]
    settings = (
        f"const rendered={json.dumps(ready)};\n"
        f"const filmChapters={json.dumps(titles)};\n"
        f"const filmCues={json.dumps(cues)};\n"
    )
    # Use the same micro-life engine as the standalone studio.
    return (settings + engine_bundle + (WEB / "player.js").read_text()).encode()


def package(name):
    if name != "covers.zip":
        # Limit the source download to a committed snapshot. Local settings stay local.
        ref = "HEAD:film" if name == "source.zip" else "HEAD"
        return subprocess.check_output(
            [
                "git",
                "archive",
                "--format=zip",
                "--prefix=Reverse Engineering Life/",
                ref,
            ],
            cwd=ROOT,
        )
    buffer = io.BytesIO()
    picks = json.loads((ROOT / "cover/picks.json").read_text())
    with zipfile.ZipFile(buffer, "w") as archive:
        for i, (_, title, _) in enumerate(picks, 1):
            filename = f"{i:02d}-{title.lower().replace(' ', '-')}.jpg"
            archive.write(WEB / "covers" / f"{i:02d}.jpg", filename)
        archive.write(WEB / "covers/21.jpg", "21-rain-rings-on-a-pond.jpg")
    return buffer.getvalue()


class Handler(http.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, b, t):
        self.send_response(200)
        self.send_header("Content-Type", t)
        self.send_header("Cache-Control", "no-cache")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def life_asset(self, name, head=False):
        if not re.fullmatch(
            r"(?:series\.js|life\.css|covers\.html|covers\.zip|covers/(?:0[1-9]|1[0-9]|2[01])(?:-sm)?\.jpg|source\.zip|feature-source\.zip|part-(?:0[1-9]|10)\.jpg|(?:shot-0[1-7]|reverse-engineering-life(?:-10min)?)(?:-sm\.jpg|\.mp4|\.jpg))",
            name,
        ):
            return self.send_error(404)
        # The two stable poster URLs always resolve to the same selection.
        if name in (
            "reverse-engineering-life-10min.jpg",
            "reverse-engineering-life-10min-sm.jpg",
        ):
            cid = cover_id()
            if cid != "00":
                name = (
                    "covers/"
                    + cid
                    + ("-sm.jpg" if name.endswith("-sm.jpg") else ".jpg")
                )
        file = media_path(name)
        if not file.is_file():
            return self.send_error(404)
        size = file.stat().st_size
        start, end = 0, size - 1
        partial = self.headers.get("Range")
        if partial:
            match = re.fullmatch(r"bytes=(\d{0,16})-(\d{0,16})", partial)
            if match and any(match.groups()):
                a, b = match.groups()
                if a:
                    start = int(a)
                    end = min(end, int(b)) if b else end
                else:
                    start = max(0, size - int(b))
            else:
                start = size
            if start > end:
                self.send_response(416)
                self.send_header("Content-Range", f"bytes */{size}")
                self.end_headers()
                return
        self.send_response(206 if partial else 200)
        self.send_header("Accept-Ranges", "bytes")
        if partial:
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.send_header(
            "Content-Type", mimetypes.guess_type(name)[0] or "application/octet-stream"
        )
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Content-Length", str(end - start + 1))
        self.end_headers()
        if head:
            return
        try:
            with file.open("rb") as media:
                media.seek(start)
                while start <= end:
                    chunk = media.read(min(256 * 1024, end - start + 1))
                    if not chunk:
                        break
                    start += len(chunk)
                    self.wfile.write(chunk)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def do_HEAD(self):
        if self.headers.get("Host") != HOST:
            return self.send_error(403)
        path = url.urlsplit(self.path).path.strip("/")
        if path.startswith("life/"):
            return self.life_asset(path[5:], True)
        self.send_error(404)

    def do_GET(self):
        if self.headers.get("Host") != HOST:
            return self.send_error(403)
        path = url.urlsplit(self.path).path.strip("/")
        if path == "life/cover":
            return self.send(
                json.dumps({"id": cover_id()}).encode(), "application/json"
            )
        if not path:
            return self.send(
                (WEB / "index.html").read_bytes(), "text/html; charset=utf-8"
            )
        if path == "life/series.js":
            return self.send(series(), "text/javascript; charset=utf-8")
        if path in ("life/source.zip", "life/feature-source.zip", "life/covers.zip"):
            if path != "life/covers.zip" and not (ROOT / ".git").exists():
                self.send_response(302)
                self.send_header(
                    "Location",
                    "https://github.com/gokayfem/reverse-engineering-life/archive/refs/heads/main.zip",
                )
                self.end_headers()
                return
            return self.send(package(path[5:]), "application/zip")
        if path in programs:
            return self.send((ROOT / path).read_bytes(), "text/plain; charset=utf-8")
        if path.startswith("life/"):
            return self.life_asset(path[5:])
        self.send_error(404)

    def do_POST(self):
        if (
            self.headers.get("Origin") != "http://" + HOST
            or self.headers.get("Host") != HOST
        ):
            return self.send_error(403)
        if (
            self.path != "/life/cover"
            or self.headers.get("Content-Type") != "application/json"
        ):
            return self.send_error(403)
        try:
            n = int(self.headers.get("Content-Length", 0))
            if not 0 < n <= 1024:
                return self.send_error(400)
            a = json.loads(self.rfile.read(n))
        except (ValueError, UnicodeError):
            return self.send_error(400)
        if self.path == "/life/cover":
            cid = a.get("id") if isinstance(a, dict) else None
            if not isinstance(cid, str) or not re.fullmatch(
                r"(?:0[0-9]|1[0-9]|2[01])", cid
            ):
                return self.send_error(400)
            if cid != "00" and not all(
                (WEB / "covers" / (cid + suffix)).is_file()
                for suffix in (".jpg", "-sm.jpg")
            ):
                return self.send_error(404)
            with cover_lock:
                cover_state.write_text(cid)
            return self.send(json.dumps({"id": cid}).encode(), "application/json")


if __name__ == "__main__":
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with http.ThreadingHTTPServer(("127.0.0.1", 8765), Handler) as server:
        print(f"Open http://{HOST}/", flush=True)
        server.serve_forever()
