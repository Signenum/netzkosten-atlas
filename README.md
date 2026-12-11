# Netzkosten-Atlas Deutschland

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24782402.svg)](https://doi.org/10.5281/zenodo.24782402)

Wo sind Netzanschluss, Netzausbau und Netznutzung in Deutschland günstig, und wo teuer?
Der Atlas vergleicht die Verteilnetzbetreiber (VNB) mit öffentlich verfügbaren Daten:

- **Netzausbau-Kennwerte** aus den Netzausbauplänen 2026 (§ 14d EnWG, VNBdigital): €/m Leitung (HS, MS, NS), T€ je Ortsnetzstation, Mio. € je Umspannwerk
- **Baukostenzuschuss (BKZ)** 2026: nur veröffentlichte, am Original belegte Werte – überwiegend aus dem [BKZ-Datensatz von Paul Schneider-Strittmatter](https://github.com/pstrittmatter13/bkz-karte) (CC BY 4.0), keine Ersatzwerte
- **Netzentgelte** 2026 (Jahresleistungspreissystem), dazu 2025 und 2027 (vorläufig), wo verfügbar
- **Entwicklungen**: Kostenansätze NAP 2024 → NAP 2026, geplanter Ausbaubedarf je Zeitraum, Netzentgelte 2025 → 2027

Die Karte zeigt die **Netzgebiete der Mittelspannung aller rund 630 Verteilnetzbetreiber**, genähert auf Gemeindeebene. Die Ansicht „Netzbetreiber“ färbt jedes Netzgebiet ein; die Kennzahl-Ansichten zeigen Gebiete ohne erfasste Daten schraffiert.

![Vorschau](docs/vorschau.png)

## Benutzung

**Online:** https://signenum.github.io/netzkosten-atlas/

Offline: Repository herunterladen und `index.html` im Browser öffnen. Alle Daten, d3.js und die Schriften liegen im Repository, es werden keine Inhalte von Drittanbietern geladen.

- Kennzahl oben rechts wählen, Netzgebiet oder Eintrag der Rangliste anklicken für den Steckbrief mit Quellen
- Mausrad bzw. Pinch zum Zoomen
- Unter der Karte: Entwicklungsgrafiken

Die Excel-Datei `Netzkosten_Auswertung_Deutschland.xlsx` enthält alle Rohdaten, Kennwerte, Rankings und Quellen mit Formeln.

## Inhalt

| Pfad | Inhalt |
|---|---|
| `index.html` | Interaktive Karte (eine Datei, wird über GitHub Pages veröffentlicht) |
| `assets/` | d3.js 7.8.5 (ISC-Lizenz) und Schriften Barlow, Barlow Semi Condensed, JetBrains Mono (SIL Open Font License) |
| `Netzkosten_Auswertung_Deutschland.xlsx` | Auswertung mit Formeln, Rohdaten und Quellen |
| `data/vnb_kennwerte.csv` | Eine Zeile je VNB mit allen Kennzahlen |
| `data/nap_rohdaten.csv` | Mengen und Kosten aus den Netzausbauplänen 2026/2024 |
| `data/netzentgelte.csv` | LP/AP je Netzebene 2025, 2026, 2027 (vorläufig) mit Quelle |
| `data/bkz.csv` | Veröffentlichte Baukostenzuschüsse mit Quelle |
| `data/gemeinde_vnb_hs.csv` | Hochspannungs-Netzbetreiber je Gemeinde (Grundlage der Karte für BKZ HS und HS/MS; Zuordnung nach Schneider-Strittmatter 2026) |
| `data/bkz_abgleich_paul.csv` | Abgleich der früheren eigenen BKZ-Werte mit dem Datensatz Schneider-Strittmatter (Dezember 2026) |
| `data/netzgebiete.geojson` | Netzgebiete (Mittelspannung), genähert auf Gemeindeebene |
| `data/gemeinde_vnb.csv` | Zuordnung Gemeinde → Netzbetreiber (Mittelspannung) |
| `data/fehlende_preisblaetter.csv` | Welche Preisblätter noch fehlen, sortiert nach Einwohnern – Mithilfe willkommen |
| `src/` | Python-Skripte, mit denen Excel, Karte und Daten erzeugt werden |
| `METHODIK.md` | Berechnung, Annahmen und Grenzen |

## Grenzen

- Nicht alle rund 860 VNB sind erfasst, sondern die großen Flächen- und Stadtnetze (siehe `data/vnb_kennwerte.csv`). Gebiete anderer Netzbetreiber sind in der Kosten-Ansicht hellgrau.
- Die NAP-Kennwerte sind Planwerte der Netzbetreiber, nicht abgerechnete Kosten, und je nach Netzbetreiber unterschiedlich abgegrenzt.
- Netzgebiete sind aus Stichproben abgeleitet. Gemeinden mit mehreren Netzbetreibern werden dem überwiegenden zugeordnet.
- BKZ: Gemeinden ohne belegten Wert bleiben grau; es wird nicht geschätzt.

Details in [METHODIK.md](METHODIK.md). Korrekturen und fehlende Preisblätter gern als Issue oder Pull Request.

## Zitieren

Maier, D., & Schneider-Strittmatter, P. (2026). *Netzkosten-Atlas: Grid Costs of German Distribution System Operators by Municipality: Connection Costs, Construction Cost Contributions and Network Charges* (Version 1.0.0) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.24782402

## Quellen und Lizenzen

- Netzausbaupläne: VNBdigital (www.vnbdigital.de), Dokumente der jeweiligen Netzbetreiber
- Netzentgelte und BKZ: Preisblätter der Netzbetreiber, je Wert verlinkt in Excel und Karte
- BKZ-Werte: Schneider-Strittmatter, P. (2026): *Baukostenzuschüsse der Stromverteilnetzbetreiber oberhalb der Niederspannung in Deutschland, Stichtag 24.11.2026*, Version 1.0.0, https://github.com/pstrittmatter13/bkz-karte, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.de); übernommen und den Netzgebieten dieses Atlas zugeordnet
- Netzgebiete: Zuordnung über Stichproben-Abfragen bei VNBdigital (Stand November 2026)
- Gemeinde- und Ländergrenzen: © GeoBasis-DE / BKG 2026, VG250-EW, Datenlizenz Deutschland – Namensnennung – Version 2.0 (dl-de/by-2-0), aufbereitet über [dimfalk/vg250](https://github.com/dimfalk/vg250)

Dieses Werk (Auswertung, Daten-Aufbereitung, Karte und Code) steht unter **CC BY-NC 4.0** ([LICENSE](LICENSE)): Nutzung, Weitergabe und Bearbeitung mit Namensnennung, nicht kommerziell. Die Geobasisdaten des BKG bleiben unter dl-de/by-2-0.

Autoren: Daniel Maier, Paul Schneider-Strittmatter · Keine Gewähr für Richtigkeit und Vollständigkeit. Maßgeblich sind die Preisblätter der Netzbetreiber.
