"""Small offline instrument rack. All samples start from oscillators and seeded noise."""

import numpy as np
from numpy import sin, cos, pi, exp, tanh, interp, clip
from scipy.signal import butter, sosfilt, fftconvolve
from score import step
from zlib import crc32

r = 44100
tau = pi * 2


def hz(n):
    return 440 * 2 ** ((n - 57) / 12)


def sat(x, g):
    return tanh(g * x) / g


def bp(x, l, h):
    return sosfilt(butter(2, [l, h], fs=r, btype="bandpass", output="sos"), x, axis=0)


def stereo(x, p=0):
    return np.stack((x * (1 - p), x * (1 + p)), 1)


def level(x, target):
    return x * (target / (np.std(x) + 1e-8))


def room(x, rng, time=0.6, amt=0.14):
    t = np.arange(round(r * time)) / r
    z = np.empty_like(x)
    for i in [0, 1]:
        ir = (
            bp(rng.normal(size=len(t)), 200, 4400)
            * np.minimum(1, t / 0.038)
            * exp(-6 * t / time)
        )
        ir[t < 0.013] = 0
        wet = fftconvolve(x[:, i], ir)[: len(x)]
        z[:, i] = x[:, i] + level(wet, x[:, i].std() * amt)
    return z


def env(t, ts, vs):
    return interp(t, ts, vs)


def noise(rng, t, a, b):
    return level(bp(rng.standard_normal(len(t)), a, b), 1)


def percussion(k, p, rng):
    hot = k.startswith("Hot")
    k = k.removeprefix("Hot")
    dur = {
        "Thud": 0.295,
        "Crack": 0.245,
        "Snap": 0.199,
        "Zip": 0.024,
        "Rattle": 0.048,
        "Drag": 0.053,
        "Rust": 0.053,
        "Foil": 0.162,
        "Tick": 0.086,
    }[k]
    t = np.arange(round(dur * r)) / r

    def nz(a, b):
        return noise(rng, t, a, b)

    if k == "Thud":
        phase = tau * (
            34 * t + 8.55 * (1 - exp(-t / 0.0163)) + 1.28 * (1 - exp(-t / 0.0011))
        )
        body = sin(phase) + 0.31 * sin(phase * 2 + 0.6) + 0.14 * sin(phase * 3 + 0.4)
        body *= env(
            t,
            [0, 0.005, 0.024, 0.038, 0.057, 0.118, 0.185, 0.27],
            [0.56, 0.54, 0.35, 0.28, 0.29, 0.2, 0.05, 0],
        )
        thump = (
            sin(tau * (34.6 * t + 0.79 * (1 - exp(-t / 0.012))) + 0.2)
            * 0.115
            * exp(-t / 0.099)
        )
        x = stereo(sat(body + thump + 0.106 * nz(290, 2800) * exp(-t / 0.006), 1.68))
    elif k in ("Tick", "Foil"):
        l = 0.024 if k == "Tick" else 0.044
        metal = np.sign(
            sum(sin(tau * u * t) for u in [3301, 4902, 7169, 8763, 9360, 11908])
        )
        texture = level(bp(nz(7300, 16540) + 0.59 * metal, 6100, 17500), 1)
        g = 0.082 * (
            exp(-t / l)
            + 0.57 * exp(-t / 0.006)
            + 0.41 * exp(-(((t - 0.026) / 0.022) ** 2))
        )
        x = stereo(texture * g, 0.12) + stereo(
            nz(7600, 17000) * g * 0.25, np.ones(len(t)) * 0.69
        )
    elif k == "Rust":
        x = stereo(
            0.115 * (nz(700, 3910) + 0.32 * nz(4250, 12450)) * exp(-t / 0.039), 0.08
        )
    else:
        phase = tau * (
            56 * t + 11.64 * (1 - exp(-t / 0.0129)) + 1.04 * (1 - exp(-t / 0.00084))
        )
        contour = env(
            t,
            [0, 0.008, 0.018, 0.028, 0.034, 0.048, 0.077, 0.16],
            [0.52, 0.51, 0.43, 0.36, 0.19, 0.085, 0.014, 0],
        )
        shell = contour * tanh(
            1.65 * sin(phase + 0.3)
            + 0.09 * sin(2 * phase)
            + 0.22 * sin(phase * 3 + 0.73)
        )
        ring = 0.083 * exp(-t / 0.026) * sin(tau * 309 * t + 0.27 * sin(tau * 68 * t))
        snap = (
            nz(2100, 5010) * 0.82
            + nz(2700, 3150) * 0.27
            + nz(4200, 4540) * 0.31
            + 0.27 * nz(1000, 1830)
            + 0.335 * nz(5400, 12700)
        )
        amp = env(
            t,
            [0, 0.006, 0.013, 0.024, 0.035, 0.06, 0.09, 0.13, 0.21],
            [0.103, 0.091, 0.094, 0.145, 0.116, 0.064, 0.043, 0.019, 0],
        )
        amp *= 1.24
        if k == "Crack":
            amp *= 1.21
        if k == "Zip":
            amp *= 0.65
        if hot:
            amp *= 1.40
        dust = nz(400, 1350) * 0.069 * exp(-t / 0.018)
        x = stereo(sat(shell + ring + amp * snap + dust, 1.22)) + stereo(
            amp * nz(2000, 8400) * 0.39, -0.85
        )
        if hot:
            x = 1.19 * sat(x, 1.1)
        if k in ("Crack", "Snap"):
            x = room(x, rng, 0.19, 0.169)
    return x * clip((dur - t) / 0.003, 0, 1)[:, None] * clip(t / 0.00027, 0, 1)[:, None]


