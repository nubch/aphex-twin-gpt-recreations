# Can AI Recreate Aphex Twin?

I gave GPT-6.3 (High) four Aphex Twin recordings and asked it to rebuild them in [Renoise](https://www.renoise.com/). I wanted to be able to open each project, mute a drum track, change a note and hear what the model had actually built.

My part was to pick the tracks, listen to each version and give feedback. I never touched the DAW. The model downloaded Renoise, wrote the code that generated the instruments and patterns, and recorded each project playing in the tracker.

**[Read the editing and production chat](./Aphex-Twin-Chat.md)** · Translated from German and edited for relevance. Project notes fill gaps where earlier replies were unavailable.

## Get the four Renoise projects

**[Download all four Renoise projects (ZIP, 141 MB)](https://github.com/nubch/aphex-twin-gpt-recreations/releases/download/Renoise-Files/Aphex-Twin-Renoise.zip)**

[GitHub release page](https://github.com/nubch/aphex-twin-gpt-recreations/releases/tag/Renoise-Files) · [Google Drive mirror](https://drive.google.com/file/d/1YXcmWU9Ca4YYpbBN22t_7cM_4NZovM2A/view?usp=sharing)

The ZIP archive exceeds GitHub's 100 MiB limit for regular repository files, so it is distributed as a GitHub Release asset instead. Extract the archive and open the `.xrns` files in [Renoise](https://www.renoise.com/). All instruments are embedded. No Python script is required.

### Alternative: reconstruct the projects from the repository

1. [Download the repository ZIP](https://github.com/nubch/aphex-twin-gpt-recreations/archive/refs/heads/main.zip) and extract it.
2. Open a terminal in the extracted folder. Run `python3 unpack.py` on macOS or Linux, or `py unpack.py` on Windows.
3. Open any of the four files in `projects/` with Renoise.

The songs are stored in parts under `data/`. The script runs offline with standard Python 3, verifies each SHA-256 checksum and preserves existing edits.

## Listening guide

| Video | Track | What to listen for |
| --- | --- | --- |
| 00:12 | Alberto Balsalm | The short drum reverb against the much longer synth tails |
| 01:42 | 4 | The bow attacks and vibrato of the sampled string sections |
| 03:13 | Start as You Mean to Go On | How the filter sweeps change the sound going into the reverb |
| 04:43 | Come to Daddy (Mummy Mix) | The two takes of “You’ve got so many machines, Richard” and the rapid drum rolls |

The video runs 5:59. The first three excerpts are 90 seconds each. The last is 75 seconds.

## What changed when I gave feedback?

### Alberto Balsalm — more space

The first mix sounded too dry to me. I asked the model to compare the stereo information with the original and push the reverb toward an older digital sound. It kept the 13 existing tracks and added two more, **Drum Plate** and **Synth Hall**, with decay times of about 1.75 and 4.6 seconds.

If you have the project, mute both tracks to hear the earlier mix. The extra reverb is rendered as audio, so changing a synth note won’t automatically update its tail.

### 4 — real strings

I asked for a real string sample after hearing the first version. The model used cello, viola and violin ensemble recordings from [Versilian Studios Chamber Orchestra 2 Community Edition](https://versilian-studios.com/vsco-community/). It adjusted the tuning, attacks and dynamics while retaining the players’ vibrato.

### Start as You Mean to Go On — distortion and filter sweeps

The model used the recording to estimate timing, pitch and changes in tone. It generated sounds from oscillators and noise, approximated analog saturation digitally and built impulse responses for the reverb. The original studio signal chain remains unknown.

### Come to Daddy (Mummy Mix) — no samples from the record

I asked the model to avoid using any audio from the original, including the voices. It synthesized the dialogue locally with Flite, resampled its own sounds for the glitches and used Renoise’s delay column to place individual hits between grid lines.

The result has **24 tracks, 103 samples and 872 note events**. The project was rebuilt without the reference MP3 using the saved timing data and synthesis code. All 103 samples matched byte for byte. The voices are still the most obvious giveaway, and the short reply around six seconds in is a best guess.

## Projects and source code

The recordings were made with Renoise 3.5.5 on Linux. See [source](source/) for the synthesis code, scores and build instructions. The build notes are in German. Rebuilding the strings from source requires the CC0 samples listed in [recordings.tsv](source/Four-Strings/recordings.tsv). Run `python download_bank.py` in that folder to fetch them.

| Project file | Track |
| --- | --- |
| [`01-Alberto-Rack94.xrns`](source/Rack94/) | Alberto Balsalm |
| [`02-Four-Strings.xrns`](source/Four-Strings/) | 4 |
| [`03-Start.xrns`](source/Start/) | Start as You Mean to Go On |
| [`04-Mummy-Mix-V2.xrns`](source/Mummy-Mix/) | Come to Daddy (Mummy Mix) |

## Credits

Original music by Richard D. James (Aphex Twin). The video uses the original artwork for *…I Care Because You Do*, *Richard D. James Album* and *Come to Daddy*.

The [VSCO 2 Community Edition recordings](https://github.com/sgossner/VSCO-2-CE/tree/440300901dfe9275fd84e0b7763af1f8443ae62e) used in “4” are available under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). That dedication applies only to the orchestral samples.

This is an independent fan project with no affiliation to Aphex Twin, Warp Records or Renoise.
