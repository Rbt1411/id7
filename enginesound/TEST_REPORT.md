# Lokaler Prüfbericht (1.3.0)

- Fünf JS-Testdateien (Core, Knob, Service, Tone Route, Track): zwei vollständige erfolgreiche Durchläufe.
- Alle vier Host-Synthesizer kompiliert. Testton jeder Engine als WAV gerendert, jeweils genau drei Pulse bei 0,20 / 0,65 / 1,10 s, Gesamtlänge 2,25 s.
- ALSA-Mock: Teilwrites, EAGAIN/EINTR, 24/48 kHz, Mono/Stereo, XRUN, Fade, Reconnect bestanden.
- Vorhandene Synth-Kerntests für Enhance, Replica, Simulate bestanden; der vollständige native Upstream-Testlauf muss in CI abgeschlossen werden.
- Engine-Sound-App-Vorschau sowohl im vollständigen als auch im auf die Store-Pfade reduzierten Checkout gebaut; kein BMW-SDK vorhanden.
- Tacho-JavaScript-Syntax und Laden des Theme-Moduls erfolgreich. Bytevergleich mit dem Upload: sämtliche ursprünglichen Tacho-App-, Kit- und Theme-Dateien unverändert.
- MGU-Zielcompiler (Zig) war lokal nicht verfügbar; keine neuen Binärdateien mit falscher GLIBC-Version veröffentlicht. GitHub Actions kompiliert die vier Programme für x86-64/GLIBC 2.27, prüft ABI und die drei Töne und veröffentlicht erst dann die Store-Einträge. Kein Test an einer physischen BMW-Headunit; kein Nachweis, dass SmartX-Aussetzer im Auto vollständig weg sind.
