from sound import *
from scipy.io.wavfile import write
from lxml import etree as ET
import json, copy, zipfile, io, os
from pathlib import Path

os.chdir(Path(__file__).parent)


def label(m):
    return "C-C#D-D#E-F-F#G-G#A-A#B-"[2 * (m % 12) : 2 * (m % 12) + 2] + str(m // 12)


from score import names, score, bpm, length

cols = [
    "248,123,76",
    "255,157,87",
    "252,212,117",
    "238,195,134",
    "83,201,156",
    "80,182,232",
    "126,148,248",
    "188,132,237",
    "242,151,195",
    "210,151,234",
    "232,196,129",
    "172,216,239",
    "243,154,84",
]
tones = {}
patterns = {s: {} for s in names}
patches = []
for nm, events in zip(names, score):
    for pos, (patch, pt, vol, delay) in sorted(events.items(), key=lambda z: int(z[0])):
        if patch not in patches:
            tones[len(patches)] = (patch, {})
            patches.append(patch)
        b = patches.index(patch)
        if pt not in tones[b][1]:
            tones[b][1][pt] = synth(patch, pt)
        patterns[nm][int(pos)] = (b, pt, vol, delay)
print("Instruments", len(tones), "Samples", sum(len(q) for _, q in tones.values()))
root = ET.parse("base.xml").getroot()


def setv(node, **attr):
    for k, v in attr.items():
        node.find(k).text = str(v)


def add(node, key, v=None, **args):
    sub = ET.SubElement(node, key, **args)
    if v != None:
        sub.text = str(v)
    return sub


setv(
    root.find("GlobalSongData"),
    BeatsPerMin=bpm,
    LinesPerBeat=8,
    GlobalTrackHeadroom=0.86,
    Artist="Aphex Twin / reconstruction",
    SongName="4",
)
pool = root.find("PatternPool")
setv(pool, HighliteStep=8, DefaultPatternLength=128)
seq = root.find("PatternSequence/SequenceEntries")
seq.clear()
pool = pool.find("Patterns")
pool.clear()
tracks = root.find("Tracks")
tr = tracks[0]
master = tracks[-1]
tracks.clear()
for i, nm in enumerate(names):
    t = copy.deepcopy(tr)
    setv(
        t,
        Name=nm,
        Color=cols[i],
        ColorBlend=0.28,
        VolumeColumnIsVisible="true",
        DelayColumnIsVisible="true" if i in (0, 1, 2, 3, 12) else "false",
    )
    tracks.append(t)
tracks.append(master)
mx = add(
    master.find("FilterDevices/Devices"), "MaximizerDevice", type="MaximizerDevice"
)
add(mx, "IsMaximized", "true")
add(mx, "IsSelected", "false")
for k, v in dict(
    IsActive=1,
    InputGain=2.1,
    Threshold=-0.7,
    TransientRelease=1,
    LongTermRelease=72,
    Ceiling=-0.55,
).items():
    child = add(mx, k)
    add(child, "Value", v)
    add(child, "Visualization", "Device only")
master.find(".//BpmAutomator/Value").text = str(bpm)
master.find(".//LpbAutomator/Value").text = "8"

parts = {
    0: "Count in",
    1: "Bows",
    3: "First theme",
    5: "Glass",
    9: "Full break",
    13: "Harmonics",
    17: "Call",
    18: "Reprise",
    20: "Dissolve",
    22: "Strings only",
    26: "Rebuild",
    28: "Rush",
    30: "Harmonics",
    34: "Call",
    35: "Coda",
    37: "Fade",
}
sizes = (
    [33] + ([128] * 16 + [32]) * 2 + [128] * 4 + [round(length / r / step) - 33 - 4672]
)
pos = 0
for i, size in enumerate(sizes):
    part = parts.get(i, part if i else "")
    e = add(seq, "SequenceEntry")
    add(e, "Pattern", i)
    add(e, "IsSectionStart", str(i in parts).lower())
    add(e, "SectionName", part if i in parts else "")
    p = add(pool, "Pattern")
    add(p, "Name", f"{i+1:02} / {part}")
    add(p, "NumberOfLines", size)
    pts = add(p, "Tracks")
    for nm in names:
        t = add(pts, "PatternTrack", type="PatternTrack")
        add(t, "SelectedPresetIsModified", "false")
        lines = add(t, "Lines")
        for l in range(size):
            if l + pos in patterns[nm]:
                b, pit, v, delay = patterns[nm][l + pos]
                nc = add(
                    add(add(lines, "Line", index=str(l)), "NoteColumns"), "NoteColumn"
                )
                add(nc, "Note", label(pit))
                add(nc, "Instrument", f"{b:02X}")
                if v != 128:
                    add(nc, "Volume", f"{v:02X}")
                if delay:
                    add(nc, "Delay", f"{delay:02X}")
    pos += size
    add(
        add(pts, "PatternMasterTrack", type="PatternMasterTrack"),
        "SelectedPresetIsModified",
        "false",
    )
instruments = root.find("Instruments")
ref = instruments[0]
instruments.clear()
sampleref = ref.find(".//Samples/Sample")
filename = "Four.xrns"
with zipfile.ZipFile(filename, "w", zipfile.ZIP_DEFLATED, compresslevel=2) as z:
    for k, (nm, samples) in tones.items():
        ins = copy.deepcopy(ref)
        setv(ins, Name=nm)
        instruments.append(ins)
        lst = ins.find(".//Samples")
        lst.clear()
        pitches = sorted(samples)
        for no, pt in enumerate(pitches):
            a = samples[pt]
            sm = copy.deepcopy(sampleref)
            l = len(a)
            sn = nm + " " + label(pt)
            setv(
                sm,
                Name=sn,
                DisplayLength=l,
                LoopEnd=l,
                NewNoteAction="None",
                AutoFade="false",
            )
            setv(
                sm.find("Mapping"),
                BaseNote=pt,
                NoteStart=0 if no == 0 else (pitches[no - 1] + pt) // 2 + 1,
                NoteEnd=119 if no == len(pitches) - 1 else (pt + pitches[no + 1]) // 2,
            )
            lst.append(sm)
            buf = io.BytesIO()
            write(buf, r, np.clip(np.round(a * 32768), -32768, 32767).astype("<i2"))
            z.writestr(
                f"SampleData/Instrument{k:02d} ({nm})/Sample{no:02d} ({sn}).wav",
                buf.getvalue(),
            )
    z.writestr("Song.xml", ET.tostring(root, encoding="UTF-8", xml_declaration=True))
print("file", os.stat(filename).st_size)
