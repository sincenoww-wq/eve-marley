# -*- coding: utf-8 -*-
"""Génère le site statique Eve Marly dans ../src (publié par Cloudflare).
Tri des produits : build/curation.py. Fournisseurs, prix et tailles : build/products.json et build/boudoir.json."""
import os, re, json, html, math, shutil, datetime, hashlib
from articles import ARTICLES
import journal_lire
ARTICLES = journal_lire.lire() + [dict(a) for a in ARTICLES]
import curation as C

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', 'src')
SITE, BRAND, EMAIL = 'https://evemarly.com', 'Eve Marly', 'contact@evemarly.com'
TODAY = datetime.date(2026, 12, 29).isoformat()
COEF = 2.5
load = lambda n: json.load(open(os.path.join(HERE, n), encoding='utf-8'))
BRUT = load('products.json') + load('boudoir.json')
SHOP, BOUDOIR = C.appliquer(BRUT)
# Un rayon ou un salon sans pièce n'apparaît nulle part sur le site
RAYONS_VIDES = [r for r in C.RAYONS if not any(p['cat'] == r[0] and not p['masque'] for p in SHOP)]
C.RAYONS = [r for r in C.RAYONS if r not in RAYONS_VIDES]
C.SALONS = [x for x in C.SALONS if any(p['sub'] == x[0] for p in BOUDOIR)]
ver = lambda p: hashlib.md5(open(os.path.join(ROOT, p), 'rb').read()).hexdigest()[:8]
CSS_V, JS_V = ver('assets/site.css'), ver('assets/site.js')
FRAMES = len([f for f in os.listdir(os.path.join(ROOT, 'film', 'd')) if f.endswith('.webp')])
INDEXNOW = '3589872e641029d91d81f989b5441d3d'  # clé publique IndexNow (Bing, Yandex…), déposée à la racine du site
SOCIAL = []  # ex. ('Instagram', 'https://www.instagram.com/…') : affiché dans le pied de page dès qu'une adresse existe
CATS = ['Guides', 'Entretien', 'Matières', 'Savoir-faire', 'Style', 'Cadeaux', 'Féminité']
RAYON = {r[0]: r for r in C.RAYONS}
SALON = dict(C.SALONS)

def e(s): return html.escape(str(s), quote=True)
def anchor(s): return re.sub(r'[^a-z0-9]+', '-', s.lower().replace('é', 'e').replace('è', 'e')).strip('-')
def euros(v): return f"{v:.2f}".replace('.', ',') + ' €'
def sell_price(cost):
    """Prix de vente = coût (produit + livraison) × 2,5, arrondi à x,90 €."""
    return max(9.9, math.ceil(cost * COEF) - 0.10)
def T(u, n):
    """Version allégée d'une photo fournisseur (n × n pixels au plus)."""
    if 'aliexpress-media.com' not in u: return u
    return f"{u}_{n}x{n}.{'png' if u.lower().endswith('.png') else 'jpg'}"
def write(path, content):
    if path.endswith('.html'): content = re.sub(r' ([:?!;»])(?=[\s<])', '\u00a0\\1', content).replace('« ', '«\u00a0')
    full = os.path.join(ROOT, path); os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, 'w', encoding='utf-8') as f: f.write(content)

# ---------- Couleurs ----------
FAMILLES = [('noir', 'Noir', '#17130f', ['Noir']), ('blanc', 'Blanc', '#ffffff', ['Blanc', 'Ivoire', 'Crème']), ('jaune', 'Jaune', '#ecd07a', ['Jaune', 'Jaune pâle']), ('nude', 'Nude', '#dcb898', ['Beige', 'Nude', 'Champagne', 'Doré', 'Abricot']),
    ('rose', 'Rose', '#ee9db4', ['Rose', 'Rose pâle', 'Fuchsia', 'Corail']), ('rouge', 'Rouge', '#c8102e', ['Rouge', 'Framboise']), ('bordeaux', 'Bordeaux', '#6d1029', ['Bordeaux']),
    ('violet', 'Violet', '#8a6bb0', ['Violet', 'Lavande']), ('bleu', 'Bleu', '#3b62a0', ['Bleu', 'Bleu ciel', 'Bleu nuit', 'Bleu roi', 'Bleu gris']), ('vert', 'Vert', '#1f5c48', ['Vert', 'Vert émeraude', 'Kaki', 'Turquoise']),
    ('brun', 'Brun', '#5d3524', ['Brun', 'Café']), ('gris', 'Gris', '#94949c', ['Gris', 'Gris perle'])]
FAM = {n: k for k, _, _, ns in FAMILLES for n in ns}
def coloris(p):
    out = {}
    for c in p.get('colors', []):
        n, im = (c, '') if isinstance(c, str) else (c['n'], c.get('img', ''))
        k = FAM.get(re.sub(r' (\d+|à .+)$', '', n))
        if k and k not in out: out[k] = T(im, 640) if im else ''
    return out

# ---------- Gabarit ----------
LOGO = f'<a class="logo" href="/" aria-label="{BRAND}, accueil"><i class="mono" aria-hidden="true"></i><i class="nom" aria-hidden="true"></i></a>'
COEUR = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20.3C6.200 16.300 3 12.900 3 9.200 3 6.500 5.100 4.500 7.600 4.500c1.800 0 3.500 1 4.400 2.700.9-1.700 2.600-2.700 4.400-2.700C18.900 4.500 21 6.500 21 9.200c0 3.700-3.200 7.100-9 11.100z"/></svg>'

