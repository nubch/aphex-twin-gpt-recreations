from score import r, step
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


from voice import voice


def sine(t, f, p=0):
    return sin(2 * pi * f * t + p)


def env(t, atk, fall):
    return (1 - exp(-t / atk)) * exp(-t / fall)


def mono(x):
    return pair(x, x * 0.037)


def rings(t, g, freqs):
    return sum(sine(t, f, g.uniform(0, 6.28)) * a for f, a in freqs)


def colour(t, g, lo, hi):
    return unit(band(g.normal(size=len(t)), lo, hi, 4))


def stereo(x, s, amt):
    return pair(x, unit(s) * amt * x.std())


def dry(k, n, g):
    if k in ["Machines", "Radio", "Reply", "Nasty", "Tea"]:
        z = voice(k)
        if k == "Radio":
            t = np.arange(len(z)) / r
            z *= 0.88 + 0.12 * sin(2 * pi * 24 * t)
            z += np.roll(z, 338) * 0.24
        return pair(z, np.roll(z, 102) * 0.15)
    if k == "Piston":
        t = clock(0.243)
        u = t * 2 ** ((n - 36) / 12)
        a = (
            sine(u, 96, 0.43) * 0.111
            + sine(u, 125, -1.92) * 0.127
            + sine(u, 172, 0.3) * 0.039
            + sine(u, 224, 1.7) * 0.016
        )
        b = (
            sine(u, 78.5, 0.9) * 0.081
            + sine(u, 114.3, 1.33) * 0.082
            + sine(u, 168, 0.6) * 0.054
            + sine(u, 52.4, 1.1) * 0.056
            + sine(u, 34.4, 4.7) * 0.035
        )
        x = a * e(t, 0, 1.3, 0.054, 1, 0.086, 0) + b * e(
            t, 0, 0.24, 0.055, 0.34, 0.085, 1, 0.15, 0.74, 0.205, 0.44, 0.243, 0
        )
        x += 0.19 * sin(phase(110 + 192 * exp(-u / 0.004))) * exp(-t / 0.016)
        return mono(0.49 * tanh(2.42 * x) * gate(t, 0.00023, 0.016))
    if k == "Felt":
        t = clock(0.124)
        x = sin(phase(47 + 81 * exp(-t / 0.013) + 256 * exp(-t / 0.0013)) - 0.32)
        return mono(
            x
            * 0.347
            * e(
                t,
                0,
                1,
                0.022,
                0.89,
                0.036,
                0.69,
                0.048,
                0.29,
                0.066,
                0.059,
                0.11,
                0.025,
                0.124,
                0,
            )
            * gate(t)
        )
    if k.startswith("Drop "):
        d = float(k.split()[1]) * 0.094417
        t = clock(d)
        f = 36.8 if n == 14 else 41.53
        x = sin(
            phase(f + 91 * exp(-t / 0.033) + 76 * exp(-t / 0.0045) + 0.28 * sin(23 * t))
            - 0.98
        )
        e1 = (
            e(
                t,
                0,
                0.3,
                0.02,
                0.4,
                0.043,
                0.66,
                0.095,
                1,
                d * 0.56,
                0.98,
                d * 0.81,
                0.82,
                d,
                0.03,
            )
            if d > 0.4
            else e(t, 0, 0.28, 0.044, 0.66, 0.088, 1, d, 0.46)
        )
        if d > 0.635:
            e1 *= e(t, 0, 1, 0.205, 1, d - 0.14, 0.22, d, 0.01)
        return mono(0.496 * tanh(x * 1.14) * 1.23 * e1 * gate(t, 0.001, 0.031))
    if k in ["Oak", "Porcelain", "Grain"]:
        t = clock(0.209)
        u = t * 2 ** ((n - 48) / 12)
        # hard resonator with diffuse inharmonic modes
        fm = [
            (746, 0.79),
            (771, 0.74),
            (830, 0.64),
            (1092, 1.12),
            (1117, 1),
            (1182, 0.9),
            (1234, 0.77),
            (1484, 0.94),
            (1991, 0.87),
            (3803, 1.1),
            (3582, 0.64),
        ]
        b = unit(rings(u, g, fm) + colour(t, g, 740, 1900) * 1.6)
        body = unit(
            rings(u, g, [(f, 1) for f in [747, 770, 798, 860, 1092, 1118, 1185, 1486]])
        )
        c = colour(t, g, 1210, 3800)
        a = colour(t, g, 4600, 11200)
        low = unit(b + 0.43 * c)
        side = colour(t, g, 2150, 5060)
        z = (
            pair(0.76 * low, 0.55 * side + 0.45 * colour(t, g, 910, 1560))
            * (0.078 * exp(-t / 0.06))[:, None]
        )
        z += (
            pair(0.51 * c, 0.9 * colour(t, g, 1590, 4500))
            * (0.061 * exp(-t / 0.008))[:, None]
        )
        if k != "Porcelain":
            z += (
                pair(0.85 * a, 0.49 * colour(t, g, 5500, 13700))
                * (0.129 * exp(-t / 0.015))[:, None]
            )
        z += (
            pair(body, 0.78 * colour(t, g, 3800, 4900))
            * (0.043 * env(t, 0.007, 0.091))[:, None]
        )
        if k == "Grain":
            z *= exp(-t[:, None] / 0.041)
        return z * gate(t, 0.00035, 0.024)[:, None]
    if k in ["Latch", "Slam", "Latch noise", "Dart", "Tunnel"]:
        t = clock(0.36)
        s = 2 ** ((n - 60) / 12)
        a = colour(t, g, 4570 * s, 10500 * s)
        b = colour(t, g, 1980 * s, 4700 * s)
        c = colour(t, g, 6400 * s, 10600 * s)
        z = (
            pair(0.84 * a, 0.5 * c) * (0.256 * exp(-t / 0.009))[:, None]
            + pair(0.38 * b, 0.91 * colour(t, g, 2100, 4500))
            * (0.14 * exp(-t / 0.01))[:, None]
        )
        if k in ["Slam", "Tunnel", "Dart"]:
            m = unit(
                rings(
                    t,
                    g,
                    [(f, 1) for f in [650, 790, 1142, 1232, 1700, 2120, 3125, 3174]],
                )
                + colour(t, g, 756, 3580) * 4
            )
            z += (
                pair(m * 0.63, colour(t, g, 2390, 4040) * 0.79)
                * (0.036 * exp(-t / 0.101))[:, None]
            )
            z += pair(c, 0.51 * a) * (0.09 * exp(-t / 0.062))[:, None]
            if k == "Tunnel":
                return spread((c * 0.055 + 0.031 * m) * exp(-t / 0.08), 1) * 1.54
        if k == "Latch noise":
            z = pair(a, b * 0.49) * (0.057 * exp(-t / 0.049))[:, None]
        return z * gate(t, 0.00023, 0.02)[:, None]
    if k in ["Comb", "Foil"]:
        t = clock(0.3802)
        ix = n - 48
        contours = [
            [1, 0.96, 0.96, 1, 0.92],
            [0.38, 0.54, 0.87, 0.96, 1],
            [1, 0.64, 0.31, 0.28, 0.065],
            [0.62, 0.24, 0.63, 0.94, 0.87],
            [0.98, 0.96, 1, 0.24, 0.073],
            [1, 0.61, 0.56, 0.52, 0.52],
            [0.96, 0.49, 0.59, 0.9, 1],
            [0.96, 0.97, 0.99, 0.57, 0.72],
        ]
        a = np.interp(t, [0, 0.099, 0.175, 0.216, 0.375], contours[ix]) * gate(
            t, 0.00025, 0.005
        )
        if k == "Comb":
            # two metallic frequencies with slightly different cycle lengths
            u = t + 0.000003 * sin(61 * t) + 0.0000014 * sin(201 * t)
            ff = [
                5656,
                6059,
                6211,
                6261,
                6413,
                6463,
                6514,
                6716,
                6917,
                7119.6,
                7271.4,
                7473,
                7680,
                7877,
                8029,
                8635,
                8786,
            ]

            def bank():
                return unit(
                    rings(
                        u,
                        g,
                        zip(
                            ff,
                            [
                                0.56,
                                0.5,
                                0.5,
                                0.62,
                                1,
                                0.38,
                                0.43,
                                0.58,
                                0.67,
                                0.67,
                                0.94,
                                0.47,
                                0.33,
                                0.41,
                                0.69,
                                0.38,
                                0.48,
                            ],
                        ),
                    )
                )

            z = pair(0.94 * bank(), 0.4 * bank()) * 0.095
        else:
            x = colour(t, g, 5480, 9470)
            s = colour(t, g, 5200, 10200)
            z = (
                pair(x * 0.81, s * 0.58) * 0.095
                + pair(0.36 * colour(t, g, 2410, 4450), colour(t, g, 3100, 4660))
                * 0.016
            )
            z += pair(
                0.008 * colour(t, g, 1260, 3330), 0.021 * colour(t, g, 4100, 5800)
            )
        return z * a[:, None]
    if k == "Motor":
        t = clock(0.767)
        u = phase(117.6 + 0.55 * sin(18 * t) + 0.58 * sin(5 * t))
        y = (
            0.24 * sin(u)
            + 0.085 * sin(0.75 * u)
            + 0.044 * sin(1.5 * u)
            + 0.019 * sin(2.5 * u)
            + 0.016 * sin(0.5 * u)
            + 0.009 * sin(7 * u)
            + 0.01 * sin(4 * u)
            + 0.009 * sin(5 * u)
        )
        return mono(y * gate(t, 0.005, 0.017))
    if k in ["Short", "Ratchet", "Spit", "Cloth", "Rip"]:
        d = dict(Short=0.141, Ratchet=0.336, Spit=0.334, Cloth=0.312, Rip=0.355)[k]
        t = clock(d)
        u = t.copy()
        if k == "Spit":
            u += 0.000009 * sin(2 * pi * t * 44) + 0.000005 * sin(2 * pi * t * 78)
        if k == "Cloth":
            u += 0.000098 * sin(2 * pi * t * 21) + 0.000023 * sin(2 * pi * t * 108)
        if k == "Rip":
            u += 0.000008 * sin(2 * pi * t * 31)

        def bank():
            return unit(
                rings(
                    u,
                    g,
                    [
                        (7070, 0.24 if k == "Rip" else 0.96),
                        (10037, 0.65),
                        (7609, 0.53),
                        (8743, 0.47),
                        (9983, 0.41),
                        (7016, 0.4),
                        (7520, 0.29),
                        (6960, 0.34),
                        (7417, 0.35),
                        (6122, 0.43),
                    ],
                )
            )

        a = (
            pair(bank() * 0.86, bank() * 0.53) * 0.104
            + pair(colour(t, g, 4400, 12800), colour(t, g, 4100, 10900) * 0.65) * 0.054
        )

        def rasp():
            return unit(
                rings(
                    u,
                    g,
                    [
                        (2968, 0.73),
                        (4641, 0.83),
                        (2322, 0.59),
                        (3060, 0.4),
                        (2918, 0.34),
                        (2375, 0.4),
                    ],
                )
            )

        a += pair(0.49 * rasp(), 0.94 * rasp()) * (0.096 if k == "Rip" else 0.054)
        if k in ["Rip", "Cloth", "Spit"]:
            a += (
                pair(colour(t, g, 880, 3800), colour(t, g, 1200, 4100))
                * 0.035
                * (0.71 + 0.29 * sin(2 * pi * t * (34 + 28 * t)))[:, None]
            )
        if k == "Spit" or k == "Cloth":
            w = t / d
            bends = (
                np.cumsum(
                    1
                    + 0.47 * sin(2 * pi * (w * 1.03 + 0.09)) * w**0.44
                    + 0.08 * sin(41 * w)
                    + 0.035 * sin(108 * w)
                )
                / r
            )
            # tear the oscillator output into short grains and scan at changing speed
            b = np.stack([np.interp(bends % (0.94 * d), t, u) for u in a.T], 1)
            noise = pair(colour(t, g, 740, 3070), colour(t, g, 2550, 5870)) * 0.062
            a = (a * (1 - w[:, None]) ** 2 + b * (0.24 + 0.82 * w[:, None]) + noise) * (
                0.83 + 0.19 * sin(54 * w) + 0.16 * sin(147 * w)
            )[:, None]
            a *= e(w, 0, 0.62, 0.13, 0.86, 0.37, 1, 0.55, 0.77, 0.78, 1, 1, 0.32)[
                :, None
            ]
        if k == "Cloth":
            a *= 0.56
        if k == "Rip":
            a *= e(t, 0, 0.21, 0.062, 0.64, 0.2, 1, 0.29, 1, 0.35, 0.21)[:, None]
        return a * gate(t, 0.0008, 0.029)[:, None]
    if k in ["Bend", "Tweet", "Skew", "Gargle", "Beak"]:
        d = dict(Bend=0.306, Tweet=0.343, Skew=0.272, Gargle=0.409, Beak=0.239)[k]
        t = clock(d)
        if k in ["Beak", "Bend"]:
            u = t * (0.988 if k == "Beak" else 1) + 0.000007 * sin(97 * t)

            def reed():
                return unit(
                    rings(
                        u,
                        g,
                        [
                            (4689, 0.93),
                            (4899, 0.89),
                            (4484, 0.44),
                            (5102, 0.47),
                            (4585, 0.32),
                            (4840, 0.28),
                            (6253, 0.37),
                        ],
                    )
                )

            z = pair(0.39 * reed(), 0.95 * reed()) * 0.049
            m = unit(
                rings(
                    u,
                    g,
                    [
                        (f, 1)
                        for f in [1155, 1362, 1664, 1871, 1745, 1833, 1355, 1260, 1087]
                    ],
                )
            )
            z += pair(m, colour(t, g, 750, 2150) * 0.57) * 0.037
            z += pair(colour(t, g, 1200, 2300), colour(t, g, 2300, 4400)) * 0.016
            if k == "Beak":
                z += pair(0.9 * m, colour(t, g, 2450, 4550)) * 0.026
        elif k == "Gargle":
            u = t + 0.00041 * sin(74 * t)
            z = (
                pair(
                    unit(rings(u, g, [(f, 1) for f in np.arange(688, 1450, 53)])),
                    colour(t, g, 720, 1480) * 0.42,
                )
                * 0.031
            )
        else:
            u = t + 0.000015 * sin(157 * t) + 0.000009 * sin(302 * t)
            f = 2944 if k == "Tweet" else 2270

            def fan():
                return unit(
                    rings(u, g, [(f + i * 92, 1) for i in [0, -1, 1, -2, 2, -3]])
                    + colour(t, g, f - 360, f + 350) * 1.3
                )

            z = pair(0.46 * fan(), 0.92 * fan()) * 0.062
            z += (
                pair(sine(t, 6135 if k == "Tweet" else 7792), sine(t, 6205) * 0.62)
                * 0.032
            )
        return z * gate(t, 0.002, 0.048)[:, None]
    return tonal(k, n, g)


