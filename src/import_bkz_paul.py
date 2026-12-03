"""BKZ-Werte aus dem Datensatz von Paul Schneider-Strittmatter übernehmen.

Quelle: Schneider-Strittmatter, P. (2026): Baukostenzuschüsse der Stromverteilnetzbetreiber oberhalb der
Niederspannung in Deutschland, Stichtag 24.11.2026. Version 1.0.0, CC BY 4.0.
https://github.com/pstrittmatter13/bkz-karte

Aufruf: python import_bkz_paul.py pfad/zu/bkz-karte
- übernimmt alle Werte mit in_auswertung = ja (HS, HS/MS, MS, MS/NS) sowie die am Original geprüften,
  am Stichtag gültigen NS-Werte (bei Paul außerhalb seines Geltungsbereichs, aber belegt)
- Zuordnung Netzbetreiber (MaStR-Nr.) -> VNBdigital-ID über Namensgleichheit, sonst über die Gemeinden
  der Mittelspannung (Überlappung >= 50 %); Ergebnis in geo/bkz_paul_zuordnung.csv
- eigene Werte (bkz.json) werden für jeden Netzbetreiber im Paul-Datensatz durch Pauls Werte ersetzt;
  eigene Werte bleiben nur, wo Paul nichts gefunden hat und ein 2026er Originaldokument vorliegt (Liste KEEP)
- schreibt bkz.json neu und ../data/bkz_abgleich_paul.csv (Abweichungen eigene vs. Paul)
"""
import sys, os, re, csv, json, pickle, collections
S = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.insert(0, S)
from meta import key, META

P = sys.argv[1] if len(sys.argv) > 1 else '/tmp/bkz-karte'
LEVELS = ['HS', 'HS/MS', 'MS', 'MS/NS', 'NS']
# eigene Funde, die bei Paul als "keine Angabe gefunden" geführt sind, aber mit 2026er Original belegt sind
KEEP = {'GRUPPEN-GAS- UND ELEKTRIZITÄTSWERK BERGSTRASSE AKTIENGESELLSCHAFT', 'Gelsenwasser Energienetze GmbH'}
CITE = 'Schneider-Strittmatter (2026), BKZ-Datensatz 2026, CC BY 4.0'

names = json.load(open(S + 'geo/names.json', encoding='utf-8'))
BK_OLD = json.load(open(S + 'bkz.json', encoding='utf-8'))
ex = json.load(open(S + 'extra_vnb.json', encoding='utf-8'))
K = json.load(open(P + '/data/karte.json', encoding='utf-8'))
rows = list(csv.DictReader(open(P + '/datensatz/bkz_werte_lang.csv', encoding='utf-8-sig'), delimiter=';'))

def kkey(n):
    try: return key(n)
    except KeyError: return 'n:' + n

# ---------- Zuordnung MaStR-Nr. -> VNBdigital-ID
d, G = pickle.load(open(S + 'geo/gem.pkl', 'rb'))
ours = list(csv.DictReader(open(S + 'geo/gemeinde_vnb.csv', encoding='utf-8')))
byname = collections.defaultdict(list)
for i in range(len(ours)): byname[str(d.GEM[i])].append((float(d.EWZ[i]) if d.EWZ[i] == d.EWZ[i] else 0, i))
gj = json.load(open(P + '/data/gemeinden.geojson', encoding='utf-8'))
ags2i = {}
for f in gj['features']:
    p = f['properties']; c = byname.get(p['name'])
    if c: ags2i[p['ags']] = min(c, key=lambda t: abs(t[0] - (p['ew'] or 0)))[1]
ov = collections.defaultdict(collections.Counter)
for ags, g in K['gem'].items():
    if ags in ags2i and g.get('ms'): ov[g['ms'][0]][ours[ags2i[ags]]['VNB_ID_VNBdigital']] += 1

def norm(s):
    s = s.lower().replace('＆', '&')
    s = re.sub(r'gmbh|co\.?|kg|\bag\b|mbh|&|\+|-|\.|,|\(|\)|aktiengesellschaft', ' ', s)
    return ' '.join(s.split())
nidx = collections.defaultdict(list)
for vid, n in names.items(): nidx[norm(n)].append(vid)
# Netzbetreiber nur in der Hochspannung bzw. ohne eigenes MS-Gebiet im Atlas: direkt über den eigenen Namen
DIRECT = {'Creos Deutschland GmbH': 'Creos Deutschland GmbH'}

zuo = {}
for nr, v in K['vnb'].items():
    if not v['docs']: continue
    hit = nidx.get(norm(v['name']), [])
    c = ov.get(nr); best = c.most_common(1)[0] if c else None
    share = best[1] / sum(c.values()) if c else 0
    if v['name'] in DIRECT: vid, how = None, 'direkt'
    elif len(hit) == 1: vid, how = hit[0], 'Name'
    elif best and share >= 0.5: vid, how = best[0], 'Gemeinden (%.0f %%)' % (share * 100)
    else: vid, how = None, 'nicht zugeordnet'
    our = DIRECT.get(v['name']) or (names.get(vid) if vid else None)
    zuo[nr] = dict(name=v['name'], status=v['status'], vid=vid or '', our=our or '', how=how)
