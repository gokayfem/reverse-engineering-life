"""Substrate. Original 60-second stereo cue for Reverse Engineering Life."""

import numpy as np, wave

S = 48000
M = S * 60
rng = np.random.default_rng(587)
tau = np.pi * 2
sin = np.sin
exp = np.exp
uni = rng.uniform


def sec(x):
    return np.arange(round(S * x)) / S


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def env(t, atk, dur, tail):
    a = np.clip(t / atk, 0, 1)
    b = np.clip((dur - t) / tail, 0, 1)
    return a * a * (3 - 2 * a) * b * b * (3 - 2 * b)


def band(n, lo, hi, fall=2):
    f = np.fft.rfftfreq(n, 1 / S)
    spec = np.fft.rfft(rng.normal(size=n))
    spec *= np.minimum(1, (f / lo) ** fall) * np.minimum(1, (hi / (f + 0.01)) ** fall)
    z = np.fft.irfft(spec, n=n)
    return z / np.std(z)


mix = np.zeros((M, 2))
bus = np.zeros_like(mix)


def play(pos, data, gain=1, pan=0, send=0.32):
    start = round(pos * S)
    a = max(0, start)
    b = min(M, start + len(data))
    if b <= a:
        return
    data = data[a - start : b - start] * gain
    if data.ndim == 1:
        data = data[:, None] * np.sqrt([0.5 - 0.5 * pan, 0.5 + 0.5 * pan])
    mix[a:b] += data
    bus[a:b] += data * send


def pad(pos, dur, chord, amp, bright=1):
    t = sec(dur)
    for j, key in enumerate(chord):
        n = hz(key)
        for k in range(5):
            p = uni(0, tau)
            w = uni(0.036, 0.137)
            phase = (
                tau * t * n * (1 + uni(-0.003, 0.003)) + 0.24 * sin(tau * w * t + p) + p
            )
            bow = 0.7 + 0.3 * sin(t * w * tau + p)
            z = (
                sin(phase + 0.25 * sin(phase * 2))
                + 0.22 * sin(phase * 2 + 0.7)
                + bright * 0.087 * sin(phase * 4 + 0.6)
                + 0.054 * sin(phase * 3)
            )
            play(
                pos,
                z * bow * env(t, uni(0.4, 2.3), dur, uni(1.65, 3.7)),
                amp / (3 + j * 0.54),
                uni(-0.94, 0.94),
                0.62,
            )


def sub(pos, dur, key, amp, edge=0.08):
    t = sec(dur)
    x = t * tau * hz(key)
    z = sin(x + 0.072 * sin(x)) + 0.18 * sin(2 * x + 0.28) + 0.091 * sin(3 * x)
    play(pos, z * env(t, edge, dur, min(dur * 0.48, 0.57)), amp, 0, 0.042)


def bell(pos, key, amp, pan, length=2.7):
    t = sec(length)
    x = tau * t * hz(key)
    z = (
        sin(x + 0.9 * exp(-t * 12) * sin(2.004 * x))
        + sin(2.002 * x + 0.4) * exp(-t * 4) * 0.21
        + 0.154 * sin(3.014 * x) * exp(-t * 7)
        + 0.083 * sin(x * 5.12) * exp(-t * 15)
    )
    play(pos, z * env(t, 0.004, length, 0.3) * exp(-t * 4 / length), amp, pan, 0.86)


def wash(pos, dur, gain, lo, hi):
    t = sec(dur)
    for side in [-0.79, 0.79]:
        n = band(t.size, lo, hi)
        play(pos, n * env(t, dur * 0.83, dur, dur * 0.17) ** 2, gain, side, 0.68)


def impact(pos, gain=1):
    t = sec(2.6)
    play(
        pos,
        gain
        * (
            sin(tau * (41 * t + 6.4 * (1 - exp(-t * 16)))) * exp(-t * 4) * 0.72
            + band(len(t), 47, 113) * 0.27 * exp(-t * 2.8)
        )
        * env(t, 0.003, 2.6, 0.3),
        0.54,
        0,
        0.35,
    )
    wash(pos - 0.67, 0.78, 0.044 * gain, 110, 2600)


