# Methodik

## 1. Netzausbau-Kennwerte (Netzausbaupläne)

Quelle sind die Netzausbaupläne (NAP) nach § 14d EnWG, veröffentlicht auf VNBdigital. Grundlage ist der **NAP 2026** (Veröffentlichung Oktober/November 2026) mit der Standardtabelle je Netzebene:

| Netzebene | Art | Einheit |
|---|---|---|
| HS (110 kV) | Leitung | km |
| HS/MS | Umspannwerk | Anzahl |
| MS | Leitung | km |
| MS/NS | Ortsnetzstation | Anzahl |
| NS | Leitung | km |

Zeiträume: T5 = 2025–2030, T10 = 2031–2035, Z = 2036–2045. Der NAP 2026 enthält nur **netzdimensionierenden Ausbau** (ohne reinen 1:1-Ersatz).

Kennwert je VNB und Netzebene:

- Leitungen: `€/m = Σ Mio. € × 1.000 ÷ Σ km` über T5 + T10 (bis 2035). Nur wenn dort keine Mengen stehen, wird der Zielnetz-Zeitraum Z verwendet.
- Ortsnetzstationen: `T€ je Station`, Umspannwerke: `Mio. € je Standortmaßnahme`.

Wo ein Netzbetreiber im NAP 2026 für eine Netzebene keine Werte ausweist, wird je Netzebene der **NAP 2024** als Fallback verwendet (in den Daten als „NAP 2024 (Fallback)“ markiert). Die Netzbetreiber grenzen unterschiedlich ab (Trassen- vs. Stromkreis-km, Umspannwerke vs. Transformatoren, Rundung). Die Kennwerte sind daher Indikatoren, keine Ausschreibungspreise.

## 2. Netzentgelte

Aus den Preisblättern der Netzbetreiber (Jahresleistungspreissystem für Entnahme mit Leistungsmessung), je Netzebene: Leistungspreis (LP) und Arbeitspreis (AP), jeweils unter und ab 2.500 Benutzungsstunden.

Plausibilitätsprüfung jedes Werts: `LP≥ ≈ LP< + 2.500 h × (AP< − AP≥)` (Stetigkeit bei 2.500 h nach StromNEV, Anlage 4).

Referenzkunden (netto, ohne Umlagen, Konzessionsabgabe, Stromsteuer, USt.):

- **MS**: 1 MW, 4.000 h/a → `ct/kWh = LP≥ ÷ 40 + AP≥`
- **NS mit Leistungsmessung**: 100 kW, 1.600 h/a → Tarif unter 2.500 h

2026 ist durch den Bundeszuschuss zu den Übertragungsnetzkosten (6,5 Mrd. €) gesenkt. Die Werte für 2027 stammen aus den vorläufigen Preisblättern vom 15.10.2026; der Zuschuss soll 2027 auf rund 5,5 Mrd. € sinken.

## 3. Baukostenzuschuss (BKZ)