def tonal(k, n, g):
    if k == "Mains":
        t = clock(3.017 if n == 48 else 2.71)
        amp = (
            e(
                t,
                0,
                0,
                0.4,
                0,
                0.46,
                0.034,
                1.98,
                0.034,
                2.1,
                0,
                2.35,
                0.007,
                2.5,
                0.033,
                2.98,
                0.052,
            )
            if n == 48
            else e(t, 0, 0.02, 1, 0.038, 1.36, 0.134, 2.37, 0.13, 2.52, 0.032)
        )
        return mono((sine(t, 50.51) + 0.14 * sine(t, 151.53)) * amp * gate(t))
    if k == "Air":
        t = clock(3.52 if n == 48 else 2.88)
        a = colour(t, g, 790, 3800)
        return (
            pair(a, colour(t, g, 1450, 4160) * 0.71)
            * (0.0021 if n == 48 else 0.0043)
            * gate(t, 0.34, 0.31)[:, None]
        )
    if k == "Return":
        t = clock({36: 1.188, 45: 2.656, 48: 1.24}[n])
        if n == 36:
            x = (
                0.266 * sine(t, 129.18)
                + 0.019 * sine(t, 387.54)
                + 0.035 * sine(t + 0.000012 * sin(47 * t), 1171)
                + 0.012 * sine(t, 2740)
            )
            return mono(x * gate(t, 0.12, 0.031) * exp(3.04 * (t - t[-1])))
        x = (
            rings(t, g, [(1639, 0.018), (2018, 0.016), (2744, 0.006), (1297, 0.008)])
            if n == 45
            else rings(t, g, [(1264, 0.021), (1098, 0.015), (2004, 0.012)])
        )
        return pair(x, colour(t, g, 1350, 2480) * 0.012) * gate(t, 0.58, 0.52)[:, None]
    if k in ["Chop", "Bell Gate"]:
        t = clock(0.27)
        x = (
            0.422 * sine(t, 54.55) + 0.04 * sine(t, 163.65)
            if k == "Chop"
            else 0.064 * sine(t, 492.8)
            + 0.024 * sine(t, 2364.4)
            + 0.021 * sine(t, 2254.7)
        )
        return mono(x * gate(t, 0.005, 0.014))
    # fundamentals, sidebands, and release envelopes
    d, hold, tau, partials, high = {
        23: (
            3.1,
            1.5,
            0.426,
            [(61.05, 0.322), (122.1, 0.084), (183.15, 0.016), (244.2, 0.013)],
            [(554, 0.075), (615, 0.047), (493, 0.031), (738, 0.012), (1107, 0.013)],
        ),
        24: (
            2.67,
            1.5,
            0.35,
            [(61.05, 0.46), (183.1, 0.032)],
            [(554, 0.12), (491, 0.017)],
        ),
        11: (
            3.75,
            1.87,
            0.34,
            [(30.53, 0.19), (91.59, 0.111), (152.65, 0.024)],
            [(276, 0.084), (266, 0.015), (288, 0.014)],
        ),
        12: (
            2.66,
            1.86,
            0.31,
            [(30.53, 0.192), (91.59, 0.114), (152.65, 0.023)],
            [(276, 0.085), (266, 0.014), (288, 0.014)],
        ),
        21: (
            1.61,
            0.045,
            0.36,
            [(54.65, 0.142), (163.95, 0.016)],
            [
                (492.7, 0.024),
                (3830, 0.061),
                (3939, 0.059),
                (3392, 0.016),
                (4377, 0.015),
                (3721, 0.014),
                (4048, 0.014),
            ],
        ),
        22: (
            1.07,
            0.041,
            0.215,
            [(54.6, 0.236), (163.8, 0.019)],
            [(493, 0.19), (2254, 0.024), (2364, 0.028)],
        ),
        32: (
            4.58,
            4.21,
            0.17,
            [(103.22, 0.201), (69.33, 0.034), (139.4, 0.016)],
            [
                (275.6, 0.074),
                (448, 0.017),
                (592, 0.043),
                (971, 0.04),
                (682, 0.026),
                (304, 0.016),
            ],
        ),
        29: (1.28, 0.27, 0.25, [(86.17, 0.149)], []),
        36: (
            1.89,
            0.145,
            0.274,
            [(129.17, 0.241), (387.5, 0.015)],
            [(1171, 0.037), (2741, 0.01)],
        ),
        30: (
            1.98,
            0.99,
            0.31,
            [(86.23, 0.425)],
            [(784, 0.083), (746, 0.02), (3745, 0.016), (4528, 0.014), (4267, 0.015)],
        ),
    }[n]
    t = clock(d)
    amp = exp(-np.maximum(0, t - hold) / tau) * gate(
        t, 0.017 if n != 21 else 0.004, 0.06
    )
    if n == 32:
        amp *= e(t, 0, 1, 0.95, 1, 1.45, 0.54, 3.98, 0.54, 4.26, 0.17)
    if k == "Hollow":
        x = rings(t + 0.000018 * sin(19 * t), g, partials)
        return mono(x * amp)
    u = t + 0.000044 * sin(16 * t) + 0.000017 * sin(48 * t)
    if n in [11, 12]:
        u += 0.00151 * (1 - exp(-t / 0.09))
    if n in [23, 24]:
        u += 0.00029 * exp(-t / 0.13)
    x = sum(
        a
        * sine(u, f, g.random() * 6.28)
        * exp(
            -t
            / (
                0.43
                if n == 32 and f > 550
                else 16 if n == 32 else 0.67 if n != 21 else 1.4
            )
        )
        for f, a in high
    )
    if k == "Crystals":
        if n in [23, 24]:
            cloud = rings(
                t,
                g,
                [
                    (f, 0.009)
                    for f in [
                        3205,
                        2341,
                        2586,
                        2775,
                        2651,
                        2898,
                        3022,
                        2958,
                        3081,
                        3264,
                    ]
                ],
            )
            x = e(t, 0, 0.32, 0.28, 0.66, 1.08, 1, 1.65, 0.57, 2.52, 0) * cloud
            wash = colour(t, g, 5400, 9270) * 0.045 * exp(-t / 0.41)
            return (
                pair(x * 0.45 + wash, 0.91 * x + 0.37 * wash)
                * gate(t, 0.009, 0.031)[:, None]
            )
        if n in [11, 12]:
            cloud = rings(
                t,
                g,
                [
                    (f, 0.005)
                    for f in [
                        1488,
                        1170,
                        1598,
                        1911,
                        2037,
                        1264,
                        1448,
                        1787,
                        1542,
                        1025,
                        1520,
                    ]
                ],
            )
            space = colour(t, g, 650, 2450) * 0.011
            return pair(0.77 * cloud + 0.6 * space, 0.83 * cloud - space) * amp[:, None]
        z = colour(t, g, 1400, 3490) * 0.024 * exp(-t / 0.21) + rings(
            t, g, [(f, 0.007) for f in [1098, 1244, 1673, 2784, 3174, 4893]]
        ) * exp(-t / 0.62)
        return pair(z * 0.43, 0.97 * z) * amp[:, None]
    if k == "Plate":
        z = spread(band(x * amp, 205, 4900), 2)
        return (0.51 if n == 32 else 0.6) * pair(z.mean(1), z[:, 0] - z[:, 1])
    return pair(x, np.roll(x, 239) * (0.46 if n == 21 else 0.138)) * amp[:, None]


