"""Chapeau en cartes avec icône, et menu d'ancres de la page publique.

    from chapeau_nav import chapeau_cartes, menu
    public = chapeau_cartes(public, [('III', 'Titre de la carte 1'), ('V', 'Titre de la carte 2')])
    public = menu(public)

chapeau_cartes : dans le hero, chaque paragraphe .lede devient une carte (.vg-carte) qui
porte un pictogramme de pilier (assets/pil-icons.json) et un titre court. Les cartes
sont posées dans une .power-grid : deux colonnes sur ordinateur, une sur mobile.
menu : pose une ancre sur chaque section repérée par son étiquette et insère, juste
après le hero, une barre .nav qui suit l'ordre de la page.
"""
import json
import re
from pathlib import Path

ICONES = json.loads((Path(__file__).resolve().parent.parent / 'assets' / 'pil-icons.json').read_text(encoding='utf-8'))

# étiquette de section -> (ancre, libellé du menu)
FACULTATIVES = {'tendances'}

ANCRES = [
    ('L’essentiel', 'essentiel', 'L’essentiel'),
    ('Repères', 'reperes', 'Repères'),
    ('Neuf piliers', 'piliers', 'Neuf piliers'),
    ('Commerce', 'commerce', 'Commerce'),
    ('Tendances', 'tendances', 'Tendances'),
    ('Réseaux', 'reseaux', 'Réseaux'),
    ('Forces et failles', 'forces-failles', 'Forces et failles'),
    ('Les verrous', 'verrous', 'Verrous'),
    ('Emprises extérieures', 'emprises', 'Emprises'),
    ('Voisinage', 'voisinage', 'Voisinage'),
    ('Verdict', 'verdict', 'Verdict'),
]


def _picto(roman):
    return ('<svg class="vg-picto" viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" '
            'stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="%s"/></svg>' % ICONES[roman]['path'])


def chapeau_cartes(public, cartes):
    i = public.index('<header class="hero"')
    j = public.index('</header>', i)
    hero = public[i:j]
    # un paragraphe logé dans un encadré titré (repère historique) : l'encadré cède la place à la carte
    encadres = {}
    for m in re.finditer(r'<div class="legend-full"( id="[^"]*")?><div class="micro-title">(.*?)</div>(<p class="lede">.*?</p>)</div>', hero, flags=re.S):
        encadres[m.group(3)] = (m.group(1) or '', m.group(2))
        hero = hero.replace(m.group(0), m.group(3))
    ledes = re.findall(r'<p class="lede">.*?</p>', hero, flags=re.S)
    assert len(ledes) == len(cartes), (len(ledes), len(cartes))
    a = hero.index(ledes[0])
    b = hero.index(ledes[-1]) + len(ledes[-1])
    reste = hero[a:b]
    for l in ledes:
        reste = reste.replace(l, '', 1)
    assert not reste.strip(), 'chapeau non contigu'
    bloc = ('<div class="power-grid chapeau">' if len(cartes) > 1 else '<div class="chapeau">') + ''.join(
        '<div class="vg-carte"%s><div class="vg-tete">%s<strong class="vg-titre">%s</strong></div>%s</div>'
        % (encadres.get(l, ('', ''))[0], _picto(r), t or encadres[l][1], l) for (r, t), l in zip(cartes, ledes)) + '</div>'
    return public[:i] + hero[:a] + bloc + hero[b:] + public[j:]


def menu(public):
    liens = []
    for label, ancre, texte in ANCRES:
        motif = '<section class="section"><div class="section-head"><div><div class="section-label">' + label + '</div>'
        n = public.count(motif)
        if n == 0:
            motif = '<section class="section" id="' + ancre + '"><div class="section-head"><div><div class="section-label">' + label + '</div>'
            n = public.count(motif)
            if n == 0 and ancre in FACULTATIVES:
                continue
            assert n == 1, (label, n)
        else:
            assert n == 1, (label, n)
            public = public.replace(motif, motif.replace('<section class="section">', '<section class="section" id="' + ancre + '">'))
        liens.append((public.index(motif.replace('<section class="section">', '<section class="section" id="' + ancre + '">')), ancre, texte))
    liens.sort()
    nav = '<nav class="nav" aria-label="Sommaire de la fiche"><span class="nav-titre">Sommaire</span>' + ''.join(
        '<a href="#%s">%s</a>' % (a, t) for _, a, t in liens) + '</nav>'
    j = public.index('</header>') + len('</header>')
    return public[:j] + nav + public[j:]


