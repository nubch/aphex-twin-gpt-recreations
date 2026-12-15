from score import r, step, chords
import numpy as np
from scipy import signal as sig
from numpy import pi, exp, sin, tanh
from functools import lru_cache


def clock(d):
    return np.arange(round(d * r)) / r


def e(t, *pts):
    return np.interp(t, pts[::2], pts[1::2])


def phase(f):
    return np.cumsum(f) * (2 * pi / r)


def unit(x):
    return x / (x.std() + 1.0e-10)


def band(x, lo, hi, n=2):
    return sig.sosfilt(
        sig.butter(n, [lo, hi], fs=r, btype="bandpass", output="sos"), x, axis=0
    )


def sat(x, g=1.6):
    return (tanh(g * x + 0.078) - tanh(0.078)) / tanh(g)


def pair(a, b=0):
    return np.stack([a + b, a - b], 1)


def gate(t, on=0.0005, off=0.012):
    return np.minimum(t / on, 1) * np.minimum((t[-1] - t) / off, 1)


def pitch(n):
    return 267.45 * 2 ** ((n - 48) / 12)


@lru_cache(None)
def ir(k, room):
    g = np.random.default_rng(42 + 7 * k + 13 * room)
    t = clock([0.51, 2.4, 3.8][room])
    a = g.normal(size=len(t)) * exp(-t * [14, 2.55, 1.66][room])
    a *= e(t, 0, 0, 0.009 + room * 0.009, 0, 0.033 + room * 0.033, 1)
    for d in [0.014, 0.023, 0.032, 0.039, 0.068, 0.084, 0.144, 0.229]:
        a[int(r * (d * (1 + room * 0.55) + g.random() * 0.007))] += (
            g.uniform(-1, 1) * [19, 35, 48][room]
        )
    return a / (a @ a) ** 0.5


def spread(x, room=0):
    return np.stack([sig.fftconvolve(x, ir(k, room)) for k in range(2)], 1)


def room(a, amount):
    b = spread(band(a.mean(1), 95, 5900))
    b *= amount * (a.std() / (b[: len(a)].std() + 0.000001))
    b[: len(a)] += a
    return b


def hum(k, g):
    d = [0.60, 0.639, 0.645, 0.639, 0.669, 0.699, 0.659, 0.764][k]
    t = clock(d)
    u = t / d
    delta = [0, -3, -1.2, -1, 0, 1.6, 0, 1][k]
    f = (
        e(
            u,
            0,
            156,
            0.081,
            154,
            0.16,
            151,
            0.21,
            139,
            0.24,
            146,
            0.289,
            150,
            0.329,
            156,
            0.354,
            150,
            0.41,
            147,
            0.49,
            151,
            0.54,
            150,
            0.81,
            148.8,
            0.93,
            147,
            1,
            141,
        )
        + delta
    )
    vol = e(
        u,
        0,
        0,
        0.026,
        0.81,
        0.083,
        0.9,
        0.155,
        0.8,
        0.178,
        0.13,
        0.224,
        0.52,
        0.279,
        0.68,
        0.32,
        0.61,
        0.348,
        0.18,
        0.383,
        0.55,
        0.473,
        0.79,
        0.62,
        0.94,
        0.86,
        0.75,
        0.937,
        0.55,
        0.988,
        0.05,
        1,
        0,
    )
    if k == 0:
        f = e(
            t,
            0,
            157,
            0.06,
            159,
            0.09,
            140,
            0.13,
            148,
            0.22,
            150,
            0.267,
            154,
            0.34,
            159,
            0.44,
            154,
            0.52,
            149,
            0.6,
            147,
        )
        vol = e(
            t,
            0,
            0,
            0.019,
            0.78,
            0.065,
            0.75,
            0.084,
            0.21,
            0.128,
            0.64,
            0.23,
            0.54,
            0.27,
            0.87,
            0.40,
            1.1,
            0.52,
            0.93,
            0.6,
            0,
        )
    if k == 7:
        vol = e(
            t,
            0,
            0,
            0.021,
            0.88,
            0.110,
            0.72,
            0.127,
            0.21,
            0.154,
            0.67,
            0.193,
            0.47,
            0.23,
            0.77,
            0.344,
            0.86,
            0.466,
            1.0,
            0.525,
            0.8,
            0.556,
            0.08,
            0.618,
            0.14,
            0.746,
            0,
        )
    p = phase(f + 1.65 * sin(t * 34) + 0.5 * sin(t * 59))
    # The middle syllable loses most of the upper partials
    hollow = e(
        u,
        0,
        0.81,
        0.115,
        0.72,
        0.166,
        0.086,
        0.284,
        0.085,
        0.337,
        0.76,
        0.398,
        1,
        0.68,
        0.99,
        0.936,
        0.87,
        1,
        0.23,
    )
    if k == 0:
        hollow = e(
            u, 0, 0.51, 0.103, 0.58, 0.137, 0, 0.35, 0.035, 0.43, 0.70, 0.81, 1, 1, 0.76
        )
    z = sin(p) + hollow * (
        (0.409 + 0.069 * sin(t * 16)) * sin(2 * p + 0.8)
        + 0.081 * sin(3 * p + 2)
        + 0.021 * sin(4 * p)
    )
    z += 0.053 * unit(band(g.normal(size=len(t)), 90, 269))
    a = 0.056 * vol * z + 0.0011 * unit(band(g.normal(size=len(t)), 185, 830)) * vol
    if k in (0, 6):
        a += (
            0.019
            * sin(phase(82 + 26 * sin(t * 23)))
            * exp(-(((t - 0.244) / 0.06) ** 2))
        )
    if k in [0, 6]:
        a += (
            0.005
            * unit(band(g.normal(size=len(t)), 90, 880))
            * exp(-(((t - 0.251) / 0.021) ** 2))
        )
    return pair(a)


