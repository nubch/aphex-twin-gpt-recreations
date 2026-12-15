import numpy as np, ctypes, glob, subprocess as sp, sys, os
from scipy.signal import butter, sosfilt, resample_poly, lfilter
from scipy.io.wavfile import write


def read(f):
    return np.frombuffer(
        sp.check_output(["ffmpeg", "-loglevel", "error", "-i", f, "-f", "f32le", "-"]),
        "<f4",
    ).reshape(-1, 2)


def bp(x, l, h, rate=44100, n=2):
    return sosfilt(
        butter(n, [l, h], fs=rate, btype="bandpass", output="sos"), x, axis=0
    )


def diff(x, d, g):
    a = np.zeros(d + 1)
    a[0] = 1
    a[-1] = g
    return lfilter(a[::-1], a, x, axis=0)


def effect(x, hall):
    a = resample_poly(x, 1, 3, axis=0)
    a = bp(a, 112 if hall else 175, 3670 if hall else 4230, 14700)
    a = np.tanh(2.4 * a) / 2.4
    early = np.zeros_like(a)
    for j, (d, v) in enumerate(
        [
            (14, 0.43),
            (23, -0.33),
            (31, 0.28),
            (37, 0.23),
            (47, -0.28),
            (63, 0.21),
            (83, -0.18),
        ]
    ):
        i = int((d + hall * 18) * 14.7)
        early[i:, j % 2] += v * a[:-i].mean(1)
    for d, g in [(61, 0.65), (89, -0.64), (149, 0.59), (199, 0.57)]:
        a = diff(a, d, g)
    a = np.ascontiguousarray(a, "f")
    z = np.zeros_like(a)
    ctypes.CDLL("./tank.so").tank(
        ctypes.c_void_p(a.ctypes.data),
        ctypes.c_void_p(z.ctypes.data),
        len(a),
        int(hall),
    )
    z = diff(diff(z, 109, 0.56), 47, -0.52)
    z = np.roll(z, 321 if hall else 94, axis=0)
    z[: 321 if hall else 94] = 0
    z += early * (0.61 if hall else 0.97)
    z = resample_poly(z, 3, 1, axis=0)
    mid = bp(z.mean(1), 165, 3150, 44100, 3) * 0.65
    side = bp((z[:, 0] - z[:, 1]) * 0.5, 135, 2700, 44100, 4)
    side += 0.48 * bp(side, 520, 1660)
    return np.stack((mid + side, mid - side), axis=1)


if not os.path.exists("dry.npy"):
    sp.run("gcc -O3 -shared -fPIC rack.c -lm -o tank.so".split(), check=True)
    a = np.zeros((3969000, 2), "f")
    d = a.copy()
    s = a.copy()
    for i, f in enumerate(sorted(glob.glob("../Stems/*.flac"))):
        x = read(f)
        if i in (0, 1, 2, 3, 4):
            d += x * [0.095, 1.25, 0.25, 0.71, 0.85][i]
        if 5 <= i <= 11:
            s += x * [0.24, 1, 1, 1, 1.15, 1.13, 0.14][i - 5]
        a += x
    np.save("dry", a)
    for name, signal, hall in [("Drums", d, False), ("Synths", s, True)]:
        w = effect(signal, hall)
        np.save(name, w.astype("f"))
a = np.load("dry.npy")
mix = a.copy()
for name, level in zip(["Drums", "Synths"], [float(i) for i in sys.argv[1:]]):
    w = np.load(name + ".npy")
    w *= level / w[331200:].std()
    mid = w.mean(1, keepdims=True)
    w = mid * 1.28 + (w - mid) * 0.70
    if name == "Synths":
        w[:325000] = mid[:325000] * 2.05 + (w[:325000] - mid[:325000] * 1.28) * 0.29
    print(name, w.std(), abs(w).max(), w[:230000].std())
    np.save("fx" + name, w)
    mix += w
write("rough.wav", 44100, (np.clip(mix * 1.27, -0.999, 0.999) * 32767).astype("<i2"))
