from pathlib import Path
import json

r = 44100
bpm = 159
step = 60 / bpm / 8
length = r * 75
names = [
    "Hammer",
    "Skin",
    "Wire",
    "Roll L",
    "Roll R",
    "Snap",
    "Sub Dive",
    "Static",
    "Speech",
    "Carrier",
    "Chime",
    "Clank",
    "Rotor",
    "Dust",
    "Elastic",
    "Rasp",
    "Zap",
    "Wood",
    "Grit",
    "Glass",
    "Room",
    "Reverse",
    "Line hum",
    "Hiss",
]
score = [{} for n in names]
grid = json.loads((Path(__file__).parent / "assets/timing.json").read_text())


def sec(i):
    return 3.002 + i * 0.094417


def put(tr, t, name, n=48, v=128):
    if t >= 75:
        return
    pos, delay = divmod(round(t / step * 256), 256)
    for j in tr if type(tr) == tuple else [tr]:
        if pos not in score[j]:
            score[j][pos] = (name, n, min(128, max(1, round(v))), delay)
            return
    print("collision", tr, round(t, 4), name)


def hit(tr, i, name, n=48, v=128):
    put(tr, sec(i), name, n, v)


for i, c in grid["hammer"]:
    if abs(i - round(i)) < 0.09 and round(i) != 152:
        hit(0, i, "Piston", 36, 120 * c)
for i in [
    65,
    90,
    137,
    142,
    146,
    158,
    168,
    173,
    196,
    230,
    247,
    288,
    329,
    332,
    340,
    355,
    414,
    489,
    492,
]:
    if not any(abs(i - k) < 0.09 for k, c in grid["hammer"]):
        hit(0, i, "Piston", 36, 60 if i < 180 else 52)
for i, c in grid["skin"]:
    if (
        i < 198
        and (abs(i * 2 - round(i * 2)) < 0.15 or 103 < i < 128)
        or i > 198
        and abs(i - round(i)) < 0.07
        or 304.6 < i < 308
    ):
        hit((1, 11), i, "Felt", 33, 80 * c)
for i, c in grid["clave"]:
    hit(
        (2, 11, 17),
        i - 0.014,
        "Porcelain" if 45.7 < i < 51.6 else "Oak",
        48,
        120 * c**0.72,
    )
for i, c in grid["tick"]:
    hit((3, 4, 5), i - 0.004, "Latch", 60, 119 * c**0.8)
for i in [
    10.33,
    10.66,
    11,
    11.33,
    11.66,
    21.25,
    21.5,
    31.75,
    33,
    33.5,
    67.48,
    87,
    108.7,
    144,
    145,
    174,
    175,
]:
    hit((4, 3, 5), i, "Latch", 60, 42)
for i, c in grid["late"]:
    hit((2, 11), i, "Oak", 47, c * 106)
for i, c in grid["metal"]:
    hit((3, 4), i, "Latch", 59, c * 84)
for i in [
    0,
    7,
    10,
    12,
    16,
    19,
    24,
    28,
    30,
    35,
    38,
    41,
    44,
    46,
    48,
    54,
    66,
    69,
    86.22,
    89.22,
    91.22,
]:
    hit(0, 664.12 + i, "Piston", 35, 110 if i != 54 else 78)
for i in [4, 9, 14, 20, 26.2, 36, 42, 45, 52, 55, 68, 71, 88.22, 95.22]:
    hit(1, 664.12 + i, "Felt", 33, 86)
for i in [28, 114, 684.14, 710.13, 718.12]:
    hit(5, i, "Slam", 52, 117 if i < 200 else 62)
    hit(20, i, "Tunnel", 52, 113 if i < 200 else 74)
for i in [66, 146.07, 152, 158, 166.68, 228, 388]:
    hit(
        15,
        i,
        {66: "Short", 152: "Spit", 158: "Cloth", 166.68: "Rip"}.get(i, "Ratchet"),
        47,
        128 if i < 180 else 82,
    )
for i in [78, 176, 248, 408]:
    hit(14, i, "Bend", 49, 122 if i != 248 else 92)
for i in [216, 252, 376, 412]:
    hit(16, i, "Tweet", 58, 120 if i in (216, 376) else 92)
for i in [268, 428]:
    hit(16, i, "Skew", 50)
for i in [316, 476]:
    hit(17, i, "Gargle", 44)
for i in [198, 358, 296, 456]:
    hit(5, i, "Dart", 53, 94)
for i in [208, 368]:
    hit(12, i, "Motor", 34)
for i in [304, 464]:
    for j in range(4):
        hit(11, i + 0.82 + j * 0.97, "Grain", 42, 99 - j * 5)
