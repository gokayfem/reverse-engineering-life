"""Ascension. A choral and rhythmic arrangement of Conservation at 120 BPM.

The tuning, formants, impulse responses and drum sounds are synthesized here.
Times in the arrangement are seconds. One bar lasts two seconds.
"""

import argparse
from functools import lru_cache
from pathlib import Path
import subprocess
import sys
import wave

import numpy as np
from score import chords, paths, voicing

SR = 48000
TWO_PI = 2 * np.pi
# Each chapter has its own swell. The lower values open space in the beat.
ENERGY = [
    [
        (0, 0.35),
        (3, 0.49),
        (6, 0.74),
        (10, 0.86),
        (18, 0.96),
        (33, 0.78),
        (35, 0.36),
        (40, 0.52),
        (42, 0.93),
        (52, 0.99),
        (56, 0.8),
        (59, 0.35),
    ],
    [
        (0, 0.88),
        (12, 0.98),
        (18, 0.62),
        (23, 0.72),
        (26, 0.98),
        (34, 0.89),
        (36, 0.35),
        (40, 0.44),
        (44, 0.94),
        (54, 0.99),
        (58, 0.55),
    ],
    [
        (0, 0.49),
        (6, 0.67),
        (9, 0.78),
        (15, 0.92),
        (24, 0.55),
        (27, 0.34),
        (31, 0.56),
        (32, 0.82),
        (44, 0.98),
        (51, 0.71),
        (55, 0.37),
        (59, 0.29),
    ],
    [
        (0, 0.21),
        (7, 0.35),
        (13, 0.54),
        (17, 0.73),
        (26, 0.68),
        (31, 0.42),
        (37, 0.36),
        (40, 0.71),
        (43, 0.89),
        (44, 0.39),
        (49, 0.23),
        (52, 0.63),
        (59, 0.95),
    ],
    [
        (0, 1),
        (14, 0.94),
        (16, 0.62),
        (20, 0.78),
        (24, 1),
        (38, 0.98),
        (40, 0.46),
        (46, 0.66),
        (48, 0.93),
        (55, 1),
        (59, 0.56),
    ],
    [
        (0, 0.81),
        (7, 0.94),
        (14, 0.74),
        (16, 0.41),
        (20, 0.52),
        (23, 0.87),
        (30, 0.99),
        (42, 0.87),
        (46, 0.51),
        (50, 0.36),
        (54, 0.72),
        (58, 0.61),
    ],
    [
        (0, 0.37),
        (8, 0.23),
        (13, 0.39),
        (17, 0.74),
        (25, 0.85),
        (31, 0.68),
        (34, 0.34),
        (39, 0.24),
        (42, 0.57),
        (47, 0.78),
        (52, 0.94),
        (58, 0.67),
    ],
    [
        (0, 0.66),
        (7, 0.81),
        (14, 0.91),
        (19, 0.66),
        (23, 0.81),
        (25, 0.98),
        (34, 0.88),
        (36, 0.52),
        (40, 0.37),
        (42, 0.81),
        (46, 0.89),
        (54, 0.98),
        (59, 0.61),
    ],
    [
        (0, 0.91),
        (7, 1),
        (16, 0.88),
        (21, 0.77),
        (24, 0.93),
        (31, 1),
        (35, 0.52),
        (36, 0.23),
        (41, 0.29),
        (43, 0.69),
        (44, 1),
        (54, 0.97),
        (59, 0.81),
    ],
    [
        (0, 1),
        (12, 0.96),
        (16, 0.87),
        (18, 0.53),
        (22, 0.29),
        (24, 0.67),
        (28, 0.91),
        (30, 1),
        (43, 1),
        (45, 0.97),
        (46, 0.84),
        (50, 0.63),
        (53, 0.31),
        (56, 0.06),
        (59, 0),
    ],
]

