from scan import *
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io.wavfile import write
from scipy.ndimage import uniform_filter1d
from functools import lru_cache
import io, os, zipfile, hashlib
from lxml import etree as ET
import json

r = 44100
step = 60 / 166.94 / 8
files = {(family(p), pitch(p)): p for p in Path("bank").glob("*.wav")}
used = set()


def filt(x, cut, mode="low", order=2):
    return sosfilt(butter(order, cut, mode, fs=r, output="sos"), x, axis=0)


@lru_cache(maxsize=32)
def load(f, p):
    path = files[f, p]
    used.add(path.name)
    sr, x = get(path)
    assert sr == r
    x = filt(x, 67, "high")
    db = np.sqrt((x[: r * 4].reshape(400, 441, 2) ** 2).mean((1, 2)))
    a = np.flatnonzero(db > 0.22 * np.percentile(db, 75))[0]
    return x[max(0, a * 441 - 640) :]


def shape(k, pt, old, part):
    name, num = k.split()
    dur = float(num) * step * 2
    t = np.arange(len(old)) / r
    group = {
        "Vc": "Vc",
        "Va": "Va",
        "Vn": "Vn",
        "Air": "Va" if pt < 50 else "Vn",
        "High": "Vn",
    }[part]
    pts = sorted(p for f, p in files if f == group)
    root = min(pts, key=lambda p: abs(p - pt))
    x = load(group, root)
    seed = int(hashlib.md5((part + k + str(pt)).encode()).hexdigest()[:8], 16)
    rand = np.random.default_rng(seed)
    off = rand.uniform(0.012, 0.065) if dur > 1.3 else rand.uniform(0.067, 0.16)
    if part == "Air":
        off += 0.32
    if part == "High":
        off += 0.144
    if group == "Vn" and root == 47 and pt >= 46:
        root = 50
        x = load(group, root)
    drift = (
        rand.uniform(-0.0021, 0.0021)
        + 0.00085 * np.sin(t * 7.7 + rand.uniform(0, 6))
        + 0.00056 * np.sin(t * 23.9)
    )
    idx = off * r + np.cumsum((1 + drift) * 2 ** ((pt - root) / 12))
    assert idx[-1] + 1 < len(x)
    j = idx.astype(int)
    v = (idx - j)[:, None]
    x = x[j] * (1 - v) + x[j + 1] * v
    mid = x.mean(1, keepdims=True)
    side = x - mid
    x = mid + side * min(
        0.92, mid.std() / (side.std() + 1e-8) * (0.44 if part == "Vc" else 0.59)
    )
    f = 440 * 2 ** ((pt - 57) / 12)
    deep = filt(x, 1.42 * f, "low", 3)
    body = filt(x, 2.7 * f, "low", 2)
    edge = filt(x, 5100, "low", 2)
    x = 0.74 * deep + 0.39 * body + (0.21 if part == "Vc" else 0.26) * edge
    power = uniform_filter1d((x * x).mean(1), size=14000, mode="reflect")
    x *= np.clip((np.mean(power) / (power + 1e-14)) ** 0.31, 0.53, 1.9)[:, None]
    att = min(
        dur * 0.27,
        {"Reed": 0.11, "Bow": 0.34, "Cello": 0.093, "Arc": 0.26, "Mist": 0.29}[name],
    )
    rel = {"Reed": 0.12, "Bow": 0.125, "Cello": 0.076, "Arc": 0.14, "Mist": 0.17}[name]
    a = (1 - np.exp(-2.2 * t / att)) * np.exp(-np.maximum(t - dur + 0.006, 0) / rel)
    a *= 1 + 0.105 * np.sin(4.5 * t + rand.uniform(0, 6)) + 0.08 * np.sin(2 * t + 0.45)
    if name == "Bow":
        a *= 0.71 + 0.36 * np.minimum(1, t / 0.72)
    if name == "Arc" and pt == 56 and dur > 1.3:
        a *= 0.66 + 0.78 * t / dur
    if part == "High":
        a *= 0.74 + 0.34 * t / dur
    x *= a[:, None]
    pan = {"Vc": 0.06, "Va": 0.018, "Vn": -0.095, "Air": 0.12, "High": -0.035}[part]
    x *= np.array([1 - pan, 1 + pan])
    x = np.tanh(0.238 * x / x.std())
    for ch in range(2):
        tt = np.arange(round(0.57 * r)) / r
        ir = (
            filt(rand.normal(size=len(tt)), [280, 4120], "bandpass")
            * np.exp(-tt * 10)
            * np.minimum(1, tt / 0.033)
        )
        wet = fftconvolve(ir, x[:, ch])[: len(x)]
        x[:, ch] += wet * (0.031 / wet.std())
    x *= np.clip((len(x) / r - t) / 0.048, 0, 1)[:, None]
    x *= np.clip(t / 0.003, 0, 1)[:, None]
    gain = {"Vc": 1.005, "Va": 0.94, "Vn": 0.94, "Air": 0.96, "High": 0.9}[part]
    x *= min(0.968 / abs(x).max(), old.std() * gain / x.std())
    return np.round(x * 32767).astype("<i2")


