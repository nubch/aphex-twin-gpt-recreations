# Start as You Mean to Go On • Aphex Twin
## Renoise | 00:00–01:30

Öffne Start.xrns in Renoise. Alle Instrumente sind im Projekt eingebettet. Für die Wiedergabe brauchst du weder VSTs noch externe Samples. Als Vorlage für Timing, Tonhöhen, Klangverlauf und Pegel diente die Aufnahme von Aphex Twin. Der Nachbau verwendet selbst erzeugte Oszillatoren, Rauschen und Impulsantworten. Die ursprüngliche Studiotechnik ist unbekannt. Die analoge Sättigung ist digital angenähert.

### Im Pattern-Editor

151 BPM, acht Zeilen pro Beat, 1.812 Zeilen. Das kurze erste Pattern bildet den Vorlauf ab. Ein volles Pattern umfasst zwei Takte. Die folgenden Nummern stehen vorn im Pattern-Namen. Renoise selbst zählt ab 00.

| Pattern | Zeit | Detail |
|---|---|---|
| 02 / Overdrive | 0:00,12 | Gedämpfter Auftakt und erste Hallwolke |
| 04 / Open | 0:06,47 | Öffnung der Drums in den Höhen |
| 06 / Roll off | 0:12,83 | Gedämpfte Snare und erneuter Anstieg |
| 08 / Resonance | 0:19,19 | Der Beat bricht auf, der Hall läuft weiter |
| 10 / Sweep | 0:25,55 | Gegenläufige Resonanzfahrten |
| 12 / Chrome | 0:31,91 | Heller Wiedereinstieg |
| 22 / Open hats | 1:03,69 | Längere Gates im oberen Register |
| 28 / Fill | 1:22,77 | Die Fläche klingt aus |
| 29 / Double | 1:25,94 | Geänderte Kickfolge bis zum Ausschnittende |

### Sound bearbeiten

* Sub Kick und Drive teilen die kurze Attack und den tiefen Körper auf. Im Break übernimmt Resonance den oberen Teil. Die drei kurzen Antworten liegen auf Squawk.
* Wire und Chop verwenden Rauschen und eine Gruppe eng beieinanderliegender Teiltöne. Alloy und Hiss steuern Metallanteil und Höhen. Bend ist der fallende Effekt am Ende der Zweitaktfigur.
* Chorale und Reed enthalten die direkten Töne. Cathedral enthält den diffusen Stereo-Hall der Grundtöne. Air trägt die langen Obertöne. Zieh beide Fader herunter, um die direkte Stimme zu hören.
* Die Filterbewegungen stecken in den einzelnen Instrumentensamples und ihrer Abfolge. Bei den Percussion-Instrumenten wählen Noten unterschiedliche Klangvarianten. Beim Instrument Reed entspricht die Note der Tonhöhe.
* Die zwölf 24-Bit-FLACs im separaten Stems-Archiv beginnen bei 0 und enden bei 90 Sekunden. Sie enthalten den Headroom des Projekts vor dem Master-Maximizer. Fürs Summieren in einer anderen DAW alle Dateien als Stereo importieren, Warping ausschalten und den Master zunächst absenken. Die Stereoaufnahme aus Renoise hat am Ausschnittende eine 8 ms lange Blende.

### Neu bauen

Mit Python 3.12 im entpackten Ordner ausführen. Für die Einzelspuren muss ffmpeg im Suchpfad liegen.

```sh
python -m pip install -r requirements.txt
python produce.py
python stems.py
```

score.py enthält Noten, Gate-Längen, Anschlagstärken, zeitliche Verschiebungen und den Verlauf der Filterfrequenzen. In sound.py liegen Synthese, Sättigung, Resonanzfilter und die Hallimpulse. produce.py schreibt aus base.xml und den gerenderten Instrumenten das selbstständige XRNS. stems.py liest diese Datei und setzt jede Spur aus den eingebetteten Samples und Pattern-Daten zusammen. Beim erneuten Bauen im gleichen Ordner werden gleichnamige Ausgaben überschrieben.
