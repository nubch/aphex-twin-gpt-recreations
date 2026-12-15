from score import r, step
from scipy import signal as sig
import numpy as np
from functools import lru_cache
from numpy import exp, sin, pi, tanh


def clock(d):
    return np.arange(round(d * r)) / r


def env(t, *points):
    return np.interp(t, points[::2], points[1::2])


def osc(f):
    return np.cumsum(f) * (2 * pi / r)


def unit(a):
    return a / (a.std() + 1e-10)


def band(x, lo, hi, n=2):
    return sig.sosfilt(sig.butter(n, [lo, hi], fs=r, btype="bandpass", output="sos"), x)


def driven(x, g=1.5):
    return tanh(x * g + 0.12) - tanh(0.12)


def stereo(x, s=0):
    return np.stack([x + s, x - s], axis=1)


def gate(t, a=0.0007, ramp=0.003):
    return np.minimum(t / a, 1) * np.minimum((t[-1] - t) / ramp, 1)


def kick(g, pt):
    t = clock([0, 0.128, 0.244, 0.234, 0, 0.573][g])
    p = osc(
        env(
            t,
            0,
            530,
            0.011,
            322,
            0.021,
            268,
            0.031,
            226,
            0.042,
            180,
            0.055,
            132,
            0.072,
            103,
            0.088,
            89,
            0.103,
            80,
            0.126,
            69,
            0.15,
            63,
            0.18,
            58,
            0.21,
            55,
            0.24,
            53,
            0.28,
            51.7,
            0.35,
            51.2,
            0.46,
            51,
            0.495,
            59,
            0.55,
            46,
        )
    )
    a = env(
        t,
        0,
        0.04,
        0.009,
        0.11,
        0.029,
        0.16,
        0.052,
        0.265,
        0.07,
        0.45,
        0.096,
        0.46,
        0.115,
        0.39,
        0.148,
        0.64,
        0.18,
        0.75,
        0.22,
        0.71,
        0.26,
        0.65,
        0.36,
        0.68,
        0.46,
        0.64,
        0.49,
        0.79,
        0.51,
        0.28,
        0.57,
        0,
    )
    if g == 3:
        a *= env(t, 0.092, 1, 0.109, 0.53, 0.2, 0.53)
    if g != 5:
        k = 0.097 if g == 1 else 0.199
        a *= env(t, k, 1, k + 0.01, 0.86, k + 0.021, 0.25, t[-1], 0)
    if pt == 21:
        a *= env(t, 0.09, 1, 0.18, 0.71, 0.29, 0.43)
    b = sin(p + 0.055 * sin(p * 2)) + 0.067 * sin(2 * p + 1.4) + 0.065 * sin(p * 0.5)
    a *= env(t, 0, 0.05, 0.024, 0.18, 0.038, 0.72, 0.15, 0.94, 0.198, 0.975, 0.24, 0.89)
    drive = 1.56 + 1.57 * exp(-t / 0.053)
    z = a * (0.59 * driven(b, drive) + 0.41 * b) + 0.117 * sin(
        2 * pi * (88 * t - 286 * t * t)
    ) * exp(-19 * t)
    return stereo(z, 0.076 * z + 0.047 * np.roll(z, 83))


