#!/usr/bin/env python3
"""Mesure la présence des livrables des 47 pays ; ne certifie pas leur qualité."""
import argparse
import json
import re
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
EFFECTIFS = [8, 8, 11, 6, 14]
TOTAL = sum(EFFECTIFS)


def nomenclature():
    data = json.loads((RACINE / 'references/pays-asie.json').read_text(encoding='utf-8'))
    regions = data['regions']
    pays = [p for r in regions for p in r['pays']]
    if [len(r['pays']) for r in regions] != EFFECTIFS:
        raise ValueError('Effectifs régionaux incompatibles avec la nomenclature asiatique.')
    if len(pays) != TOTAL or data['_meta']['effectif'] != TOTAL:
        raise ValueError('Effectif total incompatible avec la nomenclature asiatique.')
    for cle in ('nom', 'iso2', 'iso3'):
        if len({p[cle] for p in pays}) != TOTAL:
            raise ValueError(f'{TOTAL} pays uniques attendus : ' + cle)
    if {'rus', 'tur', 'cyp'} & {p['iso3'] for p in pays}:
        raise ValueError('Russie, Turquie et Chypre sont hors série.')
    return regions


class DossierInerte(HTMLParser):
    def __init__(self, iso):
        super().__init__()
        self.ident = 'sapere-' + iso + '-master'
        self.present = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'template' and attrs.get('id') == self.ident:
            self.present |= attrs.get('data-role') == 'dossier-analytique-sapere'


def etat(atelier, iso, version='v3'):
    motif = re.compile(r'Claude-Sapere_' + iso + r'_(Master|Public)_(\d{4}-\d{2}-\d{2})\.html', re.I)
    fichiers = []
    for p in atelier.rglob('*.html'):
        if any(part.startswith(('.', '_archives')) for part in p.relative_to(atelier).parts):
            continue
        m = motif.fullmatch(p.name)
        if m:
            fichiers.append((m[2], m[1].lower(), p))
    if not fichiers:
        return 'ABSENTE', ''
    date = max(f[0] for f in fichiers)
    courants = [(role, p) for d, role, p in fichiers if d == date]
    if any(sum(role == r for role, _ in courants) > 1 for r in ('master', 'public')):
        return 'DOUBLON À RÉSOUDRE', date
    roles = dict(courants)
    if 'master' not in roles:
        return 'PUBLIC SANS MASTER', str(roles['public'])
    if 'public' not in roles:
        return 'MASTER SEUL', str(roles['master'])
    public = roles['public'].read_text(encoding='utf-8')
    master = roles['master'].read_text(encoding='utf-8')
    parser = DossierInerte(iso)
    parser.feed(public)
    v3 = all(re.search(r'Grille\s+SAPERE\s+' + re.escape(version) + r'\b', re.sub(r'<[^>]*>', ' ', h), re.I)
             for h in (master, public))
    if not parser.present or not v3:
        return 'COUPLE À CORRIGER', str(roles['public'])
    return 'COUPLE PRÉSENT', str(roles['public'])


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('atelier', nargs='?', default='.', type=Path)
    ap.add_argument('--court', action='store_true')
    args = ap.parse_args()
    if not args.atelier.is_dir():
        ap.error('Dossier de travail introuvable.')
    compte = Counter()
    for region in nomenclature():
        lignes = [(p, *etat(args.atelier, p['iso3'])) for p in region['pays']]
        compte.update(e for _, e, _ in lignes)
        print(region['nom'] + ' : ' + str(len(lignes)) + ' pays')
        if not args.court:
            for p, statut, fichier in lignes:
                print(f"  {p['iso3'].upper()} · {p['nom']} · {statut} · {fichier}")
    print(f'\n{TOTAL} pays : ' + ', '.join(f'{n} {s.lower()}' for s, n in compte.items()))
    print('Présence sur disque seulement ; dérivation, sources et rendu restent à vérifier.')


if __name__ == '__main__':
    main()