for i in [
    26.24,
    112.21,
    124.44,
    188,
    197.03,
    212.14,
    220.13,
    231.02,
    234.05,
    253.83,
    274.04,
    278.05,
    296.97,
    301,
    307.84,
    348.02,
    357.02,
    372.14,
    380.12,
    434.06,
    438.06,
    467.83,
    690.31,
]:
    k = round(i) if i < 340 else round(i) - 160
    d, v = {
        26: (2.7, 106),
        112: (2.7, 117),
        124: (2.2, 68),
        188: (5.6, 126),
        197: (3.6, 109),
        212: (4.6, 84),
        220: (8.2, 85),
        231: (2.5, 40),
        234: (5.8, 61),
        254: (2, 38),
        274: (4, 84),
        278: (2.5, 78),
        297: (3.4, 39),
        301: (3, 34),
        308: (8.4, 118),
    }.get(k, (3.4, 121))
    if i > 380 and i < 382:
        d = 3.1
    hit(6, i, "Drop " + str(d), 14 if k == 308 else 16, v)
for i in [
    20,
    64,
    80,
    88,
    92,
    98,
    106,
    120,
    128,
    134,
    144,
    170,
    182,
    196,
    248,
    264,
    280,
    300,
    308,
    320,
    344,
    360,
    374,
    396,
    408,
    424,
    440,
    460,
    468,
    480,
    500,
    680.12,
    700.12,
    716.12,
    728.13,
    750.35,
]:
    hit(18, i, "Latch noise", 57, 31 if 200 < i < 510 else 44)
# 80 steps of comb noise. Height and contour are independent.
levels = [
    101,
    60,
    82,
    49,
    80,
    129,
    84,
    86,
    103,
    127,
    124,
    80,
    137,
    133,
    98,
    98,
    25,
    82,
    75,
    114,
    36,
    110,
    116,
    112,
    115,
    118,
    128,
    132,
    120,
    126,
    87,
    18,
    106,
    37,
    101,
    123,
    101,
    118,
    129,
    60,
    103,
    61,
    83,
    48,
    78,
    116,
    80,
    78,
    94,
    105,
    78,
    50,
    86,
    89,
    65,
    101,
    35,
    110,
    129,
    124,
    51,
    110,
    121,
    118,
    115,
    118,
    90,
    92,
    75,
    92,
    90,
    18,
    105,
    37,
    100,
    121,
    101,
    118,
    128,
    60,
]
shapes = [
    1,
    1,
    2,
    3,
    4,
    1,
    5,
    1,
    6,
    1,
    0,
    3,
    0,
    0,
    1,
    1,
    5,
    6,
    6,
    4,
    1,
    6,
    7,
    4,
    0,
    0,
    0,
    7,
    1,
    0,
    1,
    1,
    0,
    7,
    0,
    7,
    2,
    6,
    0,
    4,
]
for m, vol in enumerate(levels):
    i = 184 + m * 4
    form = shapes[m % 40]
    if i == 464:
        form = 7
    hit(7, i - 0.01, "Comb", 48 + form, vol * 0.89)
    hit(13, i - 0.012, "Foil", 48 + form, vol * 0.89)
for t, name in [
    (0.42, "Radio"),
    (3.127, "Machines"),
    (5.96, "Reply"),
    (25.86, "Nasty"),
    (63.007, "Tea"),
]:
    put(8, t, name)
for t, n in [(0, 48), (63, 49)]:
    put(22, t, "Mains", n)
for t, n in [(0, 48), (60.1, 49)]:
    put(23, t, "Air", n)
for t, n in [
    (50.587, 23),
    (54.76, 11),
    (57.398, 21),
    (58.53, 32),
    (63, 29),
    (65.71, 24),
    (68.73, 36),
    (69.86, 12),
    (73.851, 22),
    (74.707, 30),
]:
    put(9, t, "Hollow", n)
    if n != 29:
        put(10, t, "Overtones", n)
        put(20, t, "Plate", n, 128 if t < 65 else 88)
    if n in [23, 21, 32, 11, 12, 24, 30]:
        put(19, t, "Crystals", n)
for j in range(5):
    t = 72.505 + j * 0.265
    put(9, t, "Chop", 21, 119 - j * 3)
    put(14, t, "Beak", 46, 125)
    put(10, t, "Bell Gate", 57, 113)
put(21, 53.582, "Return", 36)
put(21, 60.09, "Return", 45)
put(21, 71.19, "Return", 48)
order = [
    0,
    1,
    2,
    3,
    4,
    6,
    7,
    8,
    9,
    10,
    14,
    15,
    16,
    5,
    11,
    12,
    13,
    17,
    18,
    19,
    20,
    21,
    22,
    23,
]
names = [names[k] for k in order]
score = [score[k] for k in order]
