# -*- coding: utf-8 -*-
"""Génère le site statique Eve Marly dans ../src (le dossier publié par Cloudflare Pages)."""
import os, json, html, datetime
from articles import ARTICLES

ROOT = os.path.join(os.path.dirname(__file__), '..', 'src')
SITE = 'https://evemarly.com'
BRAND = 'Eve Marly'
EMAIL = 'contact@evemarly.com'
TODAY = datetime.date(2026, 11, 11).isoformat()
import hashlib
def ver(path):
    return hashlib.md5(open(os.path.join(ROOT, path), 'rb').read()).hexdigest()[:8]
CSS_V = ver('assets/site.css')
JS_V = ver('assets/site.js')
FRAMES = len([f for f in os.listdir(os.path.join(ROOT, 'film', 'd')) if f.endswith('.webp')])

SOCIAL = [('Instagram', '#', 'fa-instagram'), ('TikTok', '#', 'fa-tiktok')]
CATS = ['Guides', 'Entretien', 'Matières', 'Savoir-faire', 'Style', 'Cadeaux', 'Féminité']

LOGO = ('<a class="logo" href="/" aria-label="' + BRAND + ', accueil">'
        '<img class="mark" src="/img/logo-mono.webp" alt="" width="271" height="546">'
        '<span class="lockup"><img class="nom" src="/img/logo-nom.webp" alt="EVE MARLY" width="1444" height="153">'
        '<span class="sub">Maison de lingerie</span></span></a>')
def e(s): return html.escape(s, quote=True)

def write(path, content):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, 'w', encoding='utf-8') as f: f.write(content)

def head(title, desc, path, img='/img/og.jpg', kind='website', extra_ld=None, preload=''):
    url = SITE + path
    img_abs = img if img.startswith('http') else SITE + img
    ld = [{
        "@context": "https://schema.org", "@type": "Organization", "name": BRAND,
        "url": SITE + "/", "logo": SITE + "/apple-touch-icon.png", "email": EMAIL,
        "sameAs": []
    }]
    if extra_ld: ld += extra_ld
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="view-transition" content="same-origin">
<meta name="theme-color" content="#0b0608">
<meta property="og:type" content="{kind}">
<meta property="og:site_name" content="{BRAND}">
<meta property="og:locale" content="fr_FR">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{img_abs}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{img_abs}">
<link rel="icon" href="/favicon-64.png" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bodoni+Moda:ital,opsz,wght@0,6..96,400;0,6..96,500;1,6..96,400&family=Jost:wght@300;400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/css/fontawesome.min.css" crossorigin="anonymous" referrerpolicy="no-referrer">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/css/brands.min.css" crossorigin="anonymous" referrerpolicy="no-referrer">
<link rel="stylesheet" href="/assets/site.css?v={CSS_V}">
{preload}<script type="application/ld+json">{json.dumps(ld if len(ld) > 1 else ld[0], ensure_ascii=False)}</script>
</head>
"""

def nav(current=''):
    def a(href, label, key, keep=False):
        cur = ' aria-current="page"' if key == current else ''
        cls = ' class="keep"' if keep else ''
        return f'<li{cls}><a href="{href}"{cur}>{label}</a></li>'
    return f"""<a class="skip" href="#contenu">Aller au contenu</a>
<header class="nav">
  {LOGO}
  <nav aria-label="Navigation principale"><ul>
    {a('/boutique/','Boutique','boutique',True) if PRODUCTS_DATA else a('/#collection','Collection','collection')}
    {a('/boudoir/','Le Boudoir','boudoir',True)}
    {a('/#maison','La Maison','maison')}
    {a('/journal/','Journal','journal')}
    {a('/#liste',"Liste d'attente",'liste')}
  </ul></nav>
  <button class="burger" type="button" aria-label="Ouvrir le menu" aria-expanded="false" aria-controls="mmenu"><span></span><span></span></button>
</header>
<div class="mmenu" id="mmenu" hidden>
  <nav aria-label="Menu mobile"><ol>
    <li><a href="/boutique/"{' aria-current="page"' if current == 'boutique' else ''}><small>01</small>Boutique</a></li>
    <li><a href="/boudoir/"{' aria-current="page"' if current == 'boudoir' else ''}><small>02</small>Le Boudoir</a></li>
    <li><a href="/#collection"><small>03</small>Les salons</a></li>
    <li><a href="/#maison"><small>04</small>La Maison</a></li>
    <li><a href="/journal/"{' aria-current="page"' if current == 'journal' else ''}><small>05</small>Journal</a></li>
    <li><a href="/#liste"><small>06</small>Liste d'attente</a></li>
  </ol></nav>
  <div class="mm-foot">
    <div class="mm-cats">{''.join(f'<a href="/boutique/#{e(c)}">{e(c)}</a>' for c in SHOP_CATS)}</div>
    <div class="mm-soc">{''.join(f'<a href="{h}" rel="noopener" aria-label="{BRAND} sur {n}"><i class="fa-brands {ic}" aria-hidden="true"></i></a>' for n, h, ic in SOCIAL)}</div>
    <p>Livraison offerte · Colis discret · <a href="mailto:{EMAIL}">{EMAIL}</a></p>
  </div>
</div>
"""

LOCK = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg>'
BOX = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 8l9-5 9 5v8l-9 5-9-5z"/><path d="M3 8l9 5 9-5M12 13v8"/></svg>'
SHIELD = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/></svg>'
SWAP = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 8h13l-3-3M20 16H7l3 3"/></svg>'

def footer():
    soc = ''.join(f'<a href="{h}" rel="noopener" aria-label="{BRAND} sur {n}" title="{n}"><i class="fa-brands {ic}" aria-hidden="true"></i></a>' for n, h, ic in SOCIAL)
    pay = ''.join(f'<li>{p}</li>' for p in ['CB', 'Visa', 'Mastercard', 'American Express', 'Apple Pay', 'Google Pay'])
    return f"""<footer class="site">
