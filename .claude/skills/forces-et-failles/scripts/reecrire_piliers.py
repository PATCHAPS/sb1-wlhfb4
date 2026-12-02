#!/usr/bin/env python3
"""Remplace, dans la partie visible d'une page PUBLIC Forces et Failles, les blocs « Ce qui tient »,
« Ce qui fragilise » et « Tendance depuis 2020 » de chaque pilier (décision « un fait par pilier »
du 24 octobre 2026). Sert aux fiches déjà publiées dont la page en ligne a reçu des retouches
après le générateur (maillage) : on corrige la copie conforme du widget, sans régénérer.

Usage (module) : reecrire(chemin_entree, chemin_sortie, NOUVEAU)
  NOUVEAU = {'I': (['tient 1', 'tient 2'], ['fragilise 1', 'fragilise 2'], 'tendance'), ...}
  Un élément None laisse le bloc d'origine en place. Le dossier MASTER inerte n'est pas touché.
"""
import re
from html import escape


def _bloc(classe, titre, lignes, ligne='idea-line'):
    return ('<div class="micro %s"><div class="micro-title">%s</div>' % (classe, titre)
            + ''.join('<div class="%s">%s</div>' % (ligne, escape(l, quote=False)) for l in lignes) + '</div>')


def reecrire(entree, sortie, nouveau):
    s = open(entree, encoding='utf-8').read()
    coupe = s.find('<!--\n  SAPERE MASTER')
    vis, reste = (s, '') if coupe < 0 else (s[:coupe], s[coupe:])
    vus = set()

    def pilier(m):
        p = m.group(0)
        num = re.search(r'<span class="pil-num">(.*?)</span>', p).group(1)
        if num not in nouveau:
            return p
        h, w, trx = nouveau[num]
        vus.add(num)
        mm = re.search(r'<div class="pillar-more">(.*?)</div></div></div>', p, re.S)
        hold = re.search(r'<div class="micro hold">.*?</div></div>', mm.group(0), re.S).group(0)
        frag = re.search(r'<div class="micro frag">.*?</div></div>', mm.group(0), re.S).group(0)
        ligne = 'micro-line' if 'class="micro-line"' in hold else 'idea-line'
        neuf = ('<div class="pillar-more">' + (_bloc('hold', 'Ce qui tient', h, ligne) if h else hold)
                + (_bloc('frag', 'Ce qui fragilise', w, ligne) if w else frag) + '</div>')
        p = p[:mm.start()] + neuf + p[mm.end():]
        if trx:
            p = re.sub(r'<div class="pillar-trend">.*?</div>',
                       lambda _: '<div class="pillar-trend"><b>Tendance depuis 2020.</b> ' + escape(trx, quote=False) + '</div>',
                       p, count=1, flags=re.S)
        return p

    vis = re.sub(r'<details class="pillar">.*?</details>', pilier, vis, flags=re.S)
    manque = set(nouveau) - vus
    if manque:
        raise SystemExit('piliers introuvables : %s' % sorted(manque))
    open(sortie, 'w', encoding='utf-8').write(vis + reste)
