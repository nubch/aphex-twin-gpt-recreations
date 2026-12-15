import numpy as np

r = 44100
bpm = 151
step = 60 / bpm / 8
length = r * 90
names = [
    "Sub Kick",
    "Drive",
    "Snare",
    "Alloy",
    "Hiss",
    "Bend",
    "Squawk",
    "Resonance",
    "Chorale",
    "Reed",
    "Cathedral",
    "Air",
]
score = [{} for s in names]


def hit(tr, i, patch, pt, vol=128, offset=0):
    t = (0.117 + 2 * step * i + offset - max(0, min(i - 847, 40)) * 0.00054) / step
    row, delay = divmod(round(t * 256), 256)
    if row >= 1812:
        return
    assert row not in score[tr]
    score[tr][row] = (patch, int(pt), int(np.clip(round(vol), 1, 128)), delay)


# Synth settings on each step. Independent gates for the low and high layers.
curve = [
    (0, 1280),
    (57, 1280),
    (64, 1650),
    (68, 2120),
    (71, 1720),
    (76, 3200),
    (78, 1970),
    (83, 1210),
    (89, 1100),
    (96, 1170),
    (120, 1180),
    (132, 935),
    (142, 670),
    (146, 685),
    (151, 940),
    (156, 1320),
    (160, 1860),
    (164, 1290),
    (169, 760),
    (172, 1140),
    (177, 2450),
    (180, 1210),
    (186, 830),
    (192, 680),
]


def cutoff(i):
    if i >= 320:
        return 3300
    return int(round(np.interp(i, *zip(*curve)) / 100)) * 100


for m in list(range(0, 192, 32)) + list(range(320, 905, 32)):
    ks = [0, 3, 6, 8, 11, 14, 17, 19, 22, 24, 27]
    if m == 864:
        ks = [0, 3, 6, 8, 11, 14, 16, 19, 22, 24, 27, 30]
    if m == 896:
        ks = [1, 3, 6, 8]
    for j in ks:
        i = m + j
        gate = (
            1
            if (j in (3, 17) or j == 27 and m != 864 or j == 19 and m == 864)
            else 3 if j in (11, 19, 27) else 2
        )
        hit(
            0,
            i,
            "Diode " + str(gate),
            20,
            125 if m < 320 else 117,
            [-0.0005, -0.0012, 0.0014, -0.002][j % 4],
        )
        hit(1, i, "Bite", 30 + cutoff(i) // 100, 123)
    for j in (4, 12, 20, 28):
        i = m + j
        c = cutoff(i)
        end = j == 28 and m < 864
        hit(
            2,
            i,
            "Chop" if end else "Wire",
            30 + c // 100,
            126 if j == 4 else 116,
            0.0006,
        )
        hit(
            4,
            i,
            "Fizz short" if end else "Fizz",
            48,
            119 if c > 2650 else 76 if c >= 1900 else 27 if c >= 1100 else 12,
            0.0006,
        )
    if m < 864:
        hit(5, m + 29, "Doppler", 49, 127)
        hit(5, m + 30, "Doppler", 42, 123)
    for j in range(32):
        if j % 8 in (4, 5) or j in ks:
            continue
        i = m + j
        c = cutoff(i)
        h = j % 8 == 2 or j in (16, 30, 31) or (m == 864 and j == 17)
        if i < 320 and j in (16, 31):
            continue
        if (
            (m in (544, 768, 800, 832) and j == 31)
            or (m in (736, 768, 800, 832) and j == 16)
            or i == 738
        ):
            continue
        if i < 320 and not h and j != 29:
            hit(3, i, "Tick", 30 + c // 100, 88)
            continue
        if j == 29 and m < 864:
            continue
        if i < 320 and j == 30:
            hit(4, i, "Fizz micro", 48, 56)
            continue
        long = (i >= 640 and i < 864 and (j % 8 == 2 or j in (30, 31))) or (
            576 <= i < 640 and j in (2, 10)
        )
        if not h and 576 <= i < 864 and j < 16 and m != 704:
            continue
        hit(
            3,
            i,
            "Latch" if long else "Alloy" if h else "Tick",
            30 + c // 100,
            (128 if h else 114) if j != 31 else 105,
            -0.002,
        )
        if h and c > 2000:
            hit(4, i, "Fizz micro", 48, 105 if long else 81)
# Sparse resonant solo
for k in range(8):
    i = 192 + 16 * k
    for j in [0, 6]:
        hit(
            0,
            i + j,
            "Diode 2" if j == 0 else "Diode 5",
            21 if k == 6 and j == 6 else 20,
            127,
        )
        hit(7, i + j, "Squelch" if j == 0 else "Growl", 41 + k, 126)
    for j in (2, 3, 4):
        hit(6, i + j, "Zap " + str(j), 41 + k, 126 if j != 3 else 121)
# Sustained notes and fully wet parallel tracks
for m in list(range(0, 192, 64)) + list(range(320, 832, 64)):
    for j, p, v in [
        (0, 64, 92),
        (6, 57, 124),
        (12, 62, 99),
        (18, 55, 127),
        (34, 67, 86),
        (40, 59, 103),
        (46, 62, 120),
    ]:
        if j == 0 and m == 320:
            continue
        hit(8 if j in (6, 18, 40) else 9, m + j, "Reed", p, v)
        hit(10, m + j, "Vault", p, v)
        hit(11, m + j, "Shimmer", p, v)