<div class="wrap">
  <div class="f-grid">
    <div>
      {LOGO}
      <p style="max-width:34ch;margin:18px 0 0">Lingerie de séduction. Dentelle, satin et transparences.</p>
      <div class="social" aria-label="Réseaux sociaux">{soc}</div>
    </div>
    <div><h3>La Maison</h3><ul><li><a href="/boutique/">Boutique</a></li><li><a href="/#collection">La galerie</a></li><li><a href="/#maison">Notre histoire</a></li><li><a href="/#rituel">Le rituel</a></li><li><a href="/#liste">Liste d'attente</a></li></ul></div>
    <div><h3>Journal</h3><ul><li><a href="/journal/">Tous les articles</a></li><li><a href="/journal/comment-choisir-sa-taille-de-soutien-gorge/">Guide des tailles</a></li><li><a href="/journal/entretenir-lingerie-en-soie/">Entretien de la soie</a></li><li><a href="/journal/offrir-de-la-lingerie-guide-cadeau/">Offrir de la lingerie</a></li></ul></div>
    <div><h3>Aide</h3><ul><li><a href="mailto:{EMAIL}">{EMAIL}</a></li><li><a href="/mentions-legales/">Mentions légales</a></li><li><a href="/confidentialite/">Confidentialité</a></li><li><a href="/cgv/">Conditions de vente</a></li></ul></div>
  </div>
  <div class="trust">
    <ul class="pay" aria-label="Moyens de paiement acceptés">{pay}</ul>
    <ul class="secure">
      <li>{LOCK}Paiement 100 % sécurisé</li>
      <li>{SHIELD}Connexion chiffrée HTTPS</li>
      <li>{BOX}Envoi discret</li>
      <li>{SWAP}Échange de taille</li>
    </ul>
  </div>
  <div class="legal">
    <span>© 2026 {BRAND}. Tous droits réservés.</span>
    <span class="made">Créé par <a href="https://www.iaiser.fr/" title="iAiser, création de sites web et IA"><b>iAiser</b></a> ©</span>
  </div>
</div>
</footer>
<script src="/assets/site.js?v={JS_V}" defer></script>
</body>
</html>
"""

def waitlist(title='Soyez la première à <em>découvrir</em> la collection.'):
    return f"""<section class="sec waitlist" id="liste" aria-labelledby="liste-t">
<div class="wrap inner">
  <div class="eyebrow">Liste d'attente</div>
  <h2 id="liste-t">{title}</h2>
  <p>Les nouveautés et les offres de lancement en avant-première. Un e-mail de temps en temps, jamais plus.</p>
  <form class="wl" novalidate>
    <label class="sr" for="email-{abs(hash(title))%999}">Adresse e-mail</label>
    <input id="email-{abs(hash(title))%999}" type="email" name="email" placeholder="Votre adresse e-mail" autocomplete="email" required>
    <button type="submit">M'inscrire</button>
  </form>
  <div class="msg" role="status"></div>
  <p class="consent">En vous inscrivant, vous acceptez de recevoir nos e-mails. Désinscription en un clic. Voir notre <a href="/confidentialite/">politique de confidentialité</a>.</p>
</div>
</section>
"""

PRODUCTS = [
    ('Balconnet Aube', 'Dentelle Leavers', '180 €', 'p-balconnet'),
    ('Culotte Aube', 'Dentelle et tulle', '85 €', 'p-culotte'),
    ('String Aube', 'Dentelle et tulle', '75 €', 'p-string'),
    ('Body Minuit', 'Dentelle Leavers', '260 €', 'p-body'),
    ('Nuisette Lune', 'Soie', '290 €', 'p-nuisette'),
    ('Kimono Lune', 'Soie', '390 €', 'p-kimono'),
]

# Le portant : (clé, nom, matière, prix, phrase, image, largeur px, hauteur px, a son propre cintre)
RACK = [
    ('kimono', 'Kimono en satin', 'Satin', 'Bientôt', "Un kimono long et fluide, manches larges et ceinture assortie.", 458, 900, True),
    ('balconnet', 'Soutien-gorge en dentelle', 'Dentelle', 'Bientôt', "Un soutien-gorge en dentelle noire, armatures fines et anneaux dorés.", 967, 760, False),
    ('body', 'Body en dentelle', 'Dentelle et tulle', 'Bientôt', "Un body en dentelle et tulle, qui se porte aussi sous une veste.", 346, 760, False),
    ('culotte', 'Culotte en dentelle', 'Dentelle et tulle', 'Bientôt', "Une culotte bordée de festons, assortie au soutien-gorge.", 904, 760, False),
    ('nuisette', 'Nuisette en satin', 'Satin', 'Bientôt', "Une nuisette en satin champagne, bordée de dentelle au décolleté et à l'ourlet.", 427, 900, True),
    ('string', 'String en dentelle', 'Dentelle et tulle', 'Bientôt', "Un string en dentelle et tulle.", 862, 760, False),
]
# hauteur affichée (px, desktop) de chaque pièce
RACK_H = {'kimono': 560, 'balconnet': 250, 'body': 430, 'culotte': 235, 'nuisette': 470, 'string': 215}

HANGER = '<svg class="hanger" viewBox="0 0 200 90" aria-hidden="true"><path d="M100 6c-9 0-14 7-12 14 1.6 5.6 7 7 12 9.5V40M100 40L14 78h172z" fill="none" stroke="currentColor" stroke-width="3.2" stroke-linejoin="round" stroke-linecap="round"/></svg>'

def rack_html():
    items = ''
    for i, (k, n, m, p, d, w, h, own, ) in enumerate(RACK):
        dh = RACK_H[k]
        dw = round(w * (dh / h))
        hanger = '' if own else HANGER
        items += f"""<li class="piece{' own' if own else ''}" style="--w:{dw}px;--h:{dh}px">
  <button type="button" class="swing" data-i="{i}" aria-label="{e(n)}, {e(m)}, {p}. Voir le détail" aria-haspopup="dialog">
    {hanger}<img src="/img/rack/{k}.webp" alt="" width="{w}" height="{h}" loading="lazy" decoding="async">
  </button>
  <span class="tagline"><b>{e(n)}</b><small>{p}</small></span>
</li>"""
    data = json.dumps([{"k": k, "n": n, "m": m, "p": p, "d": d, "w": w, "h": h} for k, n, m, p, d, w, h, own in RACK], ensure_ascii=False)
    return f"""<section class="rack-sec" id="collection" aria-labelledby="coll-t">
  <div class="rack-head wrap">
    <div><div class="eyebrow">Première collection</div><h2 id="coll-t">Le <em>portant</em></h2></div>
    <p class="note">Passez la souris sur une pièce, cliquez pour la découvrir. Visuels provisoires.</p>
  </div>
  <div class="rack-stage">
    <div class="rack-word" aria-hidden="true">{BRAND.upper()}</div>
    <div class="rail" aria-hidden="true"></div>
    <ul class="rack" role="list">{items}</ul>
  </div>
  <dialog class="piece-dlg" aria-labelledby="dlg-n">
    <div class="dlg-in">
      <div class="dlg-img"><img src="" alt=""></div>
      <div class="dlg-txt">
        <div class="eyebrow" id="dlg-m"></div>
        <h3 id="dlg-n"></h3>
        <p class="dlg-p"></p>
        <p class="dlg-d"></p>
        <p class="note">Visuel provisoire. La boutique ouvre bientôt.</p>
        <a class="btn" href="#liste" data-close>Rejoindre la liste d'attente</a>
      </div>
      <button type="button" class="dlg-x" aria-label="Fermer" data-close>×</button>
    </div>
  </dialog>
  <script type="application/json" id="rack-data">{data}</script>