with open(S + 'geo/bkz_paul_zuordnung.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f, delimiter=';'); w.writerow(['mastr_nr', 'name_paul', 'status_paul', 'vnbdigital_id', 'name_atlas', 'zuordnung_ueber'])
    for nr, z in sorted(zuo.items(), key=lambda x: x[1]['name']): w.writerow([nr, z['name'], z['status'], z['vid'], z['our'], z['how']])

# ---------- Pauls Werte je Netzbetreiber
docs = K['docs']
paul = collections.defaultdict(dict)  # our name -> {lv: (wert, id, url, gueltig_ab, anm)}
skipped = []
for r in rows:
    lv = r['netzebene']
    ok = r['in_auswertung'] == 'ja' or (lv == 'NS' and r['gilt_stichtag'] == 'ja' and r['wert_status'].startswith('PDF geprüft')
                                         and r['ausschlussgrund'].startswith('NS'))
    if not ok or lv not in LEVELS: continue
    nr = docs.get(r['id'], {}).get('nr')
    z = zuo.get(nr)
    if not z or not z['our']:
        skipped.append((r['netzbetreiber'], lv, r['wert_eur_kw'])); continue
    paul[z['our']][lv] = (float(r['wert_eur_kw']), r['id'], r['doc_url'], r['gueltig_ab'], r['methode'], r['faktor_num'], r['speicher_regel'])

# ---------- Abgleich und neue bkz.json
okey = {kkey(n): n for n in BK_OLD}
new, report = {}, []
for our, lv in paul.items():
    any_ = next(iter(lv.values()))
    rec = {'src': any_[2], 'stand': any_[3] or '2026', 'beleg': 'Paul %s' % any_[1], 'quelle_datensatz': CITE}
    notes = []
    if any_[5] and any_[5] not in ('1.0', '1', ''): notes.append('Abschlag Faktor %s eingerechnet' % any_[5].replace('.', ','))
    if any_[6]: notes.append('Speicher: ' + any_[6][:80])
    if notes: rec['note'] = '; '.join(notes)
    for l, t in lv.items(): rec[l] = round(t[0], 2)
    new[our] = rec
    old_name = okey.get(kkey(our))
    old = BK_OLD.get(old_name) if old_name else None
    for l in LEVELS:
        a = old.get(l) if old else None; b = rec.get(l)
        if a is None and b is None: continue
        if a is None: st = 'neu (Paul)'
        elif b is None: st = 'entfernt (bei Paul kein Wert)'
        else:
            dv = b - a
            st = 'gleich' if abs(dv) < 0.05 else 'abweichend'
        report.append([META[kkey(our)][0] if kkey(our) in META else our, l, a, b, None if a is None or b is None else round(b - a, 2),
                       None if a in (None, 0) or b is None else round(100 * (b - a) / a, 1), st, old.get('src', '') if old else '', rec['src'], rec['beleg']])
    if old_name and old_name != our:
        new[old_name] = new.pop(our)  # Schlüssel wie bisher beibehalten
for n, v in BK_OLD.items():
    if any(kkey(n) == kkey(x) for x in new): continue
    disp = META[kkey(n)][0] if kkey(n) in META else n
    if n in KEEP:
        v = dict(v, beleg='eigene Recherche (bei Paul: keine Angabe gefunden)'); new[n] = v
        for l in LEVELS:
            if l in v: report.append([disp, l, v[l], None, None, None, 'nur eigene Recherche (behalten)', v['src'], '', 'eigene'])
    else:
        for l in LEVELS:
            if l in v: report.append([disp, l, v[l], None, None, None, 'entfernt (nicht belegt)', v.get('src', ''), '', ''])

# Netzbetreiber, die bisher nicht im Atlas sind -> extra_vnb.json (Name wie names.json)
BL = {}
for r in ours: BL.setdefault(r['VNB_ID_VNBdigital'], collections.Counter())[r['Land']] += 1
LK = {"Baden-Württemberg": "BW", "Bayern": "BY", "Berlin": "BE", "Brandenburg": "BB", "Bremen": "HB", "Hamburg": "HH", "Hessen": "HE",
      "Mecklenburg-Vorpommern": "MV", "Niedersachsen": "NI", "Nordrhein-Westfalen": "NW", "Rheinland-Pfalz": "RP", "Saarland": "SL",
      "Sachsen": "SN", "Sachsen-Anhalt": "ST", "Schleswig-Holstein": "SH", "Thüringen": "TH"}
vid_of = {v: k for k, v in names.items()}
added = []
for n in list(new):
    if kkey(n).startswith('n:'):
        vid = vid_of.get(n)
        bl = '/'.join(LK.get(l, l) for l, _ in BL.get(vid, collections.Counter()).most_common()) or '?'
        disp = re.sub(r'\s*(GmbH|mbH|AG|KG|&|Co\.|＆)(\s|$).*$', '', n).strip() or n
        ex[n] = {'disp': disp, 'bl': bl, 'typ': 'Stadt' if re.search(r'stadtwerk|städtisch', n, re.I) else 'Fläche', 'id': vid}
        added.append(disp)

json.dump(new, open(S + 'bkz.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(ex, open(S + 'extra_vnb.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
os.makedirs(S + '../data', exist_ok=True)
with open(S + '../data/bkz_abgleich_paul.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(['VNB', 'Netzebene', 'BKZ_bisher', 'BKZ_Paul', 'Differenz_EUR_kW', 'Differenz_Prozent', 'Ergebnis', 'Quelle_bisher', 'Quelle_Paul', 'Beleg'])
    for r in sorted(report, key=lambda r: (r[0].lower(), LEVELS.index(r[1]))):
        w.writerow([('' if x is None else str(x).replace('.', ',') if isinstance(x, float) else x) for x in r])
c = collections.Counter(r[6] for r in report)
print('BKZ-Netzbetreiber:', len(new), '| neu im Atlas:', len(added), '| Ergebnis:', dict(c))
print('nicht zugeordnet:', sorted(set((a, b) for a, b, _ in skipped)))
