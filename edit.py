from order import *
import random, math, struct
from PIL import Image, ImageFont, ImageDraw

# Dissolve lengths, in 24 fps frames. These center on the score grid.
spans = dict(
    W=23, J=39, H=31, F=30, L=20, M=5, C=29, R=26, D=25, K=20, N=40, P=21, S=26, B=31
)
rng = random.Random(464)
cuts = []
original = {
    "materials/13": 636,
    "fur/01": 709,
    "fur/02": 775,
    "fur/03": 122,
    "sculpt/06": 800,
    "fur/05": 663,
    "fur/06": 634,
    "fur/07": 80,
    "fur/08": 170,
    "fur/09": 690,
    "fur/10": 114,
    "fur/04": 159,
    "materials/01": 759,
    "sculpt/11": 570,
}
for act, track in enumerate(order):
    rows = [list(parse(x)) for x in track.split()]
    d = 120 - sum(x[1] for x in rows)
    if act == 7:
        priority = lambda j: (-rows[j][1], rng.random())
    else:
        priority = lambda j: (
            rows[j][0].startswith("shot/"),
            abs(rows[j][1] - 5),
            rng.random(),
        )
    for j in sorted(range(len(rows)), key=priority)[: abs(d)]:
        rows[j][1] += 1 if d > 0 else -1
    beats = 0
    for j, (k, beatsize, op) in enumerate(rows):
        start = 1440 * act + beats * 12
        kind = (
            1
            if k.startswith("terrain/")
            else 2
            if k.startswith("shot/")
            else 3
            if k.startswith("fur/")
            or k in ["materials/13", "sculpt/11", "sculpt/06", "materials/01"]
            else 0
        )
        if act == 8 and op in "FKL":
            mult = 0.79
        else:
            mult = rng.uniform(0.82, 1.16)
        frames = round(spans[op] * mult)
        if start == 0:
            frames = 0
        if j == 0 and start > 0:
            frames = min(40, frames + 8)
        if k == "mechanical/08":
            frames = 37
        if k == "shot/07":
            frames = 42
        if k == "shot/01":
            frames = 40
        if k == "shot/02":
            frames = 0
        slug = k.replace("/", "-")
        name = (
            db[k]["title"]
            if k in db
            else [
                "Condensation",
                "First division",
                "Inheritance",
                "Selection",
                "Chemical trails",
                "Tidal bloom",
                "Colony",
            ][int(k[-2:]) - 1]
        )
        ver = db[k]["candidate"]["version"] if k in db else "micro-life"
        v = dict(
            key=k,
            slug=slug,
            act=act,
            kind=kind,
            name=name,
            version=ver,
            op=op,
            start=start,
            duration=beatsize * 12,
            span=frames,
            seed=rng.randint(11, 997),
            drift=rng.choice([-1, 1]) * rng.uniform(0.04, 0.12),
        )
        if k == "mechanical/08":
            v.update(drift=-0.12, seed=654)
        if kind == 1:
            v["drift"] *= 1.34
        if k in [
            "materials/05",
            "sculpt/16",
            "mechanical/05",
            "volumes/35",
            "materials/14",
        ]:
            v["drift"] *= 0.38
        if kind == 2:
            v["drift"] *= 0.45
        if k in original:
            v["seed"] = original[k]
        cuts.append(v)
        beats += beatsize
    assert beats == 120
assert set(db).issubset({v["key"] for v in cuts})
for j, v in enumerate(cuts):
    prev = cuts[j - 1]
    nxt = cuts[j + 1] if j + 1 < len(cuts) else None
    length = min(v["duration"], prev["duration"])
    v["span"] = min(v["span"], int(length * 0.84))
for j, v in enumerate(cuts):
    v["end"] = v["start"] + v["duration"]
    v["endspan"] = cuts[j + 1]["span"] if j + 1 < len(cuts) else 0
    v["look"] = (
        1
        if v["kind"] == 1 or v["key"] in ["sculpt/01"]
        else 2
        if v["kind"] == 2
        else 3
        if v["key"].startswith(("construction/", "mechanical/", "sculpt/"))
        else 0
    )
print(
    "Shots",
    len(cuts),
    "frames",
    cuts[-1]["end"],
    "abstract",
    sum(v["kind"] == 3 for v in cuts),
)
Path("reel.txt").write_text(
    "".join(
        " ".join(
            str(v[k])
            for k in [
                "slug",
                "act",
                "kind",
                "op",
                "start",
                "end",
                "span",
                "endspan",
                "seed",
                "drift",
                "look",
            ]
        )
        + "\n"
        for v in cuts
    )
)
Path("reel.json").write_text(json.dumps(cuts, indent=1))
Path("markers.ffmeta").write_text(
    ";FFMETADATA1\ntitle=Reverse Engineering Life\nartist=gokaygokay\n"
    + "".join(
        f"[CHAPTER]\nTIMEBASE=1/1000\nSTART={j * 60000}\nEND={(j + 1) * 60000}\ntitle={s}\n"
        for j, s in enumerate(titles)
    )
)
# A typographic matte for the opening. Render text at double resolution.
im = Image.new("L", (3840, 2160))
draw = ImageDraw.Draw(im)


def type_line(text, pt, y, space):
    font = ImageFont.truetype("/System/Library/Fonts/HelveticaNeue.ttc", pt * 2)
    widths = [font.getlength(c) for c in text]
    x = (3840 - sum(widths) - (len(text) - 1) * space * 2) * 0.5
    for w, c in zip(widths, text):
        draw.text((x, y * 2), c, font=font, anchor="lm", fill=255)
        x += w + space * 2


type_line("REVERSE ENGINEERING LIFE", 44, 813, 12)
type_line("gokaygokay", 46, 180, 6)
Path("name.raw").write_bytes(
    im.resize((1920, 1080), Image.Resampling.LANCZOS).tobytes()
)

import csv, io

ops = dict(
    H="Horizon",
    L="Luminance",
    R="Ripple",
    J="Bearing to cap",
    P="Aperture",
    S="Spiral",
    D="Radial dive",
    F="Advection",
    N="Particle cloud",
    B="Nucleation",
    C="Cell division",
    K="Fracture",
    W="Weave",
    M="Match",
)
csvfile = io.StringIO()
w = csv.writer(csvfile)
w.writerow(
    [
        "Shot",
        "Scene",
        "Timecode",
        "Frame",
        "Chapter",
        "Source",
        "Version",
        "Treatment",
        "Incoming transition",
        "Transition frames",
    ]
)
for j, v in enumerate(json.load(open("reel.json"))):
    s = v["start"]
    m, sf = divmod(s, 1440)
    t, f = divmod(sf, 24)
    w.writerow(
        [
            j + 1,
            v["name"],
            f"00:{m:02}:{t:02}:{f:02}",
            s,
            titles[v["act"]],
            v["key"],
            v["version"],
            ["Standard", "Landscape", "Micro life", "Pigment only"][v["kind"]],
            ops[v["op"]] if j else "Fade in",
            v["span"],
        ]
    )
Path("Cues.csv").write_bytes(csvfile.getvalue().encode("utf8"))