def drop(pos, amp, pan):
    t = sec(0.154)
    k = uni(380, 2850)
    z = sin(tau * k * (t - 0.004 * (1 - exp(-t * 111)))) * 0.85 + 0.146 * band(
        len(t), 400, 6700
    )
    play(
        pos, z * exp(-t * uni(48, 138)) * env(t, 0.00056, 0.154, 0.028), amp, pan, 0.55
    )


def kick(p, a):
    t = sec(0.44)
    x = tau * (49 * t + 1.95 * (1 - exp(-t * 54)) + 1.04 * (1 - exp(-t * 185)))
    z = np.tanh(1.64 * sin(x)) * exp(-t * 11.4) + 0.13 * band(t.size, 3000, 8700) * exp(
        -t * 320
    )
    play(p, z * env(t, 0.00064, 0.44, 0.08), a * 0.62, 0, 0.052)


def snare(p, a):
    t = sec(0.38)
    z = sin(tau * (179 * t + 1.68 * (1 - exp(-t * 61)))) * exp(-t * 27)
    z += 0.72 * band(len(t), 1100, 9600) * (0.8 + 0.2 * sin(t * 260)) * exp(
        -t * 22
    ) + 0.37 * band(len(t), 430, 2750) * exp(-t * 18)
    play(
        p,
        np.tanh(z * 1.17) * env(t, 0.001, 0.38, 0.08),
        0.34 * a,
        uni(-0.13, 0.13),
        0.245,
    )


def hat(p, a, openhat):
    t = sec(0.2)
    z = band(len(t), 6700, 13600) * exp(-t * (21 if openhat else 78))
    play(p, z * env(t, 0.0008, 0.2, 0.04), a * 0.094, uni(-0.56, 0.56), 0.21)


# Bed of movement, little vortices and isolated granules
for j in range(2):
    t = sec(60)
    drift = 0.67 + 0.17 * sin(1.79 * t + j) + 0.14 * sin(0.53 * t + 0.17)
    play(
        0,
        (band(M, 48, 171) * 0.027 + band(M, 600, 1750) * 0.0038)
        * drift
        * env(t, 1.35, 60, 6),
        1,
        [-0.75, 0.75][j],
        0.13,
    )
for a, b, n, g in [
    (0, 8, 173, 0.055),
    (8, 16, 100, 0.051),
    (16, 24, 175, 0.047),
    (24, 40, 201, 0.039),
    (40, 48, 280, 0.048),
    (48, 56, 69, 0.041),
]:
    for i in range(n):
        p = uni(a, b)
        drop(p, g * uni(0.24, 1) ** 2, uni(-0.94, 0.94))
for end in [4, 8, 13, 16, 24, 32, 40, 48, 55.82]:
    wash(end - 2.41, 2.78, 0.023 if end < 30 else 0.038, 430, 2800)
for hit, amp in [
    (0, 0.75),
    (7.97, 0.83),
    (13.07, 0.8),
    (16, 0.65),
    (24, 0.82),
    (32, 0.65),
    (40, 0.9),
    (48, 1.07),
    (55.92, 0.79),
]:
    impact(hit, amp)
# D minor, then the shared upper tones move against a changing bass.
for p, d, ch, g in [
    (0, 10.2, [38, 50, 57, 64, 65, 76], 0.112),
    (6.9, 11.4, [34, 53, 57, 60, 65, 72], 0.123),
    (14.8, 11.3, [38, 50, 57, 64, 69, 77], 0.127),
    (22.4, 11.2, [34, 53, 57, 62, 65, 74], 0.122),
    (30.6, 11, [41, 48, 55, 60, 64, 72], 0.134),
    (38.25, 11.8, [36, 50, 55, 60, 67, 76], 0.16),
    (46.5, 11.4, [38, 50, 57, 62, 64, 77, 81], 0.157),
    (53.9, 5.97, [38, 50, 57, 64], 0.071),
]:
    pad(p, d, ch, g)
for p, d, n in [
    (0, 7.94, 26),
    (8, 4.82, 22),
    (13, 2.94, 29),
    (16, 4, 26),
    (20, 4, 26),
    (24, 4, 22),
    (28, 4, 22),
    (32, 4, 29),
    (36, 4, 29),
    (40, 4, 24),
    (44, 4, 24),
    (48, 7.82, 26),
    (56, 3.5, 26),
]:
    sub(p, d, n, 0.245 if p < 48 else 0.218, 0.13)
