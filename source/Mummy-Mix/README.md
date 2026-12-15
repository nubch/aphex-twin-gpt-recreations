# Come to Daddy (Mummy Mix) – Nachbau für Renoise

Die ersten 75 Sekunden, 159 BPM, 8 Zeilen pro Beat, 25 Patterns. Zum Abspielen genügt die fertige Datei Mummy-Mix-V2.xrns in Renoise 3.5.5. Das Projekt braucht keine externen Instrumente oder Plug-ins.

## Spuren

- Hammer und Skin sind zwei Bassdrums. Wire, Roll L, Roll R, Clank und Wood bilden die kurzen Schläge und Rolls. Die beiden Roll-Spuren erlauben eng gesetzte Trigger. Die Stereoanteile stecken schon in den Instrumenten.
- Sub Dive spielt die tiefen Pitch-Hüllkurven. Static und Dust bilden zusammen den rauschenden Kammfilterklang, Rotor ergänzt die tiefe Modulation.
- Elastic, Rasp, Zap, Snap und Grit sind synthetische Geräusche. Für die kurzen Reißgeräusche werden eigene Oszillatorstimmen und Rauschen mit wechselnder Geschwindigkeit ausgelesen.
- Speech enthält fünf neu synthetisierte Sprachclips. Für die ersten beiden Einsätze wird „You’ve got so many machines, Richard“ als zusammenhängender Satz synthetisiert. Der Wortlaut steht in assets/intro.txt. Die Männerantwort bei 0:06 ist frei nach Gehör geschätzt.
- Carrier, Chime und Glass trennen die langen Basstöne, Obertöne und metallischen Anteile. Room enthält zusätzliche Hallfahnen. Kurze Räume und Klangbewegungen sind teilweise bereits in die Sounds gerechnet.
- Reverse enthält die Anschweller. Line hum und Hiss ergänzen Netzbrummen und Luft.

## Erneut bauen

Die Originalaufnahme ist für den Bau entbehrlich. In assets/timing.json stehen ausschließlich die aus der Analyse gewonnenen Einsatzzeiten in Sechzehnteln relativ zum ersten Beat und die Anschlagsstärken. Die restliche Partitur steht in score.py. sound.py erzeugt die Instrumente aus Oszillatoren, Hüllkurven, gefiltertem Rauschen und künstlichen Impulsantworten. voice.py nutzt FFmpeg mit Flite und Rubber Band für die gesprochenen Passagen. Bei anderen Programmversionen können sich die Stimmen leicht ändern.

Im entpackten Ordner mit Python 3.12 und FFmpeg mit den Filtern flite und rubberband ausführen.

```sh
python -m pip install -r requirements.txt
python produce.py
python stems.py
```

produce.py erstellt die XRNS einschließlich der 103 Stereo-Samples. stems.py summiert je Spur die Instrumente anhand der Noten, Lautstärken und Delays in der XRNS. So entstehen 24 gleich lange FLACs in 44,1 kHz mit 24 Bit, alle ab 0:00. Sie liegen vor dem Master-Maximizer. Für einen eigenen Mix alle Spuren am selben Startpunkt ausrichten. Die mitgelieferte Stereo-Fassung wurde direkt bei der Wiedergabe in Renoise aufgenommen und am Ende über 8 ms ausgeblendet.