# pictogrammes des repères chiffrés (trait 1,5, grille 24)
PICTOS_REPERES = {
    'PIB nominal': ICONES['I']['path'],
    'PIB en PPA': ICONES['IV']['path'],
    'marchandises': 'M3 17.5h18l-2.2 3H5.2zM5.5 17.5v-5h13v5M8.5 12.5V9h7v3.5M12 9V5.5',
    'services': 'M8 7V5.5A1.5 1.5 0 0 1 9.5 4h5A1.5 1.5 0 0 1 16 5.5V7M3.75 7h16.5v11.5H3.75zM3.75 12.5h16.5M12 11.5v2',
    'Réserves': 'M9 12.75 11.25 15 15 9.75M12 2.714A11.959 11.959 0 0 1 3.598 6 11.99 11.99 0 0 0 3 9.749c0 5.592 3.824 10.29 9 11.623 5.176-1.332 9-6.03 9-11.622 0-1.31-.21-2.571-.598-3.751h-.152c-3.196 0-6.1-1.248-8.25-3.285Z',
    'Recherche': ICONES['VII']['path'],
    'énergétique': 'M12 3s6 7 6 11a6 6 0 0 1-12 0c0-4 6-11 6-11z',
    'Fécondité': ICONES['III']['path'],
    'alimentaire': 'M12 21V9M12 9c0-3 2-5 5-5 0 3-2 5-5 5zM12 13c0-3-2-5-5-5 0 3 2 5 5 5zM12 17c0-2.5 2-4 4.5-4 0 2.5-2 4-4.5 4z',
}


def _picto_repere(label):
    for cle, d in PICTOS_REPERES.items():
        if cle in label:
            return ('<svg class="kpi-picto" viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" '
                    'stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">'
                    '<path d="%s"/></svg>' % d)
    return ''


def reperes_cartes(public, note=None):
    """Repères : PIB en grandes cartes, services sur fond lavé, un pictogramme par carte,
    une note de périmètre facultative sous la grille."""
    debut = public.index('<div class="section-label">Repères</div>')
    i = public.index('<div class="kpis">', debut)
    j = public.index('</section>', i)
    bloc = public[i:j]

    def carte(m):
        html = m.group(0)
        label = re.sub(r'<[^>]+>', '', m.group(1))
        cls = 'kpi'
        if label.startswith('PIB'):
            cls += ' kpi-large'
        if 'services' in label:
            cls += ' kpi-service'
        tete = '<div class="kpi-head">' + m.group(0)[len('<div class="kpi">'):m.end(1) - m.start(0) + len('</div>')] + _picto_repere(label) + '</div>'
        return '<div class="' + cls + '">' + tete

    bloc2, n = re.subn(r'<div class="kpi"><div class="kpi-label">(.*?)</div>', carte, bloc)
    assert n >= 8, n
    if note:
        k = bloc2.rindex('</div>') + len('</div>')
        bloc2 = bloc2[:k] + '<p class="kpi-note">' + note + '</p>' + bloc2[k:]
    return public[:i] + bloc2 + public[j:]


