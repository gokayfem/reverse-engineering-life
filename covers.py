from pathlib import Path
import subprocess as sp

dir = Path("release/life")


def still(frame, name, width):
    p = sp.Popen(["./movie", "1920", "-"], stdin=sp.PIPE, stdout=sp.PIPE)
    p.stdin.write((str(frame) + "\n").encode())
    p.stdin.close()
    sp.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-v",
            "error",
            "-y",
            "-pixel_format",
            "bgra",
            "-video_size",
            "1920x1080",
            "-f",
            "rawvideo",
            "-i",
            "pipe:0",
            "-vf",
            f"scale={width}:-2:flags=lanczos",
            "-frames:v",
            "1",
            "-q:v",
            "2",
            str(dir / (name + ".jpg")),
        ],
        stdin=p.stdout,
        check=True,
    )
    assert p.wait() == 0


if __name__ == "__main__":
    for j, t in enumerate(
        [8.25, 68.5, 142.5, 230, 277.5, 321.0, 361.5, 459.75, 520.8, 589.5]
    ):
        still(round(t * 24), "part-%02d" % (j + 1), 352)
    for width, suffix in [(1920, ""), (384, "-sm")]:
        still(5678, "reverse-engineering-life-10min" + suffix, width)
