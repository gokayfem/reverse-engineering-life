import os, time, subprocess, shutil, pathlib

D = pathlib.Path("release/life")


def call(*args):
    subprocess.run(
        ["ffmpeg", "-nostdin", "-loglevel", "error", "-y", *args], check=True
    )


def post(name, t, movie):
    call("-ss", str(t), "-i", movie, "-frames:v", "1", "-q:v", "2", D / (name + ".jpg"))
    call(
        "-i",
        D / (name + ".jpg"),
        "-vf",
        "scale=384:216",
        "-q:v",
        "2",
        D / (name + "-sm.jpg"),
    )


for i, at in enumerate([6.22, 4.34, 4.23, 2.1, 2.4, 2.34, 6.5, 1.92], 1):
    name = "shot-0" + str(i)
    movie = pathlib.Path("cut") / (name + ".mp4")
    for j in range(250):
        if (
            movie.exists()
            and subprocess.call(
                ["ffprobe", "-v", "error", movie], stderr=subprocess.DEVNULL
            )
            == 0
        ):
            break
        time.sleep(2)
    else:
        raise Exception("Not rendered")
    if i == 8:
        break
    print("Clip ready", i, flush=True)
    post(name, at, movie)
    if i == 1:
        post("reverse-engineering-life", 5.94, movie)
L = pathlib.Path("chapters.txt")
L.write_text("".join(f"file 'cut/shot-0{i}.mp4'\n" for i in range(1, 9)))
name = "reverse-engineering-life"
# One HD upload master, stereo sound, fade the colony into the end card.
call(
    "-f",
    "concat",
    "-safe",
    "0",
    "-i",
    L,
    "-i",
    "substrate.wav",
    "-map",
    "0:v:0",
    "-map",
    "1:a:0",
    "-af",
    "volume=-1.3dB",
    "-vf",
    "fade=t=out:st=55.35:d=0.65:enable=lt(t\\,56)",
    "-c:v",
    "libx264",
    "-threads",
    "7",
    "-preset",
    "fast",
    "-crf",
    "16",
    "-maxrate",
    "42M",
    "-bufsize",
    "84M",
    "-g",
    "48",
    "-keyint_min",
    "24",
    "-pix_fmt",
    "yuv420p",
    "-colorspace",
    "bt709",
    "-color_primaries",
    "bt709",
    "-color_trc",
    "bt709",
    "-c:a",
    "aac",
    "-b:a",
    "256k",
    "-movflags",
    "+faststart",
    "-metadata",
    "title=Reverse Engineering Life",
    D / (name + ".mp4"),
)
print("Master ready", flush=True)