def kick(g):
    t = clock(0.38)
    p = phase(
        e(
            t,
            0,
            233,
            0.008,
            159,
            0.016,
            104,
            0.023,
            93,
            0.039,
            83,
            0.047,
            65,
            0.057,
            57,
            0.082,
            53,
            0.13,
            55,
            0.24,
            54,
            0.36,
            52,
        )
    )
    a = e(
        t,
        0,
        0.023,
        0.007,
        0.084,
        0.017,
        0.19,
        0.023,
        0.35,
        0.038,
        0.586,
        0.047,
        0.352,
        0.059,
        0.289,
        0.083,
        0.257,
        0.122,
        0.16,
        0.17,
        0.077,
        0.24,
        0.046,
        0.33,
        0.014,
        0.38,
        0,
    )
    z = a * (0.78 * sin(p) + 0.22 * sat(sin(p), 1.35) + 0.052 * sin(2 * p + 1.6))
    z += 0.079 * sin(2 * pi * 93.2 * t + 0.45) * exp(-t / 0.089) + 0.044 * sin(
        2 * pi * 72 * t + 0.81
    ) * exp(-t / 0.106)
    z += 0.053 * unit(band(g.standard_normal(len(t)), 212, 942)) * exp(-t / 0.012)
    z += (
        0.018
        * unit(band(g.standard_normal(len(t)), 1600, 6940))
        * exp(-(((t - 0.014) / 0.009) ** 2))
    )
    return pair(z, 0.116 * z + 0.044 * np.roll(z, 65))