def speech(k, rng):
    # Two short interjections from a pulse train, shaped with moving resonances
    t = np.arange(round(r * 0.68)) / r

    def nz(a, b):
        return noise(rng, t, a, b)

    if k == "Clack":
        x = (
            0.37 * nz(400, 2950) * exp(-t / 0.018)
            + 0.19 * nz(2200, 8800) * exp(-t / 0.006)
            + 0.47
            * sin(tau * (660 * t + 2.7 * (1 - exp(-t / 0.005))))
            * exp(-t / 0.023)
        )
        x += 0.28 * sin(tau * 182 * t) * exp(-t / 0.046) + 0.185 * nz(1000, 3000) * exp(
            -abs(t - 0.021) / 0.007
        )
        return room(stereo(0.88 * tanh(1.75 * x)), rng, 0.28, 0.33)
    if k == "Call":
        knots = [0, 0.062, 0.098, 0.146, 0.182, 0.238, 0.28, 0.346, 0.408, 0.454]
        fs = [
            [315, 340, 422, 485, 430, 490, 535, 558, 470, 337],
            [1020, 1240, 1880, 1950, 2090, 1900, 1720, 1650, 1600, 1520],
            [1560, 1660, 2360, 2490, 2560, 2550, 2500, 2430, 2160, 2120],
        ]
        pitch = [161, 172, 181, 187, 190, 193, 188, 194, 201, 211]
        levels = [0, 0.42, 0.71, 0.83, 0, 0, 0.8, 1, 0.6, 0]
        hiss = 0.227 * nz(2000, 5000) * exp(-(((t - 0.221) / 0.03) ** 2)) + 0.132 * nz(
            1400, 4150
        ) * exp(-(((t - 0.469) / 0.015) ** 2))
    else:
        knots = [0, 0.037, 0.069, 0.104, 0.134, 0.176, 0.21, 0.253]
        fs = [
            [265, 284, 390, 620, 640, 576, 530, 360],
            [2240, 2230, 2050, 1740, 1695, 1640, 1560, 1450],
            [2900, 2760, 2670, 2600, 2600, 2540, 2480, 2400],
        ]
        pitch = [166, 169, 168, 161, 158, 153, 148, 145]
        levels = [0, 0.37, 0.59, 1, 1, 0.56, 0.165, 0]
        hiss = 0.009 * nz(790, 3700) * exp(-(((t - 0.181) / 0.047) ** 2))
    phase = tau * np.cumsum(interp(t, knots, pitch) + 0.9 * nz(3, 27)) / r
    freqs = np.array([interp(t, knots, f) for f in fs])
    x = 0
    for n in range(1, 28):
        v = n * interp(t, knots, pitch)
        gain = sum(
            a * exp(-0.5 * ((v - form) / w) ** 2)
            for form, a, w in zip(freqs, [1, 0.6, 0.28], [82, 103, 145])
        )
        x += (gain + 0.39 / n) * sin(phase * n + 0.7 * n + 0.2 * sin(n))
    x = bp(x * interp(t, knots, levels) * 0.229 + hiss, 151, 4300)
    if k == "Call":
        x += (
            0.222
            * sin(tau * (80 * t + 0.7 * sin(tau * 2.7 * t)))
            * exp(-(((t - 0.229) / 0.155) ** 2))
        )
    x += 0.021 * nz(300, 6030) * clip(1.1 - t * 1.72, 0, 1)
    return room(
        stereo(0.63 * tanh(x * 1.65), -0.09 if k == "Call" else 0.03),
        rng,
        0.43,
        0.57 if k == "Call" else 0.165,
    )


