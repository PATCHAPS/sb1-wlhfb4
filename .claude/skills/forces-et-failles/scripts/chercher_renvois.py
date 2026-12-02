#!/usr/bin/env python3
"""Cherche les articles SAPERE déjà publiés qui peuvent recevoir ou donner un renvoi.

Usage :
    python3 chercher_renvois.py "Angola" "Lobito"            # un ou plusieurs mots-clés
    python3 chercher_renvois.py "Royaumes combattants" --max 15

Lecture seule : interroge la recherche publique de sapere.page (aucun mot de passe).
Si DIAGNOSTIC_MAILLAGE_2026-10-20.tsv est présent à côté du dossier outils/, chaque
résultat indique ses liens entrants et sortants, et les orphelins (0 entrant) sont
signalés : à pertinence égale, ils passent devant, et c'est eux qu'il faut citer.
Tri : mot-clé dans le titre, puis nombre de mots-clés trouvés, puis orphelins d'abord.
"""
import csv, html, json, os, re, sys, time, urllib.parse, urllib.request

ICI = os.path.dirname(os.path.abspath(__file__))
DIAG = os.path.join(ICI, '..', 'DIAGNOSTIC_MAILLAGE_2026-10-20.tsv')


def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'SAPERE-maillage/1.0'})
    return json.loads(urllib.request.urlopen(req, timeout=60).read())


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not args:
        sys.exit(__doc__)
    n_max = int(sys.argv[sys.argv.index('--max') + 1]) if '--max' in sys.argv else 10
    diag = {}
    if os.path.exists(DIAG):
        for r in csv.DictReader(open(DIAG, encoding='utf-8'), delimiter='\t'):
            diag[int(r['id'])] = r
    vus, score = {}, {}
    for mot in args:
        q = urllib.parse.quote(mot)
        for rang, p in enumerate(get(f'https://sapere.page/wp-json/wp/v2/posts?search={q}&per_page=50&_fields=id,link,title,date')):
            vus.setdefault(p['id'], p)
            titre = html.unescape(p['title']['rendered']).lower()
            # pertinence : mot dans le titre (fort), puis présence dans la recherche, puis rang
            score[p['id']] = score.get(p['id'], 0) + (100 if mot.lower() in titre else 10) - rang * 0.1
        time.sleep(1)
    lignes = []
    for pid, p in vus.items():
        d = diag.get(pid)
        entrants = int(d['liens_entrants']) if d else None
        lignes.append((-round(score[pid]), entrants if entrants is not None else 99, p['date'][:10],
                       html.unescape(re.sub('<[^>]+>', '', p['title']['rendered'])), p['link'],
                       d['categories'] if d else '', d['liens_sortants'] if d else '?'))
    lignes.sort(key=lambda l: (l[0], l[1], l[2]))
    for _, e, date, titre, lien, cats, s in lignes[:n_max]:
        etat = 'ORPHELIN' if e == 0 else (f'{e} entrant(s)' if e != 99 else 'hors diagnostic')
        print(f'{etat:16} {date}  {titre}\n{"":16} {lien}  [{cats}] sortants={s}')
    print(f'\n{len(lignes)} article(s) trouvé(s). Entrants et sortants : diagnostic du 20 octobre 2026.')


if __name__ == '__main__':
    main()