PICTOS_IDEES = {
    'puce': 'M8.25 3v1.5M4.5 8.25H3m18 0h-1.5M4.5 12H3m18 0h-1.5m-15 3.75H3m18 0h-1.5M8.25 19.5V21M12 3v1.5m0 15V21m3.75-18v1.5m0 15V21m-9-1.5h10.5a2.25 2.25 0 0 0 2.25-2.25V6.75a2.25 2.25 0 0 0-2.25-2.25H6.75A2.25 2.25 0 0 0 4.5 6.75v10.5a2.25 2.25 0 0 0 2.25 2.25Zm.75-12h9v9h-9v-9Z',
    'goutte': 'M12 3s6 7 6 11a6 6 0 0 1-12 0c0-4 6-11 6-11z',
    'flamme': 'M12 21a6 6 0 0 0 6-6c0-4-3-6-4-9-1 2-2 3-3.5 3.5C10 7 9.5 5.5 9 4c-2 3-3 6-3 11a6 6 0 0 0 6 6z',
    'personnes': ICONES['III']['path'],
    'balance': ICONES['VIII']['path'],
    'bouclier': 'M12 2.714A11.959 11.959 0 0 1 3.598 6 11.99 11.99 0 0 0 3 9.749c0 5.592 3.824 10.29 9 11.623 5.176-1.332 9-6.03 9-11.622 0-1.31-.21-2.571-.598-3.751h-.152c-3.196 0-6.1-1.248-8.25-3.285Z',
    'reseau': 'M9.5 12a2.5 2.5 0 1 0 5 0 2.5 2.5 0 1 0-5 0M6.5 6.5l3.7 3.7M17.5 6.5l-3.7 3.7M6.5 17.5l3.7-3.7M17.5 17.5l-3.7-3.7M3.5 3.5h3v3h-3zM17.5 3.5h3v3h-3zM3.5 17.5h3v3h-3zM17.5 17.5h3v3h-3z',
    'horloge': 'M12 6v6h4.5m4.5 0a9 9 0 1 1-18 0 9 9 0 0 1 18 0Z',
    'billet': ICONES['I']['path'],
    'vague': 'M2 16c2 0 2-1.5 4-1.5S8 16 10 16s2-1.5 4-1.5 2 1.5 4 1.5 2-1.5 4-1.5M2 20c2 0 2-1.5 4-1.5S8 20 10 20s2-1.5 4-1.5 2 1.5 4 1.5 2-1.5 4-1.5M8 12l4-8 4 8',
}


def six_idees_cartes(public, pictos):
    """L'essentiel : les six idées en cartes compactes, pictogramme et titre sur une ligne,
    numéro à droite, texte dessous."""
    debut = public.index('<div class="section-label">L’essentiel</div>')
    i = public.index('<div class="verdict-grid">', debut)
    j = public.index('</section>', i)
    cartes = re.findall(r'<div class="verdict"><div class="eyebrow">(\d\d)</div><strong>(.*?)</strong><p>(.*?)</p></div>', public[i:j], flags=re.S)
    assert len(cartes) == len(pictos) == 6, (len(cartes), len(pictos))
    html = '<ul class="idees">' + ''.join(
        '<li class="idee"><div class="idee-tete"><svg class="idee-picto" viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" '
        'stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="%s"/></svg>'
        '<strong class="idee-titre">%s</strong><span class="idee-num">%s</span></div><p class="idee-texte">%s</p></li>'
        % (PICTOS_IDEES[pi], t, n, x) for pi, (n, t, x) in zip(pictos, cartes)) + '</ul>'
    k = public.index('</div>', public.rindex('</p></div>', i, j) + len('</p></div>')) + len('</div>')
    return public[:i] + html + public[k:]

PICTOS_IDEES['courbe'] = 'M3 3v18h18M7 15l4-4 3 3 5-6'
PICTOS_IDEES['livre'] = ('M12 6.042A8.967 8.967 0 0 0 6 3.75c-1.052 0-2.062.18-3 .512v14.25A8.987 8.987 0 0 1 6 18c2.305 0 4.408.867 6 2.292'
                         'm0-14.25a8.966 8.966 0 0 1 6-2.292c1.052 0 2.062.18 3 .512v14.25A8.987 8.987 0 0 0 18 18a8.967 8.967 0 0 0-6 2.292m0-14.25v14.25')


def _idee(picto, titre, etiquette, texte):
    return ('<li class="idee"><div class="idee-tete"><svg class="idee-picto" viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" '
            'stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="%s"/></svg>'
            '<strong class="idee-titre">%s</strong><span class="idee-num">%s</span></div><p class="idee-texte">%s</p></li>'
            % (PICTOS_IDEES[picto], titre, etiquette, texte))


