import numpy as np

r = 44100
bpm = 94
step = 60 / bpm / 8
length = 90 * r
names = [
    "Kick",
    "Wood",
    "Scissors",
    "Drag",
    "Tin",
    "Bass",
    "Pluck",
    "Keys L",
    "Keys R",
    "Glass",
    "Horn",
    "Hum",
    "Hall",
]
score = [{} for s in names]


def emit(tr, t, patch, pt, vol):
    row, dl = divmod(round(t / step * 256), 256)
    if row >= 1128:
        return
    assert row not in score[tr], (tr, t, patch, row, score[tr][row])
    score[tr][row] = (patch, int(pt), int(np.clip(round(vol), 1, 128)), dl)


def hit(tr, i, patch, pt=48, vol=120, offset=-0.008):
    emit(tr, 7.51 + 2 * step * i + offset, patch, pt, vol)


for i, t in enumerate([0.183, 0.774, 1.399, 2.035, 2.66, 3.319, 4.01, 4.664]):
    emit(11, t, "Murmur " + str(i + 1), 38, 126)
# 6-bar drum phrases
for m in range(0, 384, 96):
    for k in range(3):
        b = m + k * 32
        if k < 2:
            hit(3, b, "Steel drag", 44, 126 if k == 0 else 81, 0.022)
            for j, v in zip(
                [0, 3, 9, 11, 16, 19, 25, 27],
                [
                    [112, 98, 104, 75, 111, 97, 96, 98],
                    [110, 74, 99, 97, 114, 81, 106, 82],
                ][k],
            ):
                hit(
                    0,
                    b + j,
                    "Felt",
                    24,
                    v,
                    -0.009 + [0, -0.0005, 0.0001, -0.001][j % 4],
                )
            for j, v in zip(
                [4, 7, 12, 15, 20, 23, 28, 31],
                [
                    [126, 108, 124, 75, 124, 125, 124, 123],
                    [108, 124, 125, 110, 123, 126, 126, 110],
                ][k],
            ):
                hit(1, b + j, "Block", 43, v, -0.011 - 0.001 * (j % 2))
        else:
            for j, v in zip(
                [0, 3, 9, 11, 16, 19, 25, 27], [127, 71, 107, 105, 107, 70, 69, 87]
            ):
                hit(3, b + j, "Rattle", 52, v, -0.01)
            for j, v in zip(
                [4, 7, 12, 15, 20, 23, 28, 31], [126, 89, 125, 54, 123, 75, 125, 106]
            ):
                hit(4, b + j, "Can", 57, v, -0.012)
        for j, v in zip(
            [2, 6, 8, 10, 14, 18, 22, 24, 26, 30],
            [111, 120, 115, 121, 119, 123, 102, 120, 124, 121],
        ):
            hit(
                2,
                b + j,
                "Shears",
                60,
                v if k < 2 else v - 6,
                -0.012 + 0.0027 * (j % 16 == 8),
            )
        # Tuned low notes share short plucks and longer resonant bodies
        for j, p, v in [
            (0, 22, 74 if k == 2 else 105),
            (8, 27, 111 if k == 1 else 123),
            (
                15 if k == 1 else 16,
                26,
                [68 if m == 0 else 95, 99 if m == 96 else 119, 80][k],
            ),
            (24, 31, 116),
        ]:
            if not (b == 0 and j == 0):
                hit(5, b + j, "Round", p, v, -0.004)
        for j, p, v in [
            (0, 34, 79 if k != 2 else 47),
            (4, 34, 114),
            (7, 39, 92),
            (12, 39, 79 if k == 0 else 101),
            (15 if k != 2 else 16, 38, 116 if k == 0 else 46),
            (19 if k == 1 else 20, 38, 105),
        ]:
            if j == 0 and b == 0:
                continue
            if k == 1 and j == 15:
                continue
            if k == 0 and j == 12 and m >= 192:
                continue
            if k == 0 and j == 12 and m == 0:
                v = 58
            patch = "Chime" if j in (7, 19, 20) else "Oak"
            hit(6, b + j, patch, p, v if b + j != 356 else 38)
        if k == 0:
            if m < 192:
                hit(6, b + 26, "Wah" if not m else "Pearl", 50, 120)
                hit(6, b + 29, "Nasal" if not m else "Pearl", 46, 120)
            else:
                hit(6, b + 26, "Pearl", 50, 88)
                hit(6, b + 29, "Pearl", 46, 103)
        else:
            hit(6, b + 26, "Oak", 43, 96 if k == 1 else 84)
            hit(6, b + 28, "Plink", 50, 112 if k == 1 else 93)
            hit(
                6,
                b + 30,
                ("Nasal" if m == 0 else "Reed") if k == 1 else "Pearl",
                46,
                122 if k == 1 else 98,
            )
    if m >= 192:
        for j, p, v in [
            (6, 43, 117),
            (8, 48, 124),
            (11, 48, 88),
            (15, 46, 111),
            (23, 46, 109),
            (27, 46, 102),
            (30, 48, 127),
        ]:
            hit(7, m + j, "Velvet", p, v)
        for j, p, v in [
            (7, 45, 125),
            (8, 53, 105),
            (11, 55, 80),
            (15, 50, 128),
            (23, 50, 109),
            (27, 50, 98),
        ]:
            hit(8, m + j, "Velvet", p, v)
        for j, p, v in [
            (38, 60, 122),
            (40, 60, 67),
            (42, 60, 79),
            (44, 60, 85),
            (45, 60, 106),
            (46, 58, 122),
            (55, 62, 126),
        ]:
            hit(9, m + j, "Pipe", p, v)
