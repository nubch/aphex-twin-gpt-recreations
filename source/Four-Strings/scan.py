from pathlib import Path
import numpy as np
from scipy.io.wavfile import read
import re, warnings
from scipy.io.wavfile import WavFileWarning

warnings.filterwarnings("ignore", category=WavFileWarning)


def get(p):
    sr, x = read(p)
    x = x.astype("f") / 2 ** (x.itemsize * 8 - 1)
    return sr, x


def pitch(p):
    name = re.search("_([A-G]#?)([0-5])_", p.name)
    return (
        12
        + int(name[2]) * 12
        + "C-C#D-D#E-F-F#G-G#A-A#B-".index(name[1].ljust(2, "-")) // 2
    )


def family(p):
    return "Va" if "Viola" in p.name else "Vn" if "Vln" in p.name else "Vc"
