#!/usr/bin/env python3
"""Feuille de style d'une fiche « Les Forces et les Failles », tirée du socle unique.

    from feuille import feuille
    acc = accent_du_score(score)            # 3,6 -> 'n2'
    publiccss = feuille('sapere-sgp-nf', accent=acc, volet='public')
    mastercss = feuille('sapere-sgp',    accent=acc, volet='master')

Le générateur n'ajoute rien à ce que renvoie cette fonction : une règle propre à une
fiche est une règle qui manque au socle, et c'est au socle qu'on l'ajoute.
"""
import re
from pathlib import Path
SOCLE = Path(__file__).resolve().parent.parent / 'assets' / 'socle-ff.css'
ACCENTS = {'n1': '#14532D', 'n2': '#5F7A1A', 'n3': '#1E5C99', 'n4': '#D35400', 'n5': '#111111'}


def accent_du_score(score):
    """La couleur d'accent d'une fiche est celle de la classe de son score."""
    s = float(str(score).replace(',', '.'))
    return 'n1' if s >= 4.0 else 'n2' if s >= 3.0 else 'n3' if s >= 2.5 else 'n4' if s >= 1.5 else 'n5'

def feuille(portee, accent='#1E5C99', volet='public', socle=None):
    if volet not in ('public', 'master'):
        raise ValueError('volet : public ou master')
    if not re.fullmatch(r'[a-z][\w-]*', portee):
        raise ValueError('portée : identifiant HTML sans « # »')
    if not re.fullmatch(r'#[0-9A-Fa-f]{3}(?:[0-9A-Fa-f]{3})?', ACCENTS.get(accent, accent)):
        raise ValueError('accent : couleur hexadécimale ou n1 à n5')
    css = Path(socle or SOCLE).read_text(encoding='utf-8')
    autre = 'master' if volet == 'public' else 'public'
    css = re.sub(r'[ \t]*/\*@%s\*/.*?/\*@/%s\*/\n?' % (autre, autre), '', css, flags=re.S)
    css = re.sub(r'[ \t]*/\*@/?%s\*/\n?' % volet, '', css)
    return css.replace('__ACCENT__', ACCENTS.get(accent, accent)).replace('__NF__', portee)

if __name__ == '__main__':
    import sys
    sys.stdout.write(feuille(*sys.argv[1:]))