# Turn at 1:08.8
for m in [384, 480]:
    for j in [0, 8, 15, 17, 24, 32, 41, 43, 56, 58, 60, 61, 68, 80, 88, 90]:
        hit(
            0,
            m + j,
            "Hard felt",
            24,
            {60: 76, 61: 65, 68: 69, 88: 102}.get(j, 127),
            -0.01,
        )
    for j in [
        4,
        7,
        12,
        20,
        23,
        26,
        30,
        36,
        39,
        44,
        47,
        50,
        54,
        63,
        72,
        73,
        77,
        84,
        92,
        95,
    ]:
        hit(
            1,
            m + j,
            "Double",
            43,
            106 if j in (7, 23, 30, 36, 39, 44, 47, 54, 72) else 122,
            -0.012,
        )
    for j, v in zip(
        [
            2,
            6,
            10,
            14,
            16,
            18,
            22,
            29,
            31,
            34,
            38,
            40,
            42,
            52,
            55,
            62,
            64,
            72,
            74,
            87,
            89,
            94,
        ],
        [
            42,
            92,
            102,
            102,
            90,
            127,
            73,
            94,
            122,
            91,
            92,
            89,
            127,
            103,
            92,
            124,
            128,
            90,
            111,
            98,
            120,
            45,
        ],
    ):
        hit(2, m + j, "Snap" if j not in (18, 42, 64) else "Wide snap", 61, v, -0.011)
    for j in [33, 48, 56, 60, 64, 68, 72, 74, 76, 80, 84, 88, 90, 92, 94]:
        hit(3, m + j, "Shears", 60, 68 if j in [33, 48, 56, 80, 90] else 114, -0.01)
    for j in [46, 49, 68, 72, 94]:
        hit(4, m + j, "Can" if j == 68 else "Clash", 57, 99 if j == 46 else 117, -0.013)
    for j, p, v in [
        (0, 24, 97),
        (8, 34, 116),
        (14, 27, 126),
        (26, 29, 99),
        (28, 31, 109),
        (32, 24, 96),
        (40, 34, 120),
        (48, 29, 120),
        (52, 31, 100),
        (56, 34, 97),
        (62, 27, 120),
        (72, 29, 54),
        (80, 31, 82),
        (88, 34, 107),
        (93, 34, 82),
    ]:
        hit(5, m + j, "Round", p, v)
    for j, p, v in [
        (1, 36, 113),
        (11, 36, 122),
        (14, 39, 113),
        (24, 39, 57),
        (26, 41, 82),
        (28, 43, 81),
        (32, 43, 97),
        (34, 36, 74),
        (42, 36, 125),
        (48, 41, 127),
        (52, 43, 120),
        (58, 36, 86),
        (62, 39, 75),
        (81, 43, 84),
        (90, 36, 87),
    ]:
        hit(6, m + j, "Oak", p, v)
    for j, p, v in [
        (2, 48, 113),
        (8, 46, 112),
        (11, 48, 112),
        (14, 43, 86),
        (24, 46, 83),
        (26, 45, 128),
        (28, 46, 107),
        (30, 48, 69),
        (32, 43, 103),
        (40, 46, 126),
        (42, 48, 114),
        (48, 45, 79),
        (52, 46, 101),
        (56, 46, 111),
        (58, 48, 126),
        (68, 50, 67),
        (72, 48, 68),
        (80, 46, 82),
        (88, 46, 116),
        (90, 48, 103),
    ]:
        hit(7, m + j, "Velvet", p, v)
    for j, p, v in [
        (8, 50, 77),
        (11, 51, 103),
        (14, 51, 83),
        (26, 53, 77),
        (28, 55, 98),
        (30, 50, 92),
        (40, 50, 92),
        (42, 51, 89),
        (48, 53, 58),
        (56, 50, 84),
        (58, 51, 69),
        (62, 55, 93),
        (68, 53, 95),
        (72, 53, 120),
        (80, 45, 63),
        (88, 50, 86),
        (90, 51, 85),
    ]:
        hit(8, m + j, "Keys", p, v)
    for j, p, v in [
        (11, 63, 62),
        (30, 50, 109),
        (36, 48, 81),
        (40, 50, 94),
        (42, 46, 105),
        (45, 55, 113),
        (48, 57, 79),
        (58, 60, 84),
        (62, 55, 121),
        (68, 53, 110),
        (72, 48, 111),
        (76, 58, 112),
        (80, 58, 116),
        (84, 53, 124),
        (88, 53, 121),
        (90, 48, 119),
        (93, 34, 123),
    ]:
        if m == 480 and j < 24:
            continue
        hit(9, m + j, "Brass" if j != 93 else "Bloom", p, v)
