# 1.0.7 DEV – Rendering-Fix

- V5-Face als statisches RGBA-Bild (960×320) und separate Live-Zeiger; einfache GLSL-Darstellung.
- Diagnose zeigt Wartegrund und Layerfehler; bei expliziter Ablehnung Rückfall auf Originalanzeige.
- 4 Store-Build-Varianten erfolgreich; Bench 8 Layer, 13,2 MiB; künstliche Pixelbudget-Ablehnung mit Rückfall getestet. Desktop-Mesa-Shader gerendert. Kein Fahrzeugtest.

## 1.0.6 DEV – Store output fix
- Always write the declared dist archive, also in Store mode. Mirror identical bytes to MGU_OUT if different.
- Use the assigned Store ID consistently.
- No changes to Classic M V5 artwork or vehicle logic.

## 1.0.5 DEV – Store build fix
- Use upstream generic builder directly; honor Store-remapped application IDs.
- Flatten build dependencies; no vendor wrapper or duplicate app source.
- Classic M V5 artwork and vehicle logic unchanged.

## 2026-12-02 – Custom Cluster 1.0.4 DEV

- Repository auf Custom Cluster als einzige App reduziert.
- Store-Katalog, Build-Wrapper und Strukturtests entsprechend angepasst.
- Classic M V5: App- und Vendor-Quellen unverändert. 330 km/h, 6.000 U/min, 3D-Instrumente.
- Fahrzeugtest und Prüfung der originalen Warnanzeigen ausstehend.