def head(title, desc, path, img='/img/og.jpg', kind='website', extra_ld=None, preload='', theme='#fbf7f5'):
    url = SITE + path; img_abs = img if img.startswith(('http', '%%')) else SITE + img
    ld = [{"@context": "https://schema.org", "@type": "Organization", "name": BRAND, "url": SITE + "/", "logo": SITE + "/apple-touch-icon.png", "email": EMAIL}] + (extra_ld or [])
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
<meta name="google-site-verification" content="qWZE3GHdAHDHPminFPcayDVQSXEnA8XzDg6QANerptc">
<meta name="theme-color" content="{theme}">
<meta property="og:type" content="{kind}">
<meta property="og:site_name" content="{BRAND}">
<meta property="og:locale" content="fr_FR">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{e(img_abs)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon-64.png" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" href="/fonts/bodoni-moda.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preconnect" href="https://ae-pic-a1.aliexpress-media.com">
{preload}<link rel="stylesheet" href="/assets/site.css?v={CSS_V}">
<script type="application/ld+json">{json.dumps(ld if len(ld) > 1 else ld[0], ensure_ascii=False)}</script>
</head>
"""

def nav(cur=''):
    c = lambda k: ' aria-current="page"' if k == cur else ''
    ray = ''.join(f'<li><a href="/boutique/{r[2]}/">{e(r[1])}</a></li>' for r in C.RAYONS)
    sal = ''.join(f'<li><a href="/boudoir/#{anchor(k)}">{e(n)}</a></li>' for k, n in C.SALONS)
    return f"""<a class="skip" href="#contenu">Aller au contenu</a>
<header class="nav">
  <nav class="nav-l" aria-label="Collections"><ul>
    <li class="has"><a href="/boutique/"{c('boutique')}>La boutique</a><div class="sous"><ul>{ray}</ul></div></li>
    <li><a href="/boudoir/"{c('boudoir')}>Le Boudoir</a></li>
  </ul></nav>
  <button class="burger" type="button" aria-label="Ouvrir le menu" aria-expanded="false" aria-controls="menu"><span></span><span></span></button>
  {LOGO}
  <div class="nav-r"><nav class="nav-l" aria-label="Conseils"><ul>
    <li><a href="/guide-des-tailles/"{c('tailles')}>Ma taille</a></li>
    <li><a href="/journal/"{c('journal')}>Le Journal</a></li>
  </ul></nav>
  <button class="envies-b" type="button" aria-haspopup="dialog">{COEUR}<b class="n" hidden>0</b></button></div>
</header>
<div class="menu" id="menu" hidden>
  <nav aria-label="Menu">
    <div class="m-jour"><a class="m-t" href="/boutique/">La boutique</a><ul>{ray}</ul></div>
    <div class="m-nuit"><a class="m-t" href="/boudoir/">Le Boudoir</a><ul>{sal}</ul></div>
    <ul class="m-bas"><li><a href="/guide-des-tailles/">Ma taille</a></li><li><a href="/journal/">Journal</a></li><li><a href="/#liste">Liste d’attente</a></li></ul>
  </nav>
</div>
<dialog class="envies" aria-labelledby="env-t"><div class="env-h"><h2 id="env-t">Mes envies</h2><button type="button" class="x" aria-label="Fermer">×</button></div>
  <ul class="env-l"></ul>
  <p class="env-v">Rien pour l’instant. Touchez le cœur d’une pièce pour la retrouver ici.</p>
</dialog>
"""

def waitlist():
    return """<section class="liste" id="liste" aria-labelledby="liste-t">
  <h2 id="liste-t">Prévenez-moi à l’ouverture</h2>
  <div><p>Le paiement en ligne arrive. Laissez votre e-mail : vous serez la première informée, avec les offres de lancement.</p>
  <form class="wl" novalidate>
    <label class="sr" for="wl-e">Adresse e-mail</label>
    <input id="wl-e" type="email" name="email" placeholder="Votre adresse e-mail" autocomplete="email" required>
    <button type="submit">M’inscrire</button>
  </form>
  <p class="msg" role="status"></p>
  <p class="petit">Un e-mail de temps en temps, désinscription en un clic. <a href="/confidentialite/">Vos données</a></p></div>
</section>
"""

def footer():
    soc = ''.join(f'<li><a href="{h}" rel="noopener">{n}</a></li>' for n, h in SOCIAL)
    pay = ''.join(f'<li>{p}</li>' for p in ['CB', 'Visa', 'Mastercard', 'American Express', 'Apple Pay', 'Google Pay'])
    ray = ''.join(f'<li><a href="/boutique/{r[2]}/">{e(r[1])}</a></li>' for r in C.RAYONS)
    sal = ''.join(f'<li><a href="/boudoir/#{anchor(k)}">{e(n)}</a></li>' for k, n in C.SALONS)
    return f"""<footer class="pied"><i class="dentelle bas" aria-hidden="true"></i>
  <div class="p-in">
    <div class="p-nom"><i aria-hidden="true"></i><span class="sr">{BRAND}</span></div>
    <div class="p-cols">
      <div><h3>La boutique</h3><ul>{ray}</ul></div>
      <div><h3>Le Boudoir</h3><ul>{sal}</ul></div>
      <div><h3>Conseils</h3><ul><li><a href="/guide-des-tailles/">Trouver ma taille</a></li><li><a href="/journal/laver-lingerie-en-dentelle/">Laver la dentelle</a></li><li><a href="/journal/entretenir-lingerie-en-soie/">Entretenir le satin</a></li><li><a href="/journal/offrir-de-la-lingerie-guide-cadeau/">Offrir de la lingerie</a></li><li><a href="/journal/">Tout le Journal</a></li></ul></div>
      <div><h3>Aide</h3><ul><li><a href="mailto:{EMAIL}">{EMAIL}</a></li>{soc}<li><a href="/cgv/">Conditions de vente</a></li><li><a href="/mentions-legales/">Mentions légales</a></li><li><a href="/confidentialite/">Confidentialité</a></li></ul></div>
    </div>
    <div class="p-conf"><ul class="secure"><li>Paiement sécurisé</li><li>Connexion chiffrée HTTPS</li><li>Colis discret</li><li>Échange de taille</li></ul><ul class="pay" aria-label="Moyens de paiement">{pay}</ul></div>
    <div class="p-fin"><span>© 2026 {BRAND}. Tous droits réservés.</span><span>Créé par <a href="https://www.iaiser.fr/" title="iAiser, création de sites web et IA">iAiser</a> ©</span></div>
  </div>
</footer>
<script src="/assets/site.js?v={JS_V}" defer></script>
</body>
</html>
"""

# ---------- Cartes produit ----------
def forme(p):
    return 'haut' if p['cat'] in ('Nuisettes', 'Kimonos', 'Pyjamas', 'Pyjamas coton') or p.get('sub') in ('Jarretelles', 'Corsets', 'Bodies', 'Nuits') and p['cat'] == 'Le Boudoir' else 'carre'

def card(p, eager=False):
    pr, im, co = sell_price(p['cost']), T(p['images'][0], 640), coloris(p)
    st = f' style="--z:{p["zoom"]};--o:{p.get("orig", "50% 50%")}"' if p.get('zoom') else ''
    dots = ''.join(f'<i style="--c:{h}" title="{n}"></i>' for k, n, h, _ in FAMILLES if k in co) if len(co) > 1 else ''
    autre = next((u for u in p['images'][1:] if u != p['images'][0]), None)
    b2 = f'<img class="b" data-src="{e(T(autre, 640))}" alt="" decoding="async" referrerpolicy="no-referrer">' if autre else ''
    return f"""<article class="pc {forme(p)}{' contain' if p.get('fit') == 'contain' else ''}" data-slug="{p['slug']}" data-cat="{e(p['cat'])}" data-sub="{e(p.get('sub', ''))}" data-prix="{pr:.2f}" data-co="{e(json.dumps(co, separators=(',', ':')))}"{' data-m hidden' if p.get('masque') else ''}>
  <a href="/produit/{p['slug']}/"><span class="ph"{st}><img src="{e(im)}" alt="" {'fetchpriority="high"' if eager else 'loading="lazy"'} decoding="async" referrerpolicy="no-referrer">{b2}</span>
  <span class="t"><b>{e(p['name'])}</b><span class="prix">{euros(pr)}</span></span></a>
  <span class="dots" aria-hidden="true">{dots}</span>
  <button type="button" class="coeur" aria-pressed="false" aria-label="Garder {e(p['name'])} dans mes envies" data-slug="{p['slug']}" data-name="{e(p['name'])}" data-price="{euros(pr)}" data-img="{e(im)}">{COEUR}</button>
</article>"""

def outils(pool, tri=True):
    fam = set(k for p in pool if not p.get('masque') for k in coloris(p))
    sw = ''.join(f'<button type="button" data-c="{k}" aria-pressed="false" style="--c:{h}"><i></i><span>{n}</span></button>' for k, n, h, _ in FAMILLES if k in fam)
    t = '<label class="tri">Trier <select><option value="">Notre sélection</option><option value="up">Prix croissant</option><option value="down">Prix décroissant</option></select></label>' if tri else ''
    return f'<div class="outils"><div class="couleurs" role="group" aria-label="Voir les pièces dans une couleur">{sw}</div>{t}<p class="res" role="status"></p></div>'

def rail(cur):
    a = f'<a href="/boutique/"{" aria-current=page" if cur == "" else ""}>Tout</a>'
    a += ''.join(f'<a href="/boutique/{r[2]}/"{" aria-current=page" if cur == r[0] else ""}>{e(r[1])}</a>' for r in C.RAYONS)
    return f'<nav class="rail" aria-label="Rayons">{a}</nav>'

def itemlist(ps):
    return {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{SITE}/produit/{p['slug']}/", "name": p['name']} for i, p in enumerate(ps)]}
def fil(*l):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(l)]}

def shop():
    vis = [p for p in SHOP if not p['masque']]
    secs = ''
    for k, titre, slug, phrase in C.RAYONS:
        ps = [p for p in SHOP if p['cat'] == k]
        secs += f"""<section class="rayon" id="{slug}" data-rayon="{e(k)}" aria-labelledby="r-{slug}">
  <header><h2 id="r-{slug}"><a href="/boutique/{slug}/">{e(titre)}</a></h2><p>{phrase}</p></header>
  <div class="grille">{''.join(card(p) for p in ps)}</div>
</section>"""
    body = f"""<body class="p-shop haut">
{nav('boutique')}
<main id="contenu">
  <header class="tete"><canvas aria-hidden="true"></canvas><h1>La boutique</h1><p>La lingerie de tous les jours, le satin du soir et de quoi bien dormir. Les transparences et les jarretelles vous attendent au <a href="/boudoir/">Boudoir</a>.</p></header>
  <div class="barre">{rail('')}{outils(SHOP, False)}</div>
  {secs}
  <p class="vide" hidden>Aucune pièce de la boutique n’existe dans cette couleur.</p>
</main>
"""
    write('boutique/index.html', head(f'Boutique : ensembles, nuisettes et tenues de nuit | {BRAND}', 'La boutique Eve Marly, rayon par rayon : ensembles en dentelle et en satin, nuisettes, kimonos, pyjamas en satin, en coton et en velours. Livraison offerte.', '/boutique/', extra_ld=[itemlist(vis)]) + body + footer())
    for k, titre, slug, phrase in C.RAYONS:
        ps = [p for p in SHOP if p['cat'] == k]
        body = f"""<body class="p-shop p-rayon haut">
{nav('boutique')}
<main id="contenu">
  <header class="tete"><canvas aria-hidden="true"></canvas><h1>{e(titre).replace('Soutiens-gorge', '<span>Soutiens-gorge</span>')}</h1><p>{phrase}</p></header>
  <div class="barre">{rail(k)}{outils(ps)}</div>
  <section class="rayon" data-rayon="{e(k)}" aria-label="{e(titre)}"><div class="grille">{''.join(card(p, i < 4) for i, p in enumerate(ps))}</div></section>
  <p class="vide" hidden>Aucune pièce de ce rayon n’existe dans cette couleur. <a href="/boutique/">Voir toute la boutique</a></p>
</main>
"""
        write(f'boutique/{slug}/index.html', head(f'{titre} | {BRAND}', f'{titre} {BRAND}. {phrase} Livraison offerte, suivie et discrète.', f'/boutique/{slug}/', extra_ld=[itemlist([p for p in ps if not p['masque']]), fil(('Accueil', '/'), ('Boutique', '/boutique/'), (titre, f'/boutique/{slug}/'))]) + body + footer())

AGE_GATE = """<div class="gate" id="agegate" role="dialog" aria-modal="true" aria-labelledby="ag-t">
  <canvas aria-hidden="true"></canvas>
  <div class="ag"><span class="ag-n" aria-hidden="true">18+</span><h2 id="ag-t">Derrière ce rideau, le Boudoir</h2><p>Lingerie transparente, corsets et jarretelles, portés. Cet espace est réservé aux personnes de 18 ans et plus.</p>
  <div><button class="bt plein" type="button" id="ag-yes">J’ai 18 ans ou plus, ouvrir le rideau</button><a class="bt" href="/boutique/">J’ai moins de 18 ans</a></div></div>
</div>
<script>try{if(sessionStorage.getItem('em-adulte')==='1')document.getElementById('agegate').classList.add('vite')}catch(e){}</script>"""

def boudoir():
    ray = ''.join(f'<a href="#{anchor(k)}">{e(n)}</a>' for k, n in C.SALONS)
    secs = ''.join(f"""<section class="rayon" id="{anchor(k)}" data-salon="{e(k)}" aria-labelledby="s-{anchor(k)}">
  <header><h2 id="s-{anchor(k)}">{e(n)}</h2></header>
  <div class="grille">{''.join(card(p) for p in BOUDOIR if p['sub'] == k)}</div>
</section>""" for k, n in C.SALONS)
    body = f"""<body class="nuit p-boudoir haut">
{nav('boudoir')}
{AGE_GATE}
<main id="contenu">
  <section class="alcove"><picture><source media="(max-width:760px)" srcset="/img/maison/boudoir-pied-m.webp"><img src="/img/maison/boudoir-pied.webp" alt="Une femme aux longs cheveux noirs, en pied, en ensemble de dentelle noire, porte-jarretelles, bas et long peignoir de satin ouvert" width="2200" height="1228" fetchpriority="high"></picture>
    <div><h1>Le Boudoir</h1><p>Jarretelles, corsets, tulle brodé et dentelle transparente. Ici, tout se devine et presque tout se voit.</p></div></section>
  <div class="barre"><nav class="rail" aria-label="Collections du Boudoir">{ray}</nav>{outils(BOUDOIR, False)}</div>
  {secs}
  <p class="vide" hidden>Aucune pièce du Boudoir n’existe dans cette couleur.</p>
</main>
"""
    write('boudoir/index.html', head(f'Le Boudoir : jarretelles, corsets et dentelle transparente | {BRAND}', 'Le Boudoir Eve Marly : parures à jarretelles, corsets, tulle brodé, dentelle transparente et nuisettes. Réservé aux adultes. Livraison offerte et discrète.', '/boudoir/', extra_ld=[itemlist(BOUDOIR)], theme='#22070d') + body + footer())

# ---------- Fiche produit ----------
def pdp(p, tpl=False):
    """tpl=True : modèle à trous rempli par le Worker pour les produits ajoutés dans l'administration."""
    bd = p['cat'] == 'Le Boudoir'
    path = f"/produit/{p['slug']}/"
    pr = 0 if tpl else sell_price(p['cost'])
    prix, prixn = ('%%PRICE%%', '%%PRICEN%%') if tpl else (euros(pr), f'{pr:.2f}')
    N = '%%NAME%%' if tpl else e(p['name']); D = '%%DESC%%' if tpl else e(p['desc'])
    im = p['images']; big = im[0] if tpl else T(im[0], 960)
    if tpl: thumbs, colors, sizes, details = '%%THUMBS%%', '%%COLORS%%', '%%SIZES%%', '%%DETAILS%%'
    else:
        thumbs = ''.join(f'<button type="button" class="thumb" data-src="{e(T(u, 960))}" aria-label="Photo {i+1}"><img src="{e(T(u, 220))}" alt="" loading="lazy" referrerpolicy="no-referrer"></button>' for i, u in enumerate(im))
        def chip(c):
            n, u = (c, '') if isinstance(c, str) else (c['n'], c.get('img', ''))
            n2 = re.sub(r' (\d+)$', r', version \1', n) if not n.startswith('Modèle') else n
            sw = f'<i class="sw" style="background-image:url({e(T(u, 220))})" aria-hidden="true"></i>' if u else ''
            return f'<label class="chip{" has-sw" if u else ""}"><input type="radio" name="couleur" value="{e(n)}"' + (f' data-img="{e(T(u, 960))}"' if u else '') + (' checked' if u and u == im[0] else '') + f'><span>{sw}{e(n2)}</span></label>'
        colors = '<fieldset><legend>Couleur</legend><div class="chips">' + ''.join(map(chip, p['colors'])) + '</div></fieldset>' if p.get('colors') else ''
        sizes = '<fieldset><legend>Taille <a href="/guide-des-tailles/">Trouver ma taille</a></legend><div class="chips">' + ''.join(f'<label class="chip"><input type="radio" name="taille" value="{e(t)}"><span>{e(t)}</span></label>' for t in p['sizes']) + '</div></fieldset>' if p.get('sizes') else ''
        details = '<details open><summary>Détails</summary><ul>' + ''.join(f'<li>{e(d)}</li>' for d in p['details']) + '</ul></details>' if p.get('details') else ''
    if tpl: crumb, crumbs_ld, rel_html = '<a href="/boutique/">Boutique</a> <span>/</span> %%CAT%%', [('Accueil', '/'), ('Boutique', '/boutique/')], ''
    else:
        if bd: crumb, up = f'<a href="/boudoir/">Le Boudoir</a> <span>/</span> <a href="/boudoir/#{anchor(p["sub"])}">{e(SALON[p["sub"]])}</a>', ('Le Boudoir', '/boudoir/')
        else: r = RAYON[p['cat']]; crumb, up = f'<a href="/boutique/">Boutique</a> <span>/</span> <a href="/boutique/{r[2]}/">{e(r[1])}</a>', (r[1], f'/boutique/{r[2]}/')
        crumbs_ld = [('Accueil', '/'), up, (p['name'], path)]
        fam = [x for x in (BOUDOIR if bd else SHOP) if x['cat'] == p['cat'] and x.get('sub') == p.get('sub') and (not x['masque'] or x is p)]
        i = fam.index(p); near = sorted((x for x in fam if x is not p), key=lambda x: abs(fam.index(x) - i))[:4]
        rel_html = f'<section class="rayon proches" aria-labelledby="rel-t"><header><h2 id="rel-t">Dans le même esprit</h2></header><div class="grille">{"".join(card(x) for x in near)}</div></section>' if near else ''
    ld = [{"@context": "https://schema.org", "@type": "Product", "name": '%%NAME%%' if tpl else p['name'], "image": ['%%IMG0%%'] if tpl else [u if u.startswith('http') else SITE + u for u in im], "description": '%%DESC%%' if tpl else p['desc'], "brand": {"@type": "Brand", "name": BRAND},
           "offers": {"@type": "Offer", "price": prixn, "priceCurrency": "EUR", "availability": "https://schema.org/PreOrder", "url": SITE + path}}, fil(*crumbs_ld)]
    st = f' style="--z:{p["zoom"]};--o:{p.get("orig", "50% 50%")}"' if p.get('zoom') else ''
    body = f"""<body class="p-fiche{' nuit' if bd else ''}">
{nav('boudoir' if bd else 'boutique')}
{AGE_GATE if bd else ''}
<main id="contenu">
  <p class="fil">{crumb}</p>
  <div class="fiche">
    <div class="gal"><div class="pdp-main"{st}><img src="{e(big)}" alt="{N}" fetchpriority="high" referrerpolicy="no-referrer"></div><div class="pdp-thumbs">{thumbs}</div></div>
    <div class="infos">
      <h1>{N}</h1>
      <p class="pdp-price">{prix}</p>
      <p class="pdp-desc">{D}</p>
      <form class="pdp-form" onsubmit="return false">{colors}{sizes}</form>
      <button type="button" class="bt plein coeur long" aria-pressed="false" data-slug="{p['slug']}" data-name="{N}" data-price="{prix}" data-img="{e(im[0] if tpl else T(im[0], 640))}">{COEUR}<span>Garder dans mes envies</span></button>
      <p class="note">Le paiement en ligne ouvre très bientôt. <a href="/#liste">Me prévenir à l’ouverture</a></p>
      <ul class="serv"><li>Livraison offerte et suivie, 7 à 15 jours ouvrés environ</li><li>Colis neutre, sans le nom de la marque</li><li>Échange possible si la taille ne va pas</li></ul>
      {details}
      <details><summary>Entretien</summary><p>Lavage à la main à l’eau froide, séchage à plat. Nos conseils pour <a href="/journal/laver-lingerie-en-dentelle/">la dentelle</a> et pour <a href="/journal/entretenir-lingerie-en-soie/">le satin et la soie</a>.</p></details>
    </div>
  </div>
  {rel_html}
</main>
"""
    ti = f"%%NAME%% | {BRAND}" if tpl else f"{p['name']} | {BRAND}"
    return head(ti, '%%DESC%%' if tpl else p['desc'][:155], path, img=im[0], kind='product', extra_ld=ld, theme='#22070d' if bd else '#f8f5ef') + body + footer()

def fiches():
    d = os.path.join(ROOT, 'produit'); shutil.rmtree(d, ignore_errors=True)
    for x in RAYONS_VIDES: shutil.rmtree(os.path.join(ROOT, 'boutique', x[2]), ignore_errors=True)
    for p in SHOP + BOUDOIR: write(f"produit/{p['slug']}/index.html", pdp(p))
    for old, new in [(a, b) for a, b in C.DOUBLONS.items() if any(p['slug'] == b for p in SHOP + BOUDOIR)]:
        u = f'/produit/{new}/'
        write(f'produit/{old}/index.html', f'<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>{BRAND}</title><link rel="canonical" href="{SITE}{u}"><meta http-equiv="refresh" content="0;url={u}"></head><body><p><a href="{u}">Cette pièce a changé d’adresse.</a></p></body></html>')
    h = pdp(dict(slug='%%SLUG%%', name='', cat='', cost=0, images=['%%IMG0%%'], desc=''), tpl=True)
    for k in ('THUMBS', 'COLORS', 'SIZES', 'DETAILS', 'PRICE', 'PRICEN', 'NAME', 'IMG0', 'SLUG', 'CAT', 'DESC'): assert f'%%{k}%%' in h, k
    write('assets/fiche-modele.txt', h)
    cat = [dict(slug=p['slug'], name=p['name'], cat=p['cat'], price=sell_price(p['cost']), img=p['images'][0]) for p in SHOP + BOUDOIR]
    write('assets/catalogue.json', json.dumps(dict(cats=['Porte-jarretelles'] + [r[0] for r in C.RAYONS] + ['Le Boudoir'], products=cat), ensure_ascii=False))

# ---------- Ma taille ----------
def calc():
    return """<form class="calc" onsubmit="return false" aria-label="Calculer ma taille de soutien-gorge">
  <div class="c-ch"><label for="c-d">Sous la poitrine <output id="c-do">75 cm</output></label><input id="c-d" type="range" min="63" max="102" value="75"></div>
  <div class="c-ch"><label for="c-p">Au plus fort de la poitrine <output id="c-po">90 cm</output></label><input id="c-p" type="range" min="74" max="130" value="90"></div>
  <div class="c-r" aria-live="polite"><p>Votre taille de départ</p><strong id="c-t">90B</strong><p id="c-s"></p><a class="bt" id="c-l" href="/boutique/">Voir la boutique</a></div>
</form>"""

def tailles():
    body = f"""<body class="p-taille">
{nav('tailles')}
<main id="contenu">
  <header class="tete"><h1>Trouver ma taille</h1><p>Un mètre ruban, deux mesures, et une taille de départ. L’essayage a toujours le dernier mot.</p></header>
  {calc()}
  <div class="prose">
    <h2>Bien prendre les deux mesures</h2>
    <ol><li><strong>Sous la poitrine</strong> : le mètre bien à l’horizontale, ajusté sans serrer. Expirez avant de lire.</li><li><strong>Au plus fort de la poitrine</strong> : sans écraser, toujours à l’horizontale, avec un soutien-gorge non rembourré.</li></ol>
    <h2>Quand la fiche indique S, M, L ou 34, 36, 38</h2>
    <p>Certaines pièces utilisent des tailles internationales. Voici les correspondances les plus courantes ; en cas de doute, fiez-vous aux tailles proposées sur la fiche.</p>
    <div class="tablewrap"><table><thead><tr><th>Lettre</th><th>Tour français</th><th>Tour international</th></tr></thead><tbody><tr><td>S</td><td>85</td><td>32 ou 70</td></tr><tr><td>M</td><td>90</td><td>34 ou 75</td></tr><tr><td>L</td><td>95</td><td>36 ou 80</td></tr><tr><td>XL</td><td>100</td><td>38 ou 85</td></tr></tbody></table></div>
    <p>Les tours notés 70, 75, 80 sont des tours européens : ajoutez 15 pour retrouver votre tour français. Un 75B européen est un 90B français.</p>
    <p><a href="/journal/comment-choisir-sa-taille-de-soutien-gorge/">Lire le guide complet, avec les signes à vérifier à l’essayage</a></p>
  </div>
</main>
"""
    write('guide-des-tailles/index.html', head(f'Trouver ma taille de soutien-gorge | {BRAND}', 'Calculez votre taille de soutien-gorge avec deux mesures, et convertissez les tailles européennes et internationales.', '/guide-des-tailles/') + body + footer())

# ---------- Accueil ----------
def zs(p): return f' style="--z:{p["zoom"]};--o:{p.get("orig", "50% 50%")}"' if p.get('zoom') else ''

def home():
    par = {p['slug']: p for p in SHOP + BOUDOIR}
    nb = {r: sum(1 for p in SHOP if p['cat'] == k and not p['masque']) for k, _, r, _ in C.RAYONS}
    def ph(slug, n=0): return e(T(par[slug]['images'][n], 960))
    # (adresse, titre, photo, photo détourée sur fond blanc)
    pans = [('/boutique/ensembles/', 'Ensembles', ph('ensemble-satin-romance'), 0, 'ensembles'), ('/boutique/nuisettes/', 'Nuisettes', ph('nuisette-satin-ivoire'), 0, 'nuisettes'), ('/boutique/kimonos/', 'Kimonos', ph('nuisette-longue-et-deshabille'), 0, 'kimonos'),
        ('/boutique/pyjamas/', 'Pyjamas', ph('caraco-short-satin-dentelle'), 0, 'pyjamas'), ('/boutique/pyjamas-coton/', 'Coton', ph('pyjama-coton-gaufre-fleuri', 1), 0, 'pyjamas-coton'), ('/boudoir/', 'Le Boudoir', '/img/maison/satin-bordeaux.webp', 0, None)]
    def compte(r): n = nb[r] if r else sum(1 for p in BOUDOIR if not p['masque']); return f"{n} pièce{'s' if n > 1 else ''}" + ('' if r else ', 18 ans et plus')
    tuiles = ''.join(f'<li style="--i:{i}"{" class=on" if i == 0 else ""}><a class="pn{" plat" if pl else ""}" href="{u}"><img src="{im}" alt="" loading="lazy" decoding="async" referrerpolicy="no-referrer"><span><b>{t}</b><small>{compte(r)}</small></span></a></li>' for i, (u, t, im, pl, r) in enumerate(pans))
    desh = ['nuisette-longue-et-deshabille', 'kimono-court-manches-plumes']
    coups = ['ensemble-satin-lisere-dentelle', 'nuisette-longue-et-deshabille', 'ensemble-corbeille-festons', 'caraco-short-satin-dentelle', 'kimono-satin-manches-plumes', 'pyjama-coton-gaufre-fleuri', 'ensemble-satin-corbeille-dentelle', 'nuisette-satin-ivoire', 'parure-dentelle-rose-nude', 'ensemble-nuit-kimono-4-pieces']
    tein = [(k, n, h) for k, n, h, _ in FAMILLES if any(k in coloris(p) for p in SHOP if not p['masque'])]
    tein.sort(key=lambda x: ['rouge', 'rose', 'nude', 'jaune', 'blanc', 'gris', 'bleu', 'violet', 'bordeaux', 'vert', 'noir', 'brun'].index(x[0]))
    sw = ''.join(f'<button type="button" data-k="{k}" data-n="{n}" style="--c:{h}" aria-pressed="{"true" if i == 0 else "false"}" aria-label="{n}"></button>' for i, (k, n, h) in enumerate(tein))
    lettres = lambda m: ''.join(f'<i style="--i:{i}">{"&nbsp;" if c == " " else c}</i>' for i, c in enumerate(m))
    posts = ''.join(post_card(a) for a in ARTICLES[:3])
    body = f"""<body class="home haut" data-heure="jour">
{nav()}
<main id="contenu">
<section class="ouv" data-h="jour" aria-label="Du jour à la nuit">
  <h1 class="sr">Eve Marly, lingerie du jour à la nuit</h1>
  <picture class="o-j"><img src="/img/maison/champagne-pied.webp" alt="Une femme en pied, en longue nuisette et kimono de satin champagne, dans un salon parisien clair" width="1500" height="1228" fetchpriority="high"></picture>
  <picture class="o-n"><img src="/img/maison/dentelle-noire.webp" alt="Une femme aux cheveux bruns ondulés, en satin noir et dentelle, à la lueur des bougies" width="2200" height="1228"></picture>
  <canvas aria-hidden="true"></canvas>
  <p class="o-t" aria-hidden="true"><span class="a">{lettres('Du jour')}</span><span class="b">{lettres('à la nuit')}</span></p>
  <div class="o-b"><a class="bt jour" href="/boutique/">La boutique</a><a class="bt noct" href="/boudoir/">Le Boudoir, 18+</a><button type="button" class="o-p" aria-pressed="false" aria-label="Arrêter l’animation"><svg class="pa" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 5h3v14H7zM14 5h3v14h-3z"/></svg><svg class="pl" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5l11 7-11 7z"/></svg></button></div>
</section>

<section class="pan" data-h="jour" aria-labelledby="pan-t"><h2 id="pan-t">Que cherchez-vous ?</h2><ul>{tuiles}</ul></section>

<section class="rayon coups" data-h="poudre" aria-labelledby="cp-t"><header><div><h2 id="cp-t">Les pièces choisies</h2><p><a href="/boutique/">Voir toute la boutique</a></p></div><div class="fl"><button type="button" data-d="-1" aria-label="Pièces précédentes"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg></button><button type="button" data-d="1" aria-label="Pièces suivantes"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg></button></div></header><div class="rail-p">{''.join(card(par[s]) for s in coups)}</div></section>

<section class="robe" data-h="poudre" aria-labelledby="so-t"><div class="r-s"><h2 id="so-t">Choisir par couleur</h2><p class="s-n" aria-live="polite"><i>{tein[0][1]}</i></p>
  <div class="r-c"><canvas aria-hidden="true"></canvas><svg class="patron" viewBox="-60 -70 520 720" aria-hidden="true"></svg></div>
  <div class="s-b"><div class="s-c" role="group" aria-label="Couleurs">{sw}</div><a class="bt" href="/boutique/?couleur={tein[0][0]}">Voir ces pièces</a></div></div></section>

<section class="desh" data-h="soir" aria-labelledby="de-t"><div class="fx"><img src="/img/maison/champagne-pied.webp" alt="Une femme en pied, en longue nuisette et kimono de satin champagne, près d’un bouquet de fleurs blanches" width="1500" height="1228" loading="lazy"></div>
  <div class="rayon"><header><h2 id="de-t">L’heure du déshabillé</h2><p>Pour le café du matin et la fin de soirée. <a href="/boutique/kimonos/">Tous les déshabillés</a></p></header><div class="grille">{''.join(card(par[s]) for s in desh)}</div></div></section>

<section data-h="nuit" class="film" data-frames="188" data-d="/film/d/" data-m="/film/m/" aria-label="Le film de la maison">
  <div class="film-stage"><canvas aria-hidden="true"></canvas>
    <p class="scene">Un fil d’or.</p><p class="scene">Une lumière de fin de jour.</p><p class="scene">Un salon où l’on s’attarde.</p>
    <a class="film-skip" href="#boudoir">Passer le film</a></div>
</section>

<section data-h="nuit" class="porte" id="boudoir" aria-labelledby="po-t"><div class="po-s">
  <picture><source media="(min-width:900px)" srcset="/img/maison/satin-bordeaux-l.webp"><img src="/img/maison/satin-bordeaux.webp" alt="Une femme aux cheveux noirs bouclés, en satin bordeaux, boucles d’oreilles en perle" width="1024" height="1024" loading="lazy"></picture>
  <canvas aria-hidden="true"></canvas>
  <div class="po-t"><h2 id="po-t">Le Boudoir</h2><p>Jarretelles, corsets, tulle brodé, dentelle transparente. Pour le reste, il faut passer le rideau.</p><a class="bt plein" href="/boudoir/">Entrer dans le Boudoir, 18+</a></div>
</div></section>

<section data-h="nuit" class="mesure" aria-labelledby="me-t"><header><h2 id="me-t">Quelle est votre taille ?</h2><p>Deux mesures au mètre ruban suffisent pour savoir par où commencer.</p></header>{calc()}</section>

<section data-h="nuit" class="jrn" aria-labelledby="jr-t"><header><h2 id="jr-t">Le Journal</h2><p><a href="/journal/">Tous les articles</a></p></header><div class="posts">{posts}</div></section>

<ul class="promesses"><li><b>Livraison offerte</b>Suivie, en 7 à 15 jours ouvrés environ.</li><li><b>Colis discret</b>Neutre, sans le nom de la marque à l’extérieur.</li><li><b>Échange de taille</b>Si la première ne va pas, on en trouve une autre.</li></ul>
{waitlist()}
</main>
"""
    write('index.html', head(f'{BRAND}, lingerie du jour à la nuit : dentelle, satin et Boudoir', 'Eve Marly : nuisettes en satin, ensembles brodés, coffret de nuit, et un Boudoir de jarretelles et corsets. Livraison offerte, suivie et discrète.', '/', extra_ld=[{"@context": "https://schema.org", "@type": "WebSite", "name": BRAND, "url": SITE + "/", "inLanguage": "fr-FR"}]) + body + footer())

# ---------- Journal ----------
def post_card(a):
    return f"""<a class="post" href="/journal/{a['slug']}/" data-cat="{e(a['cat'])}"><img src="/img/{a['img']}.webp" alt="" loading="lazy" width="1100" height="614"><h3>{e(a['title'])}</h3><p>{e(a['cat'])}, {a['read']} min de lecture</p></a>"""

def journal():
    filt = '<button type="button" data-cat="all" aria-pressed="true">Tous</button>' + ''.join(f'<button type="button" data-cat="{e(c)}" aria-pressed="false">{e(c)}</button>' for c in CATS if any(a['cat'] == c for a in ARTICLES))
    body = f"""<body class="p-journal">
{nav('journal')}
<main id="contenu">
  <header class="tete"><h1>Le Journal</h1><p>Tailles, entretien, matières et idées cadeaux : ce qu’on aimerait savoir avant d’acheter de la lingerie.</p></header>
  <div class="barre"><div class="rail filters" role="group" aria-label="Filtrer par thème">{filt}</div></div>
  <div class="jrn"><div class="posts">{''.join(post_card(a) for a in ARTICLES)}</div></div>
  {waitlist()}
</main>
"""
    write('journal/index.html', head(f'Le Journal : conseils lingerie, soie et dentelle | {BRAND}', 'Guides des tailles, entretien de la soie et de la dentelle, morphologie, cadeaux et féminité : les conseils lingerie de La Maison Eve Marly.', '/journal/', extra_ld=[{"@context": "https://schema.org", "@type": "Blog", "name": f"Le Journal {BRAND}", "url": SITE + "/journal/"}, fil(('Accueil', '/'), ('Journal', '/journal/'))]) + body + footer())

def article(a):
    path = f"/journal/{a['slug']}/"
    k = next(i for i, x in enumerate(ARTICLES) if x['slug'] == a['slug']); others = ARTICLES[k + 1:] + ARTICLES[:k]
    same = [x for x in others if x['cat'] == a['cat']] + [x for x in others if x['cat'] != a['cat']]
    d = datetime.date.fromisoformat(a['date'])
    mois = ['janvier','février','mars','avril','mai','juin','juillet','août','septembre','octobre','novembre','décembre'][d.month-1]
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": a['title'], "description": a['desc'], "image": f"{SITE}/img/{a['img']}.webp", "datePublished": a['date'], "dateModified": a['date'], "inLanguage": "fr-FR", "mainEntityOfPage": SITE + path,
           "author": {"@type": "Organization", "name": f"La Maison {BRAND}", "url": SITE + "/"}, "publisher": {"@type": "Organization", "name": BRAND, "logo": {"@type": "ImageObject", "url": SITE + "/apple-touch-icon.png"}}}, fil(('Accueil', '/'), ('Journal', '/journal/'), (a['title'], path))]
    if a.get('faq'): ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for q, r in a['faq']]})
    body = f"""<body class="p-article">
{nav('journal')}
<main id="contenu">
<article class="article">
  <p class="fil"><a href="/journal/">Journal</a> <span>/</span> {e(a['cat'])}</p>
  <h1>{e(a['title'])}</h1>
  <p class="meta">Par La Maison {BRAND}, le <time datetime="{a['date']}">{d.day} {mois} {d.year}</time>. {a['read']} min de lecture.</p>
  <img class="une" src="/img/{a['img']}.webp" alt="" width="1100" height="614">
  <div class="prose">{a['body']}</div>
</article>
<section class="jrn" aria-labelledby="rel-t"><header><h2 id="rel-t">À lire ensuite</h2><p><a href="/boutique/">Aller à la boutique</a></p></header><div class="posts">{''.join(post_card(x) for x in same[:3])}</div></section>
</main>
"""
    write(f"journal/{a['slug']}/index.html", head(f"{a['title']} | {BRAND}", a['desc'], path, img=f"/img/{a['img']}.webp", kind='article', extra_ld=ld) + body + footer())