def drum(kind, g):
    t = clock(0.38)

    def no(a, b, n=2):
        return unit(band(g.standard_normal(len(t)), a, b, n))

    def ring(h, d, amp):
        return sin(2 * pi * h * t + g.uniform(0, 6.28)) * exp(-t / d) * amp

    if kind in ("Block", "Double"):
        z = np.zeros_like(t)
        for delay, v in ([(0, 1)] if kind == "Block" else [(0, 0.87), (0.041, 0.81)]):
            u = np.maximum(0, t - delay)
            hit = (
                0.044 * no(2810, 7690, 4)
                + 0.087 * no(430, 1380)
                + 0.042 * no(1220, 3700)
            )
            hit += (
                0.093 * sin(2 * pi * 926 * u)
                + 0.076 * sin(2 * pi * 531 * u)
                + 0.05 * sin(2 * pi * 1120 * u)
            )
            hit += 0.043 * sin(phase(242 + 209 * exp(-u / 0.004))) + 0.046 * no(
                139, 480
            )
            a = e(
                u,
                0,
                0.15,
                0.001,
                1,
                0.009,
                1,
                0.023,
                0.83,
                0.035,
                0.43,
                0.053,
                0.085,
                0.081,
                0.012,
                0.22,
                0,
            )
            if kind == "Double":
                a *= exp(-u / 0.037) * 1.24
            z += v * sat(hit, 3.5) * 0.352 * a * (t >= delay)
        z += 0.02 * no(210, 850) * exp(-t / 0.058)
        if kind == "Block":
            z += 0.051 * no(510, 1170) * exp(-t / 0.043) + 0.033 * no(3260, 6530) * exp(
                -t / 0.022
            )
            z += 0.031 * sin(2 * pi * 917 * t) * exp(-t / 0.081) + 0.033 * no(
                720, 1260
            ) * exp(-t / 0.06)
            z += 0.032 * no(3200, 5760) * exp(-t / 0.031)
            z += 0.027 * no(240, 555) * exp(-t / 0.062)
        else:
            z += 0.061 * no(277, 1100) * exp(-t / 0.036) + 0.034 * no(3500, 7100) * exp(
                -t / 0.027
            )
    elif kind == "Shears":
        z = (
            0.048 * no(3130, 9200, 5)
            + 0.013 * no(1700, 5300, 3)
            + 0.008 * no(6700, 11500)
        ) * e(
            t,
            0,
            0.1,
            0.004,
            0.38,
            0.012,
            0.2,
            0.018,
            0.29,
            0.031,
            0.65,
            0.039,
            0.5,
            0.043,
            1.38,
            0.049,
            1,
            0.058,
            0.42,
            0.072,
            0.16,
            0.103,
            0.08,
            0.16,
            0,
        )
        z += sum(ring(h, 0.039, 0.009) for h in [3410, 3451, 4307, 4716])
        z += 0.028 * no(555, 1610) * exp(-(((t - 0.044) / 0.006) ** 2))
    elif kind in ("Snap", "Wide snap", "Clash"):
        z = 0.058 * no(1980, 6580, 4) + 0.028 * no(1100, 4770, 3)
        z += sum(sin(2 * pi * h * t) * 0.009 for h in [2870, 3206, 4406, 4616, 2191])
        if kind == "Clash":
            z += 0.058 * no(4000, 6200) + 0.042 * no(711, 2237)
        z *= e(
            t,
            0,
            0,
            0.006,
            0.12,
            0.012,
            1.35,
            0.025,
            0.75,
            0.05,
            0.22,
            0.077,
            0.083,
            0.175,
            0,
        )
        if kind == "Wide snap":
            z *= 1.53
    else:
        tin = kind == "Can"
        modes = (
            [
                (1984, 0.126, 0.021),
                (2070, 0.107, 0.022),
                (3367, 0.056, 0.059),
                (3203, 0.13, 0.018),
                (6027, 0.048, 0.036),
                (6681, 0.061, 0.033),
                (3992, 0.08, 0.017),
                (2242, 0.074, 0.013),
                (3935, 0.092, 0.012),
                (1811, 0.163, 0.008),
            ]
            if tin
            else [
                (3499, 0.09, 0.021),
                (3558, 0.103, 0.017),
                (3997, 0.082, 0.017),
                (4234, 0.057, 0.012),
                (2390, 0.141, 0.014),
                (3295, 0.09, 0.009),
                (2901, 0.085, 0.011),
                (1741, 0.26, 0.007),
            ]
        )
        z = sum(ring(h, d, w) for h, d, w in modes)
        z += (
            no(2510, 9400, 3)
            * (0.081 if tin else 0.027)
            * exp(-t / (0.025 if tin else 0.04))
        )
        z += no(850, 3310) * 0.023 * exp(-t / 0.029)
        z += no(1200, 6730) * 0.017 * exp(-(((t - 0.102) / 0.015) ** 2))
        z += no(177, 521) * 0.027 * exp(-t / 0.073)
        if not tin:
            z += 0.016 * no(1650, 4870) * exp(-(((t - 0.073) / 0.025) ** 2))
        z += 0.024 * no(3700, 6200) * exp(-t / 0.071) + 0.014 * no(1210, 3010) * exp(
            -t / 0.091
        )
        if tin:
            z += 0.026 * no(1840, 4340) * exp(-t / 0.06)
            z += 0.016 * no(170, 945) * exp(-t / 0.067) + 0.022 * sin(
                2 * pi * 1984 * t
            ) * exp(-t / 0.078)
        else:
            z += 0.019 * no(2900, 4600) * exp(-(((t - 0.038) / 0.051) ** 2))
    return pair(z, 0.019 * z)


