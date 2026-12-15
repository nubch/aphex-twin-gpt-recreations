import numpy as np, zipfile, copy, io
from lxml import etree as E
from scipy.io.wavfile import write

z = zipfile.ZipFile("../Alberto-Balsalm.xrns")
a = E.fromstring(z.read("Song.xml"))
a.find("GlobalSongData/SongName").text = "Alberto Balsalm - Rack 94"
tracks = a.find("Tracks")
ins = a.find("Instruments")
out = zipfile.ZipFile(
    "../Alberto-Rack94.xrns", "w", zipfile.ZIP_DEFLATED, compresslevel=2
)
for f in z.namelist():
    if f != "Song.xml":
        out.writestr(f, z.read(f))
for j, (key, name, col) in enumerate(
    [("Drums", "Drum Plate", "255,122,92"), ("Synths", "Synth Hall", "100,208,248")]
):
    x = np.load("fx" + key + ".npy") / 0.86
    tr = copy.deepcopy(tracks[0])
    tr.find("Name").text = name
    tr.find("Color").text = col
    tracks.insert(len(tracks) - 1, tr)
    b = len(ins)
    inst = copy.deepcopy(ins[0])
    ins.append(inst)
    inst.find("Name").text = name
    samples = inst.find(".//Samples")
    sm = samples[0]
    samples.clear()
    pos = 0
    for i, p in enumerate(a.find("PatternPool/Patterns")):
        l = int(p.findtext("NumberOfLines"))
        start = round(pos * 44100 * 60 / 94 / 8)
        pos += l
        end = round(pos * 44100 * 60 / 94 / 8)
        y = x[start : end + 640].copy()
        if i:
            y[:640] *= np.linspace(0, 1, 640)[:, None]
        if end < len(x):
            y[-640:] *= np.linspace(1, 0, 640)[:, None]
        pt = 36 + i
        new = copy.deepcopy(sm)
        samples.append(new)
        sn = f"{name} {i+1:02}"
        for k, v in [
            ("Name", sn),
            ("DisplayLength", len(y)),
            ("LoopEnd", len(y)),
            ("Mapping/BaseNote", pt),
            ("Mapping/NoteStart", pt),
            ("Mapping/NoteEnd", pt),
        ]:
            new.find(k).text = str(v)
        f = io.BytesIO()
        write(f, 44100, np.rint(y * 32768).astype("<i2"))
        out.writestr(
            f"SampleData/Instrument{b:02d} ({name})/Sample{i:02d} ({sn}).wav",
            f.getvalue(),
        )
        note = "C-C#D-D#E-F-F#G-G#A-A#B-"[2 * (pt % 12) : 2 * (pt % 12) + 2] + str(
            pt // 12
        )
        t = E.fromstring(
            f'<PatternTrack type="PatternTrack"><SelectedPresetIsModified>false</SelectedPresetIsModified><Lines><Line index="0"><NoteColumns><NoteColumn><Note>{note}</Note><Instrument>{b:02X}</Instrument></NoteColumn></NoteColumns></Line></Lines></PatternTrack>'
        )
        p.find("Tracks").insert(-1, t)
out.writestr("Song.xml", E.tostring(a, encoding="UTF-8", xml_declaration=True))
out.close()