def metal(patch, c, gen):
    sn = patch in ["Wire", "Chop"]
    tick = patch == "Tick"
    bite = patch == "Bite"
    bright = c >= 2600
    d = {
        "Bite": 0.102,
        "Wire": 0.2,
        "Chop": 0.113,
        "Tick": 0.097,
        "Alloy": 0.076 if bright else 0.099,
        "Latch": 0.101,
    }[patch]
    t = clock(d)
    noise = gen.normal(size=len(t))
    if sn:
        # Random-phase comb and resonating transistor noise
        freqs = np.arange(9, 124) * 50.6 + 7
        freqs += gen.normal(0, 5 if bright else 2, len(freqs))
        z = sum(
            sin(
                2 * pi * f * t
                + gen.uniform(0, 6.28)
                + 0.32 * sin(2 * pi * gen.uniform(2, 15) * t)
            )
            * exp(-(((f - c * 0.979) / (0.154 * c)) ** 2))
            for f in freqs
        )
        a = unit(z) * (0.48 if bright else 0.71) + unit(
            band(noise, 0.86 * c, 1.16 * c, 3)
        ) * (0.98 if bright else 0.89)
        a = unit(driven(unit(a), 1.42))
        a += 0.19 * unit(band(noise, 700, 4600))
        a = (
            unit(band(a, 540, 5000 if bright else 4340))
            * env(t, 0, 0.82, 0.008, 1.05, 0.06, 1, 0.18, 1, 0.2, 0.85)
            * (0.189 if bright else 0.176 if c >= 1000 else 0.142)
        )
        a += (
            0.035
            * unit(band(gen.normal(size=len(t)), 3200, 5170))
            * (1 if c > 950 else 0.33)
        )
        a += 0.053 * unit(band(noise, 850, 2390)) * exp(-t / 0.135)
    elif bite:
        p = osc(112 + 235 * exp(-t / 0.009) + 24 * sin(361 * t) + 38 * noise)
        z = (p / pi % 2 - 1) + 0.34 * sin(p * 6) + 0.43 * noise
        y = unit(band(z, c * 0.53, c * 1.12, 2)) + 0.4 * unit(band(z, 610, 3210))
        y = unit(band(driven(y, 1.76), 395, 4700 if bright else 2750))
        a = y * env(
            t,
            0,
            0.18,
            0.013,
            0.16,
            0.027,
            0.1,
            0.047,
            0.061,
            0.071,
            0.032,
            0.082,
            0.041,
            0.09,
            0.067,
            0.102,
            0.069,
        )
        a += unit(band(z, 238, 689)) * 0.098 * exp(-t / 0.043)
        a += unit(band(gen.normal(size=len(t)), 1480, 3060)) * 0.052 * exp(-t / 0.051)
        if bright:
            a = band(a, 218, 2850, 2) + 0.038 * unit(band(noise, 1740, 2410)) * exp(
                -t / 0.06
            )
        a += 0.066 * unit(band(noise, 102, 270)) * exp(-t / 0.069)
        crunch = driven(np.sign(sin(p) + 0.7 * noise) + 0.48 * noise, 2)
        a += 0.088 * unit(band(crunch, 327, 1170)) * exp(-t / 0.055)
        a += 0.064 * unit(band(crunch, 1590, 3480)) * exp(-t / 0.061)
        a *= env(t, 0, 0.49, 0.01, 0.95, 0.031, 1.14, 0.074, 0.97, 0.10, 0.95)
        if bright:
            a += (
                0.092
                * unit(band(gen.normal(size=len(t)), 1970, 3960))
                * env(t, 0, 0.64, 0.015, 1, 0.038, 0.87, 0.067, 0.08, 0.096, 0.3)
            )
        else:
            a += 0.046 * unit(band(noise, 1650, 2900)) * exp(-t / 0.096)
        if bright:
            a += 0.046 * unit(band(noise, 4600, 8550)) * exp(-t / 0.05)
    else:
        if c <= 1500 and not tick:
            c *= 1.13
        f = 130.72
        z = sum(
            sin(2 * pi * f * k * t + gen.random() * 6.28)
            * exp(-(((k * f - c * 1.022) / (0.102 * c)) ** 2))
            for k in range(3, 40)
        )
        a = unit(z) + (0.70 if tick else 0.46) * unit(band(noise, 0.86 * c, 1.22 * c))
        a = unit(band(driven(a, 1.43), max(420, 0.51 * c), min(6500, c * 2.15), 3))
        a *= (
            env(
                t,
                0,
                0.63,
                0.007,
                1,
                0.036,
                0.95,
                0.05,
                0.79,
                0.069,
                0.29,
                0.082,
                0.35,
                0.098,
                0.78,
            )
            if tick
            else env(
                t,
                0,
                1.2,
                0.015,
                1,
                0.053,
                0.91,
                0.08,
                0.9 if patch == "Latch" else 0.59,
                0.099,
                0.78,
            )
        )
        a *= (0.153 if bright else 0.092) if tick else 0.172 if bright else 0.098
        if tick:
            a *= env(
                t,
                0,
                1,
                0.042,
                1,
                0.058,
                0.52,
                0.064,
                0.03,
                0.075,
                0.05,
                0.083,
                0.9,
                0.09,
                0.13,
                0.097,
                0.06,
            )
        if not bright:
            a += 0.043 * unit(band(noise, 650, 1260))
        else:
            a += 0.026 * unit(band(noise, 1350, 2720))
        if bright:
            a += 0.039 * unit(band(noise, 3900, 10800)) * exp(-t / 0.045)
    return stereo(a, 0.055 * np.roll(a, 70))