</section>
"""

def post_card(a):
    return f"""<a class="post rv" href="/journal/{a['slug']}/" data-cat="{e(a['cat'])}">
  <div class="ph"><img src="/img/{a['img']}.webp" alt="" loading="lazy" width="1100" height="614"></div>
  <span class="cat">{e(a['cat'])} · {a['read']} min</span>
  <h3>{e(a['title'])}</h3>
  <p>{e(a['desc'])}</p>
</a>"""

# ---------- V3 : la galerie, une salle par catégorie ----------
ROOMS = [
    ('Porte-jarretelles', 'velours', 'Rouge profond', "Parures coordonnées, jarretelles et transparences."),
    ('Ensembles', 'laiton', 'Ivoire', "Soutien-gorge et string assortis, dentelle et broderies."),
    ('Soutiens-gorge', 'bois', 'Rose poudré', "Balconnets, triangles et emboîtants en dentelle."),
    ('Bodies', 'fer', 'Noir', "Dentelle fine, à porter dessous ou le soir sous une veste."),
    ('Nuisettes', 'sauge', 'Champagne', "Satin fluide, robes de nuit et bordures de dentelle."),
    ('Kimonos', 'arche', 'Bordeaux', "Satin, à nouer ou à laisser glisser."),
    ('Culottes', 'poudre', 'Nude', "Strings et culottes en dentelle."),
    ('Pyjamas', 'cuivre', 'Prune', "Pyjashorts en satin et dentelle."),
]

def room_id(cat):
    return 'salle-' + cat.lower().replace(' ', '-')

LAYOUTS = {'Porte-jarretelles': 'fan', 'Ensembles': 'gal', 'Soutiens-gorge': 'cols', 'Bodies': 'mos',
           'Nuisettes': 'gal', 'Kimonos': 'fan', 'Culottes': 'mos', 'Pyjamas': 'mos'}
HINTS = {'mos': 'Survolez les pièces', 'gal': 'Défilez : la salle se traverse', 'fan': 'Défilez : les cartes se déploient', 'cols': 'Défilez : les colonnes se croisent', 'ring': 'Défilez : le carrousel tourne'}

def frame(pr, i, extra=''):
    price = euros(sell_price(pr['cost']))
    return f"""<a class="fr" style="--i:{i}{extra}" href="/produit/{pr['slug']}/" aria-label="{e(pr['name'])}, {price}">
  <span class="ph"><img src="{e(pr['images'][0])}" alt="" loading="lazy" decoding="async" referrerpolicy="no-referrer"></span>
  <span class="cartel"><b>{e(pr['name'])}</b><small>{price}</small></span>
</a>"""

def dressing_html():
    P = PRODUCTS_DATA
    rooms, chips, navl = '', '', ''
    for n, (cat, style, mat, line) in enumerate(ROOMS, 1):
        prods = [x for x in P if x['cat'] == cat]
        if not prods: continue
        rid = room_id(cat)
        show = prods[:12]
        cards = ''.join(frame(pr, i) for i, pr in enumerate(show))
        rooms += f"""<section class="room l-row" id="{rid}" data-lay="row" aria-labelledby="{rid}-t">
  <div class="wrap row-head">
    <div><div class="eyebrow">Salon {n:02d}</div><h2 id="{rid}-t">{e(cat)}</h2><p>{e(line)}</p></div>
    <div class="row-ctl"><button type="button" class="row-btn" data-dir="-1" aria-label="Pièces précédentes">←</button><button type="button" class="row-btn" data-dir="1" aria-label="Pièces suivantes">→</button><a class="btn" href="/boutique/#{e(cat)}">Voir les {len(prods)} pièces</a></div>
  </div>
  <div class="rtrack" tabindex="0" aria-label="{e(cat)} : défilement horizontal">{cards}
    <a class="row-end" href="/boutique/#{e(cat)}"><span>Tout le salon<br><em>{e(cat)}</em><small>{len(prods)} pièces</small></span></a>
  </div>
  <div class="wrap"><div class="row-bar" aria-hidden="true"><b></b></div></div>
</section>
"""
        chips += f'<li><a href="#{rid}">{e(cat)}</a></li>'
        navl += f'<li><a href="#{rid}"><i></i><span>{e(cat)}</span></a></li>'
    return f"""<div class="dressing" id="collection">
<section class="dress-intro" aria-labelledby="dr-t">
  <div class="wrap">
    <div class="eyebrow">Les collections</div>
    <h2 id="dr-t">Les collections, <em>salon par salon.</em></h2>
    <p>Un salon par collection. Faites glisser les pièces, cliquez pour ouvrir la fiche.</p>
    <ul class="dress-chips">{chips}</ul>
  </div>