def drag(g):
    t = clock(0.69)
    n = g.standard_normal(len(t))
    q = unit(band(n, 4, 43))
    f = (
        e(
            t,
            0,
            193,
            0.045,
            218,
            0.08,
            223,
            0.12,
            207,
            0.187,
            212,
            0.23,
            201,
            0.33,
            217,
            0.46,
            209,
            0.58,
            187,
        )
        + 6 * q
    )
    p = phase(f)
    a = e(
        t,
        0,
        0,
        0.012,
        0.16,
        0.035,
        0.66,
        0.054,
        0.94,
        0.11,
        1,
        0.164,
        0.77,
        0.227,
        0.68,
        0.242,
        0.33,
        0.29,
        0.27,
        0.34,
        0.25,
        0.46,
        0.172,
        0.61,
        0.017,
        0.69,
        0,
    )
    z = (
        0.225 * sin(p)
        + 0.076 * sin(phase(230 + 4 * q + 3 * sin(47 * t)))
        + 0.061 * sin(2 * p + 0.5)
        + 0.041 * sin(3 * p)
        + 0.039 * sin(4 * p)
    )
    z += 0.075 * unit(band(n, 334, 1060)) + 0.031 * unit(band(n, 1060, 1560))
    z += 0.078 * sin(phase(670 + 17 * q + 12 * sin(31 * t))) + 0.047 * sin(
        phase(923 + 33 * q)
    )
    z = band(sat(z, 2.1), 115, 1320, 4) * 0.358
    z += 0.059 * sin(phase(208 + 5 * q)) + 0.034 * sin(phase(451 + 9 * q))
    z += 0.039 * unit(band(n, 842, 1210))
    z += 0.056 * unit(band(g.normal(size=len(t)), 97, 415))
    z += 0.038 * unit(band(g.normal(size=len(t)), 878, 1355))
    z += 0.056 * sin(phase(928 + 19 * q)) * exp(-(((t - 0.156) / 0.084) ** 2))
    z += 0.012 * unit(band(n, 1650, 3150)) * exp(-(((t - 0.09) / 0.055) ** 2))
    z = band(z, 120, 1360, 4)
    z += 0.062 * sin(phase(106 + 4 * q)) + 0.037 * unit(band(n, 1170, 1530))
    z += 0.036 * unit(band(n, 1790, 3300)) * exp(-(((t - 0.101) / 0.044) ** 2))
    z += 0.079 * unit(band(n, 130, 570)) * exp(-(((t - 0.195) / 0.198) ** 2))
    return pair(a * z, 0.041 * a * unit(band(n, 105, 914)))


