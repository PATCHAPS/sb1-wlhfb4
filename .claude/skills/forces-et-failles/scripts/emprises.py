#!/usr/bin/env python3
"""Infographie « Emprises extérieures » : orbite + cartes.

    from emprises import emprises_html
    html = emprises_html(EMPRISES, pays='Singapour')

EMPRISES : [(acteur, points 1-5, 'domaine, domaine', texte_html), ...]
Le texte garde ses sources (<span class="cite">…</span>) ; la dernière phrase, si elle
nuance (« n’est pas », « ne … pas », « sans »), devient la « Limite » de la carte.
Toutes les informations du tableau d'origine sont conservées : acteur, points,
domaines, mécanisme, limite, sources, et la note de méthode.
"""
import math, re
from html import escape

DRAPEAUX = {'États-Unis':'🇺🇸','Malaisie':'🇲🇾','Chine':'🇨🇳','Taïwan':'🇹🇼','Allemagne':'🇩🇪','France':'🇫🇷',
 'Japon':'🇯🇵','Inde':'🇮🇳','Russie':'🇷🇺','Royaume-Uni':'🇬🇧','Australie':'🇦🇺','Indonésie':'🇮🇩','Thaïlande':'🇹🇭',
 'Viêt Nam':'🇻🇳','Vietnam':'🇻🇳','Philippines':'🇵🇭','Corée du Sud':'🇰🇷','Singapour':'🇸🇬','Brunei':'🇧🇳','Cambodge':'🇰🇭',
 'Laos':'🇱🇦','Birmanie':'🇲🇲','Myanmar':'🇲🇲','Timor oriental':'🇹🇱','Portugal':'🇵🇹','Arabie saoudite':'🇸🇦',
 'Émirats arabes unis':'🇦🇪','Qatar':'🇶🇦','Turquie':'🇹🇷','Italie':'🇮🇹','Espagne':'🇪🇸','Pays-Bas':'🇳🇱','Canada':'🇨🇦',
 'Brésil':'🇧🇷','Nouvelle-Zélande':'🇳🇿','Union européenne':'🇪🇺','Hong Kong':'🇭🇰'}
NUANCE = re.compile(r"\bn[’']\w+ pas\b|\bne \w+ pas\b|\bsans\b|\bn[’']équivaut\b|\bne décrit\b", re.I)
NIVEAUX = {1:'marginale', 2:'modérée', 3:'notable', 4:'forte', 5:'déterminante'}

def _decoupe(texte):
    cite = ''
    m = re.search(r'\s*(<span class="cite">.*</span>)\s*$', texte, re.S)
    if m:
        cite, texte = m.group(1), texte[:m.start()]
    phrases = re.split(r'(?<=[.!?])\s+(?=[A-ZÀ-ÖÉ])', texte.strip())
    if len(phrases) > 1 and NUANCE.search(re.sub(r'<[^>]+>', '', phrases[-1])):
        return ' '.join(phrases[:-1]), phrases[-1], cite
    return texte.strip(), '', cite

def _jauge(n):
    return ('<span class="emp-jauge" role="img" aria-label="Emprise %d sur 5, %s">' % (n, NIVEAUX[n])
            + ''.join('<i class="%s"></i>' % ('on' if k < n else '') for k in range(5)) + '</span>')

