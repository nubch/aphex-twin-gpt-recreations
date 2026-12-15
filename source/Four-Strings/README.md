# 4 • Chamber Strings

Die Renoise-Fassung enthält das komplette Arrangement. Zum Hören und Weiterarbeiten genügt Four-Strings.xrns. Alle Instrumente sind im Projekt gespeichert. Getestet mit Renoise 3.5.5 unter Linux.

## Was geändert wurde

Die Streicher verwenden gehaltene Töne mit Vibrato aus der **Versilian Studios Chamber Orchestra 2 Community Edition**. Die Ordner Cello Section, Viola Section und Violin Section enthalten die Ensembleaufnahmen. Die unveränderten WAV-Dateien in diesem Paket liegen unter bank. Die Dateinamen folgen der Oktavzählung der Sample-Sammlung. Die Grundtöne in Renoise sind für die klingende Tonhöhe angepasst.

- [Versilian Studios](https://versilian-studios.com/vsco-community/) · [Originalsammlung](https://github.com/sgossner/VSCO-2-CE/tree/440300901dfe9275fd84e0b7763af1f8443ae62e) · [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)
- Die CC0-Freigabe betrifft die Orchesteraufnahmen. Die Komposition „4“ stammt von Aphex Twin.
- recordings.tsv führt für jede Aufnahme die Herkunft, den Direktlink und den SHA-256-Prüfwert auf.
- strings.py stimmt die Töne auf die Zielnoten, kürzt die Bogenansätze je nach Notendauer, formt Dynamik und Ausklang und fügt eine dezente Sättigung und einen kurzen Raum hinzu. Das Vibrato und die Schwankungen der einzelnen Spieler bleiben hörbar.

## Im Tracker

Ab 1:58 hörst du den Streicherpart ohne Drums. Für die isolierte Wiedergabe in diesem Teil die Spuren Cello, Viola, Violin und Strings solo schalten. In anderen Abschnitten enthält Glass + Vln ebenfalls hohe Violinen. Die Instrumente mit „Chime“ im Namen auf dieser Spur bleiben synthetisch.

Bei 166,94 BPM und acht Zeilen pro Beat entsprechen zwei Zeilen einer Sechzehntel. In „Celli 16 Bo“ bedeutet die Zahl 16 Sechzehntel vor dem Ausklang. Bei einer anderen Notenlänge lässt sich ein Instrument mit der entsprechenden Zahl wählen. Die eingebetteten Hüllkurven und Tonlängen sind auf das Projekttempo zugeschnitten. Die Timing-Spalten der Drums beim Bearbeiten eingeblendet lassen.

## Aus dem Quellcode erzeugen

In einem frischen Ordner mit Python 3.12 ausführen. Die Skripte ersetzen gleichnamige Ausgaben. Eigene Renoise-Bearbeitungen separat speichern.

```sh
python -m pip install -r requirements.txt
python download_bank.py
python build.py
```

Der erste Durchlauf erzeugt die synthetische Ausgangsfassung Four.xrns aus score.py, sound.py, produce.py und base.xml. Im zweiten Durchlauf ersetzt strings.py die Streicher aus den Aufnahmen und speichert Four-Strings.xrns. Alle benötigten Aufnahmen sind enthalten.

Optional berechnet `python stems.py` mit FFmpeg die 13 synchronen FLAC-Spuren vor dem Master-Maximizer direkt aus den enthaltenen Samples, Noten und Lautstärken. Das Skript ist auf dieses Arrangement mit unveränderten Tonhöhen, Routings und Tempo ausgelegt. Für eigene Änderungen an Effekten oder Routing die Renderfunktion von Renoise verwenden.
