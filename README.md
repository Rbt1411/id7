# Custom Cluster – nLCI Kombi

Version 1.0.0 | Rbt1411/id7 | BMW iDrive 7


## Engine Sound 1.3.0

Separates Motorsound-Projekt (iDrive 7). Original von [loenne007](https://github.com/loenne007/idrive-enginesound), MIT. Tacho-App, Theme und Tacho-Kit bleiben in ihren bisherigen Ordnern.

**Erst nach erfolgreichem GitHub-Actions-Workflow `Engine Sound – build and publish MGU Store source`** werden die vier für die MGU kompilierten Sound-Engines und die beiden Store-Einträge gemeinsam auf `main` veröffentlicht. Bis dahin zeigt der MGU Store nur den bisherigen Tacho an. Unter Actions bei Bedarf den Engine-Sound-Workflow auf `main` manuell starten. Danach die Quelle `Rbt1411/id7`, Branch `main`, im MGU Store aktualisieren und `Engine Sound` installieren/aktualisieren. Der Dienst `lfb-enginesound` 1.3.0 ist eine automatische Abhängigkeit.

Testton: drei kurze 880-Hz-Signale statt einer 10-Sekunden-Serie. Angeforderter ALSA-Puffer 96 ms (Fallback 64 ms), tatsächlicher Puffer abhängig von SmartX, begrenzte Warteschlange für Teilwrites, sanfte 12-ms-Einblendung nach Aussetzern. Original-Speaker-Protection und die AudioManager-Routen bleiben erhalten.

Keine getestete Fahrzeugfreigabe: zunächst im Stand mit geringer Lautstärke testen. Bei Störungen App ausschalten und Diagnose/Dropouts prüfen. Keine parallelen alternativen Builds derselben App/Dienst-ID installieren. Falls Engine Sound bereits von einer anderen Quelle installiert ist und der Store eine zweite App anbietet, die alte Engine-Sound-App zuerst ausschalten, ihre Einstellungen notieren und sie entfernen (nur Engine Sound, nicht Custom Cluster). Der BMW SDK wird erst auf der MGU ergänzt und ist nicht Teil dieses Repositories. Tacho-Workflow: automatisch bei Theme-Änderungen; bei reinen Änderungen an dessen Build-Skript manuell starten.