# Waveform spectra of the different keyboard registers
def voice(patch, pt, g):
    f = pitch(pt)
    if patch == "Round":
        f = {22: 59.6, 24: 67.2, 26: 74.95, 27: 79.59, 29: 89.1, 31: 100.6, 34: 118.9}[
            pt
        ]
        w = [1, 0.23, 0.077, 0.034, 0.02]
        amp = {
            22: 0.088,
            24: 0.16,
            26: 0.212,
            27: 0.242,
            29: 0.24,
            31: 0.222,
            34: 0.158,
        }[pt]
        dec = 0.575
    elif patch in ("Oak", "Chime"):
        f = {
            34: 118.77,
            36: 133.52,
            38: 149.84,
            39: 158.83,
            41: 178.72,
            43: 199.67,
        }.get(pt, f)
        w = (
            [1, 0.17, 0.27, 0.12, 0.08, 0.019, 0.018]
            if patch == "Oak"
            else [1, 0.62, 0.22, 0.11, 0.14, 0.12, 0.05]
        )
        if pt == 39 and patch == "Chime":
            w = [0.8, 0.93, 0.114, 0.27, 0.35, 0.08]
        if pt == 43:
            w = [1, 0.52, 0.11, 0.07, 0.07]
        if pt == 34 and patch == "Oak":
            w = [1, 0.18, 0.165, 0.029, 0.068]
        amp = {34: 0.166, 36: 0.129, 38: 0.132, 39: 0.118, 41: 0.12, 43: 0.119}.get(
            pt, 0.132
        )
        dec = 0.59
    elif patch == "Velvet" or patch == "Keys":
        w = [1, 0.32, 0.16, 0.046, 0.026, 0.008]
        if patch == "Keys":
            w = [0.72, 0.59, 0.22, 0.087, 0.05]
        amp = 0.134
        dec = 0.68
    elif patch == "Pipe":
        w = [1, 0.67, 0.073, 0.032, 0.014]
        amp = 0.097
        dec = 0.631
    elif patch in ("Brass", "Bloom"):
        w = {
            34: [
                0.68,
                0.74,
                0.28,
                0.41,
                0.26,
                0.45,
                0.39,
                0.83,
                0.26,
                0.25,
                0.13,
                0.07,
                0.09,
                0.055,
            ],
            36: [
                0.72,
                0.64,
                0.58,
                0.23,
                0.17,
                0.53,
                0.42,
                0.49,
                0.28,
                0.1,
                0.132,
                0.08,
            ],
            39: [0.6, 0.59, 0.31, 0.52, 0.39, 0.52, 0.46, 0.31, 0.21, 0.17],
            41: [0.49, 0.31, 0.53, 0.55, 0.49, 0.74, 0.25, 0.16, 0.12, 0.13],
            43: [0.66, 0.47, 0.3, 0.76, 0.83, 0.56, 0.15, 0.13, 0.15, 0.074],
            46: [0.48, 0.46, 0.64, 1, 0.25, 0.23, 0.09, 0.12],
            48: [0.36, 0.42, 0.92, 0.57, 0.17, 0.06, 0.12, 0.04],
            50: [0.59, 0.48, 0.89, 0.41, 0.13, 0.095, 0.044],
            51: [0.62, 0.45, 0.84, 0.19, 0.28, 0.17],
            53: [0.54, 0.56, 1, 0.334, 0.14, 0.09, 0.055],
            55: [0.43, 1, 0.51, 0.092, 0.063],
            58: [0.34, 1, 0.39, 0.16, 0.066],
        }.get(pt, [0.75, 0.71, 0.43, 0.22])
        amp = 0.14
        dec = 0.484 if patch == "Brass" else 0.74
    else:
        w = {
            "Wah": [0.32, 0.68, 1, 0.055, 0.046, 0.09, 0.04],
            "Nasal": [0.54, 0.29, 0.51, 1, 0.38, 0.32, 0.10, 0.045],
            "Pearl": [1, 0.46, 0.29, 0.38, 0.08, 0.025],
            "Plink": [1, 0.49, 0.72, 0.26, 0.06, 0.04],
            "Reed": [0.56, 0.52, 1, 0.23, 0.06, 0.04],
        }[patch]
        amp = 0.12 if patch in ("Nasal", "Wah", "Reed") else 0.142
        dec = 0.56
    if patch in ("Pearl", "Nasal", "Wah", "Reed", "Plink"):
        f *= 0.994
    if patch == "Bloom":
        f *= 0.996
    low = patch == "Round"
    brass = patch in ("Brass", "Bloom")
    t = clock(2.2 if brass else 1.92)
    p = phase(
        f
        * (
            1
            + 0.013 * exp(-t / 0.023)
            + 0.0018 * sin(29 * t)
            + 0.0023 * sin(6.7 * t + pt)
        )
    )
    z = 0
    side = 0
    if patch == "Velvet" or patch == "Keys":
        amp *= 0.86
    if low and pt == 31:
        amp *= 0.862
    if pt in (27, 26) and low:
        amp *= 0.85
    if patch == "Pipe":
        amp *= 0.82
    if patch == "Brass":
        amp *= 0.82
    if patch == "Bloom":
        amp *= 0.88
    if patch == "Oak" and pt == 39:
        amp *= 0.89
    if patch == "Oak" and pt == 34:
        amp *= 0.90
    if patch == "Velvet" and pt == 48:
        amp *= 0.92
    if patch == "Brass" and pt == 55:
        amp *= 0.88
    if patch == "Brass" and pt == 58:
        amp *= 1.24
    if patch == "Bloom":
        w = w + [0.172, 0.153, 0.127, 0.106, 0.096, 0.065, 0.044, 0.036, 0.034, 0.027]
        w = [
            v * (0.76 if (h + 1) * f < 500 else 1.15 if (h + 1) * f > 1330 else 1)
            for h, v in enumerate(w)
        ]
    for h, v in enumerate(w, 1):
        phi = g.uniform(-pi, pi)
        det = (0.0013 if low else 0.0039) * sin(t * 5 + pt) + (
            0.003 if brass else 0.0012
        ) * sin(13 * t + h)
        lfo = phase(f * h * det) + g.uniform(-0.75, 0.75)
        theta = p * h + phi
        mode = sin(theta) + 0.151 * sin(theta + lfo)
        if brass:
            mode = sin(theta + 0.31 * sin(lfo * 2)) + 0.18 * sin(theta + lfo * 1.7)
            if patch == "Bloom":
                mode *= (
                    0.77
                    + 0.30 * sin(13 * t + h * 1.35 + pt)
                    + 0.14 * sin(23 * t + h * 0.46)
                )
        if patch in ("Nasal", "Wah", "Reed"):
            mode = sin(theta + 0.52 * sin(21 * t + 0.1 * h)) + 0.18 * sin(
                theta - lfo * 2
            )
        harmonic = exp(-t * (h - 1) * (0.085 if brass else 0.27))
        if brass and patch == "Bloom":
            sweep = e(
                t,
                0,
                0.92,
                0.032,
                1.3,
                0.09,
                0.75,
                0.22,
                1.25,
                0.41,
                0.53,
                0.62,
                1,
                0.785,
                0.83,
                1.1,
                0.42,
            )
            harmonic *= 0.49 + 0.86 * exp(-(((h * f - 898 * sweep) / 363) ** 2))
        if brass:
            harmonic *= 0.47 + 0.62 * e(
                t,
                0,
                0.92,
                0.09,
                0.97,
                0.18,
                0.52,
                0.3,
                0.85,
                0.53,
                0.71,
                0.7,
                0.15,
                1.3,
                0,
            )
        if patch == "Bloom":
            harmonic *= e(
                t, 0, 0.69, 0.041, 1.17, 0.085, 0.84, 0.18, 1.08, 0.32, 0.78, 0.61, 1
            )
        z += v * harmonic * mode
        pan = (
            (0.115 if pt in (27, 29, 48, 50) else -0.071)
            if h == 1
            else (-0.26 if h * f > 819 else -0.029)
        )
        side += (
            v
            * harmonic
            * (
                pan * mode
                + 0.195 * sin(theta - 1.11)
                + 0.227 * sin(theta - lfo * 1.3)
                + 0.117 * sin(theta + 1.7 * lfo + 0.1 * h)
            )
        )
    if low and pt in (27, 31, 26):
        side += (
            0.48
            * sin(p + 0.7 * sin(11 * t + pt))
            * e(t, 0, 0.12, 0.143, 0.4, 0.32, 1, 0.56, 1.34, 0.83, 0.83)
        )
    if patch in ("Oak", "Chime", "Pipe", "Brass", "Bloom", "Wah", "Nasal", "Reed"):
        side += 0.22 * sin(p + sin(7 * t) + 2 * sin(t * 16))
        side += 0.14 * sin(2 * p + sin(11 * t))
    attack = 0.014 if low else 0.005
    if patch == "Pipe":
        attack = 0.019
    vol = (0.76 * exp(-t / dec) + 0.24 * exp(-t / 0.131)) * gate(t, attack, 0.149)
    if patch in ("Velvet", "Pipe", "Keys"):
        vol = exp(-t / dec) * gate(t, attack, 0.114)
    if patch == "Bloom":
        vol *= e(t, 0, 0.92, 0.11, 1, 0.3, 1.22, 0.59, 1.54, 0.985, 0.99, 1.35, 0.96)
    if patch == "Bloom":
        vol *= 1.17
    if patch == "Brass":
        vol *= e(
            t,
            0,
            0.75,
            0.023,
            1.19,
            0.056,
            1.14,
            0.186,
            0.75,
            0.262,
            0.67,
            0.49,
            0.79,
            1.26,
            0.55,
        )
        if pt in (48, 53, 55, 58):
            side += 0.31 * sin(2 * p + 0.56 * sin(t * 27))
    if patch == "Pipe":
        vol *= e(
            t, 0, 0.95, 0.042, 1.12, 0.13, 1.08, 0.29, 0.63, 0.40, 0.73, 0.68, 0.69
        )
    if patch in ("Nasal", "Wah", "Reed"):
        vol *= e(
            t,
            0,
            0.79,
            0.05,
            1.01,
            0.136,
            1.22,
            0.202,
            1.08,
            0.33,
            0.78,
            0.53,
            0.86,
            0.89,
            0.45,
        )
        z += 0.165 * sin(phase(4.01 * f + 10 * sin(t * 16))) * exp(-t / 0.22)
        side += 0.39 * sin(phase(3 * f + 4 * sin(t * 20)))
    if patch in ("Velvet", "Keys"):
        z += 0.105 * sin(3 * p + 0.42 * sin(t * 18)) * exp(-t / 0.16)
        vol *= e(t, 0, 1.17, 0.04, 1.09, 0.29, 0.82, 0.53, 0.97)
    if patch == "Brass" and pt in [55, 50, 53]:
        vol *= 0.97
    if low:
        vol *= e(
            t, 0, 0.8, 0.053, 1, 0.14, 1.08, 0.32, 0.96, 0.53, 0.99, 0.94, 0.80, 1.52, 0
        )
    noise = unit(band(g.standard_normal(len(t)), max(50, f * 0.5), min(4700, f * 5)))
    z += noise * (0.057 if low else 0.123) * exp(-t / 0.026)
    if patch in ("Nasal", "Wah", "Reed", "Bloom", "Brass"):
        z += 0.076 * unit(band(g.normal(size=len(t)), 830, 1980)) * exp(-t / 0.102)
    if patch == "Bloom":
        z += 0.073 * unit(band(g.normal(size=len(t)), 630, 4250)) * exp(-t / 0.49)
        z += 0.133 * sin(phase(6 * f + 5 * sin(25 * t))) * exp(-t / 0.28)
        z = sat(z * 0.63, 0.98) * 1.49
    return pair(z * vol * amp, side * vol * amp)