def simple(path, title, desc, h1, content):
    body = f"""<body class="p-article">
{nav()}
<main id="contenu"><article class="article"><h1>{e(h1)}</h1><div class="prose">{content}</div></article></main>
"""
    write(path.strip('/') + '/index.html', head(title, desc, path) + body + footer())

def legal():
    simple('/mentions-legales/', f'Mentions légales | {BRAND}', f'Mentions légales du site evemarly.com, édité par {BRAND}.', 'Mentions légales', f"""
<h2>Éditeur du site</h2>
<p>Le site <strong>evemarly.com</strong> est édité par <strong>EVEMARLY</strong>, société en cours de création, détenue par <strong>Madame Ilham Errouane</strong>.</p>
<ul>
<li>Forme juridique : [À COMPLÉTER À L'IMMATRICULATION]</li>
<li>Siège social : [ADRESSE À COMPLÉTER]</li>
<li>SIREN / SIRET : en cours d'immatriculation</li>
<li>Numéro de TVA intracommunautaire : [À COMPLÉTER]</li>
<li>E-mail : <a href="mailto:{EMAIL}">{EMAIL}</a></li>
</ul>
<h2>Directrice de la publication</h2>
<p>Madame Ilham Errouane.</p>
<h2>Hébergement</h2>
<p>Le site est hébergé par <strong>Cloudflare, Inc.</strong>, 101 Townsend St, San Francisco, CA 94107, États-Unis. Site : cloudflare.com.</p>
<h2>Propriété intellectuelle</h2>
<p>L'ensemble des contenus de ce site (textes, images, vidéos, logo, charte graphique) est la propriété d'{BRAND}, sauf mention contraire. Toute reproduction, même partielle, sans autorisation écrite préalable est interdite.</p>
<h2>Conception</h2>
<p>Site conçu et réalisé par iAiser.</p>
""")
    simple('/confidentialite/', f'Politique de confidentialité | {BRAND}', f'Comment {BRAND} collecte, utilise et protège vos données personnelles.', 'Politique de confidentialité', f"""
<p>La présente politique explique quelles données personnelles {BRAND} collecte sur evemarly.com, pourquoi, et quels sont vos droits, conformément au Règlement général sur la protection des données (RGPD).</p>
<h2>Responsable du traitement</h2>
<p>EVEMARLY, société en cours de création, représentée par Madame Ilham Errouane. Contact : <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
<h2>Données collectées</h2>
<p>Lorsque vous vous inscrivez à la liste d'attente, nous collectons uniquement votre <strong>adresse e-mail</strong>, la date de l'inscription et la page depuis laquelle vous vous êtes inscrite.</p>
<h2>Finalité et base légale</h2>
<p>Ces données servent à vous informer de l'ouverture de la boutique, de la prévente et de nos nouveautés. Le traitement repose sur votre <strong>consentement</strong>, que vous pouvez retirer à tout moment.</p>
<h2>Durée de conservation</h2>
<p>Votre adresse est conservée jusqu'à votre désinscription, et au maximum trois ans après notre dernier contact avec vous.</p>
<h2>Destinataires</h2>
<p>Vos données ne sont ni vendues ni louées. Elles sont stockées chez notre hébergeur, Cloudflare, et pourront être transmises à notre prestataire d'envoi d'e-mails, uniquement pour vous écrire.</p>
<h2>Cookies</h2>
<p>Ce site n'utilise aucun cookie publicitaire. Nous mesurons les visites avec notre propre outil, sans cookie et sans conserver votre adresse IP. La liste « Mes envies » et la confirmation de votre âge restent enregistrées dans votre navigateur : elles ne nous sont pas transmises.</p>
<h2>Vos droits</h2>
<p>Vous disposez d'un droit d'accès, de rectification, d'effacement, d'opposition, de limitation et de portabilité de vos données. Pour les exercer, écrivez à <a href="mailto:{EMAIL}">{EMAIL}</a>. Vous pouvez aussi introduire une réclamation auprès de la CNIL (cnil.fr).</p>
<p>Dernière mise à jour : 23 décembre 2026.</p>
""")
    simple('/cgv/', f'Conditions générales de vente | {BRAND}', f'Conditions générales de vente de la boutique {BRAND}.', 'Conditions générales de vente', f"""
<p>La boutique {BRAND} n'est pas encore ouverte : aucune vente n'est réalisée sur ce site pour le moment.</p>
<p>Les conditions générales de vente complètes (prix, commande, paiement sécurisé, livraison, droit de rétractation de 14 jours, échanges, garanties légales) seront publiées sur cette page avant l'ouverture de la boutique.</p>
<p>Pour toute question : <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
""")
    body = f"""<body class="p-article">
{nav()}
<main id="contenu"><article class="article perdu"><h1>Cette page n’existe plus</h1><p>L’adresse a changé, ou la pièce a été retirée.</p><p><a class="bt plein" href="/boutique/">Aller à la boutique</a> <a class="bt" href="/">Accueil</a></p></article></main>
"""
    write('404.html', head(f'Page introuvable | {BRAND}', 'Cette page est introuvable.', '/404').replace('index, follow', 'noindex, follow') + body + footer())

