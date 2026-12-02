# -*- coding: utf-8 -*-
"""Bande de distribution régionale : ce qui remplace le rail de jetons au-delà de six pays.

La feuille publique le dit dans son commentaire : le rail a été dessiné pour six
pays ; à quatorze, il se replie et l'oeil ne tient plus les nombres. La bande
montre la DISTRIBUTION de la région sur les cinq niveaux de l'échelle, le niveau
du pays courant, et son rang en clair. Le contrôle « bande_perimee » du moteur
la recalcule depuis les MASTER.

Constaté le 18 septembre 2026 : les cinq premières fiches d'Afrique de l'Est
portaient encore le rail de quatorze jetons. Ce module est la source unique ;
les générateurs l'appellent, ils ne recopient pas la bande.

Il ajoute aussi, en tête de la matrice synthétique, la mention de défilement
« .mx-hint » que la feuille affiche sous 640 px et qu'aucun générateur ne posait.
"""
import re
from decimal import Decimal, ROUND_HALF_UP

NIV = [('n1', 'Solidement ancré', Decimal('4.0'), Decimal('5.01')),
       ('n2', 'Résilient sous contrainte', Decimal('3.0'), Decimal('4.0')),
       ('n3', 'Sous tension structurelle', Decimal('2.5'), Decimal('3.0')),
       ('n4', 'Fragile et dépendant', Decimal('1.5'), Decimal('2.5')),
       ('n5', 'Défaillance critique', Decimal('0'), Decimal('1.5'))]

def _dixieme(x):
    return Decimal(x).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP)

def _ordinal(n):
    return '%dre' % n if n == 1 else '%de' % n

def bande(rangs_txt, iso, legende, suite):
    """HTML de la bande. `suite` : la phrase qui suit « Ne sur N » (ordre et classe, sans chiffres bruts)."""
    L = [l.rstrip('\n').split('\t') for l in open(rangs_txt, encoding='utf-8') if l.strip() and not l.startswith('#')]
    moi = next(r for r in L if r[1] == iso)
    region = [r for r in L if r[0] == moi[0]]
    bruts = [(r[1], Decimal(r[4])) for r in region]
    b_moi = Decimal(moi[4]); a_moi = _dixieme(b_moi)
    rang = sum(1 for _, b in bruts if b > b_moi) + 1
    cases = []
    for cle, lib, bas, haut in NIV:
        n = sum(1 for _, b in bruts if bas <= _dixieme(b) < haut)
        cls = [cle] + (['ici'] if bas <= a_moi < haut else []) + (['vide'] if n == 0 else [])
        cases.append('<span class="bande-n %s"><span class="bande-c">%d</span><span class="bande-t">%s</span></span>'
                     % (' '.join(cls), n, lib))
    return ('<div class="bande">\n<div class="bande-lab">%s</div>\n<div class="bande-rail">\n%s\n</div>\n'
            '<div class="bande-rang"><b>%s sur %d</b> %s</div>\n</div>'
            % (legende, '\n'.join(cases), _ordinal(rang), len(region), suite))

RANG = re.compile(r'<div class="rang">\s*<div class="rang-lab">(.*?)</div>\s*<div class="rang-rail">.*?</div>\s*'
                  r'<div class="rang-cap">(.*?)</div>\s*</div>', re.S)
CAP = re.compile(r'^.*?se rang\w* \w+ sur \w+,\s*', re.S)

def appliquer(html, rangs_txt, iso):
    """Remplace le rail par la bande (la légende du rail devient la suite du rang) et pose .mx-hint."""
    m = RANG.search(html)
    if not m:
        raise SystemExit('bande_distribution : bloc de rang introuvable')
    suite = CAP.sub('', m.group(2)).strip()
    html = html[:m.start()] + bande(rangs_txt, iso, m.group(1), suite) + html[m.end():]
    if 'class="mx-hint"' not in html:
        html = html.replace('<div class="mx"><div class="mx-head">',
                            '<div class="mx-hint">Faire défiler la matrice vers la droite pour lire les tendances.</div>'
                            '<div class="mx"><div class="mx-head">', 1)
    return html
