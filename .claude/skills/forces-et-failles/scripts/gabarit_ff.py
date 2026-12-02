"""Bloc « Forces et failles » de la page publique : un gabarit figé pour tous les pays.

appliquer(html, piliers, renvois) remplace la section « Forces et failles » produite
depuis le MASTER (cartes details.tile) par le gabarit gabarit-forces-failles.html.
controler(html) vérifie qu'une page publique respecte ce gabarit ; il rend la liste des griefs.
"""
import json, re
from pathlib import Path
from bs4 import BeautifulSoup as BS

ICI = Path(__file__).parent
GAB = (ICI / 'gabarit-forces-failles.html').read_text()
ICONES = json.loads((Path('/home/user/skill-ff/assets/pil-icons.json')).read_text())
LETTRES = {1: 'Une', 2: 'Deux', 3: 'Trois', 4: 'Quatre', 5: 'Cinq', 6: 'Six', 7: 'Sept', 8: 'Huit'}
ROMAINS = set(ICONES)


def _frag(nom):
    return re.search(r'<!--%s-->(.*?)<!--/%s-->' % (nom, nom), GAB, re.S).group(1)


def _remplir(modele, **v):
    for k, val in v.items():
        modele = modele.replace('{' + k + '}', val)
    reste = re.findall(r'\{[A-Z_]+\}', modele)
    assert not reste, reste
    return modele


def _cartes(col, genre, piliers, renvois):
    out = []
    for n, tile in enumerate(col.select('details.tile'), 1):
        h3 = tile.h3.get_text(' ', strip=True)
        m = re.match(genre + r' (\d+) · (.*)$', h3)
        assert m, h3
        cle = genre + ' ' + m.group(1)
        assert piliers.get(cle) in ROMAINS, 'pilier parent manquant : ' + cle
        ligne = tile.select_one('.idea-line')
        lab = ligne.find(['strong', 'b'])
        etiquette = lab.get_text(' ', strip=True).rstrip('.').strip()
        lab.extract()
        texte = ligne.decode_contents().strip()
        icone = _remplir(_frag('ICONE'), PATH=ICONES[piliers[cle]]['path'])
        renvoi = ''
        if cle in renvois:
            href, libelle = renvois[cle]
            renvoi = _remplir(_frag('RENVOI'), HREF=href, LIBELLE=libelle)
        commun = dict(NUM='%02d' % n, ICONE=icone, TITRE=m.group(2), TEXTE=texte, RENVOI=renvoi)
        if genre == 'Force':
            out.append(_remplir(_frag('FORCE'), TAG=etiquette, **commun))
        else:
            mm = re.match(r'Poids (●+) · (.+)$', etiquette)
            assert mm, etiquette
            out.append(_remplir(_frag('FAILLE'), DOTS=mm.group(1), HORIZON=mm.group(2), **commun))
    return out


def appliquer(html, piliers, renvois=None):
    renvois = renvois or {}
    d = BS(html, 'html.parser')
    sec = [s for s in d.select('section.section') if (s.select_one('.section-label') or {}) and s.select_one('.section-label').get_text() == 'Forces et failles']
    assert len(sec) == 1, 'section Forces et failles introuvable ou multiple'
    cols = sec[0].select('.balance-col')
    assert len(cols) == 2
    forces = _cartes(cols[0], 'Force', piliers, renvois)
    failles = _cartes(cols[1], 'Faille', piliers, renvois)
    neuf = _remplir(_frag('SECTION'), N_FORCES=LETTRES[len(forces)], N_FAILLES=LETTRES[len(failles)],
                    CARTES_FORCES=''.join(forces), CARTES_FAILLES=''.join(failles))
    sec[0].replace_with(BS(neuf, 'html.parser'))
    return str(d)


def controler(html):
    """Conformité au gabarit figé. Rend la liste des griefs (vide = conforme).
    Un grief « plage : » signale un nombre de cartes hors de la règle de la série
    (3-4 forces, 3-5 failles) : c'est une question de sélection, pas de gabarit."""
    g = []
    d = BS(html.split('<template')[0], 'html.parser')
    sec = d.select('section#forces-failles')
    if len(sec) != 1:
        return ['une seule section #forces-failles attendue']
    s = sec[0]
    if s.select_one('.section-label').get_text() != 'Forces et failles':
        g.append('surtitre « Forces et failles »')
    if s.h2.get_text() != 'Ce qui tient, ce qui cède':
        g.append('titre « Ce qui tient, ce qui cède »')
    if s.select('details'):
        g.append('aucune carte repliable dans le bloc')
    cols = s.select('.balance > .balance-col')
    if len(cols) != 2:
        return g + ['deux colonnes attendues']
    for col, genre, cls, mini, maxi in ((cols[0], 'FORCE', 'good', 3, 4), (cols[1], 'FAILLE', 'bad', 3, 5)):
        t = col.select_one('.balance-title')
        items = col.select(':scope > .item')
        if not t or cls not in t.get('class', []):
            g.append('titre de colonne %s en %s' % (genre.lower(), cls))
        mot = LETTRES.get(len(items), '?')
        attendu = mot + (' forces' if genre == 'FORCE' else ' failles')
        if not t or t.get_text() != attendu:
            g.append('titre de colonne « %s »' % attendu)
        if not mini <= len(items) <= maxi:
            g.append('plage : %d cartes %s, hors de la règle %d-%d' % (len(items), genre.lower(), mini, maxi))
        for i, it in enumerate(items, 1):
            num = it.select_one(':scope > .item-num')
            pat = (r'^FORCE %02d · \S.+$' if genre == 'FORCE' else r'^FAILLE %02d · ●{1,5} · \S.+$') % i
            if not num or not re.match(pat, num.get_text()):
                g.append('%s %02d : surtitre' % (genre, i))
            if genre == 'FAILLE' and not (num and num.select_one('span.dots')):
                g.append('FAILLE %02d : poids dans span.dots' % i)
            h3 = it.select_one(':scope > h3')
            if not h3 or not h3.select_one(':scope > svg.pil-ic') or not h3.get_text(strip=True):
                g.append('%s %02d : icône et titre' % (genre, i))
            p = it.select(':scope > p')
            if not p or not p[0].select('sup.ref'):
                g.append('%s %02d : texte avec appels de source' % (genre, i))
            if len(p) > 2 or (len(p) == 2 and not p[1].select_one('a[href]')):
                g.append('%s %02d : un paragraphe, et au plus un renvoi' % (genre, i))
            if set(c.name for c in it.find_all(recursive=False)) - {'div', 'h3', 'p'}:
                g.append('%s %02d : élément hors gabarit' % (genre, i))
    return g


if __name__ == '__main__':
    import sys
    bad = 0
    for f in sys.argv[1:]:
        r = controler(Path(f).read_text())
        print(('conforme  ' if not r else 'NON CONFORME  ') + f)
        for x in r:
            print('   ', x)
        bad += bool(r)
    sys.exit(bad)