</section>
<nav class="dress-nav" aria-label="Les salles"><ol>{navl}</ol></nav>
{rooms}</div>
"""

def v2img(name, fallback):
    return f'/img/v2/{name}.webp' if os.path.exists(os.path.join(ROOT, 'img', 'v2', name + '.webp')) else fallback

def home():
    scenes = [
        ('h2', 'Eve Marly · Maison de lingerie', 'Tout commence <em>par un fil.</em>', "L'esprit des ateliers de couture parisiens, en cinq tableaux.", None),
        ('h2', 'La matière', 'Puis vient <em>la dentelle.</em>', 'Fine, souple, presque impalpable.', None),
        ('h2', 'Le dessin', 'Une ligne, <em>un geste.</em>', 'Le croquis fixe la coupe ; la main la précise.', None),
        ('h2', 'La pièce', 'La création <em>prend corps.</em>', 'Dentelle, satin, transparences : chaque détail compte.', None),
        ('h2', 'La collection', 'À vous <em>de la porter.</em>', 'Parures, bodies, nuisettes et kimonos vous attendent.', ('#collection', 'Découvrir la collection')),
    ]
    sc = ''
    for tag, eb, t, p, cta in scenes:
        btn = f'<a class="btn" href="{cta[0]}">{cta[1]}</a>' if cta else ''
        sc += f'<div class="scene"><div class="eyebrow">{eb}</div><{tag}>{t}</{tag}><p>{p}</p>{btn}</div>\n'
    dots = ''.join(f'<li><button type="button" aria-label="Aller à la scène {i+1}"><i><b></b></i></button></li>' for i in range(5))
    latest = ''.join(post_card(a) for a in ARTICLES[:3])
    P = PRODUCTS_DATA
    first = {}
    for pr in P: first.setdefault(pr['cat'], pr)
    cats = ''.join(f'<a class="cat-t rv" href="/boutique/#{e(c)}"><div class="ph"><img src="{e(first[c]["images"][0])}" alt="" loading="lazy" referrerpolicy="no-referrer"></div><span><b>{e(c)}</b><small>{sum(1 for x in P if x["cat"] == c)} pièces</small></span></a>' for c in SHOP_CATS if c in first)
    seen, feat = set(), []
    for pr in P[1:] + P[:1]:
        if pr['cat'] not in seen: seen.add(pr['cat']); feat.append(pr)
    feat_html = ''.join(product_card(x) for x in feat[:8])
    pimg = lambda k: P[k]['images'][0] if len(P) > k else '/img/atelier.webp'
    a_img = v2img('fenetre-p', pimg(0)); b_img = v2img('flatlay', pimg(1)); c_img = v2img('detail-sq', pimg(2))
    m1 = v2img('fenetre', '/img/atelier.webp'); m2 = v2img('kimono', pimg(30)); m3 = v2img('nuisette', pimg(26))
    words = ['Dentelle', 'Satin', 'Transparences', 'Porte-jarretelles', 'Kimonos', 'Livraison offerte', 'Colis discret']
    mq = ''.join(f'{w}<span>✦</span>' for w in words) * 2
    ld = [{"@context": "https://schema.org", "@type": "WebSite", "name": BRAND, "url": SITE + "/", "inLanguage": "fr-FR"}]
    body = f"""<body>
{nav()}
<main id="contenu">
<div class="splash" aria-hidden="true"><img src="/img/logo-mono.webp" alt="" width="271" height="546"><span>Eve Marly</span></div>
<section class="film" data-frames="{FRAMES}" data-d="/film/d/" data-m="/film/m/" aria-label="Le film Eve Marly">
  <div class="film-stage">
    <canvas aria-hidden="true"></canvas>
    <div class="loader" aria-hidden="true"></div>
    {sc}
    <a class="film-skip" href="#maison-intro">Passer l’introduction</a>
    <div class="film-ui"><ol class="dots">{dots}</ol><span class="film-hint" aria-hidden="true">Faites défiler</span></div>
  </div>
</section>

<section class="hero2" id="maison-intro" aria-labelledby="h-t">
  <div class="wrap">
    <div>
      <div class="eyebrow">Eve Marly · Maison de lingerie</div>
      <h1 id="h-t">L’élégance <em>à fleur de peau.</em></h1>
      <p class="intro">Parures en dentelle, porte-jarretelles, bodies et kimonos de satin : une collection choisie pièce à pièce, dans l’esprit des maisons de couture parisiennes.</p>
      <div class="ctas"><a class="btn solid" href="/boutique/">Découvrir la boutique</a><a class="btn" href="#collection">Entrer dans les salons</a><a class="btn ghost" href="/journal/offrir-de-la-lingerie-guide-cadeau/">Offrir</a></div>
      <ul class="perks"><li>Livraison offerte et suivie</li><li>Colis discret</li><li>Échange de taille</li></ul>
    </div>
    <div class="collage" aria-hidden="true">
      <img class="a" src="{a_img}" alt="" width="650" height="813">
      <img class="b" src="{b_img}" alt="" loading="lazy" referrerpolicy="no-referrer">
      <img class="c" src="{c_img}" alt="" loading="lazy" referrerpolicy="no-referrer">
      <div class="stamp">Ève<br>pour Eve Marly</div>
    </div>
  </div>
</section>
<div class="marquee" aria-hidden="true"><div>{mq}</div></div>

<section class="sec egerie" id="eve" aria-labelledby="eve-t">
  <div class="wrap eg">
    <div class="eg-txt">
      <div class="eyebrow">L'égérie</div>
      <h2 id="eve-t">Ève, <em>le visage de la maison.</em></h2>
      <p>Parisienne, discrète, attachée aux belles matières : Ève incarne l'esprit d'Eve Marly. Elle présente les collections et partage ses rituels, du premier café en kimono de satin à la robe de nuit du soir.</p>
      <a class="btn" href="/boutique/">Voir la collection</a>
    </div>
    <figure class="eg-a rv"><img src="/img/eve/portrait.webp" alt="Ève en kimono de satin ivoire" loading="lazy" width="797" height="990"></figure>
    <figure class="eg-b rv"><img src="/img/eve/salon.webp" alt="Ève en kimono de satin bordeaux" loading="lazy" width="1456" height="813"></figure>
  </div>
</section>

<section class="bd-teaser" aria-labelledby="bdt-t">
  <div class="bdt-imgs" aria-hidden="true">{''.join(f'<img src="{e(p["images"][0])}" alt="" loading="lazy" referrerpolicy="no-referrer">' for p in BOUDOIR_DATA[:5])}</div>
  <div class="bdt-in">
    <p class="bd-k">Collection privée · 18+</p>
    <h2 id="bdt-t">Le <em>Boudoir</em></h2>
    <p>Jarretelles, corsets et transparences. Derrière le rideau de velours, la collection la plus audacieuse de la maison.</p>
    <a class="btn solid" href="/boudoir/">Entrer dans le Boudoir</a>
  </div>
</section>

{dressing_html()}
<section class="sec" id="maison" aria-labelledby="maison-t" style="padding-top:20px">
  <div class="wrap mood">
    <img class="m1 rv" src="{m1}" alt="Une femme en kimono de satin bordeaux dans un boudoir" loading="lazy">
    <div class="txt rv"><div class="eyebrow" id="maison-t">La Maison</div><h2>Le goût <em>du détail.</em></h2><p style="margin:0;color:var(--ivoire-dim)">Eve Marly s’inspire de l’élégance parisienne et de l’esprit des ateliers de couture. Nos pièces sont sélectionnées une à une auprès de fabricants partenaires, pour leurs dentelles, leurs finitions et leur tombé.</p><a class="btn" href="/boutique/" style="justify-self:start">Voir la sélection</a></div>
    <img class="m2 rv" src="{m2}" alt="" loading="lazy" referrerpolicy="no-referrer">
    <img class="m3 rv" src="{m3}" alt="" loading="lazy" referrerpolicy="no-referrer">
  </div>
</section>