# The repeated top line moves from D minor into D major in the last chapter.
THEMES = {
    0: [
        (0.06, 81, 1.5),
        (1.50, 74, 0.9),
        (2.25, 76, 0.83),
        (3, 81, 2.1),
        (5.5, 83, 0.62),
        (6, 81, 1.7),
        (8, 76, 1.45),
        (9.5, 74, 1.45),
        (18, 77, 1.75),
        (19.5, 74, 1.1),
        (20.5, 72, 1.65),
        (22, 74, 2.45),
        (24.5, 69, 1.3),
        (26, 70, 2.5),
        (29, 74, 2),
        (31, 76, 1.2),
        (32, 77, 2.4),
    ],
    2: [
        (0, 72, 2.35),
        (2.5, 69, 1.5),
        (4, 77, 1.75),
        (5.5, 76, 1.4),
        (7, 74, 1.5),
        (8.5, 67, 3.0),
        (12, 72, 1.8),
        (14, 74, 2.2),
    ],
    3: [
        (44.5, 69, 2.3),
        (47.5, 74, 2.8),
        (51, 76, 1.45),
        (52.5, 77, 2.35),
        (55, 81, 1.6),
        (57, 76, 1.5),
        (58.5, 74, 1.5),
    ],
    4: [
        (0, 81, 1.7),
        (1.5, 74, 1),
        (2.25, 76, 0.8),
        (3, 77, 1.3),
        (4.5, 81, 2.2),
        (7, 76, 0.8),
        (8, 77, 2.7),
        (11, 74, 1.3),
        (12, 76, 2.2),
        (14.5, 74, 1.6),
        (24, 69, 2.5),
        (27, 72, 1.15),
        (28, 74, 2.8),
        (31, 77, 1.2),
        (32, 81, 3.5),
        (36, 79, 1.7),
        (38, 76, 1.7),
    ],
    5: [
        (22.5, 71, 1.7),
        (24, 74, 2.75),
        (27, 76, 2.4),
        (30, 78, 2.7),
        (33, 81, 2.8),
        (36, 78, 2),
        (38, 79, 3),
        (41.5, 76, 2.3),
        (44, 74, 2.4),
    ],
    6: [
        (1.5, 69, 2.6),
        (4.5, 78, 3.2),
        (8.5, 76, 2.2),
        (11, 74, 2),
        (13, 69, 3.4),
        (17, 67, 4.8),
    ],
    8: [
        (44, 81, 1.5),
        (45.5, 77, 1),
        (46.25, 76, 1.25),
        (48, 74, 3.2),
        (51.5, 72, 1.2),
        (53, 70, 2.1),
        (56, 73, 2),
        (58, 76, 1.6),
    ],
    9: [
        (0, 77, 1.5),
        (1.5, 81, 2.45),
        (4, 76, 1.85),
        (6, 74, 2.4),
        (8.5, 77, 2.7),
        (12, 81, 2.3),
        (14.5, 84, 1.8),
        (16, 81, 2),
        (18, 79, 3),
        (24, 74, 2.4),
        (26.5, 76, 1.65),
        (28, 79, 2.45),
        (30, 78, 1.4),
        (31.5, 81, 2.8),
        (34, 86, 3.25),
        (37.5, 83, 2.9),
        (40, 81, 1.55),
        (41.5, 79, 2.3),
        (43.5, 76, 2.1),
        (45.5, 78, 3.2),
        (49, 81, 2.6),
        (52, 76, 1.65),
        (53.5, 74, 4.4),
    ],
}
LIFTS = [
    (6, 18, 42),
    (0, 24, 44),
    (8, 32),
    (15, 44, 52),
    (0, 24, 48),
    (0, 22.5, 30),
    (17, 42),
    (12, 24, 42),
    (0, 24, 44),
    (0, 24, 30, 45.5),
]


def gain(a, t):
    x, y = zip(*ENERGY[a])
    return np.interp(t, x, y)


def seconds(d, sr=SR):
    return np.arange(round(d * sr)) / sr


def ease(x):
    u = np.clip(x, 0.0, 1.0)
    return u * u * (3 - 2 * u)


def envelope(t, rise, fall):
    return ease(t / rise) * ease((t[-1] - t) / fall)


def freq(note):
    return 440 * 2 ** ((note - 69) / 12)


def add(track, t, sound, level, pan=0):
    start = round((t + 3) * SR)
    left = max(0, -start)
    right = min(len(sound), len(track) - start)
    if left >= right:
        return
    sig = sound[left:right]
    if sig.ndim == 1:
        track[start + left : start + right, 0] += sig * (
            level * np.sqrt(0.5 - 0.5 * pan)
        )
        track[start + left : start + right, 1] += sig * (
            level * np.sqrt(0.5 + 0.5 * pan)
        )
    else:
        track[start + left : start + right] += level * sig


def noise(rng, t, low, high):
    n = len(t)
    f = np.fft.rfftfreq(n, 1 / SR)
    spectrum = np.fft.rfft(rng.normal(size=n))
    spectrum *= np.minimum(1, (f / low) ** 3) * np.minimum(1, (high / (f + 0.01)) ** 3)
    y = np.fft.irfft(spectrum, n)
    return y / y.std()