def trajectoire_cartes(public, histoire=None):
    """Cartouche sous le hero : la trajectoire en carte compacte avec icône, et, si la fiche
    en a un, le repère historique à côté (la section du même nom est alors retirée).
    histoire = (titre, texte)."""
    m = re.search(r'<div class="verdict-grid"><div class="verdict trajectory"><div class="eyebrow">Trajectoire</div>'
                  r'<strong>(.*?)</strong><p>(.*?)</p></div></div>', public, flags=re.S)
    assert m, 'cartouche trajectoire introuvable'
    cartes = [_idee('courbe', m.group(1), 'Trajectoire', m.group(2))]
    if histoire:
        cartes.append(_idee('livre', histoire[0], 'Repère historique', histoire[1]))
        # l'ancien repère, en section ou en encadré du chapeau, cède la place à la carte
        public, n = re.subn(r'<section class="section"><div class="section-head"><div><div class="section-label">Repère historique</div>.*?</section>',
                            '', public, count=1, flags=re.S)
    bloc = ('<div class="verdict-grid"><ul class="idees %s">' % ('idees-duo' if histoire else 'idees-solo')
            + ''.join(cartes) + '</ul></div>')
    return public[:m.start()] + bloc + public[m.end():]


def ivoire(public):
    """Habillage ivoire : la fiche prend la classe .ivoire, le titre du hero passe dans un
    bandeau (.hero-titre) jusqu’au chapeau, et la mention sous le cartouche est retirée."""
    assert public.count('<article class="sheet">') == 1
    public = public.replace('<article class="sheet">', '<article class="sheet ivoire">')
    public = public.replace('<span class="stamp-key">Évaluation éditoriale documentée, non mesure statistique</span>', '', 1)
    i = public.index('<header class="hero">') + len('<header class="hero">')
    j = public.index('<div class="power-grid chapeau">', i)
    return public[:i] + '<div class="hero-titre">' + public[i:j] + '</div>' + public[j:]


PICTOS_VERROUS = {
    'Le blocage': 'M16.5 10.5V6.75a4.5 4.5 0 1 0-9 0v3.75m-.75 11.25h10.5a2.25 2.25 0 0 0 2.25-2.25v-6.75a2.25 2.25 0 0 0-2.25-2.25H6.75a2.25 2.25 0 0 0-2.25 2.25v6.75a2.25 2.25 0 0 0 2.25 2.25Z',
    'La transmission': 'M7.5 21 3 16.5m0 0L7.5 12M3 16.5h13.5m0-13.5L21 7.5m0 0L16.5 12M21 7.5H7.5',
    'Les amortisseurs': PICTOS_IDEES['bouclier'] + 'M9 12.75 11.25 15 15 9.75',
    'Le déblocage': 'M13.5 10.5V6.75a4.5 4.5 0 1 1 9 0v3.75M3.75 21.75h10.5a2.25 2.25 0 0 0 2.25-2.25v-6.75a2.25 2.25 0 0 0-2.25-2.25H3.75a2.25 2.25 0 0 0-2.25 2.25v6.75a2.25 2.25 0 0 0 2.25 2.25Z',
}
LOUPE = 'm21 21-5.197-5.197m0 0A7.5 7.5 0 1 0 5.196 5.196a7.5 7.5 0 0 0 10.607 10.607Z'


def _svg(d):
    return ('<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" '
            'stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="%s"/></svg>' % d)


