"""Hochspannungs-Netzgebiete (HS und Umspannung HS/MS) auf Gemeindeebene.

Quelle der Zuordnung Gemeinde -> HS-Netzbetreiber: Datensatz Schneider-Strittmatter (2026),
data/karte.json, Feld gem[AGS].hs (abgeleitet aus dem Marktstammdatenregister, ergänzend VNBdigital;
CC BY 4.0, https://github.com/pstrittmatter13/bkz-karte).

Die Gemeinden dieses Atlas (VG250-Stand ec48e30, ohne AGS) werden über einen inneren Punkt
räumlich den Gemeinden des Datensatzes (UTM 32, km) zugeordnet. Gemeinden ohne HS-Zuordnung
übernehmen den häufigsten HS-Netzbetreiber ihrer Nachbargemeinden.

Aufruf: python build_geo_hs.py [pfad/zu/bkz-karte]
Ausgabe: geo/netzgebiete_hs.geojson, ../data/gemeinde_vnb_hs.csv
"""
import csv, json, os, pickle, re, sys
from collections import Counter, defaultdict
import shapely
from shapely.geometry import shape, mapping
from shapely.ops import unary_union
from shapely.strtree import STRtree
from pyproj import Transformer

H = os.path.dirname(os.path.abspath(__file__))
P = sys.argv[1] if len(sys.argv) > 1 else '/tmp/bkz-karte'
sys.path.insert(0, H)
from meta import key, META

d, G = pickle.load(open(H + '/geo/gem.pkl', 'rb'))
K = json.load(open(P + '/data/karte.json', encoding='utf-8'))
PG = json.load(open(P + '/data/gemeinden.geojson', encoding='utf-8'))['features']
pgeo = [shape(f['geometry']) for f in PG]
pags = [f['properties']['ags'] for f in PG]
tree = STRtree(pgeo)
tr = Transformer.from_crs(4326, 25832, always_xy=True)

def hs_of(ags):
    z = K['gem'].get(ags) or {}
    return z['hs'][0] if z.get('hs') else None

assign = {}
for gi, g in enumerate(G):
    p = g.representative_point()
    x, y = tr.transform(p.x, p.y)
    q = shapely.Point(x / 1000, y / 1000)
    hit = [i for i in tree.query(q, predicate='within')]
    if not hit:
        hit = [int(tree.nearest(q))]
    m = hs_of(pags[hit[0]])
    if m: assign[gi] = m

# Lücken: häufigster HS-Netzbetreiber der Nachbargemeinden (mehrere Durchläufe)
gtree = STRtree(G)
for _ in range(6):
    miss = [gi for gi in range(len(G)) if gi not in assign]
    if not miss: break
    for gi in miss:
        c = Counter(assign[j] for j in gtree.query(G[gi].buffer(0.001), predicate='intersects') if j in assign)
        if c: assign[gi] = c.most_common(1)[0][0]
print('Gemeinden mit HS-Netzbetreiber:', len(assign), 'von', len(G))

# MaStR-Nr. -> Netzbetreiber im Atlas
Z = {r['mastr_nr']: r['name_atlas'] for r in csv.DictReader(open(H + '/geo/bkz_paul_zuordnung.csv', encoding='utf-8'), delimiter=';') if r['name_atlas']}
def atlas_name(m):
    n = Z.get(m)
    if n:
        try: return META[key(n)][0]
        except Exception: return None
    return None
pname = lambda m: re.sub(r'\s*＆\s*', ' & ', (K['vnb'].get(m) or {}).get('name') or m)

groups = defaultdict(list); stats = defaultdict(lambda: [0, 0, set()])
for gi, m in assign.items():
    groups[m].append(G[gi]); st = stats[m]; st[0] += 1
    st[1] += int(d.EWZ[gi]) if d.EWZ[gi] == d.EWZ[gi] else 0
    if isinstance(d.LAN[gi], str): st[2].add(d.LAN[gi])

def rnd(geom, nd=4):
    mm = mapping(geom)
    def r(c):
        if isinstance(c[0], (float, int)): return [round(c[0], nd), round(c[1], nd)]
        return [r(e) for e in c]
    return {'type': mm['type'], 'coordinates': r(mm['coordinates'])}

keys = list(groups)
dis = [unary_union(groups[m]) for m in keys]
try:
    simp = list(shapely.coverage_simplify(dis, 0.003))
except Exception as e:
    print('coverage_simplify fehlgeschlagen:', e); simp = [g.simplify(0.003, preserve_topology=True) for g in dis]
_t = STRtree(simp); col = {}
for i in sorted(range(len(keys)), key=lambda i: -simp[i].area):
    if simp[i].is_empty: col[i] = 0; continue
    used = {col[j] for j in _t.query(simp[i].buffer(0.002), predicate='intersects') if j in col and j != i}
    col[i] = next(c for c in range(20) if c not in used) % 8
feats = []
for i, (m, u) in enumerate(zip(keys, simp)):
    if u.is_empty: continue
    g, e, l = stats[m]
    feats.append({'type': 'Feature', 'properties': {'id': m, 'v': pname(m), 'n': atlas_name(m), 'g': g, 'e': e, 'l': sorted(l), 'c': col[i], 'hs': 1}, 'geometry': rnd(u)})
json.dump({'type': 'FeatureCollection', 'features': feats}, open(H + '/geo/netzgebiete_hs.geojson', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
with open(H + '/../data/gemeinde_vnb_hs.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Gemeinde', 'Kreis', 'Land', 'HS_Netzbetreiber_MaStR', 'HS_Netzbetreiber', 'im_Atlas_als'])
    for gi in range(len(G)):
        m = assign.get(gi, '')
        w.writerow([d.GEM[gi], d.KRS[gi], d.LAN[gi], m, pname(m) if m else '', atlas_name(m) or '' if m else ''])
ew = sum(s[1] for s in stats.values()); ewa = sum(stats[m][1] for m in keys if atlas_name(m))
print(len(feats), 'HS-Netzgebiete,', sum(1 for f in feats if f['properties']['n']), 'davon im Atlas;',
      f'Einwohneranteil im Atlas {ewa / ew:.1%};', os.path.getsize(H + '/geo/netzgebiete_hs.geojson') // 1024, 'KB')