def seo_files():
    urls = [('/', '1.0', 'weekly'), ('/boutique/', '0.9', 'daily')] + [(f'/boutique/{r[2]}/', '0.9', 'weekly') for r in C.RAYONS]
    urls += [(f"/produit/{p['slug']}/", '0.8', 'weekly') for p in SHOP if not p['masque']]
    urls += [('/boudoir/', '0.8', 'weekly')] + [(f"/produit/{p['slug']}/", '0.6', 'weekly') for p in BOUDOIR]
    urls += [('/guide-des-tailles/', '0.8', 'monthly'), ('/journal/', '0.8', 'weekly')] + [(f"/journal/{a['slug']}/", '0.7', 'monthly') for a in ARTICLES]
    urls += [('/mentions-legales/', '0.2', 'yearly'), ('/confidentialite/', '0.2', 'yearly'), ('/cgv/', '0.2', 'yearly')]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{SITE}{u}</loc><lastmod>{TODAY}</lastmod><changefreq>{c}</changefreq><priority>{p}</priority></url>\n' for u, p, c in urls)
    write('sitemap.xml', sm + '</urlset>\n')
    ici = {p['slug'] for p in SHOP + BOUDOIR}; ouverts = {r[0]: f'/boutique/{r[2]}/' for r in C.RAYONS}
    def vers(p):
        if C.DOUBLONS.get(p['slug']) in ici: return f"/produit/{C.DOUBLONS[p['slug']]}/"
        f = C.FICHES.get(p['slug'], {}); c = f.get('cat', p['cat'])
        return '/boudoir/' if c == 'Le Boudoir' else ouverts.get(c, '/boutique/')
    write('_redirects', ''.join(f"/produit/{p['slug']}/ {vers(p)} 301\n" for p in BRUT if p['slug'] not in ici and 'satin-brides' not in p['slug']) + ''.join(f'/boutique/{x[2]}/ /boutique/ 302\n' for x in RAYONS_VIDES))
    write(f'{INDEXNOW}.txt', INDEXNOW)
    ray = '\n'.join(f'- [{r[1]}]({SITE}/boutique/{r[2]}/) : {r[3]}' for r in C.RAYONS)
    art = '\n'.join(f"- [{a['title']}]({SITE}/journal/{a['slug']}/) : {a['desc']}" for a in ARTICLES)
    write('llms.txt', f"""# {BRAND}

> {BRAND} est une marque française de lingerie en ligne ({SITE}) : ensembles en dentelle et en satin, nuisettes, kimonos, pyjamas, et un espace réservé aux adultes, le Boudoir, avec parures à jarretelles, corsets et tulle brodé. Livraison offerte et suivie, colis neutre. Le paiement en ligne n'est pas encore ouvert : une liste d'attente est proposée.

Contact : {EMAIL}

## Boutique
{ray}
- [Le Boudoir]({SITE}/boudoir/) : jarretelles, corsets, tulle brodé et dentelle transparente, pour les adultes.

## Outils
- [Calculateur de taille de soutien-gorge]({SITE}/guide-des-tailles/) : deux mesures, tailles française et européenne.

## Journal
{art}
""")
    write('robots.txt', f'User-agent: *\nAllow: /\nDisallow: /api/\nDisallow: /admin/\n\nSitemap: {SITE}/sitemap.xml\n')

if __name__ == '__main__':
    home(); shop(); boudoir(); fiches(); tailles(); journal()
    for a in ARTICLES: article(a)
    legal(); seo_files()
    print('OK :', len([p for p in SHOP if not p['masque']]), 'pièces en boutique,', len(BOUDOIR), 'au Boudoir,', len(ARTICLES), 'articles')
