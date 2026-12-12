"""Fast integrity checks, no rendering or live site required."""

from pathlib import Path
import csv
import io
import json
import os
import subprocess
import tempfile
import threading
import urllib.request as http
import zipfile

from order import db, titles
import serve

os.chdir(Path(__file__).resolve().parent)
cuts = json.loads(Path("reel.json").read_text())
assert len(cuts) == 246 and cuts[0]["start"] == 0 and cuts[-1]["end"] == 14400
assert len(titles) == 10 and len(db) == 237
assert {c["key"] for c in cuts} == set(db) | {f"shot/{n:02d}" for n in range(1, 8)}
assert Path("cover/opening.png").read_bytes()[16:24] == (1920).to_bytes(4, "big") + (
    1080
).to_bytes(4, "big")
assert Path("name.raw").stat().st_size == 1920 * 1080
lines = Path("reel.txt").read_text().splitlines()
with open("Cues.csv", newline="") as stream:
    rows = list(csv.DictReader(stream))
assert len(lines) == len(rows) == len(cuts)
columns = "slug act kind op start end span endspan seed drift look".split()
for i, (cut, line, row) in enumerate(zip(cuts, lines, rows)):
    assert line == " ".join(str(cut[k]) for k in columns), i
    assert int(row["Frame"]) == cut["start"] and row["Source"] == cut["key"], i
    assert row["Chapter"] == titles[cut["act"]]
    if i:
        assert cuts[i - 1]["end"] == cut["start"]
        assert cuts[i - 1]["endspan"] == cut["span"]
    if cut["kind"] != 2:
        entry = db[cut["key"]]
        assert entry["candidate"]["version"] == cut["version"]
        assert entry["slug"] == cut["slug"]
        assert (Path("studies") / (cut["slug"] + ".glsl")).is_file()
        assert all(v > 0 for v in entry["exposure"])
assert len(serve.programs) == len(db)
print("Verified 246 cues, 14,400 frames, 237 source studies and 7 micro life shots.")

for folder in (Path("."), Path("film"), Path("short"), Path("cover"), Path("web")):
    for p in folder.glob("*.py"):
        compile(p.read_text(), str(p), "exec")
    for p in [*folder.glob("*.js"), *folder.glob("*.cjs")]:
        subprocess.run(["node", "--check", p], check=True)
    for p in folder.glob("*.sh"):
        subprocess.run(["bash", "-n", p], check=True)
subprocess.run(["node", "--check"], input=serve.series(), check=True)
for page in ("web/index.html", "web/covers.html", "film/studio.html"):
    code = Path(page).read_text().split("<script>")[-1].split("</script>")[0]
    subprocess.run(["node", "--check"], input=code.encode(), check=True)
assert serve.engine_bundle in Path("film/studio.html").read_text()
for i in range(1, 22):
    for suffix in (".jpg", "-sm.jpg"):
        assert Path(f"web/covers/{i:02d}{suffix}").read_bytes().startswith(b"\xff\xd8")
with zipfile.ZipFile(io.BytesIO(serve.package("covers.zip"))) as archive:
    assert len(archive.namelist()) == 21 and archive.testzip() is None
print("Verified player scripts, offline studio, film tools and all 21 covers.")

# Exercise the real asset handler without touching the working player or selected cover.
with (
    tempfile.TemporaryDirectory() as temp,
    serve.http.ThreadingHTTPServer(("127.0.0.1", 0), serve.Handler) as server,
):
    serve.OUTPUT = Path(temp)
    serve.cover_state = serve.OUTPUT / "cover.txt"
    serve.HOST = "127.0.0.1:" + str(server.server_address[1])
    origin = "http://" + serve.HOST
    threading.Thread(target=server.serve_forever, daemon=True).start()

    def fetch(route, headers=None, data=None):
        request = http.Request(origin + route, headers=headers or {}, data=data)
        with http.urlopen(request, timeout=15) as response:
            return response.read()

    try:
        assert b"life/series.js" in fetch("/")
        assert b"Rain rings on a pond" in fetch("/life/covers.html")
        assert b"LifeSeries" in fetch("/life/series.js")
        assert json.loads(fetch("/life/cover")) == {"id": "21"}
        for cid in ("21", "03", "00"):
            payload = {"id": cid}
            result = fetch(
                "/life/cover",
                {"Origin": origin, "Content-Type": "application/json"},
                json.dumps(payload).encode(),
            )
            assert json.loads(result) == payload
            for suffix in (".jpg", "-sm.jpg"):
                stem = "reverse-engineering-life-10min"
                expected = stem if cid == "00" else "covers/" + cid
                assert (
                    fetch("/life/" + stem + suffix)
                    == Path("web/" + expected + suffix).read_bytes()
                )
        for slug in ("reverse-engineering-life", "reverse-engineering-life-10min"):
            filename = slug + ".mp4"
            sample = bytes(range(128))
            (serve.OUTPUT / filename).write_bytes(sample)
            assert fetch("/life/" + filename, {"Range": "bytes=22-66"}) == sample[22:67]
        assert (
            "reverse-engineering-life-10min"
            in fetch("/life/series.js").decode().splitlines()[0]
        )
    finally:
        server.shutdown()
print("Verified poster selection, player routes and video byte ranges.")
