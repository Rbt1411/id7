# Custom Cluster – Classic M V5

Experimentelle Custom-Cluster-App für BMW iDrive 7. Version **1.0.6 DEV**, 330 km/h, 6.000 U/min, plastische Rundinstrumente. Einzige App im Repository: `custom_cluster`.

## MGU Store

- Repository: `Rbt1411/id7`
- Branch: `main`
- Katalog: `mgu-repo.json`
- App: `apps/custom_cluster/app.json`
- Build: `python kit/tools/build.py custom_cluster` im MGU Store (`MGU_OUT`). Ein eigenständiger Build außerhalb des Stores benötigt ein kompatibles echtes OAP-SDK.
- Build-Quellen und Bibliotheken: `kit/` und `shared/`. Der Store kann die App bei einer ID-Kollision unter `custom_cluster2` (oder höher) bauen; der ursprüngliche generische Builder verarbeitet die zugewiesene ID.

Der Builder schreibt das im Katalog deklarierte Paket `dist/{id}@{version}.tgz` und spiegelt es bei abweichendem Pfad nach `MGU_OUT`.

## Vorschau und Entwicklung

Die interaktive Vorschau `Classic_M_Studio.html` verwendet simulierte Werte. Bench starten: im Repository-Ordner `node bench/server.js custom_cluster`; anschließend `http://localhost:8078` öffnen. Siehe [Cluster-README](README.development.md).

## Sicherheit

Ein kompatibler laufender `cluster-render`-Dienst ist erforderlich und nicht enthalten. BMW Original ist Standard, Autostart ist aus. Nur im Stand testen; vor dem Fahren BMW Original wiederherstellen. Warnanzeigen, Daten und Verhalten im Fahrzeug sind noch nicht verifiziert. Keine SDK-Stubs oder Simulator-Builds im Fahrzeug installieren.

## Lizenzen

Siehe [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) und die Originalhinweise der übernommenen Komponenten.
