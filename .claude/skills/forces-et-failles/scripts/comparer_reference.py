"""Compare une page PUBLIC à la fiche de référence du gabarit (Corée du Sud, v3.2), bloc par bloc.
Usage : python3 comparer_reference.py <PUBLIC_reference.html> <PUBLIC_fiche.html>
Affiche : sections dans l'ordre, nombre de repères, d'idées, de cartes, classes présentes d'un seul côté.
Code de sortie 1 si une section, un repère ou un bloc obligatoire manque (écarts de contenu propres au pays : à juger)."""
import sys
from collections import Counter
from bs4 import BeautifulSoup as BS
OBLIGATOIRES = ['fr-bloc', 'emp-autres', 'kpi-verdict', 'kpi-rank', 'idee', 'verrou-etape', 'scenario',
                'alerte-ligne', 'vg-carte', 'reading-detail', 'pillar', 'kpi-note']
def page(f):
    return BS(open(f, encoding='utf-8').read().split('<template')[0], 'html.parser')
def sections(s):
    return [(x.get('id') or '', (x.select_one('.section-label') or x).get_text(' ', strip=True)[:30]) for x in s.select('section')]
def classes(s):
    return Counter(c for t in s.find_all(class_=True) for c in t['class'])
def menu(s):
    return [a.get_text() for a in s.select('nav.nav a')]
if __name__ == '__main__':
    R, F = page(sys.argv[1]), page(sys.argv[2]); err = []
    sr, sf = [x[1] for x in sections(R)], [x[1] for x in sections(F)]
    if sr != sf: err.append('sections : référence %s / fiche %s' % (sr, sf))
    if menu(R) != menu(F): err.append('sommaire : référence %s / fiche %s' % (menu(R), menu(F)))
    cr, cf = classes(R), classes(F)
    for c in OBLIGATOIRES:
        if cr[c] and not cf[c]: err.append('bloc obligatoire absent : .' + c)
    for c in ('kpi', 'kpi-verdict', 'idee', 'pillar'):
        if cr[c] != cf[c]: err.append('nombre de .%s : référence %d / fiche %d' % (c, cr[c], cf[c]))
    seul = sorted(c for c in cr if not cf[c] and c not in OBLIGATOIRES)
    if seul: print('classes de la référence absentes de la fiche (contenu propre au pays ? à juger) :', ', '.join(seul))
    for e in err: print('ÉCART', e)
    print('comparaison au gabarit de référence :', 'conforme' if not err else '%d écart(s)' % len(err))
    sys.exit(1 if err else 0)