# One glottal cycle, with three soft vowel resonances and a breathy rolloff.
@lru_cache(None)
def vowels(key, mode):
    fundamental = freq(key)
    ring = np.arange(2048) * TWO_PI / 2048
    signal = np.zeros_like(ring)
    centers = [
        ((390, 130, 1.1), (860, 175, 0.39), (2380, 405, 0.07)),
        ((716, 185, 1.0), (1210, 166, 0.55), (2720, 380, 0.14)),
        ((530, 163, 1.0), (1690, 260, 0.38), (2510, 330, 0.09)),
    ][mode]
    for h in range(1, int(6500 / fundamental) + 1):
        color = sum(
            amp * np.exp(-0.5 * ((h * fundamental - f) / width) ** 2)
            for f, width, amp in centers
        )
        signal += (0.18 + color) * np.sin(ring * h + 0.12 * h * h) / h**0.98
    return signal / (signal.std() * 1.414)


def choir(rng, target, start, dur, key, level, pan, brightness, solo=False):
    # The ensemble has independent slow drift, vibrato, breath and stereo position.
    t = seconds(dur, 16000)
    fundamental = freq(key)
    size = 5 if solo else 4
    audio = np.zeros((len(t), 2))
    a, b = vowels(key, 0), vowels(key, 1 if not solo else 2)
    opening = (0.17 + 0.66 * brightness) * (
        0.69 + 0.28 * np.sin(t * 1.58 + start) + 0.03 * np.sin(t * 5.0)
    )
    for j in range(size):
        rate = rng.uniform(4.65, 5.38)
        phase = rng.uniform(0, TWO_PI)
        cents = (j - (size - 1) / 2) * (2.7 if solo else 5.0) + rng.uniform(-1.0, 1.0)
        cycles = t * fundamental * 2 ** (cents / 1200) + phase
        cycles += (
            0.000155 * fundamental * np.sin(TWO_PI * rate * t + phase) * ease(t / 0.46)
        )
        cycles += (
            0.00061 * fundamental * np.sin(TWO_PI * rng.uniform(0.21, 0.42) * t + phase)
        )
        cycles += 0.0017 * fundamental * np.exp(-t * 12)
        ix = (cycles * 2048).astype(np.int32) & 2047
        v = (a[ix] * (1 - opening) + b[ix] * opening) * (
            0.84 + 0.16 * np.sin(t * 2.2 + phase)
        )
        place = np.clip(pan + (-1) ** j * rng.uniform(0.27, 0.62), -0.96, 0.96)
        audio[:, 0] += v * np.sqrt(0.5 - 0.5 * place)
        audio[:, 1] += v * np.sqrt(0.5 + 0.5 * place)
    audio *= envelope(t, 0.125 if solo else 0.85, 0.56 if solo else 1.32)[
        :, None
    ] / np.sqrt(size)
    # Bandlimited interpolation at the project rate.
    up = np.fft.irfft(np.fft.rfft(audio, axis=0), len(t) * 3, axis=0) * 3
    add(target, start, up, level)


@lru_cache(None)
def harp(k, kind):
    t = seconds(1.14)
    x = TWO_PI * t * freq(k)
    f = [6.5, 12.0, 8.5][kind]
    y = np.sin(x + 0.69 * np.sin(2.002 * x) * np.exp(-27 * t))
    y += 0.52 * np.sin(2.001 * x + 0.3) * np.exp(-9 * t) + 0.22 * np.sin(
        3.003 * x
    ) * np.exp(-18 * t)
    y += 0.32 * np.sin(0.9983 * x + 0.55) + 0.15 * np.sin(4.003 * x + 0.1) * np.exp(
        -32 * t
    )
    return y * np.exp(-f * t) * envelope(t, 0.003, 0.22)


@lru_cache(None)
def bass(key, length):
    t = seconds(length)
    hz = freq(key)
    phase = TWO_PI * hz * t
    y = (
        np.sin(phase)
        + 0.33 * np.sin(phase * 2 + 0.1)
        + 0.19 * np.sin(phase * 3 + 0.24)
        + 0.16 * np.sin(phase * 4.008 + 0.9) * np.exp(-10 * t)
        + 0.12 * np.sin(phase * 6.02) * np.exp(-20 * t)
    )
    return (
        np.tanh(y * 1.21) * envelope(t, 0.012, 0.071) * (0.88 + 0.12 * np.exp(-8 * t))
    )


