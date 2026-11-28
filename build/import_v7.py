# Import v7 (28/11/2026) : variantes avec photo, nouveaux produits, Boudoir réorganisé.
# Entrées : build/data/scrape.json (relevé AliExpress), build/data/ocr.json (texte détecté sur les photos)
# Sorties : build/products.json et build/boudoir.json (désormais sources de vérité).
import json, os, re, unicodedata

D = os.path.dirname(__file__)
CDN = 'https://ae-pic-a1.aliexpress-media.com/kf/'
scrape = {x['id']: x for x in json.load(open(os.path.join(D, 'data', 'scrape.json')))}
ocr = json.load(open(os.path.join(D, 'data', 'ocr.json')))
old_p = json.load(open(os.path.join(D, 'products.json')))
old_b = json.load(open(os.path.join(D, 'boudoir.json')))
EXCL = json.load(open(os.path.join(D, 'data', 'exclusions.json')))

# ---------- texte sur photo ----------
def has_text(k):
    if k in EXCL['imgs']: return True
    w = ocr.get(k)
    if w is None: return False
    if w == ['ERR']: return False
    words = []
    for s in w:
        t, c = s.rsplit(':', 1); c = int(c)
        words.append((t, c))
    strong = [t for t, c in words if c >= 75 and len(re.sub(r'[^A-Za-z]', '', t)) >= 3]
    mid = [t for t, c in words if c >= 65 and len(re.sub(r'[^A-Za-z0-9]', '', t)) >= 2]
    return bool(strong) or len(mid) >= 3

def key(u): return u.split('/kf/')[-1]
def url(k): return CDN + k

# ---------- couleurs ----------
CT = [
 (r'wine ?red|vin rouge|claret|winered|burgund|bourgogne|bordeaux|vin\b|wine', 'Bordeaux'), (r'rose ?red|rouge rose', 'Framboise'),
 (r'hot ?pink|fuchsia|rose vif', 'Fuchsia'), (r'light ?pink|rose clair|rose pâle|baby pink', 'Rose pâle'), (r'pink|rose|lotus', 'Rose'),
 (r'red|rouge', 'Rouge'), (r'black|noir|\bbk\b|hei', 'Noir'), (r'white|blanc|\bwh\b|bai', 'Blanc'), (r'ivory|ivoire|cream|crème', 'Ivoire'),
 (r'champagne', 'Champagne'), (r'apricot|abricot', 'Abricot'), (r'nude|skin|peau|chair|nu\b', 'Nude'), (r'beige', 'Beige'),
 (r'khaki|kaki', 'Kaki'), (r'coffee|café|caf[eé]|mocha|moka|chocolat|chocolate', 'Café'), (r'brown|marron|brun', 'Brun'),
 (r'lavender|lavande|lilac|lilas', 'Lavande'), (r'purple|violet|mauve|zi\b|shenzi|qianzi', 'Violet'), (r'navy|marine|deep blue|dark blue|bleu fonc|bleu nuit|ink blue|bleu encre', 'Bleu nuit'),
 (r'sky ?blue|light ?blue|bleu ciel|bleu clair|lake blue', 'Bleu ciel'), (r'royal ?blue|bleu roi', 'Bleu roi'), (r'blue|bleu|\blan\b', 'Bleu'),
 (r'dark green|deep green|vert fonc|vert profond|emerald|émeraude|hunter', 'Vert émeraude'), (r'green|vert|sage|olive', 'Vert'),
 (r'yellow|jaune|gold|or\b|doré', 'Doré'), (r'orange|corail|coral', 'Corail'), (r'turquoise|teal|cyan|aqua', 'Turquoise'), (r'mint|menthe', 'Vert menthe'), (r'peach|pêche', 'Pêche'), (r'gr[ae]y|gris|silver|argent', 'Gris'),
]
def color_name(raw):
    s = raw.lower()
    s = re.sub(r'^[\w]*\d[\w]*[-_ ]+', '', s)   # codes « 235-green-3 », « J0149-White »
    s = re.sub(r'[-_]', ' ', s)
    for pat, fr in CT:
        if re.search(pat, s): return fr
    return None

def colors_of(d):
    for p in d.get('props', []):
        if re.search(r'couleur|color|colour', p['t'], re.I):
            out, seen, n = [], {}, 0
            for alt, k in p['v']:
                nm = color_name(alt)
                n += 1
                if not nm: nm = f'Modèle {n}'
                if nm in seen:
                    seen[nm] += 1; nm = f'{nm} {seen[nm]}'
                else: seen[nm] = 1
                im = url(k) if k and not has_text(k) else ''
                out.append({'n': nm, 'img': im})
            return out
    return []

