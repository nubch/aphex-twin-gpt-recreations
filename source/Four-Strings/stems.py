from scipy.io.wavfile import read
from lxml import etree as ET
import zipfile, numpy as np, io, os, subprocess as sp

z = zipfile.ZipFile("Four-Strings.xrns")
song = ET.fromstring(z.read("Song.xml"))
instruments = song.find("Instruments")
patterns = song.find("PatternPool/Patterns")
rate = 44100
os.makedirs("Stems", exist_ok=True)
layers = zipfile.ZipFile("Four-Strings-Stems.zip", "w", zipfile.ZIP_STORED)
total = np.zeros((9575580, 2), dtype="f")
for tr, track in enumerate(song.find("Tracks")[:-1]):
    result = np.zeros_like(total)
    step = 0
    count = 0
    for entry in song.find("PatternSequence/SequenceEntries"):
        p = patterns[int(entry.findtext("Pattern"))]
        for l in p.find("Tracks")[tr].findall("Lines/Line"):
            delay = int(l.findtext("NoteColumns/NoteColumn/Delay", "00"), 16)
            if track.findtext("DelayColumnIsVisible") != "true":
                delay = 0
            t = round(
                (step + int(l.get("index")) + delay / 256) * rate * 60 / 166.94 / 8
            )
            note = l.find("NoteColumns/NoteColumn")
            n = note.findtext("Note")
            pitch = "C-C#D-D#E-F-F#G-G#A-A#B-".index(n[:2]) // 2 + 12 * int(n[2:])
            bank = int(note.findtext("Instrument"), 16)
            vol = int(note.findtext("Volume", "80"), 16) / 128
            ins = instruments[bank]
            samples = ins.find(".//Samples")
            matches = [
                (j, s)
                for j, s in enumerate(samples)
                if int(s.findtext("Mapping/NoteStart"))
                <= pitch
                <= int(s.findtext("Mapping/NoteEnd"))
            ]
            assert len(matches) == 1
            j, s = matches[0]
            assert int(s.findtext("Mapping/BaseNote")) == pitch
            fn = "SampleData/Instrument%02d (%s)/Sample%02d (%s).wav" % (
                bank,
                ins.findtext("Name"),
                j,
                s.findtext("Name"),
            )
            sr, a = read(io.BytesIO(z.read(fn)))
            assert sr == rate
            result[t : t + len(a)] += a[: len(total) - t].astype("f") * (vol / 32768)
            count += 1
        step += int(p.findtext("NumberOfLines"))
    name = "Stems/%02d-%s.flac" % (tr + 1, track.findtext("Name"))
    total += result
    print(name, count, np.amax(abs(result)), flush=True)
    sp.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "f32le",
            "-ar",
            "44100",
            "-ac",
            "2",
            "-i",
            "-",
            "-c:a",
            "flac",
            "-sample_fmt",
            "s32",
            "-compression_level",
            "5",
            name,
        ],
        input=(result * 0.86).tobytes(),
        check=True,
    )
    layers.write(name)
layers.close()
np.save("premaster.npy", total * 0.86)
