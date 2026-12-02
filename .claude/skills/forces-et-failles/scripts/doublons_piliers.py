#!/usr/bin/env python3
"""Contrôle « un fait ne figure qu'une fois par pilier » (décision de l'auteur du 24 octobre 2026).

Dans la page PUBLIC d'une fiche Forces et Failles, chaque pilier (<details class="pillar">) compte cinq
blocs : Ce qu'on observe, Ce que dit la règle, Le jugement SAPERE, Ce qui tient / Ce qui fragilise,
Tendance depuis 2020. Le script signale, par pilier :
  - un chiffre (nombre avec ou sans unité %) présent dans « Ce qu'on observe » ou « Le jugement SAPERE » et repris dans
    « Ce qui tient », « Ce qui fragilise » ou la tendance ;
  - une suite de 6 mots identiques entre « Ce qu'on observe » et ces trois blocs.
Les années (19xx, 20xx), les noms comme « G20 », les dénominateurs (« pour 100,000 habitants »), les âges (« 65 ans ») et les nombres 1 à 10 écrits seuls ne comptent pas.
Usage : doublons_piliers.py PUBLIC.html [...]   Code de sortie 1 s'il reste un doublon.
"""
import re
import sys
from html import unescape


def texte(h):
    h = re.sub(r'<sup class="ref">.*?</sup>', '', h, flags=re.S)
    return ' '.join(unescape(re.sub(r'<[^>]+>', ' ', h)).split())


def bloc(h, motif):
    m = re.search(motif, h, re.S)
    return texte(m.group(1)) if m else ''


def chiffres(t):
    out = set()
    for m in re.finditer(r'(\d+(?:[,.]\d+)?)\s*(%|mois|milliards?|millions?|sur 100|points?|ans\b)?', t):
        n, u = m.group(1), m.group(2) or ''
        if u == 'ans':  # un âge (« 65 ans ») n'est pas une mesure
            continue
        avant = t[max(0, m.start() - 5):m.start()]
        if avant[-1:].isalpha() or avant.endswith('pour '):  # « G20 », « pour 100,000 habitants »
            continue
        if re.fullmatch(r'(19|20)\d\d', n) and not u:
            continue
        if re.fullmatch(r'\d', n) and not u:
            continue
        out.add((n + ' ' + u).strip())
    return out


def mots6(t):
    w = re.findall(r"[\wÀ-ÿ’']+", t.lower())
    return {' '.join(w[i:i + 6]) for i in range(len(w) - 5)}


def controle(chemin):
    s = open(chemin, encoding='utf-8').read()
    s = s.split('<!--\n  SAPERE MASTER')[0]
    alertes = []
    for p in re.findall(r'<details class="pillar">(.*?)</details>', s, re.S):
        num = bloc(p, r'<span class="pil-num">(.*?)</span>')
        obs = bloc(p, r'<div class="chain-step obs">(.*?)</div>') + ' ' + bloc(p, r'<div class="chain-step jug">(.*?)</div>')
        autres = {
            'tient': bloc(p, r'<div class="micro hold">(.*?)</div></div>'),
            'fragilise': bloc(p, r'<div class="micro frag">(.*?)</div></div>'),
            'tendance': bloc(p, r'<div class="pillar-trend">(.*?)</div>'),
        }
        co, mo = chiffres(obs), mots6(obs)
        for nom, t in autres.items():
            for c in sorted(co & chiffres(t)):
                alertes.append((num, nom, 'chiffre ' + c))
            for m in sorted(mo & mots6(t)):
                alertes.append((num, nom, '« ' + m + ' »'))
    return alertes


if __name__ == '__main__':
    total = 0
    for f in sys.argv[1:]:
        a = controle(f)
        total += len(a)
        print('%s : %d doublon(s)' % (f, len(a)))
        for num, nom, quoi in a:
            print('  pilier %s, %s : %s' % (num, nom, quoi))
    sys.exit(1 if total else 0)
