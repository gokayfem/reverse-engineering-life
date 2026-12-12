import json, subprocess, sys, time, datetime
from pathlib import Path

cuts = json.load(open("reel.json"))


def log(*a):
    print(datetime.datetime.now().isoformat(timespec="seconds"), *a, flush=True)


def render(allowed):
    Path("parts").mkdir(exist_ok=True)
    deadline = time.monotonic() + 1600
    while time.monotonic() < deadline:
        pending = False
        for i in allowed:
            stem = "parts/part-%02d" % i
            if Path(stem + ".mp4").exists():
                continue
            pending = True
            a = (i - 1) * 1440
            b = a + 1440
            req = [
                v["slug"]
                for v in cuts
                if v["start"] - v["span"] / 2 < b and v["end"] + v["endspan"] / 2 > a
            ]
            if not all(Path("plates/" + s + ".json").exists() for s in req):
                continue
            log("Encoding", i)
            for attempt in range(3):
                if (
                    subprocess.run(
                        ["bash", "encode.sh", str(a), str(b), stem]
                    ).returncode
                    == 0
                ):
                    break
                log("retry", i, attempt)
                time.sleep(6)
            else:
                raise RuntimeError(i)
            log("Complete", i)
        if not pending:
            return
        time.sleep(2.0)
    raise RuntimeError("Stopped waiting for missing shader renders.")


if __name__ == "__main__":
    render([int(i) for i in sys.argv[1:]] or list(range(1, 11)))