Verwendet werden nur veröffentlichte, am Original belegte BKZ-Werte (netto, €/kW). Seit Dezember 2026 stammen sie überwiegend aus dem Datensatz von Paul Schneider-Strittmatter (*Baukostenzuschüsse der Stromverteilnetzbetreiber oberhalb der Niederspannung in Deutschland, Stichtag 24.11.2026*, v1.0.0, CC BY 4.0, https://github.com/pstrittmatter13/bkz-karte):

- übernommen: alle Werte mit `in_auswertung = ja` (HS, HS/MS, MS, MS/NS) sowie die dort am Original geprüften, am Stichtag gültigen NS-Werte; €/kVA-Angaben in der dortigen Umrechnung auf €/kW
- Zuordnung der Netzbetreiber (MaStR-Nr.) zu den VNBdigital-IDs dieses Atlas über den Namen, sonst über die gemeinsamen Gemeinden der Mittelspannung (`src/geo/bkz_paul_zuordnung.csv`)
- frühere eigene Werte wurden für alle Netzbetreiber des Datensatzes ersetzt; behalten wurden nur zwei eigene Funde mit 2026er Originaldokument, die dort als „keine Angabe gefunden“ geführt sind (GGEW Bergstraße, Gelsenwasser Energienetze)
- **keine Ersatzwerte mehr:** Der frühere Proxy (Leistungspreis ≥ 2.500 h 2026 der MS) entfällt; Netzbetreiber ohne belegten BKZ bleiben in dieser Kennzahl leer
- Abgleich der früheren eigenen mit den übernommenen Werten: `data/bkz_abgleich_paul.csv`
- Karte und Excel zeigen den BKZ getrennt je Anschlussebene (HS, HS/MS, MS, MS/NS, NS); in den Gesamtindex geht nur der BKZ MS ein. NS-Werte sind nur bedingt vergleichbar, weil viele Netzbetreiber dort pauschal oder erst ab einer Leistungsgrenze (meist 30 kW) abrechnen.

Hintergrund: Nach dem BNetzA-Positionspapier (BK8, November 2024) ergibt sich der BKZ oberhalb der Niederspannung aus dem Durchschnitt des Leistungspreises ≥ 2.500 h der letzten fünf Jahre; einige Netzbetreiber setzen pauschale Abschläge an (im Datensatz als Faktor vermerkt und eingerechnet).

## 4. Gesamtindex

Für jede Kennzahl (MS-Leitung, NS-Leitung, Ortsnetzstation, Umspannwerk, BKZ MS, Netzentgelt MS) wird der Perzentilrang innerhalb aller VNB mit Wert gebildet (0 = günstigster, 1 = teuerster). Der Gesamtindex ist der Mittelwert der verfügbaren Perzentilränge, nur bei mindestens drei Kennzahlen. Kategorie: ≤ 0,33 günstig, > 0,67 teuer. Bundeslandwerte sind ungewichtete Mittel.

## 5. Netzgebiete

Es gibt keinen offenen, bundesweiten Datensatz der Netzgebietsgrenzen. Die Karte nähert die **Mittelspannungs-Netzgebiete** auf Gemeindeebene:

1. Abfrage bei VNBdigital, welcher Netzbetreiber an einem Punkt die Mittelspannung betreibt, für ein Raster von 0,06° × 0,09° (ca. 6,7 × 6,3 km) über Deutschland, zusätzlich für einen Punkt in jeder Gemeinde ab 20.000 Einwohnern (rund 9.400 Punkte) und – seit Überarbeitung im November 2026 – für einen inneren Punkt in **jeder** Gemeinde (10.978) sowie drei weitere, möglichst weit verteilte Punkte in Gemeinden, deren Zuordnung beim Abgleich unsicher war (insgesamt rund 24.000 Punkte).
2. Jede Gemeinde (VG250-EW, BKG) wird dem Netzbetreiber mit den meisten gewichteten Treffern zugeordnet (innerer Gemeindepunkt ×4, Zusatzpunkte ×2, Rasterpunkte ×1). Nur wo VNBdigital für keinen Punkt der Gemeinde einen Mittelspannungsbetreiber liefert (rund 165 Gemeinden), gilt der nächstgelegene Punkt.
3. Die Gemeinden werden je Netzbetreiber zu einer Fläche zusammengefasst und vereinfacht.

**Hochspannungs-Netzgebiete** (nur für BKZ HS und HS/MS): Der Anschluss an Hochspannung und Umspannung HS/MS liegt oft bei einem anderen Netzbetreiber als die Mittelspannung (z. B. Stadtwerke in der MS, regionaler Netzbetreiber in der HS). Für diese beiden Kennzahlen zeigt die Karte daher eigene Flächen. Die Zuordnung je Gemeinde stammt aus dem Datensatz Schneider-Strittmatter (2026, `data/karte.json`, Feld `hs`): Netzbetreiber mit den meisten an HS und HS/MS angeschlossenen Anlagen im Marktstammdatenregister, ohne solche Anlagen der Kreis (mind. 10 Anlagen, ein Netzbetreiber ≥ 60 %), sonst VNBdigital. Die Gemeinden dieses Atlas werden über einen inneren Punkt räumlich den dortigen Gemeinden zugeordnet; die eine Gemeinde ohne Treffer übernimmt den häufigsten HS-Netzbetreiber der Nachbarn (`src/build_geo_hs.py`, Ergebnis `data/gemeinde_vnb_hs.csv`). Ergebnis: 131 HS-Netzgebiete, davon 86 mit Netzbetreiber im Atlas (96 % der Einwohner). Netzbetreiber mit veröffentlichtem HS-BKZ, die nach dieser Regel in keiner Gemeinde überwiegen (z. B. Netz Leipzig, Dortmunder Netz), stehen in der Rangliste, erscheinen aber nicht als Fläche.

Folgen: Gemeinden, die sich mehrere Netzbetreiber teilen, erscheinen nur beim überwiegenden; Netzgebiete, die nur Teile einer Gemeinde umfassen, können fehlen. Als Plausibilitätsprüfung diente die gemeindescharfe MaStR-Auswertung im Energiewende-Dashboard von Mathias Bock (energiewende-dashboard.org); deren Daten sind nicht übernommen, sie dienten nur dazu, Gemeinden für zusätzliche Abfragen auszuwählen. Die Zuordnung je Gemeinde steht in `data/gemeinde_vnb.csv`.

## 6. Aktualisierung

`src/` enthält die Skripte:

- `nap26_data.py`, `nap_data.py`: aus den NAP-Dokumenten übertragene Werte (2026 bzw. 2024)
- `ne25.json`, `ne.json`, `ne27.json`, `bkz.json`: Preisblatt-Werte mit Quelle und Stand
- `import_bkz_paul.py`: übernimmt die BKZ-Werte aus dem Datensatz Schneider-Strittmatter (`python import_bkz_paul.py pfad/zu/bkz-karte`)
- `build_eval.py`: erzeugt die Excel-Auswertung
- `add_nne_sheet.py`: Blatt „NNE_Entwicklung“
- `prep_vg250.py`: bereitet die VG250-Gemeinden vor (aus [dimfalk/vg250](https://github.com/dimfalk/vg250), `data/vg250.rda`)
- `geo/stichproben_raw.txt` + `geo/decode_raw.py`: Ergebnisse der VNBdigital-Abfrage (Raster + Stützpunkte, Netzbetreiber-IDs) → `res.json`, `names.json`
- `geo/res_gem.json`: Ergebnisse der Gemeindeabfrage (Nov. 2026): `r<i>` innerer Punkt der Gemeinde i (Reihenfolge wie `gem.pkl`), `e<i>_<k>` Zusatzpunkte; Werte = VNBdigital-IDs, mehrere mit `|`
- `geo/vnbmap.json`: geprüfte Zuordnung VNBdigital-ID → Netzbetreiber im Atlas
- `build_geo.py`: Netzgebiete aus Stichproben und Gemeindegrenzen
- `build_geo_hs.py`: Hochspannungs-Netzgebiete aus dem Datensatz Schneider-Strittmatter (`python build_geo_hs.py pfad/zu/bkz-karte`, benötigt `pyproj`)
- `export_csv.py`: CSV-Dateien in `data/`
- `fehlliste.py`: Liste fehlender Preisblätter
- `export_map.py` + `map_template.html`: erzeugt `index.html`

Reihenfolge: `prep_vg250.py` → `geo/decode_raw.py` → `build_geo.py` → `build_eval.py` → `add_nne_sheet.py` → Excel-Formeln neu berechnen (z. B. LibreOffice) → `export_map.py` → `export_csv.py`. Benötigt Python 3.11+ mit pandas, openpyxl, shapely, numpy (und rdata für `prep_vg250.py`).
