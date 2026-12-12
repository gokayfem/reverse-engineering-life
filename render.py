"""Offline build for Apple silicon. The input graph and timings are frozen."""

from pathlib import Path
import os, subprocess, json

os.chdir(Path(__file__).resolve().parent)


def run(*argv):
    print(" ", *argv, flush=True)
    subprocess.run(argv, check=True)


for d in ["cut", "plates", "parts", "release/life"]:
    Path(d).mkdir(parents=True, exist_ok=True)
run("sh", "compile.sh")
run("./movie", "640")
if not Path("ascension.wav").exists():
    run("python3", "ascension.py")
if not all(Path("plates/shot-%02d.json" % i).is_file() for i in range(1, 8)):
    run("node", "produce.cjs", "1", "2", "3", "4", "5", "6", "7")
    run("python3", "extract.py")
run("node", "cache.cjs")
records = json.load(open("snapshot.json"))["items"]
for r in records:
    if not Path("plates/" + r["slug"] + ".json").exists():
        raise SystemExit("Incomplete render for " + r["key"] + ". Rerun to resume.")
run("python3", "chapters.py")
run("bash", "mux.sh")
print("Film ready in release/life")
