# -*- coding: utf-8 -*-
"""Lit build/journal/*.txt (écriture simplifiée) et renvoie les articles au format de articles.py.
=== adresse | titre | rubrique | image   > description   ! réponse courte   ## titre   ### sous-titre   - liste   1. étapes   | tableau |   ?? question
Une première ligne « date: AAAA-MM-JJ » donne la date des articles du fichier ; les plus récents passent devant."""
import glob, html, os, re
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'journal')
DATE = '2026-12-24'
def inl(t):
    t = html.escape(t, quote=False)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    t = re.sub(r'\[(.+?)\]\((http.+?)\)', r'<a href="\2" rel="noopener">\1</a>', t)
    return re.sub(r'\[(.+?)\]\((/.*?)\)', r'<a href="\1">\1</a>', t).replace("'", '’')
def bloc(ls):
    o, i = [], 0
    while i < len(ls):
        l = ls[i]
        if l.startswith('### '): o.append(f'<h3>{inl(l[4:])}</h3>')
        elif l.startswith('## '): o.append(f'<h2>{inl(l[3:])}</h2>')
        elif l.startswith('- ') or re.match(r'\d+\. ', l):
            t = 'ul' if l[0] == '-' else 'ol'; it = []
            while i < len(ls) and (ls[i].startswith('- ') if t == 'ul' else re.match(r'\d+\. ', ls[i])): it.append(f"<li>{inl(re.sub(r'^(- |[0-9]+[.] )', '', ls[i]))}</li>"); i += 1
            o.append(f'<{t}>{"".join(it)}</{t}>'); continue
        elif l.startswith('|'):
            r = []
            while i < len(ls) and ls[i].startswith('|'): r.append([inl(c.strip()) for c in ls[i].strip().strip('|').split('|')] if not ls[i].startswith('| |') else [''] + [inl(c.strip()) for c in ls[i][3:].strip().strip('|').split('|')]); i += 1
            assert len({len(x) for x in r}) == 1, r
            o.append('<div class="tablewrap"><table><thead><tr>' + ''.join(f'<th>{c}</th>' for c in r[0]) + '</tr></thead><tbody>' + ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in x) + '</tr>' for x in r[1:]) + '</tbody></table></div>'); continue
        else: o.append(f'<p>{inl(l)}</p>')
        i += 1
    return '\n'.join(o)
def lire():
    out = []; lus = []
    for f in sorted(glob.glob(os.path.join(D, '*.txt'))):
        t = open(f, encoding='utf-8').read(); m = re.match(r'date: (\S+)', t); lus.append((m.group(1) if m else DATE, t))
    lus.sort(key=lambda x: x[0], reverse=True)
    for jour, t in lus:
        for part in re.split(r'^=== ', t, flags=re.M)[1:]:
            ls = [x.rstrip() for x in part.split('\n') if x.strip()]
            slug, titre, cat, img = [x.strip() for x in ls[0].split(' | ')]
            assert ls[1][0] == '>' and ls[2][0] == '!', slug
            corps, faq, k = [], [], 3
            while k < len(ls):
                if ls[k].startswith('?? '): faq.append((ls[k][3:], ls[k + 1])); k += 2
                else: corps.append(ls[k]); k += 1
            body = f'<p class="bref"><strong>En bref.</strong> {inl(ls[2][2:])}</p>\n' + bloc(corps) + '<h2>Questions fréquentes</h2>' + ''.join(f'<h3>{inl(q)}</h3><p>{inl(r)}</p>' for q, r in faq)
            mots = len(re.sub(r'<[^>]+>', ' ', body).split())
            out.append(dict(slug=slug, title=titre.replace("'", '’'), desc=ls[1][2:].replace("'", '’'), cat=cat, img='j/' + img, date=jour, read=max(2, round(mots / 200)), body=body, faq=[(q.replace("'", '’'), re.sub(r'<[^>]+>', '', inl(r))) for q, r in faq], mots=mots))
    # Jamais deux fois la même photo à la suite dans le Journal
    res = []
    while out: k = next((i for i, a in enumerate(out) if a['img'] not in [x['img'] for x in res[-3:]]), 0); res.append(out.pop(k))
    return res