def bend(pt, gen):
    t = clock(0.11 if pt == 49 else 0.205)
    u = t if pt == 49 else t + 0.099
    f = (
        env(
            u,
            0,
            231,
            0.047,
            175,
            0.098,
            146,
            0.1,
            425,
            0.128,
            322,
            0.18,
            224,
            0.216,
            171,
            0.3,
            114,
        )
        + gen.normal(size=len(t)) * 78
    )
    p = osc(f)
    z = driven(sin(p) + 0.36 * sin(2.07 * p) + 0.37 * sin(0.53 * p))
    y = unit(band(z, 98, 960)) * 0.111
    y += 0.059 * sin(
        osc(
            env(
                u,
                0,
                1470,
                0.084,
                1100,
                0.11,
                1100,
                0.143,
                800,
                0.18,
                530,
                0.225,
                480,
                0.3,
                310,
            )
        )
        + 0.4 * sin(3 * p)
    )
    y += unit(band(gen.normal(size=len(t)), 170, 1450)) * 0.079
    y += unit(band(gen.normal(size=len(t)), 1100, 2300)) * 0.025
    return stereo(
        y
        * env(u, 0, 0.86, 0.05, 1, 0.1, 0.8, 0.125, 1.26, 0.19, 1, 0.28, 0.65, 0.305, 0)
    )


def sweep(patch, k, gen):
    short = patch.startswith("Zap")
    g = int(patch[-1]) if short else 0
    d = {2: 0.068, 3: 0.058, 4: 0.114}.get(g, 0.501 if patch == "Growl" else 0.202)
    t = clock(d)
    if short:
        cf = [650, 450, 820, 980, 905, 395, 234, 390][k]
        f = env(t, 0, 238, 0.012, 213, 0.047, 178, 0.105, 125)
        cut = (
            cf
            * env(t, 0, 0.84, 0.025, 1, 0.064, 0.89, 0.12, 0.69)
            * [0, 0, 1, 1.18, 1.66 if k in [2, 4] else 1.16][g]
        )
        p = osc(f)
        base = 0.183 * sin(p) + 0.061 * sin(p * 0.52)
    else:
        islong = patch == "Growl"
        f = 51.2 + 440 * exp(-t / 0.037) + 28 * exp(-t / 0.098)
        p = osc(f)
        base = np.zeros_like(t)
        if islong:
            ends = [
                (790, 780),
                (385, 439),
                (2090, 728),
                (1100, 930),
                (2580, 1000),
                (465, 2520),
                (285, 158),
                (514, 855),
            ]
            c1, c2 = ends[k]
            cut = env(
                t, 0, c1, 0.05, c1, 0.19, c2 if k == 2 else (c1 + c2) * 0.5, 0.49, c2
            )
            if k == 6:
                q = osc(51 + 452 * exp(-t / 0.037) + 27 * exp(-t / 0.088))
                base = (
                    0.299
                    * sin(3 * q + 0.2 * sin(q))
                    * env(t, 0, 0.21, 0.115, 0.62, 0.22, 1)
                )
        else:
            cut = np.linspace(
                [810, 652, 560, 670, 530, 530, 375, 420][k],
                [770, 480, 766, 1200, 756, 303, 240, 254][k],
                len(t),
            )
    # Overdriven saw through a resonant moving bandpass, interpolated exponentially
    z = driven(
        (p / pi % 2 - 1) + 0.44 * sin(2 * p) + 0.168 * gen.normal(size=len(t)), 2.3
    )
    y = t * 0
    for j in np.arange(6.75, 12.5, 0.25):
        w = np.maximum(0, 1 - abs(np.log2(cut) - j) * 4)
        if w.max() > 0:
            y += w * sig.lfilter(*sig.iirpeak(2**j, 6, fs=r), z)
    y = y / (
        0.045
        + np.sqrt(np.maximum(0, sig.fftconvolve(y * y, np.ones(1480) / 1480, "same")))
    )
    z = driven(y, 1.65)
    a = (0.242 if short else 0.17 if k in (1, 5, 7) else 0.131) * z
    if not short:
        a *= env(t, 0, 1.69, 0.04, 1, 0.1, 0.91, 0.19, 0.91, 0.24, 0.68, 0.5, 0.75)
        if k == 6 and islong:
            a *= 0.55
        if k in [2, 3, 4, 5] and islong:
            a *= 1.29
        if k in (2, 4) and islong:
            a += (
                0.064
                * exp(-t / 0.044)
                * unit(band(gen.normal(size=len(t)), 1950, 4800))
            )
    a += 0.064 * unit(band(gen.normal(size=len(t)), 455, 1750)) * exp(-t / 0.054)
    return stereo(a + base, 0.13 * np.roll(a + base, 82))