def beat(rng):
    t = seconds(0.49)
    ph = TWO_PI * (
        48 * t + 2.78 * (1 - np.exp(-t * 42)) + 1.08 * (1 - np.exp(-t * 152))
    )
    body = np.tanh(1.52 * np.sin(ph) + 0.27 * np.sin(ph * 2) * np.exp(-14 * t))
    return (
        body * np.exp(-8.4 * t) + 0.20 * noise(rng, t, 1600, 7200) * np.exp(-280 * t)
    ) * envelope(t, 0.0006, 0.095)


def room(track, rng):
    """Diffuse church tail with stereo predelay and a dotted-eighth return."""
    n = 2**22
    out = np.zeros_like(track)
    for channel in range(2):
        t = seconds(6.4)
        ir = noise(rng, t, 250, 5100) * np.exp(-t * 1.18) + 0.65 * noise(
            rng, t, 530, 2300
        ) * np.exp(-t * 0.91)
        ir *= envelope(t, 0.087, 1.0)
        ir *= 0.58 / np.linalg.norm(ir)
        out[:, channel] = np.fft.irfft(
            np.fft.rfft(track[:, channel], n) * np.fft.rfft(ir, n), n
        )[: len(track)]
        for j, delay in enumerate((0.375, 0.75, 1.125, 1.5)):
            d = round((delay + 0.008 * channel) * SR)
            out[d:, channel] += track[:-d, (channel + j + 1) % 2] * 0.28 * 0.57**j
    return out


