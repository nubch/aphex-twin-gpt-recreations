"""Local speech synthesis from typed phrases. No reference recording needed."""

import subprocess as sp, numpy as np
from scipy import signal
from pathlib import Path
from functools import lru_cache

r = 44100


def run(args, data=None):
    return np.frombuffer(
        sp.run(
            [
                "ffmpeg",
                "-loglevel",
                "error",
                "-nostdin",
                *args,
                "-ar",
                "44100",
                "-ac",
                "1",
                "-f",
                "f32le",
                "-",
            ],
            cwd=Path(__file__).parent,
            input=data,
            capture_output=True,
            check=True,
        ).stdout,
        "<f4",
    ).copy()


@lru_cache(None)
def phrase(words, who, d, pitch):
    v = run(["-f", "lavfi", "-i", "flite=text=" + words + ":voice=" + who])
    j = np.where(abs(v) > 0.004)[0]
    v = v[max(0, j[0] - 450) : j[-1] + 380]
    n = int(r * d)
    v = run(
        [
            "-f",
            "f32le",
            "-ar",
            "44100",
            "-ac",
            "1",
            "-i",
            "-",
            "-af",
            f"rubberband=tempo={len(v)/n:.6f}:pitch={pitch}:formant=preserved:transients=mixed",
        ],
        v.tobytes(),
    )
    v = signal.resample(v, n)
    return np.tanh(v / v.std() * 0.33)


def voice(which):
    def say(text, d, p=1.09, w="slt"):
        return phrase(text, w, d, p)

    def rest(d):
        return np.zeros(round(d * r))

    if which in ("Radio", "Machines"):
        # Pass punctuation verbatim, without a second layer of filter escaping.
        raw = run(["-f", "lavfi", "-i", "flite=textfile=assets/intro.txt:voice=slt"])
        active = np.where(abs(raw) > 0.004)[0]
        raw = raw[max(active[0] - 450, 0) : active[-1] + 380]
        v = signal.resample(raw, round(1.807 * r))
        t = np.arange(len(v)) / r
        v = np.tanh(v / v.std() * 0.30)
        v += 0.26 * signal.sosfilt(
            signal.butter(2, 3000, fs=r, btype="high", output="sos"), v
        )
        if which == "Radio":
            warp = t + 0.0036 * np.sin(t * 16) + 0.00075 * np.sin(t * 39)
            wet = np.interp(warp, t, v)
            wet = signal.resample_poly(signal.resample_poly(wet, 1, 6), 6, 1)[: len(v)]
            wet = np.round(np.tanh(1.5 * wet) * 25) / 25
            v = 0.85 * wet + 0.15 * np.interp(warp, t, v)
    elif which == "Reply":
        v = say("I have not really", 1.04, 0.94, "awb")
    elif which == "Nasty":
        v = np.r_[
            say("um", 0.35, 0.79, "rms"),
            rest(0.069),
            say("thats a nasty sound", 1.42, 0.92, "awb"),
        ]
    else:
        v = np.r_[
            say("I like those", 0.57),
            say("fast bits", 0.87, 1.04),
            rest(0.55),
            say("Would you like anything", 0.942, 1.06),
        ][: int(2.697 * r)]
    v = signal.sosfilt(
        signal.butter(
            4,
            [
                155 if which in ("Radio", "Machines", "Tea") else 95,
                4250 if which == "Radio" else 6050,
            ],
            fs=r,
            btype="bandpass",
            output="sos",
        ),
        v,
    )
    v = (
        v
        / v.std()
        * dict(Radio=0.041, Machines=0.054, Reply=0.03, Nasty=0.05, Tea=0.035)[which]
    )
    if which == "Tea":
        t = np.arange(len(v)) / r
        v += (
            0.017
            * signal.sosfilt(
                signal.butter(2, [450, 3480], fs=r, btype="bandpass", output="sos"),
                np.random.default_rng(39).normal(size=len(t)),
            )
            * np.exp(-(((t - 1.715) / 0.13) ** 2))
        )
    v[:310] *= np.linspace(0, 1, 310)
    v[-220:] *= np.linspace(1, 0, 220)
    return v


if __name__ == "__main__":
    from scipy.io.wavfile import write

    write(
        "../talk.wav",
        r,
        np.hstack(
            [voice(i) for i in ["Radio", "Machines", "Reply", "Nasty", "Tea"]]
        ).astype("f"),
    )