def synth(k, n):
    g = np.random.default_rng(433 + n + sum((i + 1) * ord(c) for i, c in enumerate(k)))
    a = dry(k, n, g)
    if k in [
        "Oak",
        "Porcelain",
        "Slam",
        "Gargle",
        "Tweet",
        "Spit",
        "Skew",
        "Machines",
        "Reply",
        "Nasty",
        "Tea",
        "Beak",
        "Bend",
    ]:
        w = spread(band(a.mean(1), 460, 6100), 0) * (
            0.48 if k in ["Gargle", "Slam", "Oak", "Porcelain"] else 0.20
        )
        w[: len(a)] += a
        a = w
    if k in ["Piston", "Felt"]:
        a -= 0.31 * band(a, 162, 315)
    if k in [
        "Oak",
        "Porcelain",
        "Latch",
        "Gargle",
        "Tunnel",
        "Slam",
        "Tweet",
        "Bend",
        "Skew",
        "Beak",
        "Cloth",
        "Spit",
        "Ratchet",
        "Short",
        "Rip",
    ]:
        m = a.mean(1)
        sd = a[:, 0] - m
        a = pair(m * 0.94, sd * 1.11)
        a += 0.35 * band(a, 3600, 5750)
        a = np.tanh(a * 1.83) / 1.73
    if k == "Tea":
        a -= 0.66 * band(a, 135, 570)
        a += 0.44 * band(a, 3480, 6350)
    if k == "Hollow":
        a *= 1.09 if n == 32 else 0.97
    if k == "Overtones" and n in (23, 24, 11, 12, 21):
        t = clock(len(a) / r)
        if n == 23:
            a *= 0.8
            a += (
                pair(
                    0.022 * sine(t, 553.7) + 0.018 * sine(t, 615.1),
                    0.01 * sine(t, 492.8),
                )
                * gate(t, 0.09, 0.16)[:, None]
                * exp(-t[:, None] / 0.84)
            )
        b = np.zeros_like(a)
        for delay, gain in [
            (0.084, 0.27),
            (0.177, 0.19),
            (0.249, 0.105),
            (0.324, 0.06),
            (0.418, 0.03),
        ]:
            j = int(delay * r)
            b[j:] += gain * a[:-j, ::-1]
        a = a * 0.89 + b
    if k == "Plate" and n == 32:
        a *= 0.63
    if k == "Beak":
        a *= 0.82
    if k == "Tea":
        a += pair(np.zeros(len(a)), colour(clock(len(a) / r), g, 3600, 5900)) * (
            abs(a[:, 0:1]) * 0.155
        )
    if k in ["Spit", "Cloth", "Short", "Ratchet", "Rip"]:
        t = clock(len(a) / r)
        if k == "Cloth":
            z = t / t[-1]
            a = (
                np.stack([np.interp(t * (1.106 - 0.62 * z), t, u) for u in a.T], 1)
                * gate(t, 0.012, 0.036)[:, None]
            )
            a += (
                pair(colour(t, g, 425, 970), colour(t, g, 1380, 3600))
                * (0.022 * (0.57 + 0.43 * sin(132 * t)) * gate(t, 0.013, 0.067))[
                    :, None
                ]
            )
        if k == "Ratchet" or k == "Short":
            a += (
                pair(colour(t, g, 4440, 7540), colour(t, g, 3750, 5750))
                * (0.037 * (1 - exp(-t / 0.09)))[:, None]
            )
        a *= gate(t, 0.0009, 0.019)[:, None]
    if k == "Piston":
        a -= 0.27 * sig.sosfiltfilt(
            sig.butter(2, [157, 312], fs=r, btype="bandpass", output="sos"), a, axis=0
        )
    if k == "Gargle" or k == "Oak":
        b = spread(band(a.mean(1), 450, 1700), 1)[: len(a)]
        a += 0.29 * b * gate(clock(len(a) / r), 0.022, 0.071)[:, None]
    if k.startswith("Drop "):
        a *= 0.919
    return (a * 0.93).clip(-0.995, 0.995).astype("f")