def chapter(a):
    rng = np.random.default_rng(4567 + a)
    n = 70 * SR
    air = np.zeros((n, 2), np.float32)
    rhythm = np.zeros_like(air)
    cloud = np.zeros_like(air)
    duck = np.zeros(n, np.float32)
    for j, (p, token) in enumerate(paths[a]):
        chord = chords[token]
        end = paths[a][j + 1][0] if j + 1 < len(paths[a]) else (57 if a == 9 else 60)
        energy = gain(a, p)
        # Carry a close third against an open octave in the upper voices.
        for k, idx in enumerate([2, 3, 4, 5]):
            note = chord[idx]
            choir(
                rng,
                cloud,
                p - 1 + (k % 2) * 0.125,
                end - p + 2.5,
                note,
                (0.057 + 0.035 * energy) * [0.82, 0.75, 1.0, 0.8][k],
                [-0.23, 0.35, -0.42, 0.26][k],
                energy,
            )
    for p, k, d in THEMES.get(a, []):
        choir(
            rng,
            air,
            p - 0.06,
            round((d + 0.55) * 8) / 8,
            k,
            0.106 if a != 9 else 0.125,
            0.04,
            0.84,
            True,
        )
        add(air, p, harp(k, 0), 0.057, -0.12)
    # High bell over the first breath and a reversed rush before each main lift.
    for p in LIFTS[a]:
        for shift in [-0.72, 0.72]:
            t = seconds(3.4)
            z = noise(rng, t, 900, 9500) * envelope(t, 3.0, 0.3) ** 3
            add(air, p - 3.13, z, 0.031, shift)
            t = seconds(3.8)
            z = noise(rng, t, 4000, 11500) * envelope(t, 0.017, 1.0) * np.exp(-t * 1.46)
            add(air, p, z, 0.034, shift)
        add(air, p, harp(voicing(a, p)[5] + 12, 0), 0.079, 0.26)
    # A high glass cascade leads into the bigger waves of sound.
    # The final reprise climbs a full octave above the first bell.
    for accent in LIFTS[a]:
        if gain(a, accent) < 0.70:
            continue
        harmony = voicing(a, accent)
        for j, degree in enumerate((1, 2, 3, 4, 5, 6)):
            moment = accent - 0.75 + j * 0.125
            note = harmony[degree] + 12
            ping = harp(note, 0)
            add(air, moment, ping, (0.04 + 0.011 * j), -0.72 + 0.28 * j)
            add(air, moment + 0.375, ping, 0.033, 0.68 - 0.25 * j)
        t = seconds(4.0)
        phase = TWO_PI * freq(harmony[5] + 12) * t
        glint = (
            np.sin(phase) + 0.62 * np.sin(1.0013 * phase) + 0.21 * np.sin(phase * 2.002)
        )
        add(
            air,
            accent,
            glint * envelope(t, 0.006, 1.5) * np.exp(-0.93 * t),
            0.066,
            0.32,
        )
    # Arpeggios interlock with the sustained line. Different accent lengths
    # keep each chapter's motion tied to its pictures.
    phrases = [
        [1, 3, 5, 4, 2, 4, 6, 3, 2, 5, 3, 4, 1, 3, 6, 5],
        [2, 5, 3, 2, 4, 3, 5, 6, 1, 3, 5, 2, 3, 4, 6, 4],
        [1, 3, 4, 5, 3, 6, 5, 2, 3, 4, 2, 6, 5, 4, 3, 2],
    ]
    pattern = phrases[a % 3]
    for i in range(480):
        p = i * 0.125
        e = gain(a, p)
        if a == 9 and p >= 53.5:
            break
        if i % 2 and (e < 0.88 or i % 16 not in (3, 9, 11, 15)):
            continue
        if e < 0.64 and i % 4 not in (0,):
            continue
        if e < 0.4 and i % 16 not in (0, 6):
            continue
        chord = voicing(a, p)
        key = chord[pattern[(i // 2 + (i % 2) * 3) % 16]]
        if key < 57:
            key += 12
        if i % 16 == 14 or i % 2:
            key += 12
        accent = [1.0, 0.65, 0.88, 1.28, 0.77, 1.03, 1.17, 0.62][i // 2 % 8]
        level = (0.020 + 0.090 * e) * accent * (0.61 if i % 2 else 1)
        add(air, p, harp(key, a % 3), level, 0.62 * np.sin(i * 1.16))
    # Formant layers, harp, cloud and the offbeat bass follow the pump.
    drum = beat(rng)
    for i in range(120):
        p = i * 0.5
        e = gain(a, p)
        if a == 9 and p >= 53.5:
            break
        bar = i // 4
        silent = e < 0.32 or (e < 0.52 and i % 4) or (e < 0.69 and i % 2)
        if i % 16 == 15 and bar % 8 == 7:
            silent = True
        if a in (1, 4, 7) and i % 16 in (10, 14) and e < 0.9:
            silent = True
        if not silent:
            strength = (0.36 + 0.57 * e) * (0.99 if i % 4 == 0 else 0.91)
            add(rhythm, p, drum, strength, 0)
            idx = round((p + 3) * SR)
            t = seconds(0.49)
            swell = (
                ease(t / 0.007)
                * np.exp(-np.maximum(t - 0.052, 0) * 8.8)
                * envelope(t, 0.001, 0.12)
            )
            duck[idx : idx + len(t)] = swell * (0.18 + 0.54 * e)
        if e < 0.43:
            continue
        root = voicing(a, p)[0]
        if root > 35:
            root -= 12
        when = [(0.112, 0.365, 1.0)]
        if i % 4 == 3 and e > 0.78:
            when = [(0.085, 0.18, 0.86), (0.29, 0.194, 0.91)]
        if a in [2, 4, 8] and i % 8 in [1, 2, 5] and e > 0.81:
            when = [(0.078, 0.225, 1.0), (0.343, 0.14, 0.81)]
        for j, (dt, length, amp) in enumerate(when):
            key = root + int(j and i % 8 == 7) * 12
            add(cloud, p + dt, bass(key, length), 0.38 * e * amp)
        if e > 0.55:
            t = seconds(0.235)
            h = (
                noise(rng, t, 6600, 12900)
                * np.exp(-t * (16 if i % 4 == 3 else 25))
                * envelope(t, 0.002, 0.055)
            )
            add(rhythm, p + 0.251, h, 0.063 * e, (-1) ** i * 0.38)
        if e > 0.78 and i % 2 == 1:
            t = seconds(0.39)
            h = noise(rng, t, 1100, 8200)
            tails = sum(
                np.exp(-np.maximum(0, t - d) * 75) * ease((t - d) / 0.0012)
                for d in [0, 0.009, 0.021]
            )
            snap = (
                h * (0.76 * tails + 0.41 * np.exp(-t * 15))
                + 0.61 * np.sin(TWO_PI * 192 * t) * np.exp(-33 * t)
            ) * envelope(t, 0.001, 0.06)
            add(rhythm, p + 0.008, snap, 0.135 * e, (-1) ** bar * 0.13)
            add(air, p + 0.011, snap, 0.049 * e, -0.18)
        if e > 0.91 and i % 8 in [4, 6, 7]:
            t = seconds(0.128)
            add(
                rhythm,
                p + 0.376,
                noise(rng, t, 5600, 10800)
                * np.exp(-t * 72)
                * envelope(t, 0.0006, 0.035),
                0.035,
                0.29,
            )
    # Reverb has its own send so that sub-bass and kick stay centred and dry.
    airy = room(air + 0.21 * cloud, rng)
    bed = air + cloud + airy
    bed *= 1 - duck[:, None]
    return bed + rhythm, duck


def finish(under, take, duck, offset):
    # Trim the old sub and keep its piano, bells and sound design visible.
    n = len(under)
    bins = np.fft.rfftfreq(n, 1 / SR)
    eq = (0.38 + 0.62 * (1 - np.exp(-((bins / 118) ** 2)))) * np.minimum(
        1, (bins / 24) ** 2
    )
    for side in (0, 1):
        under[:, side] = np.fft.irfft(np.fft.rfft(under[:, side]) * eq, n)
    secs = offset + np.arange(n) / SR
    grid = np.arange(0, 600, 0.25)
    shape = np.concatenate([gain(i, np.arange(0, 60, 0.25)) for i in range(10)])
    e = np.interp(secs, grid, shape)
    track = take + under * ((0.77 - 0.31 * e) * (1 - 0.81 * duck))[:, None]
    # Level on a slow stereo-linked curve, then a light peak softener.
    power = np.mean(track.reshape(-1, SR // 10, 2) ** 2, axis=(1, 2))
    window = np.hanning(29)
    level = np.sqrt(
        np.convolve(np.pad(power, 14, mode="edge"), window / window.sum(), mode="valid")
    )
    weights = np.clip((0.169 / (level + 0.0001)) ** 0.62, 0.72, 1.39)
    track *= np.interp(
        np.arange(n) / (SR // 10), np.arange(len(weights)) + 0.5, weights
    )[:, None]
    track *= ease(secs / 0.09)[:, None] * ease((600 - secs) / 4.0)[:, None]
    # Allow actual quiet valleys before the peak sections. Keep the kick
    # controlled while preserving the natural decay of the last chord.
    dynamics = 0.62 + 0.46 * ease((e - 0.19) / 0.78)
    return (0.87 * dynamics[:, None]) * np.tanh(track * 1.32)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--chapter",
        type=int,
        choices=range(1, 11),
        help="Audition one movement in isolation",
    )
    options = parser.parse_args()
    if not Path("conservation.wav").exists():
        subprocess.run([sys.executable, "score.py"], check=True)
    first = options.chapter - 1 if options.chapter else 0
    count = 1 if options.chapter else 10
    n = count * 60 * SR
    with wave.open("conservation.wav", "rb") as base:
        assert (
            base.getframerate(),
            base.getnchannels(),
            base.getsampwidth(),
            base.getnframes(),
        ) == (SR, 2, 2, SR * 600)
        base.setpos(first * 60 * SR)
        under = (
            np.frombuffer(base.readframes(n), dtype="<i2")
            .reshape(-1, 2)
            .astype(np.float32)
            / 32768
        )
    take = np.zeros_like(under)
    duck = np.zeros(n, np.float32)
    for j in range(count):
        v, d = chapter(first + j)
        start = j * 60 * SR - 3 * SR
        low = max(0, start)
        high = min(len(take), start + len(v))
        take[low:high] += v[low - start : high - start]
        duck[low:high] = np.maximum(duck[low:high], d[low - start : high - start])
        print("Composed chapter", first + j + 1, flush=True)
    dest = Path(f"preview-{first + 1}.wav" if options.chapter else "ascension.wav")
    # Overlapping analysis windows keep filtering and compressor gain continuous.
    tmp = dest.with_suffix(".partial.wav")
    with wave.open(str(tmp), "wb") as out:
        out.setparams((2, 2, SR, 0, "NONE", "not compressed"))
        for j in range(count):
            start = j * 60 * SR
            begin = max(0, start - 3 * SR)
            end = min(n, start + 63 * SR)
            y = finish(
                under[begin:end].copy(),
                take[begin:end],
                duck[begin:end],
                first * 60 + begin / SR,
            )
            y = y[start - begin : start - begin + 60 * SR]
            print(
                "Level",
                first + j + 1,
                round(float(np.sqrt(np.mean(y * y))), 4),
                flush=True,
            )
            out.writeframes(np.rint(y * 32767).astype("<i2").tobytes())
    tmp.replace(dest)


if __name__ == "__main__":
    main()