def synth(patch, p):
    rng = np.random.default_rng(crc32((patch + str(p)).encode()))
    k, *dur = patch.split()
    if not dur:
        x = speech(k, rng) if k in ["Call", "Reply", "Clack"] else percussion(k, p, rng)
    else:
        gate = float(dur[0]) * step * 2
        rel = {
            "Sub": 0.006,
            "Sky": 0.079,
            "Halo": 0.18,
            "Chime": 0.145,
            "Cello": 0.057,
        }.get(k, 0.104)
        t = np.arange(round((gate + rel * 5) * r)) / r
        envr = exp(-np.maximum(t - gate + 0.003, 0) / rel)
        freq = hz(p)
        if k == "Sub":
            ph = (
                tau
                * freq
                * (t + 0.00046 * (1 - exp(-t / 0.006)) + 0.00016 * sin(4 * t) ** 2)
            )
            wave = (
                sin(ph)
                + 0.57 * sin(2 * ph + 0.41)
                + 0.31 * sin(3 * ph + 0.91)
                + 0.129 * sin(4 * ph + 1.3)
                + 0.068 * sin(5 * ph + 1.7)
            )
            wave += 0.18 * sin(ph * 0.5 + 0.28) * (p <= 22)
            x = stereo(0.186 * sat(wave, 0.47) * clip(t / 0.004, 0, 1) * envr)
        elif k in ["Sky", "Halo", "Chime", "Prism"]:
            v = 8.08 + 0.07 * rng.random()
            mod = sin(tau * v * t + 0.16 * sin(1.7 * t))
            depth = 0.0149 if k != "Chime" else 0.0045
            f = freq * (1.0142 if k not in ("Chime", "Prism") else 1.001)
            ph = (
                tau
                * np.cumsum(
                    f
                    * (
                        1
                        + depth * mod
                        + 0.0013 * sin(tau * 1.52 * t)
                        - 0.011 * exp(-t / 0.013)
                    )
                )
                / r
            )
            att = {"Sky": 0.008, "Halo": 0.012, "Chime": 0.03, "Prism": 0.063}[k]
            a = (1 - exp(-t / att)) * envr
            a *= 0.95 + 0.054 * mod + 0.031 * sin(tau * 3.13 * t)
            if k == "Halo":
                a *= exp(-((t / (1.21 if p == 80 else 1.91)) ** 1.65))
            if k == "Chime":
                a *= 0.42 + 0.58 * exp(-t / 0.61)
            if k == "Sky":
                a *= 0.81 + 0.19 * exp(-t / 0.8)
            core = (
                sin(ph)
                + (0.34 if p < 70 else 0.15) * sin(ph * 2 + 0.38)
                + 0.079 * sin(3 * ph + 0.8)
                + 0.052 * sin(4 * ph + 0.72)
            )
            if k == "Chime":
                core += (
                    0.237 * sin(ph * 2.013 + 0.4)
                    + 0.197 * sin(ph * 4.006 + 0.17) * exp(-t / 0.46)
                    + 0.19 * sin(ph * 7.981) * exp(-t / 0.49)
                    + 0.23 * sin(ph * 3.017) * exp(-t / 0.72)
                    + 0.14 * sin(ph * 5.96) * exp(-t / 0.84)
                )
            if k == "Halo" and p == 80:
                core = sin(ph + 0.96 * cos(tau * 8.08 * t)) + 0.09 * sin(ph * 2)
            if k == "Prism":
                phi = tau * freq * (1.008 * t + 0.00032 * sin(15 * t)) + 0.94 * sin(
                    tau * 8.1 * t
                )
                core = (
                    0.85 * sin(2 * phi)
                    + 1.08 * sin(4 * phi + 0.42 * sin(tau * 6.4 * t))
                    + 0.14 * sin(6 * phi)
                )
                a *= clip(1.22 - 1.08 * t / gate, 0, 1)
            other = sin(ph + 0.41 * sin(4 * t) + 0.64)
            x = stereo(0.83 * core) + stereo(0.245 * other, 0.61)
            x = (
                sat(x, 0.65)
                * a[:, None]
                * {
                    "Sky": 0.26,
                    "Halo": 0.323 if p == 80 else 0.268,
                    "Chime": 0.146,
                    "Prism": 0.086,
                }[k]
            )
            x = room(x, rng, 0.69, 0.19 if k == "Sky" else 0.26)
        else:
            amp, att, bright, depth, wet = {
                "Bow": (0.198, 0.377, 0.72, 0.0056, 0.205),
                "Cello": (0.119, 0.083, 0.9, 0.0026, 0.137),
                "Reed": (0.204, 0.092, 0.48, 0.0021, 0.14),
                "Arc": (0.165, 0.405, 0.58, 0.0066, 0.205),
                "Mist": (0.102, 0.221, 0.75, 0.0041, 0.253),
            }[k]
            if k == "Arc" and p >= 69:
                amp = 0.193
                bright = 0.86
                depth = 0.0032
            if k == "Reed" and p >= 58:
                amp = 0.276
            x = np.zeros((len(t), 2))
            for j, (det, pan, g) in enumerate(
                [(0, 0.02, 1), (-0.0038, -0.65, 0.286), (0.0061, 0.79, 0.315)]
            ):
                vib = sin(
                    tau * (5.14 + 0.35 * j) * t
                    + rng.uniform(0, tau)
                    + 0.51 * sin(4.3 * t)
                )
                wobble = 0.0016 * sin(tau * (0.79 + 0.1 * j) * t) + 0.00085 * sin(
                    16.1 * t + 0.74 * j
                )
                instability = (vib * depth + wobble) * clip(
                    0.32 + 2.6 * t, 0, 1
                ) + 0.009 * exp(-t / 0.04) * (j - 1)
                f = freq * (1.0015 + det + instability)
                ph = tau * np.cumsum(f) / r + rng.random() * tau
                a = (
                    1
                    + 0.165 * sin(tau * 5.2 * t + j)
                    + 0.109 * sin(tau * 1.1 * t + 0.5 * j)
                )
                voice = sin(ph)
                for n in range(2, min(22, round(6800 / freq))):
                    body = (
                        0.7
                        + 0.66 * exp(-(((n * freq - 570) / 310) ** 2))
                        + 0.32 * exp(-(((n * freq - 2200) / 520) ** 2))
                    )
                    gain = (
                        bright
                        * body
                        / (n**1.31)
                        * (1 + 0.79 * clip((n * freq - 1150) / 1700, 0, 1))
                    )
                    if n == 2 and k in ("Cello", "Bow", "Arc"):
                        gain *= 1.6
                    voice += gain * sin(n * ph + 0.37 * n + 0.27 * vib * n)
                x += stereo(voice * a * g, pan)
            x = level(x, 0.741) * amp
            attack = min(att, gate * 0.35)
            a = (1 - exp(-t / attack * 1.92)) * envr
            if k == "Bow":
                a *= 0.74 + 0.31 * clip(t / 0.91, 0, 1)
            if k == "Arc":
                a *= 1 + 0.19 * sin(6 * t + 1.25) + 0.084 * sin(13 * t)
                if p == 56 and gate > 1.3:
                    a *= 0.66 + 0.8 * (t / gate)
                if p == 70:
                    a *= 0.84 + 0.28 * (t / gate)
            if k == "Reed":
                a *= 1 + 0.09 * sin(4.7 * t + 0.82)
            if k == "Mist":
                a *= 0.82
            x += (
                stereo(0.028 * amp * noise(rng, t, 790, 5120))
                * (0.33 + 0.67 * exp(-t / 0.16))[:, None]
            )
            x = room(sat(x * a[:, None], 1.81), rng, 0.81, wet)
    x[-min(190, len(x)) :] *= np.linspace(1, 0, min(190, len(x)))[:, None]
    return (x / max(1, np.amax(abs(x)) / 0.987)).astype("f")