def _creneaux(k):
    """Ordre des places autour du centre : les acteurs de même rang s'écartent au lieu de s'agglutiner."""
    pas = next(p for p in range(k // 2 + 1, k + 1) if math.gcd(p, k) == 1) if k > 2 else 1
    return [(j * pas) % k for j in range(k)]

def _orbite(rows, pays):
    k = len(rows)
    # Anneaux circulaires : une même cote place les acteurs à la même distance du centre.
    anneaux = {n: (r, r) for n, r in ((n, 70 + (5 - n) * (46 if k <= 8 else 50)) for n in range(1, 6))}
    nmin = min(max(1, min(5, r[1])) for r in rows)
    W, H = 2 * (anneaux[nmin][0] + 175), 2 * (anneaux[nmin][1] + 38)
    cx, cy = W // 2, H // 2
    ident = 'emp-' + re.sub(r'[^a-z]', '', pays.lower())[:12]
    desc = ' ; '.join('%s, emprise %d sur 5 (%s), domaines : %s' % (r[0], r[1], NIVEAUX[max(1, min(5, r[1]))], r[2])
                      for r in sorted(rows, key=lambda r: -r[1]))
    svg = ['<svg class="emp-orbite" viewBox="0 0 %d %d" role="img" aria-labelledby="%s-t %s-d">'
           '<title id="%s-t">Emprises extérieures sur %s, de 1 à 5 points : plus un acteur est proche du centre, plus son emprise est forte.</title>'
           '<desc id="%s-d">%s.</desc>' % (W, H, ident, ident, ident, escape(pays), ident, escape(desc))]
    niveaux = sorted({max(1, min(5, r[1])) for r in rows}, reverse=True)
    for n in niveaux:
        rx, ry = anneaux[n]
        svg.append('<ellipse class="emp-anneau" cx="%d" cy="%d" rx="%d" ry="%d"/>' % (cx, cy, rx, ry))
    ordre = sorted(range(k), key=lambda i: -rows[i][1])
    places = _creneaux(k)
    pos = {}
    for j, i in enumerate(ordre):
        n = max(1, min(5, rows[i][1]))
        a = -math.pi / 2 + 2 * math.pi * places[j] / k + math.pi / (2 * k)
        rx, ry = anneaux[n]
        pos[i] = (cx + rx * math.cos(a), cy + ry * math.sin(a), a, n)
    for i, (x, y, a, n) in pos.items():
        svg.append('<line class="emp-lien s%d" x1="%d" y1="%d" x2="%.0f" y2="%.0f"/>' % (n, cx, cy, x, y))
    mots = pays.split()
    if len(pays) > 10 and len(mots) > 1:
        lab = '<tspan x="%d" dy="-0.2em">%s</tspan><tspan x="%d" dy="1.15em">%s</tspan>' % (cx, escape(mots[0]), cx, escape(' '.join(mots[1:])))
    else:
        lab = escape(pays)
    svg.append('<circle class="emp-centre" cx="%d" cy="%d" r="40"/><text class="emp-centre-lab" x="%d" y="%d">%s</text>' % (cx, cy, cx, cy + 4, lab))
    for i, (x, y, a, n) in pos.items():
        nom = rows[i][0]
        r = 9 + 3 * n
        c, s_ = math.cos(a), math.sin(a)
        if abs(c) < 0.35:   # en haut ou en bas : l'étiquette se centre au-dessus ou au-dessous
            tx, ty, ancre = x, y + (r + 14 if s_ > 0 else -(r + 6)), 'middle'
        else:
            tx, ty, ancre = x + (r + 7) * (1 if c > 0 else -1), y + 5, 'start' if c > 0 else 'end'
        svg.append('<g class="emp-noeud s%d"><circle cx="%.0f" cy="%.0f" r="%d"/><text class="emp-noeud-n" x="%.0f" y="%.0f">%d</text>'
                   '<text class="emp-noeud-lab" x="%.0f" y="%.0f" text-anchor="%s">%s %s</text></g>'
                   % (n, x, y, r, x, y + 5, rows[i][1], tx, ty, ancre, DRAPEAUX.get(nom, ''), escape(nom)))
    svg.append('</svg>')
    return ''.join(svg)

def emprises_html(rows, pays, legende='Emprises extérieures · appréciation SAPERE, de 1 à 5 points', note=None):
    cartes = []
    for nom, n, dom, texte in rows:
        meca, lim, cite = _decoupe(texte)
        doms = ''.join('<li>%s</li>' % (d.strip()[0].upper() + d.strip()[1:]) for d in re.split(r',\s*|\s+et\s+', dom) if d.strip())
        cartes.append(
            '<li class="emp-carte s%d"><div class="emp-tete"><span class="emp-drapeau" aria-hidden="true">%s</span>'
            '<strong class="emp-nom">%s</strong>%s<span class="emp-niveau">%s</span></div>'
            '<ul class="emp-domaines" aria-label="Domaines">%s</ul><p class="emp-meca">%s</p>%s%s</li>'
            % (n, DRAPEAUX.get(nom, ''), nom, _jauge(n), NIVEAUX[n], doms, meca,
               ('<p class="emp-limite"><b>Limite</b> %s</p>' % lim) if lim else '', cite))
    note = note or ('Les points combinent dépendance technologique, exposition financière, poids commercial et capacité de pression '
                    'politique. Ce sont des appréciations explicites, pas des parts de marché. Les mêmes acteurs et points figurent '
                    'dans le dossier MASTER et la page PUBLIC.')
    return ('<figure class="emp"><figcaption class="emp-legende">%s</figcaption>%s<p class="emp-lecture">Plus un acteur est proche du centre, plus son emprise est forte ; l’épaisseur du trait suit le nombre de points.</p>'
            '<ol class="emp-grille">%s</ol><p class="emp-note">%s</p></figure>'
            % (legende, _orbite(rows, pays), ''.join(cartes), note))