# ---------- tailles ----------
def norm_size(s):
    s = s.replace("L'", 'L').replace('’', '').strip()
    s = re.sub(r'\s*\(US[^)]*\)', '', s)
    s = re.sub(r'(\d{2,3}) (?:ampères|heures|jours|degrés Celsius|degrés Fahrenheit|°C|°F|milliards|euros|e siècle)', lambda m: m.group(1) + {'ampères':'A','heures':'H','jours':'D','degrés Celsius':'C','degrés Fahrenheit':'F','°C':'C','°F':'F','milliards':'B','euros':'E','e siècle':'E'}[m.group(0)[len(m.group(1))+1:]], s)
    s = re.sub(r'\s*\((?:FR|EU)\s*([^)]*)\)', r' (\1)', s)
    s = re.sub(r'^(\d)XL', lambda m: 'XL' if m.group(1) == '1' else m.group(1) + 'XL', s)
    if re.match(r'one ?size|free ?size|taille unique', s, re.I): s = 'Taille unique'
    return s.strip()
def sizes_of(d):
    out = []
    for p in d.get('props', []):
        if re.search(r'couleur|color|colour|pièces|pieces|ship|expédi|envoi', p['t'], re.I): continue
        if re.search(r'taille|size|tasse|cup|band|bande', p['t'], re.I):
            vals = [norm_size(v[0]) for v in p['v'] if v[0]]
            vals = [v for v in vals if v and len(v) <= 22]
            if len(vals) > len(out) or (out == ['Taille unique']): out = vals
    seen = []; [seen.append(v) for v in out if v not in seen]
    O = ['XXS', 'XS', 'S', 'M', 'L', 'XL', 'XXL', '2XL', 'XXXL', '3XL', '4XL', '5XL']
    if seen and all(v.split(' ')[0] in O for v in seen): seen.sort(key=lambda v: O.index(v.split(' ')[0]))
    return seen[:24]

def gallery(d, first=None):
    ks = [k for k in d.get('imgs', [])[:6] if not has_text(k)]
    if first and key(first) in ks: ks.remove(key(first)); ks.insert(0, key(first))
    return [url(k) for k in ks]

def cost_of(d):
    sh = d.get('ship', '0')
    if sh == 'X': return None
    return round((d.get('price') or 0) + float(str(sh).replace(',', '.') or 0), 2)

def sid(p): return p['supplier_url'].split('/')[-1].split('.')[0]

# ---------- produits existants : variantes + photos sans texte ----------
MOVE = {  # Boudoir -> boutique (pièces non érotiques)
 'Parure Dentelle Ultra-fine': 'Ensembles', 'Parure Satin Café': 'Ensembles', 'Parure Mariée Brodée': 'Ensembles', 'Parure Roses Brodées': 'Ensembles',
 'Nuisette Satin Rouge': 'Nuisettes', 'Nuisette Satin Ivoire': 'Nuisettes', 'Pyjashort Satin Dentelle Noire': 'Pyjamas', 'Ensemble Nuit Kimono 4 pièces': 'Kimonos',
}
REMAP_B = {'Parures': 'Transparences', 'Nuits': 'Nuits'}
report = {'moved': [], 'text_dropped': 0, 'removed': []}

def refresh(p):
    d = scrape.get(sid(p))
    if not d: return p
    cols = colors_of(d)
    if cols: p['colors'] = cols
    else: p['colors'] = [{'n': c, 'img': ''} if isinstance(c, str) else c for c in p.get('colors', [])]
    before = list(p['images'])
    imgs = [u for u in p['images'] if not has_text(key(u))]
    for u in gallery(d):
        if u not in imgs and len(imgs) < 5: imgs.append(u)
    report['text_dropped'] += sum(1 for u in before if has_text(key(u)))
    p['images'] = imgs[:6]
    return p

shop, boud = [], []
for p in old_p:
    p = refresh(p)
    if p['images']: shop.append(p)
    else: report['removed'].append(p['name'])
for p in old_b:
    p = refresh(p)
    if not p['images']: report['removed'].append(p['name']); continue
    if p['name'] in MOVE:
        p = {k: v for k, v in p.items() if k not in ('boudoir', 'sub')}
        p['cat'] = MOVE[p['name']]; p['slug'] = p['slug'].replace('boudoir-', '', 1)
        shop.append(p); report['moved'].append(p['name'])
    else:
        p['sub'] = REMAP_B.get(p['sub'], p['sub']); boud.append(p)