<section class="sec" aria-labelledby="mat-t">
  <div class="wrap split">
    <img class="rv" src="{v2img('detail', '/img/dentelle.webp')}" alt="Détail de dentelle noire sur satin" loading="lazy">
    <div>
      <div class="eyebrow">Les matières</div>
      <h2 id="mat-t">Trois matières, choisies <em>pour la peau.</em></h2>
      <dl class="mat">
        <div><dt>Dentelle</dt><dd>Florale ou graphique, fine et souple. La matière de la plupart de nos ensembles et bodies.</dd></div>
        <div><dt>Satin</dt><dd>Fluide et lumineux, pour les nuisettes, les pyjamas et les kimonos.</dd></div>
        <div><dt>Tulle</dt><dd>Un tulle léger, presque invisible, pour les transparences et les finitions.</dd></div>
      </dl>
    </div>
  </div>
</section>

<section class="sec band-bg" id="rituel" aria-labelledby="rit-t">
  <div class="wrap">
    <div class="eyebrow">Le rituel</div>
    <h2 id="rit-t" style="max-width:16ch">De la sélection <em>jusqu'à vous.</em></h2>
    <ol class="steps">
      <li class="rv"><h3>La sélection</h3><p>Des modèles choisis pour leur coupe, leur matière et les avis des clientes.</p></li>
      <li class="rv"><h3>Le suivi</h3><p>Un numéro de suivi pour chaque commande, livrée en 7 à 15 jours ouvrés environ.</p></li>
      <li class="rv"><h3>L'envoi discret</h3><p>Un colis neutre, sans le nom de la marque à l'extérieur.</p></li>
      <li class="rv"><h3>La bonne taille</h3><p>Un guide des tailles précis et un échange simple si la taille ne convient pas.</p></li>
    </ol>
  </div>
</section>

<section class="sec" aria-labelledby="jr-t">
  <div class="wrap">
    <div class="coll-head">
      <div><div class="eyebrow">Le Journal</div><h2 id="jr-t">Conseils, matières <em>&amp; féminité</em></h2></div>
      <a class="btn" href="/journal/">Tous les articles</a>
    </div>
    <div class="posts">{latest}</div>
  </div>
</section>

{waitlist()}
</main>
"""
    write('index.html', head(f'{BRAND} · Maison de lingerie : dentelle, porte-jarretelles et satin',
        'Eve Marly, maison de lingerie : parures en dentelle, porte-jarretelles, bodies, nuisettes et kimonos en satin. Livraison offerte, suivie et discrète.',
        '/', extra_ld=ld, preload=f'<link rel="preload" as="image" href="{a_img}">\n') + body + footer())

def journal():
    filt = '<button type="button" data-cat="all" aria-pressed="true">Tous</button>' + ''.join(
        f'<button type="button" data-cat="{e(c)}" aria-pressed="false">{e(c)}</button>' for c in CATS if any(a['cat'] == c for a in ARTICLES))
    cards = ''.join(post_card(a) for a in ARTICLES)
    ld = [{"@context": "https://schema.org", "@type": "Blog", "name": f"Le Journal {BRAND}", "url": SITE + "/journal/",
           "publisher": {"@type": "Organization", "name": BRAND}},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Accueil", "item": SITE + "/"},
              {"@type": "ListItem", "position": 2, "name": "Journal", "item": SITE + "/journal/"}]}]
    body = f"""<body class="page">
{nav('journal')}
<main id="contenu" class="light">
  <div class="pagehead">
    <p class="crumbs"><a href="/">Accueil</a> / Journal</p>
    <div class="eyebrow">Le Journal</div>
    <h1>Conseils, matières <em style="color:var(--champagne)">&amp; féminité</em></h1>
    <p>Guides des tailles, entretien de la soie et de la dentelle, histoire des savoir-faire et idées cadeaux. Par La Maison Eve Marly.</p>
    <div class="filters" role="group" aria-label="Filtrer par thème">{filt}</div>
  </div>
  <div class="wrap"><div class="posts">{cards}</div></div>
  {waitlist('Recevez nos prochains <em>articles.</em>')}
</main>
"""
    write('journal/index.html', head(f'Le Journal · Conseils lingerie, soie et dentelle | {BRAND}',
        'Guides des tailles, entretien de la soie et de la dentelle, morphologie, cadeaux et féminité : les conseils lingerie de La Maison Eve Marly.',
        '/journal/', extra_ld=ld) + body + footer())

def article(a):
    path = f"/journal/{a['slug']}/"
    others = [x for x in ARTICLES if x['slug'] != a['slug']]
    same = [x for x in others if x['cat'] == a['cat']] + [x for x in others if x['cat'] != a['cat']]
    rel = ''.join(post_card(x) for x in same[:3])
    d = datetime.date.fromisoformat(a['date'])
    mois = ['janvier','février','mars','avril','mai','juin','juillet','août','septembre','octobre','novembre','décembre'][d.month-1]
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": a['title'], "description": a['desc'],
           "image": f"{SITE}/img/{a['img']}.webp", "datePublished": a['date'], "dateModified": a['date'],
           "inLanguage": "fr-FR", "mainEntityOfPage": SITE + path,
           "author": {"@type": "Organization", "name": f"La Maison {BRAND}", "url": SITE + "/"},
           "publisher": {"@type": "Organization", "name": BRAND, "logo": {"@type": "ImageObject", "url": SITE + "/apple-touch-icon.png"}}},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Accueil", "item": SITE + "/"},
              {"@type": "ListItem", "position": 2, "name": "Journal", "item": SITE + "/journal/"},
              {"@type": "ListItem", "position": 3, "name": a['title'], "item": SITE + path}]}]
    body = f"""<body class="page">
{nav('journal')}
<main id="contenu" class="light">
<article class="article">
  <p class="crumbs"><a href="/">Accueil</a> / <a href="/journal/">Journal</a> / {e(a['cat'])}</p>
  <div class="eyebrow">{e(a['cat'])}</div>
  <h1>{e(a['title'])}</h1>
  <p class="meta">Par La Maison {BRAND} · <time datetime="{a['date']}">{d.day} {mois} {d.year}</time> · {a['read']} min de lecture</p>
  <figure class="hero"><img src="/img/{a['img']}.webp" alt="" width="1100" height="614"></figure>
  <div class="prose">{a['body']}</div>
  <aside class="cta-box">
    <div class="eyebrow">Première collection</div>
    <h2>Dentelle, satin et tulle, à prix doux.</h2>
    <a class="btn" href="/boutique/">Découvrir la boutique</a>
  </aside>