for p, n, v in [
    (1, 81, 0.09),
    (2.66, 76, 0.08),
    (5.33, 74, 0.137),
    (8, 65, 0.135),
    (9.66, 69, 0.107),
    (11.33, 76, 0.072),
    (13.015, 74, 0.18),
    (13.15, 81, 0.113),
    (14.68, 84, 0.077),
    (48, 77, 0.137),
    (49.33, 76, 0.104),
    (50, 74, 0.13),
    (52, 69, 0.124),
    (53.66, 64, 0.086),
    (55.93, 62, 0.156),
]:
    bell(p, n, v, uni(-0.51, 0.51), 4.07)
# A repeating pulse splits into sixteenth notes at 180 bpm.
for bar in range(24):
    at = 16 + bar * 4 / 3
    chord = [
        [50, 57, 64, 69, 74, 77, 81, 86],
        [46, 53, 60, 65, 69, 74, 77, 81],
        [53, 60, 64, 67, 72, 76, 79, 84],
        [48, 55, 62, 67, 72, 76, 79, 86],
    ][bar // 6]
    for i, k in enumerate([0, 3, 1, 4, 2, 5, 4, 3]):
        if bar < 6 and i % 2:
            continue
        if bar % 3 == 2:
            k = [0, 2, 4, 6, 3, 7, 5, 2][i]
        if bar >= 18 and i > 4:
            k += 1 if k < 7 else 0
        bell(
            at + i / 6,
            chord[k],
            (0.086 if i % 2 == 0 else 0.049) * (0.81 + 0.14 * sin(bar)),
            0.52 * sin(3.2 * bar + 1.94 * i),
            0.72 + uni(0, 0.4),
        )
    if bar < 6:
        if bar in [0, 2, 4]:
            kick(at, 0.65)
        if bar == 5:
            for i in range(6):
                hat(at + (0.67 + i * 0.083), 0.38 + i * 0.1, False)
        continue
    strength = 0.62 if bar < 12 else 0.79 if bar < 18 else 0.94
    for i in range(16):
        p = at + i / 12
        if bar in [11, 17, 23] and i >= 13:
            continue
        if i == 0 or (i == 10 and bar % 3 != 2) or (bar >= 12 and i == 7 and bar % 2):
            kick(p, strength * (1 if i == 0 else 0.8))
        if i == 4 or (i == 12 and bar >= 12):
            snare(p + 0.005, strength)
        if i == 9 and bar >= 16:
            snare(p, 0.24)
        if i % 2 == 0 or (bar >= 15 and i in (3, 13, 15)):
            hat(
                p + uni(0, 0.004),
                strength * (0.57 if i % 4 != 2 else 1.03),
                i == 6 and bar % 2 == 0,
            )
    if bar % 6 == 5:
        for j in range(4):
            snare(at + 1 + j / 12, 0.24 + j * 0.115)
# Stereo early reflections, then a diffuse, frequency-dependent decay.
for side in range(2):
    for i, d in enumerate([0.113, 0.247, 0.369, 0.496, 0.739]):
        k = int((d + side * 0.013) * S)
        mix[k:, side] += bus[:-k, (i + side) % 2] * (0.21 * 0.74**i)
    t = sec(3.51)
    rev = band(t.size, 230, 4380) * exp(-1.91 * t) * env(t, 0.041, 3.51, 0.17)
    rev *= 0.42 / np.linalg.norm(rev)
    d = np.fft.irfft(
        np.fft.rfft(rev, M + len(t)) * np.fft.rfft(bus[:, side], M + len(t))
    )[:M]
    mix[:, side] += d
mix *= env(sec(60), 0.026, 60, 1.63)[:, None]
mix = np.tanh(1.72 * mix) * 0.94
print("peak", np.max(abs(mix)), "rms", np.mean(mix**2) ** 0.5)
with wave.open("substrate.wav", "wb") as f:
    f.setparams((2, 2, S, 0, "NONE", "not compressed"))
    f.writeframes((mix * 32767).astype("<i2").tobytes())