def verrous_etapes(public):
    """Les verrous : les lignes du verrou deviennent des étapes numérotées avec pictogramme,
    reliées par des flèches ; l’hypothèse à documenter passe en encadré pointillé avec une loupe."""
    i = public.index('<section class="section" id="verrous">')
    j = public.index('</section>', i)
    sec = public[i:j]
    n = [0]

    def etape(m):
        n[0] += 1
        titre, texte = m.group(1), m.group(2).strip()
        cls = ' ve-bloque' if titre == 'Le blocage' else ''
        return ('<li class="verrou-etape%s"><span class="ve-num">%02d</span><span class="ve-picto">%s</span>'
                '<strong class="ve-titre">%s</strong><div class="ve-texte">%s</div></li>'
                % (cls, n[0], _svg(PICTOS_VERROUS[titre]), titre, texte))

    sec2 = re.sub(r'<div class="factline"><strong>(.*?)</strong><span>(.*?)</span></div>(?=<div class="factline">|</div>)',
                  etape, sec, flags=re.S)
    assert n[0] == 4, n[0]
    a = sec2.index('<li class="verrou-etape')
    b = sec2.rindex('</li>') + len('</li>')
    sec2 = sec2[:a] + '<ol class="verrou-etapes">' + sec2[a:b] + '</ol>' + sec2[b:]
    k = sec2.find('<div class="power-card verrous"><h3>Hypothèse à documenter')
    if k >= 0:  # l'hypothèse à documenter est facultative (fiche Japon : aucune)
        sec2 = (sec2[:k] + '<div class="power-card verrous verrou-hypothese"><div class="vh-tete"><span class="vh-picto">'
                + _svg(LOUPE) + '</span><h3>' + sec2[k + len('<div class="power-card verrous"><h3>'):])
        sec2 = sec2.replace('</h3><p>Ce n’est pas un verrou constaté', '</h3></div><p>Ce n’est pas un verrou constaté', 1)
        assert '<div class="vh-tete">' in sec2 and '</h3></div><p>Ce n’est pas' in sec2
    return public[:i] + sec2 + public[j:]


FLECHE_HAUT = 'M2.25 18 9 11.25l4.306 4.306a11.95 11.95 0 0 1 5.814-5.518l2.74-1.22m0 0-5.94-2.281m5.94 2.28-2.28 5.941'
FLECHE_BAS = 'M2.25 6 9 12.75l4.286-4.286a11.948 11.948 0 0 1 4.306 6.43l.776 2.898m0 0 3.182-5.511m-3.182 5.51-5.511-3.181'
ALERTE = ('M12 9v3.75m-9.303 3.376c-.866 1.5.217 3.374 1.948 3.374h14.71c1.73 0 2.813-1.874 1.948-3.374L13.949 3.378c-.866-1.5-3.032-1.5-3.898 0L2.697 16.126Z'
          'M12 15.75h.007v.008H12v-.008Z')


def bascules_cartes(public):
    """Bascules : scénarios favorable et défavorable en deux cartes avec flèche, risque politique
    en ligne d’alerte. Voisinage : un filet entre chaque voisin."""
    i = public.index('<div class="section-label">Bascules</div>')
    j = public.index('</section>', i)
    sec = public[i:j]
    def carte(m, cls, d):
        return ('<div class="scenario %s"><span class="sc-picto">%s</span><p>%s</p></div>' % (cls, _svg(d), m))
    fav = re.search(r'<p>(<strong>Scénario favorable\.</strong>.*?)</p>', sec, re.S)
    defa = re.search(r'<p>(<strong>Scénario défavorable\.</strong>.*?)</p>', sec, re.S)
    pol = re.search(r'<p>(<strong>Un risque [^<]*\.</strong>.*?)</p>', sec, re.S)  # politique (Corée), naturel (Japon)…
    assert fav and defa and pol
    bloc = ('<div class="scenarios scenarios-duo">' + carte(fav.group(1), 'good', FLECHE_HAUT)
            + carte(defa.group(1), 'bad', FLECHE_BAS) + '</div>'
            + '<div class="alerte-ligne"><span class="al-picto">' + _svg(ALERTE) + '</span><p>' + pol.group(1) + '</p></div>')
    sec = sec[:fav.start()] + bloc + sec[pol.end():]
    assert defa.start() > fav.start() and pol.start() > defa.start()
    public = public[:i] + sec + public[j:]
    # voisinage
    i = public.index('<section class="section" id="voisinage">')
    j = public.index('</section>', i)
    sec = public[i:j]
    ps = list(re.finditer(r'<p><strong>[^<]+\.</strong>.*?</p>', sec, re.S))
    if len(ps) >= 3:
        a, b = ps[0].start(), ps[-1].end()
        sec = sec[:a] + '<div class="voisins">' + sec[a:b] + '</div>' + sec[b:]
        public = public[:i] + sec + public[j:]
    return public