</article>
<section class="wrap related" aria-labelledby="rel-t">
  <h2 id="rel-t" style="font-size:34px;margin:0 0 30px">À lire aussi</h2>
  <div class="posts">{rel}</div>
</section>
<div style="height:100px"></div>
</main>
"""
    write(f"journal/{a['slug']}/index.html", head(f"{a['title']} | {BRAND}", a['desc'], path, img=f"/img/{a['img']}.webp", kind='article', extra_ld=ld) + body + footer())

def simple(path, title, desc, h1, content, robots_index=True):
    body = f"""<body class="page">
{nav()}
<main id="contenu" class="light">
<article class="article">
  <p class="crumbs"><a href="/">Accueil</a> / {e(h1)}</p>
  <h1>{e(h1)}</h1>
  <div class="prose">{content}</div>
</article>
<div style="height:120px"></div>
</main>
"""
    write(path.strip('/') + '/index.html' if path != '/404' else '404.html', head(title, desc, path) + body + footer())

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
<p>Ce site n'utilise pas de cookies publicitaires ni de traceurs de mesure d'audience. Aucun bandeau de consentement n'est donc nécessaire à ce jour. Si cela change, cette page sera mise à jour et votre accord vous sera demandé.</p>
<h2>Vos droits</h2>
<p>Vous disposez d'un droit d'accès, de rectification, d'effacement, d'opposition, de limitation et de portabilité de vos données. Pour les exercer, écrivez à <a href="mailto:{EMAIL}">{EMAIL}</a>. Vous pouvez aussi introduire une réclamation auprès de la CNIL (cnil.fr).</p>
<p>Dernière mise à jour : 11 novembre 2026.</p>
""")
    simple('/cgv/', f'Conditions générales de vente | {BRAND}', f'Conditions générales de vente de la boutique {BRAND}.', 'Conditions générales de vente', f"""
<p>La boutique {BRAND} n'est pas encore ouverte : aucune vente n'est réalisée sur ce site pour le moment.</p>
<p>Les conditions générales de vente complètes (prix, commande, paiement sécurisé, livraison, droit de rétractation de 14 jours, échanges, garanties légales) seront publiées sur cette page avant l'ouverture de la boutique.</p>
<p>Pour toute question : <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
""")
    body = f"""<body class="page">
{nav()}
<main id="contenu" class="light">
<article class="article" style="text-align:center;padding-top:60px">
  <div class="eyebrow">Erreur 404</div>
  <h1>Cette page s'est perdue en chemin.</h1>
  <p style="color:var(--ivoire-dim)">L'adresse n'existe pas ou a changé. Revenez à l'accueil ou parcourez le Journal.</p>
  <p style="display:flex;gap:12px;justify-content:center;flex-wrap:wrap;margin-top:30px"><a class="btn" href="/">Accueil</a><a class="btn" href="/journal/">Le Journal</a></p>
</article>
<div style="height:120px"></div>
</main>
"""
    write('404.html', head(f'Page introuvable | {BRAND}', 'Cette page est introuvable.', '/404') .replace('index, follow', 'noindex, follow') + body + footer())


# ---------- Boutique ----------
import math
PRODUCTS_DATA = json.load(open(os.path.join(os.path.dirname(__file__), 'products.json'), encoding='utf-8'))
SHOP_CATS = ['Porte-jarretelles', 'Ensembles', 'Soutiens-gorge', 'Bodies', 'Nuisettes', 'Kimonos', 'Culottes', 'Pyjamas']
COEF = 2.5
BOUDOIR_DATA = json.load(open(os.path.join(os.path.dirname(__file__), 'boudoir.json'), encoding='utf-8'))
BOUDOIR_SUBS = ['Jarretelles', 'Corsets', 'Bodies', 'Transparences', 'Nuits', 'Accessoires']
PRODUCTS_DATA.sort(key=lambda p: SHOP_CATS.index(p['cat']) if p['cat'] in SHOP_CATS else 99)

def sell_price(cost):
    """Prix de vente = coût (produit + livraison) × 2,5, arrondi à x,90 €."""
    return max(9.9, math.ceil(cost * COEF) - 0.10)

def euros(v):
    return f"{v:.2f}".replace('.', ',') + ' €'

def product_card(pr):
    return f"""<a class="card rv" href="/produit/{pr['slug']}/" data-cat="{e(pr['cat'])}" data-price="{sell_price(pr['cost']):.2f}">
  <div class="ph"><img src="{e(pr['images'][0])}" alt="{e(pr['name'])}" loading="lazy" referrerpolicy="no-referrer"></div>
  <div class="meta"><h3>{e(pr['name'])}<small>{e(pr['cat'])}</small></h3><span class="price">{euros(sell_price(pr['cost']))}</span></div>
</a>"""

def shop():
    if not PRODUCTS_DATA: return
    cats = [c for c in SHOP_CATS if any(p['cat'] == c for p in PRODUCTS_DATA)]
    filt = '<button type="button" data-cat="all" aria-pressed="true">Tout</button>' + ''.join(f'<button type="button" data-cat="{e(c)}" aria-pressed="false">{e(c)}</button>' for c in cats)
    cards = ''.join(product_card(p) for p in PRODUCTS_DATA)
    ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": f"Boutique {BRAND}", "url": SITE + "/boutique/"}]
    body = f"""<body class="page">
{nav('boutique')}
<main id="contenu" class="light">
  <div class="pagehead">
    <p class="crumbs"><a href="/">Accueil</a> / Boutique</p>
    <div class="eyebrow">La boutique</div>
    <h1>Toute la <em style="color:var(--champagne)">sélection</em></h1>
    <p>Ensembles en dentelle, bodies, nuisettes et kimonos en satin. Livraison offerte et suivie.</p>
    <div class="filters shop-filters" role="group" aria-label="Filtrer par catégorie">{filt}</div>
  </div>
  <div class="wrap"><div class="grid shop-grid">{cards}</div></div>
  <div style="height:100px"></div>
</main>
"""
    write('boutique/index.html', head(f'Boutique · Lingerie en dentelle et satin | {BRAND}',
        'La boutique Eve Marly : ensembles en dentelle, soutiens-gorge, bodies, nuisettes et kimonos en satin. Livraison offerte et suivie.',
        '/boutique/', extra_ld=ld) + body + footer())
    for p in PRODUCTS_DATA: product_page(p)