# ---------- nouveaux produits ----------
FEAT = [  # (motif titre, libellé nom, détail)
 (r'cils|eyelash', 'à Cils', 'Dentelle à cils'), (r'brod|embroider', 'Brodé', 'Broderies fines'), (r'florale|fleur|floral', 'Florale', 'Motif floral'),
 (r'satin|soie|silk', 'Satin', 'Satin fluide'), (r'transparent|voile|mesh|maille|tulle|pure', 'Transparent', 'Transparences'),
 (r'jarret', '& Jarretelles', 'Jarretelles amovibles'), (r'baleine|désossé|boned', 'à Baleines', 'Baleines de maintien'),
 (r'push', 'Push-up', 'Effet push-up'), (r'armature', '', 'Armatures'), (r'nœud|noeud|bow', 'Nœud', 'Petit nœud satiné'),
 (r'festonn|scallop', 'Festonné', 'Bord festonné'), (r'dos nu|backless', 'Dos Nu', 'Dos nu'), (r'manches longues|long sleeve', 'Manches Longues', 'Manches longues'),
 (r'volant|ruffle', 'à Volants', 'Volants'), (r'taille haute|high waist', 'Taille Haute', 'Taille haute'), (r'string|thong|tanga', '', 'String assorti'),
 (r'dentelle|lace', 'Dentelle', 'Dentelle'),
]
NOUN = {'Ensembles': 'Ensemble', 'Soutiens-gorge': 'Soutien-gorge', 'Bodies': 'Body', 'Nuisettes': 'Nuisette', 'Kimonos': 'Kimono', 'Pyjamas': 'Pyjashort', 'Culottes': 'Culotte',
        'Jarretelles': 'Parure', 'Corsets': 'Corset', 'Transparences': 'Parure', 'Nuits': 'Nuisette', 'Accessoires': 'Bas', 'B:Bodies': 'Body'}
DESC = {
 'Ensembles': "Un soutien-gorge et sa culotte assortie, {f}. Une parure pensée pour se sentir belle chaque jour.",
 'Soutiens-gorge': "Un soutien-gorge {f}, qui allie maintien et légèreté sous les vêtements.",
 'Bodies': "Un body {f}, à porter en lingerie ou en haut, sous une veste ou avec un jean taille haute.",
 'Nuisettes': "Une nuisette {f}, douce sur la peau et flatteuse pour la silhouette.",
 'Kimonos': "Un kimono {f}, ceinturé à la taille : le geste élégant du matin comme du soir.",
 'Pyjamas': "Un pyjashort {f}, léger et confortable pour les nuits douces.",
 'Culottes': "Une culotte {f}, douce et respirante, qui ne marque pas sous les vêtements.",
 'Jarretelles': "Une parure complète avec porte-jarretelles, {f}. La pièce de séduction par excellence.",
 'Corsets': "Un corset {f}, qui sculpte la taille et dessine la silhouette.",
 'Transparences': "Une parure {f}, tout en transparence : la séduction dans ce qu'elle a de plus délicat.",
 'Nuits': "Une nuisette {f}, à porter sur la peau pour les soirs qui ne regardent que vous.",
 'Accessoires': "Des bas ou un porte-jarretelles {f}, pour compléter une parure de séduction.",
 'B:Bodies': "Un body {f}, qui épouse chaque courbe et se dévoile en transparence.",
}
def feats(t):
    t = t.lower(); out = []
    for pat, lab, det in FEAT:
        if re.search(pat, t): out.append((lab, det))
    return out