@lru_cache(None)
def pipe(pt):
    gen = np.random.default_rng(pt + 111)
    t = clock(2.16)
    f = 440 * 2 ** ((pt - 57) / 12) * 0.996
    w = 0
    for j, delta in enumerate([-0.0041, 0, 0.0029]):
        p = (
            osc(
                f
                * (
                    1
                    + delta
                    + 0.0023 * sin(2 * pi * 4.9 * t + j)
                    + 0.0031 * sin(6.8 * t + j * 2.3)
                )
            )
            + gen.random() * 6
        )
        w += (
            sin(p)
            + 0.074 * sin(2 * p)
            + 0.59 * sin(3 * p + 0.34 * sin(t * 4.3))
            + 0.05 * sin(5 * p)
        )
    w = unit(w) * env(
        t, 0, 0, 0.041, 0.47, 0.137, 0.92, 0.3, 1, 0.69, 0.83, 0.88, 0.45, 1.25, 0
    )
    return w


@lru_cache(None)
def cathedral(channel):
    gen = np.random.default_rng(8143 + channel)
    t = clock(6.45)
    h = (
        gen.standard_normal(len(t))
        * env(t, 0, 0, 0.025, 0, 0.108, 1, 0.19, 1)
        * exp(-t * 0.80)
    )
    for d in [0.047, 0.063, 0.071, 0.099, 0.137, 0.224, 0.391]:
        h[int((d + gen.random() * 0.013) * r)] += gen.normal(0, 17)
    return h


def pad(pt, patch):
    z = pipe(pt)
    if patch == "Reed":
        return stereo(z * 0.052)
    v = band(z, 340, 1045, 3) if patch == "Vault" else band(z, 1110, 2860, 3)
    a = np.array([sig.fftconvolve(v, cathedral(k)) for k in [0, 1, 2]])
    a = a[0] * 0.26 + a[1:] * 0.96
    t = clock(a.shape[1] / r)
    a = a / a[:, :r].std() * (0.061 if patch == "Vault" else 0.031)
    return a.T * env(t, 0, 1, 0.75, 1, 1.29, 0.90, 2, 0.76, 4, 0.85)[:, None]


def synth(patch, pt):
    gen = np.random.default_rng(pt + sum(map(ord, patch)))
    if patch.startswith("Diode"):
        a = kick(int(patch[-1]), pt)
    elif patch in ("Reed", "Vault", "Shimmer"):
        a = pad(pt, patch)
    elif patch == "Doppler":
        a = bend(pt, gen)
    elif patch[:3] in ("Zap", "Squ", "Gro"):
        a = sweep(patch, pt - 41, gen)
    elif patch.startswith("Fizz"):
        t = clock({"Fizz": 0.201, "Fizz short": 0.118, "Fizz micro": 0.053}[patch])
        a = stereo(
            unit(band(gen.normal(size=len(t)), 4400, 12900, 3))
            * env(t, 0, 0.116, 0.013, 0.090, 0.07, 0.072, 0.15, 0.051, 0.2, 0.023)
        )
    else:
        a = metal(patch, 100 * (pt - 30), gen)
    t = clock(len(a) / r)
    a = a * gate(t)[:, None]
    if patch not in ("Reed", "Vault", "Shimmer"):
        # short diffuse stereo room and console colour
        g = gen.normal(size=(round(0.154 * r), 2))
        g *= np.exp(-clock(0.154)[:, None] * 35)
        g[:138] = 0
        g /= np.sqrt(np.sum(g * g, axis=0))
        b = sig.fftconvolve(a, g, axes=0)
        a = np.pad(a, ((0, len(b) - len(a)), (0, 0))) + b * (
            0.071 if patch.startswith("Diode") else 0.124
        )
    return a.clip(-0.98, 0.98).astype("f")