def product_page(pr):
    path = f"/produit/{pr['slug']}/"
    price = sell_price(pr['cost'])
    imgs = pr['images']
    thumbs = ''.join(f'<button type="button" class="thumb" data-src="{e(u)}" aria-label="Photo {i+1}"><img src="{e(u)}" alt="" loading="lazy" referrerpolicy="no-referrer"></button>' for i, u in enumerate(imgs))
    def chip(i, c):
        n, im = (c, '') if isinstance(c, str) else (c['n'], c.get('img', ''))
        sw = f'<i class="sw" style="background-image:url({e(im)}_220x220.jpg)" aria-hidden="true"></i>' if im else ''
        di = f' data-img="{e(im)}"' if im else ''
        return f'<label class="chip{" has-sw" if im else ""}"><input type="radio" name="couleur" value="{e(n)}"{di}{" checked" if i == 0 else ""}><span>{sw}{e(n)}</span></label>'
    colors = ''.join(chip(i, c) for i, c in enumerate(pr.get('colors', [])))
    sizes = ''.join(f'<label class="chip"><input type="radio" name="taille" value="{e(t)}"><span>{e(t)}</span></label>' for t in pr.get('sizes', []))
    details = ''.join(f'<li>{e(d)}</li>' for d in pr.get('details', []))
    bd = pr.get('boudoir')
    pool = [x for x in BOUDOIR_DATA if x.get('sub') == pr.get('sub')] if bd else PRODUCTS_DATA
    rel = [x for x in pool if x['cat'] == pr['cat'] and x['slug'] != pr['slug']][:3]
    rel_html = ''.join(bd_card(x, k) for k, x in enumerate(rel)) if bd else ''.join(product_card(x) for x in rel)
    ld = [{"@context": "https://schema.org", "@type": "Product", "name": pr['name'], "image": imgs, "description": pr['desc'],
           "brand": {"@type": "Brand", "name": BRAND}, "category": pr['cat'],
           "offers": {"@type": "Offer", "price": f"{price:.2f}", "priceCurrency": "EUR", "availability": "https://schema.org/PreOrder", "url": SITE + path}},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Accueil", "item": SITE + "/"},
              {"@type": "ListItem", "position": 2, "name": "Boutique", "item": SITE + "/boutique/"},
              {"@type": "ListItem", "position": 3, "name": pr['name'], "item": SITE + path}]}]
    body = f"""<body class="page{' bd-page' if bd else ''}">
{nav('boudoir' if bd else 'boutique')}
{AGE_GATE if bd else ''}
<main id="contenu" class="{'bd-main' if bd else 'light'}">
<div class="wrap">
  <p class="crumbs"><a href="/">Accueil</a> / {'<a href="/boudoir/">Le Boudoir</a> / ' + e(pr.get('sub','')) if bd else '<a href="/boutique/">Boutique</a> / ' + e(pr['cat'])}</p>
  <div class="pdp">
    <div class="pdp-gallery">
      <div class="pdp-main"><img src="{e(imgs[0])}" alt="{e(pr['name'])}" referrerpolicy="no-referrer"></div>
      <div class="pdp-thumbs">{thumbs}</div>
    </div>
    <div class="pdp-info">
      <div class="eyebrow">{'Le Boudoir · ' + e(pr.get('sub','')) if bd else e(pr['cat'])}</div>
      <h1>{e(pr['name'])}</h1>
      <p class="pdp-price">{euros(price)}</p>
      <p class="pdp-desc">{e(pr['desc'])}</p>
      <form class="pdp-form" onsubmit="return false">
        {'<fieldset><legend>Couleur</legend><div class="chips">' + colors + '</div></fieldset>' if colors else ''}
        {'<fieldset><legend>Taille <a href="/journal/comment-choisir-sa-taille-de-soutien-gorge/">Guide des tailles</a></legend><div class="chips">' + sizes + '</div></fieldset>' if sizes else ''}
        <button class="btn pdp-buy" type="button" disabled aria-describedby="pdp-note">Commander</button>
        <p class="note" id="pdp-note">Le paiement en ligne ouvre très bientôt. <a href="/#liste">Être prévenue</a></p>
      </form>
      <ul class="pdp-trust">
        <li>Livraison offerte et suivie, en 7 à 15 jours ouvrés environ</li>
        <li>Colis discret</li>
        <li>Paiement sécurisé</li>
      </ul>
      {'<details open><summary>Détails</summary><ul>' + details + '</ul></details>' if details else ''}
      <details><summary>Entretien</summary><p>Lavage à la main à l'eau froide, séchage à plat. Nos conseils : <a href="/journal/laver-lingerie-en-dentelle/">laver la dentelle</a>, <a href="/journal/entretenir-lingerie-en-soie/">entretenir le satin et la soie</a>.</p></details>
    </div>
  </div>
  {'<section class="related" aria-labelledby="rel-t"><h2 id="rel-t" style="font-size:34px;margin:0 0 30px">Vous aimerez aussi</h2><div class="grid">' + rel_html + '</div></section>' if rel_html else ''}
</div>
<div style="height:100px"></div>
</main>
"""
    write(f"produit/{pr['slug']}/index.html", head(f"{pr['name']} · {euros(price)} | {BRAND}", pr['desc'][:155], path, img=imgs[0], kind='product', extra_ld=ld) + body + footer())

AGE_GATE = """<div class="agegate" id="agegate" role="dialog" aria-modal="true" aria-labelledby="ag-t" hidden>
  <div class="ag-box">
    <img src="/img/logo-mono.webp" alt="" width="271" height="546">
    <p class="ag-k">Le Boudoir</p>
    <h2 id="ag-t">Réservé aux adultes</h2>
    <p>Cette collection présente de la lingerie de séduction portée. Vous devez avoir 18 ans ou plus pour entrer.</p>
    <div class="ag-btns"><button class="btn solid" type="button" id="ag-yes">J'ai 18 ans ou plus, entrer</button><a class="btn ghost" href="/">Quitter</a></div>
  </div>
</div>"""

def bd_card(pr, i):
    price = euros(sell_price(pr['cost']))
    im = pr['images']; alt = im[1] if len(im) > 1 else im[0]
    return f"""<a class="bd-card" href="/produit/{pr['slug']}/" data-sub="{e(pr.get('sub',''))}" style="--i:{i % 6}">
  <span class="bd-ph"><img src="{e(im[0])}" alt="{e(pr['name'])}" loading="lazy" referrerpolicy="no-referrer"><img class="bd-alt" src="{e(alt)}" alt="" loading="lazy" referrerpolicy="no-referrer"><i class="bd-frame" aria-hidden="true"></i></span>
  <span class="bd-meta"><small>{e(pr.get('sub',''))}</small><b>{e(pr['name'])}</b><em>{price}</em></span>
</a>"""