src = zipfile.ZipFile("Four.xrns")
song = ET.fromstring(src.read("Song.xml"))
bank = song.find("Instruments")


def fn(idx, i):
    ins = bank[idx]
    s = ins.find(".//Samples")[i]
    return "SampleData/Instrument%02d (%s)/Sample%02d (%s).wav" % (
        idx,
        ins.findtext("Name"),
        i,
        s.findtext("Name"),
    )


groups = {5: "Vc", 6: "Va", 7: "Vn", 8: "Air", 10: "High"}
import copy

mapping = {}
orig = {}
changes = {}
for p in song.find("PatternPool/Patterns"):
    for tr, part in groups.items():
        for l in p.find("Tracks")[tr].findall("Lines/Line"):
            n = l.find("NoteColumns/NoteColumn")
            i = int(n.findtext("Instrument"), 16)
            key = bank[i].findtext("Name")
            if tr == 10 and not key.startswith("Arc"):
                continue
            if i not in orig:
                orig[i] = part
            if (i, part) not in mapping:
                if orig[i] == part:
                    m = i
                else:
                    m = len(bank)
                    bank.append(copy.deepcopy(bank[i]))
                mapping[i, part] = m
            m = mapping[i, part]
            n.find("Instrument").text = f"{m:02X}"
            changes[m] = (i, part)
song.find("GlobalSongData/SongName").text = "4 - Chamber Strings"
song.find("Tracks")[5].find("Name").text = "Cello"
song.find("Tracks")[8].find("Name").text = "Strings"
song.find("Tracks")[10].find("Name").text = "Glass + Vln"
com = song.find("GlobalSongData/SongComments")
for line in [
    "4 / Chamber Strings",
    "String recordings by Versilian Studios, VSCO 2 Community Edition (CC0).",
    "Cello Section, Viola Section and Violin Section / Sustain Vibrato.",
    "https://versilian-studios.com/vsco-community/",
    "Resampled, tuned, shaped and mapped for this Renoise arrangement.",
]:
    ET.SubElement(com, "Comment").text = line
oldfiles = [
    [fn(i, j) for j in range(len(ins.find(".//Samples")))] for i, ins in enumerate(bank)
]
with zipfile.ZipFile(
    "Four-Strings.xrns", "w", zipfile.ZIP_DEFLATED, compresslevel=2
) as z:
    for m, ins in enumerate(bank):
        if m not in changes:
            for item in oldfiles[m]:
                z.writestr(item, src.read(item))
            continue
        i, part = changes[m]
        name = ins.findtext("Name")
        patch = (
            {
                "Vc": "Celli",
                "Va": "Violas",
                "Vn": "Violins",
                "Air": "Divisi",
                "High": "Vln High",
            }[part]
            + " "
            + name.split()[1]
            + " "
            + name[:2]
        )
        ins.find("Name").text = patch
        for j, sm in enumerate(ins.find(".//Samples")):
            pt = int(sm.findtext("Mapping/BaseNote"))
            a = read(io.BytesIO(src.read(oldfiles[i][j])))[1].astype(float) / 32768
            s = shape(name, pt, a, part)
            sm.find("Name").text = patch + " " + sm.findtext("Name").split()[-1]
            buf = io.BytesIO()
            write(buf, r, s)
            z.writestr(fn(m, j), buf.getvalue())
    z.writestr("Song.xml", ET.tostring(song, encoding="UTF-8", xml_declaration=True))
print(len(used), sorted(used), len(changes), len(bank))
Path("used.json").write_text(json.dumps(sorted(used)))
