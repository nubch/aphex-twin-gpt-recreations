# Alberto Balsalm · Rack 94
Die 13 bisherigen Spuren bleiben erhalten. Drum Plate und Synth Hall sind reine Effektspuren mit einer kurzen Überblendung an jeder Pattern-Grenze. Die Fader steuern nur den zusätzlichen Hall. Wenn du beide stummschaltest, hörst du den vorherigen Mix. Bei Notenänderungen musst du die Hallspuren ebenfalls ändern oder neu berechnen.

Der Hall läuft intern bei 14,7 kHz. Acht modulierte Verzögerungsleitungen mit Hadamard-Matrix, Diffusoren, frühen Reflexionen und Tiefpassdämpfung erzeugen den Klang. Nominelle Abklingzeit 1,75 s für die Drums und 4,6 s für die Synths. Die alten Hallanteile der Instrumente bleiben enthalten.

## Erzeugen
In einem leeren Ordner unter Linux mit Python 3.12, GCC und ffmpeg ausführen. Die folgenden Schritte überschreiben gleichnamige Ausgaben. Für eine geänderte Partitur die alten .npy-Dateien im Ordner rack vor dem Durchlauf entfernen.

    python -m pip install -r requirements.txt
    python produce.py
    python stems.py
    cd rack
    python mix.py .017 .031
    python project.py
    cd ..
    python rack/stems.py

Die Parameter von mix.py stellen die Pegel beider Hallwege vor der Stereobearbeitung ein. Die FLAC-Einzelspuren enthalten den Projekt-Headroom vor dem Maximizer. Alle 15 Stereo-Dateien gemeinsam bei 0 starten und Warping ausschalten.
