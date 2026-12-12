import json, subprocess as sp, struct, pathlib

p = pathlib.Path("plates")
for i in range(1, 8):
    s = "shot-%02d" % i
    target = p / (s + ".seq")
    with open(target, "wb") as f:
        proc = sp.Popen(
            [
                "ffmpeg",
                "-loglevel",
                "error",
                "-threads",
                "3",
                "-i",
                "cut/" + s + ".mp4",
                "-an",
                "-vf",
                "scale=in_color_matrix=bt709:out_color_matrix=bt601:out_range=full",
                "-threads",
                "2",
                "-pix_fmt",
                "yuvj420p",
                "-q:v",
                "2",
                "-c:v",
                "mjpeg",
                "-f",
                "image2pipe",
                "pipe:1",
            ],
            stdout=sp.PIPE,
        )
        n = 0
        buf = b""
        while data := proc.stdout.read(262144):
            buf += data
            while (j := buf.find(b"\xff\xd9")) != -1:
                img = buf[: j + 2]
                buf = buf[j + 2 :]
                assert img.startswith(b"\xff\xd8")
                f.write(struct.pack("I", len(img)))
                f.write(img)
                n += 1
        assert proc.wait() == 0 and n == 192, (n, len(buf))
    (p / (s + ".json")).write_text(json.dumps(dict(w=1920, n=n, key=s)))
    print(s, target.stat().st_size, flush=True)