def space(pt):
    t = clock(1.02)
    z = 0
    for p in chords[pt - 24]:
        f = pitch(p)
        for h, amp in enumerate([1, 0.38, 0.31, 0.18, 0.09], 1):
            z += (
                amp
                * sin(phase(h * f * (1 + 0.003 * sin(t * 16 + h + p))))
                * min(1, f / 156)
            )
    z *= exp(-t / 0.265) * gate(t, 0.009, 0.12)
    wet = spread(band(z, 71, 2980), 1)
    return wet * 0.040


def synth(patch, pt):
    g = np.random.default_rng(sum(ord(c) for c in patch) + pt * 789)
    send = 0.115
    if patch == "Space":
        return space(pt).astype("f")
    if patch in ("Felt", "Hard felt"):
        a = kick(g) * (1.12 if patch == "Hard felt" else 0.98)
        send = 0.079
    elif patch.startswith("Murmur"):
        a = hum(int(patch.split()[1]) - 1, g)
        send = 0.075
    elif patch == "Steel drag":
        a = drag(g)
        send = 0.394
    elif patch in (
        "Block",
        "Double",
        "Shears",
        "Snap",
        "Wide snap",
        "Clash",
        "Can",
        "Rattle",
    ):
        a = drum(patch, g)
        send = 0.218 if patch in ("Can", "Rattle", "Double") else 0.142
    else:
        a = voice(patch, pt, g)
        send = 0.117 if patch == "Round" else 0.238
    a = room(a * gate(clock(len(a) / r))[:, None], send)
    return np.clip(a, -0.976, 0.976).astype("f")
