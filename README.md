# Custom Cluster – nLCI Kombi

Version 1.0.0 | Rbt1411/id7 | BMW iDrive 7

Dieses Repository ersetzt die alten Apps vollständig. Es enthält das eigene Theme und einen automatisierten Build, der den originalen idv7lol-Compiler und die Fahrzeug-App aus einem festgelegten Quellcode-Stand verwendet. Es wird nur **nLCI Kombi** eingebaut. Die Fahrzeug-App erscheint als **Custom Cluster**; intern bleibt die App-ID `idv7lol`, damit der originale Renderer-Client und die BMW-App-Identität unverändert bleiben.

## Wichtig: Status dieser ZIP-Datei

Das Theme und der Build sind vorbereitet, aber die Fahrzeug-App ist in dieser ZIP noch nicht kompiliert. Der Quellcode-Download war in der Erstellungsumgebung nicht möglich. GitHub Actions führt die Kompilierung und einen Offline-Preview-Build aus. Die `mgu-repo.json` liegt bereits im Hauptordner. Die darin referenzierten App- und Kit-Dateien werden erst beim erfolgreichen Build erzeugt. Erst dann ist die Quelle für den MGU Store vollständig. Der proprietäre BMW SDK wird nicht mitgeliefert; der MGU Store nutzt das SDK vom Fahrzeug. Es wurde kein Test im BMW durchgeführt.

## 1. GitHub

1. Sicherung des alten Repository-Inhalts anlegen. Alle alten Dateien im Arbeitsverzeichnis des Repositorys entfernen (den `.git`-Ordner behalten). Inhalt dieser ZIP in das Arbeitsverzeichnis kopieren, einschließlich `.github` und `.gitignore`. Kein zusätzlicher Unterordner.
2. Änderungen committen und nach `main` pushen. Alternativ ein leeres Repository verwenden. **Achtung:** Das Theme ist mit `personal use` gekennzeichnet; vor einem öffentlichen Upload Bild- und Nutzungsrechte prüfen, sonst privat halten.
3. Unter GitHub → Actions → `Custom Cluster – build MGU Store source` den Workflow ansehen oder mit `Run workflow` auf `main` starten. Falls Actions deaktiviert sind, aktivieren. Der Workflow benötigt Schreibrechte für `contents` und einen Branch, der den Bot-Push zulässt. Wenn die automatische Veröffentlichung nicht erlaubt ist, kann bei erfolgreicher Kompilierung das Artefakt `Custom-Cluster-MGU-source` heruntergeladen und dessen Inhalt selbst committed werden.
4. Erst nach erfolgreichem Build und Veröffentlichung auf `main` prüfen, dass `mgu-repo.json`, `apps/idv7lol/app.json` und `kit/tools/build.py` auf `main` sichtbar sind.

## 2. MGU Store

- Den bisherigen Custom Cluster und gegebenenfalls das Original-idv7lol deaktivieren/deinstallieren, da dieselbe interne App-ID wie beim Original verwendet wird und zwei gleichzeitig aktive Cluster-Apps Konflikte auslösen können. Original-BMW-Tacho muss wieder sichtbar sein.
- In Settings → Sources → Add GitHub repository: `Rbt1411/id7`, **Branch → main** auswählen, nicht Releases.
- App **Custom Cluster** 1.0.0 installieren. Die Original-Abhängigkeiten bleiben `cluster-render` ≥ 0.6.4 und `mgu-deploy` ≥ 0.8.19.
- App öffnen, Theme `nLCI Kombi` auswählen, im Stand über Show aktivieren. Standardmäßig bleibt das Original-Kombi sichtbar, bis Show aktiviert wird.
- Bei fehlenden, unplausiblen oder verdeckten Fahrzeuganzeigen das Theme sofort abschalten. Die Warnanzeigen, Nadelkalibrierung, Geschwindigkeit und Rückkehr zum Werksdisplay müssen geprüft werden. Der Beta-Quellcode wurde nicht in deinem BMW G31 geprüft. Die Verkehrszeichenerkennung ist im Katalog vorhanden, aber die echte Datenanbindung in dieser App-Version nicht bestätigt.

## 3. Änderungen am Theme

`themes/nlci-kombi/theme.json` enthält das vom Nutzer hochgeladene Layout mit 24 Komponenten. Positionen, Größen, Farben und Nadelbilder sind bis auf das Durchschnittsverbrauchsfeld unverändert. Drei gezielte Funktionskorrekturen:

- Tanknadel (`fuel.level` ist Prozent): Maximum 100 statt 66.
- Durchschnittsverbrauch: leeres Textfeld erhält `AVG {value} {unit}` mit einer Nachkommastelle, mittig unter der Verbrauchs-Bar; das überlappende statische Einheitenfeld wird ausgeblendet.
- Tempolimit: Schild und Wert nur bei positivem Signal anzeigen, nicht bei unbekanntem Limit.

Nicht verwendete Bildassets wurden entfernt; Theme-ID, Name, Versionsnummer und Autorenmetadaten wurden aktualisiert. Der Hinweis `personal use` bleibt unverändert. Das Außentemperaturfeld ragt in der Vorlage rechts über den Canvas hinaus; im Studio und am stehenden Fahrzeug prüfen. Die geänderte JSON kann auch im Studio als `.idv7theme` gespeichert/geöffnet werden.

## 4. Lokaler Build (optional)

Mit Git, Node.js 24 und Python 3 auf dem PC:

```powershell
python scripts/build.py
```

Das Skript lädt das festgelegte Upstream-Tag in ein temporäres Verzeichnis, prüft den Commit, führt npm ci und die TypeScript-Builds aus, kompiliert ausschließlich das eigene Theme und erzeugt die Store-Quelle. Internetzugang ist beim Build notwendig. Änderungen am Design: Theme-Datei bearbeiten und erneut bauen. Für veröffentlichte Updates `VERSION` im Buildskript sowie Theme-Version erhöhen.

Quellcode und Hinweise: siehe `THIRD_PARTY_NOTICES.md` und `LICENSE`.