for j, p, v in [
    (414, 55, 93),
    (420, 48, 102),
    (424, 50, 74),
    (426, 55, 83),
    (429, 55, 103),
    (446, 55, 88),
    (456, 41, 88),
    (464, 55, 82),
    (472, 50, 117),
    (474, 51, 107),
    (477, 46, 109),
    (481, 36, 108),
    (488, 46, 126),
    (491, 58, 124),
    (494, 43, 120),
    (506, 41, 111),
    (508, 43, 116),
    (510, 48, 123),
]:
    hit(10, j, "Bloom" if j >= 456 else "Brass", p, v)
for j, p, v in [(488, 50, 114), (491, 36, 91), (494, 39, 105), (506, 53, 87)]:
    hit(9, j, "Bloom", p, v)
# One fully wet instrument per simultaneous attack
from collections import defaultdict

sends = defaultdict(list)
for n in (5, 6, 7, 8, 9, 10):
    for row, (patch, p, v, d) in score[n].items():
        sends[row].append((patch, p, v, d))
for row, notes in sends.items():
    score[12][row] = ("Space", 0, max(v for _, p, v, d in notes), notes[0][3])
chords = sorted(set(tuple(p for _, p, v, d in notes) for notes in sends.values()))
for row, notes in sends.items():
    patch, pt, v, d = score[12][row]
    score[12][row] = (patch, 24 + chords.index(tuple(p for _, p, v, d in notes)), v, d)