def boudoir():
    if not BOUDOIR_DATA: return
    subs = [c for c in BOUDOIR_SUBS if any(p.get('sub') == c for p in BOUDOIR_DATA)]
    chips = '<button type="button" data-sub="all" aria-pressed="true">Tout <sup>' + str(len(BOUDOIR_DATA)) + '</sup></button>' + ''.join(
        f'<button type="button" data-sub="{e(c)}" aria-pressed="false">{e(c)} <sup>{sum(1 for p in BOUDOIR_DATA if p.get("sub") == c)}</sup></button>' for c in subs)
    order = sorted(BOUDOIR_DATA, key=lambda p: BOUDOIR_SUBS.index(p['sub']) if p['sub'] in BOUDOIR_SUBS else 99)
    cards = ''.join(bd_card(p, k) for k, p in enumerate(order))
    words = ['Désir', 'Dentelle', 'Transparence', 'Jarretelles', 'Satin', 'Corsets', 'Minuit']
    mq = ''.join(f'<span>{w}</span><i>✦</i>' for w in words) * 2
    ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": f"Le Boudoir · {BRAND}", "url": SITE + "/boudoir/"}]
    body = f"""<body class="page bd-page">
{nav('boudoir')}
{AGE_GATE}
<main id="contenu" class="bd-main">
  <section class="bd-hero" aria-labelledby="bd-t">
    <div class="bd-curtain l" aria-hidden="true"></div><div class="bd-curtain r" aria-hidden="true"></div>
    <div class="bd-spot" aria-hidden="true"></div>
    <div class="bd-hero-in">
      <p class="bd-k">Eve Marly · Collection privée</p>
      <h1 id="bd-t"><span>Le</span> <em>Boudoir</em></h1>
      <p class="bd-lead">Jarretelles, corsets, dentelles à cils et voiles transparents. Une collection pensée pour le désir, la confiance et les soirs qui ne regardent que vous.</p>
      <a class="bd-scroll" href="#bd-coll">Entrer <span aria-hidden="true">↓</span></a>
    </div>
    <p class="bd-18" aria-hidden="true">18+</p>
  </section>
  <div class="bd-mq" aria-hidden="true"><div>{mq}</div></div>
  <section class="bd-coll" id="bd-coll" aria-labelledby="bd-c">
    <div class="wrap">
      <div class="bd-head"><h2 id="bd-c">La collection <em>privée</em></h2>
        <div class="bd-chips" role="group" aria-label="Filtrer le Boudoir">{chips}</div></div>
      <div class="bd-grid">{cards}</div>
    </div>
  </section>
  <section class="bd-quote" aria-label="Manifeste">
    <p>« La séduction ne se montre pas,<br><em>elle se devine.</em> »</p>
    <a class="btn" href="/boutique/">Voir toute la boutique</a>
  </section>
</main>
"""
    write('boudoir/index.html', head(f'Le Boudoir · Lingerie de séduction, jarretelles et corsets | {BRAND}',
        'Le Boudoir Eve Marly : parures à jarretelles, corsets, dentelles à cils et nuisettes de séduction. Collection réservée aux adultes. Livraison offerte et discrète.',
        '/boudoir/', extra_ld=ld) + body + footer())
    for p in BOUDOIR_DATA: product_page(p)


def dynamic_files():
    """Fichiers lus par le Worker et l'administration : modèle de fiche produit et catalogue."""
    import re, shutil
    fake = dict(slug='modele-fiche', name='%%NAME%%', cat='%%CAT%%', cost=400.0, images=['%%IMG0%%'], colors=['x'], sizes=['x'], desc='%%DESC%%', details=['x'])
    product_page(fake)
    d = os.path.join(ROOT, 'produit', 'modele-fiche')
    h = open(os.path.join(d, 'index.html'), encoding='utf-8').read()
    shutil.rmtree(d)
    pr = sell_price(400.0)
    h = h.replace(euros(pr), '%%PRICE%%').replace(f'{pr:.2f}', '%%PRICEN%%').replace('modele-fiche', '%%SLUG%%')
    h = re.sub(r'<div class="pdp-thumbs">.*?</div>', '<div class="pdp-thumbs">%%THUMBS%%</div>', h, flags=re.S)
    h = re.sub(r'<fieldset><legend>Couleur</legend>.*?</fieldset>', '%%COLORS%%', h, flags=re.S)
    h = re.sub(r'<fieldset><legend>Taille .*?</fieldset>', '%%SIZES%%', h, flags=re.S)
    h = re.sub(r'<details open><summary>Détails</summary>.*?</details>', '%%DETAILS%%', h, flags=re.S)
    for k in ('THUMBS', 'COLORS', 'SIZES', 'DETAILS', 'PRICE', 'NAME', 'IMG0'): assert f'%%{k}%%' in h, k
    write('assets/fiche-modele.txt', h)
    cat = [dict(slug=p['slug'], name=p['name'], cat=p['cat'], price=sell_price(p['cost']), img=p['images'][0]) for p in PRODUCTS_DATA + BOUDOIR_DATA]
    write('assets/catalogue.json', json.dumps(dict(cats=SHOP_CATS + ['Le Boudoir'], products=cat), ensure_ascii=False))


def seo_files():
    urls = [('/', '1.0', 'weekly'), ('/journal/', '0.8', 'weekly')]
    urls += [(f"/journal/{a['slug']}/", '0.7', 'monthly') for a in ARTICLES]
    if PRODUCTS_DATA:
        urls += [('/boutique/', '0.9', 'daily')] + [(f"/produit/{p['slug']}/", '0.8', 'weekly') for p in PRODUCTS_DATA]
    if BOUDOIR_DATA:
        urls += [('/boudoir/', '0.8', 'weekly')] + [(f"/produit/{p['slug']}/", '0.6', 'weekly') for p in BOUDOIR_DATA]
    urls += [('/mentions-legales/', '0.2', 'yearly'), ('/confidentialite/', '0.2', 'yearly'), ('/cgv/', '0.2', 'yearly')]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    for u, p, c in urls:
        sm += f'  <url><loc>{SITE}{u}</loc><lastmod>{TODAY}</lastmod><changefreq>{c}</changefreq><priority>{p}</priority></url>\n'
    write('sitemap.xml', sm + '</urlset>\n')
    write('robots.txt', f'User-agent: *\nAllow: /\nDisallow: /api/\nDisallow: /admin/\n\nSitemap: {SITE}/sitemap.xml\n')

if __name__ == '__main__':
    home(); journal()
    for a in ARTICLES: article(a)
    shop(); boudoir(); dynamic_files(); legal(); seo_files()
    print('OK', FRAMES, 'images du film,', len(ARTICLES), 'articles')
