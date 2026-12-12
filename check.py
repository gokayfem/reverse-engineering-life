import json, subprocess as sp, zipfile, sys
from pathlib import Path
from order import *

D = Path("release/life")
url = D / "reverse-engineering-life-10min.mp4"


def probe(*args):
    return sp.check_output(["ffprobe", "-v", "error", *args, str(url)])


s = json.loads(probe("-of", "json", "-show_streams", "-show_chapters", "-show_format"))
v, a = s["streams"][:2]
print(
    "Master",
    s["format"]["duration"],
    s["format"]["size"],
    s["format"]["tags"].get("artist"),
    v["codec_name"],
    v["width"],
    v["height"],
    v["r_frame_rate"],
    v["nb_frames"],
    a["codec_name"],
    a["sample_rate"],
    a["channels"],
)
assert (
    v["width"] == 1920
    and v["height"] == 1080
    and v["r_frame_rate"] == "24/1"
    and v["nb_frames"] == "14400"
)
assert (
    float(s["format"]["duration"]) == 600
    and float(v["duration"]) == 600
    and abs(float(a["duration"]) - 600) < 0.01
)
assert a["channels"] == 2 and a["sample_rate"] == "48000"
assert [c["tags"]["title"] for c in s["chapters"]] == titles
assert [float(c["start_time"]) for c in s["chapters"]] == [60 * i for i in range(10)]
pts = sorted(
    int(x)
    for x in probe(
        "-select_streams",
        "v:0",
        "-show_packets",
        "-show_entries",
        "packet=pts",
        "-of",
        "csv=p=0",
    )
    .decode()
    .splitlines()
)
assert pts == [1000 * i for i in range(14400)], [
    (j, p) for j, p in enumerate(pts) if j * 1000 != p
][:5]
r = json.load(open("reel.json"))
assert len(r) == 246 and {v["key"] for v in r} == set(db) | {
    "shot/%02d" % j for j in range(1, 8)
}
assert all(r[j]["end"] == r[j + 1]["start"] for j in range(len(r) - 1))
print("Validated timecodes, approvals, audio tracks and chapter markers.", flush=True)
sp.run(
    [
        "ffmpeg",
        "-v",
        "error",
        "-xerror",
        "-nostdin",
        "-threads",
        "5",
        "-i",
        str(url),
        "-map",
        "0:v:0",
        "-map",
        "0:a:0",
        "-vf",
        "blackdetect=d=0.45:pix_th=0.02,metadata=mode=print:file=levels.txt",
        "-f",
        "null",
        "-",
    ],
    check=True,
)
print("Full decode OK.")