def slugify(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')

taken = {p['name'] for p in shop + boud}
slugs = {p['slug'] for p in shop + boud}
new_s = new_b = 0
for d in scrape.values():
    if not d.get('cat') or d['id'] in EXCL['ids']: continue
    cost = cost_of(d)
    if not cost or cost < 2:
        report['removed'].append('nouveau ' + d['id'] + ' (livraison impossible)'); continue
    imgs = gallery(d)
    if len(imgs) < 2: report['removed'].append('nouveau ' + d['id'] + ' (photos avec texte)'); continue
    boudoir = d['boud']; cat = d['cat']
    dk = 'B:Bodies' if boudoir and cat == 'Bodies' else cat
    fs = feats(d['t']); cols = colors_of(d)
    if cat == 'Accessoires': noun = 'Porte-jarretelles' if re.search(r'porte|ceinture|garter belt', d['t'], re.I) else 'Bas'
    elif cat == 'Nuits' and re.search(r'robe|dress', d['t'], re.I): noun = 'Robe'
    elif cat == 'Nuits' and re.search(r'peignoir|robe de chambre|kimono|cardigan', d['t'], re.I): noun = 'Déshabillé'
    elif cat == 'Corsets' and re.search(r'guêpière|bustier', d['t'], re.I): noun = 'Guêpière'
    elif cat == 'Culottes' and re.search(r'string|tanga|thong', d['t'], re.I): noun = 'String'
    else: noun = NOUN.get(dk, 'Pièce')
    fem = noun in ('Parure', 'Nuisette', 'Robe', 'Culotte', 'Guêpière')
    G = {'Transparent': 'Transparente', 'Brodé': 'Brodée', 'Festonné': 'Festonnée', 'Noir': 'Noire', 'Blanc': 'Blanche', 'Brun': 'Brune', 'Violet': 'Violette'}
    def ag(w): return ' '.join(G.get(x, x) if fem else ('Floral' if x == 'Florale' else x) for x in w.split())
    lab = [l for l, _ in fs if l and l not in ('& Jarretelles',) or (l == '& Jarretelles' and cat == 'Jarretelles')]
    lab = [l for l in lab if l][:2]
    if 'Dentelle' in lab and len(lab) == 2: lab.remove('Dentelle')
    main_col = cols[0]['n'] if cols and not cols[0]['n'].startswith('Modèle') else ''
    name = ag(' '.join([noun] + lab[:2] + ([main_col] if main_col else []))).replace('  ', ' ')
    base = name
    for extra in ['', ' Minuit', ' Velours', ' Opéra', ' Soirée', ' Secret', ' Ivresse', ' Étoile', ' Aube', ' Satin', ' Désir', ' Lune']:
        if base + extra not in taken: name = base + extra; break
    taken.add(name)
    t = d['t'].lower()
    mat = 'en dentelle à cils' if re.search(r'cils|eyelash', t) else 'en satin' if re.search(r'satin|soie|silk', t) else 'en tulle transparent' if re.search(r'tulle|mesh|maille|voile', t) and not re.search(r'dentelle|lace', t) else 'en dentelle'
    EX = [(r'brod|embroider', 'rehaussé de broderies fines'), (r'jarret', 'avec jarretelles amovibles'), (r'push', 'à effet push-up'), (r'baleine|désossé|boned', 'à baleines'),
          (r'festonn|scallop', 'au bord festonné'), (r'dos nu|backless', 'dos nu'), (r'volant|ruffle', 'à volants'), (r'manches longues|long sleeve', 'à manches longues'),
          (r'nœud|noeud|bow', "orné d'un petit nœud"), (r'transparent|pure|see.?through', 'aux transparences délicates'), (r'string|thong|tanga', 'avec string assorti')]
    ex = [txt for pat, txt in EX if re.search(pat, t)][:2]
    if fem: ex = [x.replace('rehaussé', 'rehaussée').replace('orné ', 'ornée ') for x in ex]
    f = mat + (', ' + ' et '.join(ex) if ex else '')
    desc = DESC[dk].format(f=f)
    details = [det for _, det in fs][:3] or ['Dentelle']
    if len(cols) > 3: details.append(f'{len(cols)} coloris')
    slug = ('boudoir-' if boudoir else '') + slugify(name)
    while slug in slugs: slug += '-2'
    slugs.add(slug)
    p = dict(slug=slug, name=name, cat=('Le Boudoir' if boudoir else cat), cost=cost, images=imgs, colors=cols, sizes=sizes_of(d),
             desc=desc, details=details[:4], supplier_url=f"https://fr.aliexpress.com/item/{d['id']}.html")
    if boudoir: p.update(sub=cat if cat != 'Bodies' else 'Bodies', boudoir=True); boud.append(p); new_b += 1
    else: shop.append(p); new_s += 1

json.dump(shop, open(os.path.join(D, 'products.json'), 'w'), ensure_ascii=False, indent=1)
json.dump(boud, open(os.path.join(D, 'boudoir.json'), 'w'), ensure_ascii=False, indent=1)
from collections import Counter
print('boutique', len(shop), Counter(p['cat'] for p in shop))
print('boudoir', len(boud), Counter(p['sub'] for p in boud))
print('nouveaux', new_s, new_b, '| déplacés', report['moved'], '| photos à texte retirées', report['text_dropped'])
print('retirés', report['removed'])
