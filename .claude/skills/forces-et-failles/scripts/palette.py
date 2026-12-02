#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Aligne une fiche « Forces et Failles » sur la palette canonique des cinq niveaux
(révision du 22 juillet 2026, references/echelle-5-niveaux.md).

    n1 Solidement ancré      #14532D
    n2 Résilient             #5F7A1A
    n3 Sous tension          #1E5C99
    n4 Fragile               #D35400
    n5 Défaillance           #111111

Ne touche QUE les usages d'échelle : segments de jauge, bordures des lignes de la
matrice, fonds des chips de piliers, libellés de la légende, score et badge du hero.
Ne touche JAMAIS les variables historiques --v, --vm, --rd, --o ni --i, qui servent
à la balance forces/failles, aux flèches de tendance, aux points d'intensité des
lignes d'influence et aux encadrés « Pourquoi cette note ? ».

Usage : palette.py <fiche.json> [--dry]
"""
import json, re, sys

N = {1: '#14532D', 2: '#5F7A1A', 3: '#1E5C99', 4: '#D35400', 5: '#111111'}
FOND = {1: 'rgba(20,83,45,0.1)', 2: 'rgba(95,122,26,0.1)', 3: 'rgba(30,92,153,0.1)',
        4: 'rgba(211,84,0,0.1)', 5: 'rgba(17,17,17,0.1)'}
# bornes -> niveau, pour reclasser un chip d'après sa note
def niveau(note):
    if note >= 4.0: return 1
    if note >= 3.0: return 2
    if note >= 2.5: return 3
    if note >= 1.5: return 4
    return 5


def aligner(fiche):
    h, css = fiche['html'], fiche['css']
    journal = []

    # 1. jauge : cinq segments, de la défaillance (à gauche) au niveau 1 (à droite)
    segs = re.findall(r'<span class="sg-seg" style="width:[\d.]+%;background:(#[0-9A-Fa-f]{3,6})"></span>', h)
    if len(segs) == 5:
        ordre = [5, 4, 3, 2, 1]
        for ancienne, niv in zip(segs, ordre):
            if ancienne.upper() != N[niv].upper():
                h = h.replace('background:%s"></span>' % ancienne, 'background:%s"></span>' % N[niv], 1)
                journal.append('jauge, segment niveau %d : %s → %s' % (niv, ancienne, N[niv]))
    else:
        journal.append('ATTENTION : %d segments de jauge trouvés au lieu de 5' % len(segs))

    # 2. bordures des lignes de la matrice
    for libelle, niv in [('Solidement ancré', 1), ('Résilient', 2), ('Sous tension', 3),
                         ('Fragile', 4), ('Défaillance critique', 5),
                         ('En défaillance', 5)]:  # ancien libellé, conservé pour les fiches publiées avant le 18 septembre 2026
        motif = re.compile(r'(<div class="mx-ylab" style="border-left:3px solid )([^"]+)("><span class="mx-yn">%s</span>)' % re.escape(libelle))
        m = motif.search(h)
        if m and m.group(2) != N[niv]:
            h = motif.sub(lambda x: x.group(1) + N[niv] + x.group(3), h, count=1)
            journal.append('matrice, ligne « %s » : %s → %s' % (libelle, m.group(2), N[niv]))

    # 3. chips : la couleur découle de la note portée par le chip
    def rechip(m):
        note = float(m.group(2).replace(',', '.'))
        voulu = N[niveau(note)]
        if m.group(1).upper() != voulu.upper():
            journal.append('chip %s : %s → %s' % (m.group(2), m.group(1), voulu))
        return m.group(0).replace('background:%s' % m.group(1), 'background:%s' % voulu)
    h = re.sub(r'<span class="chip" style="background:(#[0-9A-Fa-f]{3,6})"[^>]*>[^<]*?(\d,\d)</span>', rechip, h)
    # Les fiches du gabarit de juillet portent leurs puces en <button>, note dans un <strong> :
    # sans ce second motif, aucune de leurs puces n'était jamais alignée (constaté sur les Comores).
    h = re.sub(r'<button type="button" class="chip" data-pil="[IVX]+" style="background:(#[0-9A-Fa-f]{3,6})"[^>]*>[^<]*?<strong>(\d,\d)</strong></button>', rechip, h)

    # 4. légende des bornes
    for borne, niv in [('4,0-5,0', 1), ('3,0-3,9', 2), ('2,5-2,9', 3), ('1,5-2,4', 4), ('1,0-1,4', 5)]:
        m = re.search(r'<strong style="color:(#[0-9A-Fa-f]{3,6})">%s(?:&nbsp;|\s)?[:  ].{0,30}?</strong>' % re.escape(borne), h)
        if m:
            if m.group(1).upper() != N[niv].upper():
                h = h.replace(m.group(0), m.group(0).replace(m.group(1), N[niv]), 1)
                journal.append('légende %s : %s → %s' % (borne, m.group(1), N[niv]))
        else:
            # borne non colorée (cas du niveau 5 dans les fiches anciennes)
            m2 = re.search(r'(%s\s?[: ]\s?)([^<.]{0,30}\.)' % re.escape(borne), h)
            if m2 and '<strong' not in m2.group(0):
                h = h.replace(m2.group(0), '<strong style="color:%s">%s%s</strong>' % (N[niv], m2.group(1), m2.group(2)), 1)
                journal.append('légende %s : sans couleur → %s' % (borne, N[niv]))

    # 5. score et badge du hero, d'après la note globale affichée
    m = re.search(r'<div class="num">(\d,\d)</div>', h) or re.search(r'class="num"[^>]*>(\d,\d)', h)
    if m:
        niv = niveau(float(m.group(1).replace(',', '.')))
        css = re.sub(r'(\.num\{[^}]*color:)([^;}]+)', lambda x: x.group(1) + N[niv], css, count=1)
        css = re.sub(r'(\.badge\{[^}]*background:)(rgba\([^)]*\)|#[0-9A-Fa-f]{3,6})([^}]*?color:)([^;}]+)',
                     lambda x: x.group(1) + FOND[niv] + x.group(3) + N[niv], css, count=1)
        journal.append('hero : score %s → niveau %d (%s)' % (m.group(1), niv, N[niv]))
        # certaines fiches portent la couleur du hero en style EN LIGNE : elle gagne sur
        # la feuille, donc la corriger aussi, sans quoi le score reste à l'ancienne teinte
        def hero_en_ligne(m2):
            av = m2.group(0)
            ap = re.sub(r'color:#[0-9A-Fa-f]{3,6}', 'color:' + N[niv], av)
            ap = re.sub(r'background:rgba\([^)]*\)', 'background:' + FOND[niv], ap)
            if ap != av:
                journal.append('hero, style en ligne : %s' % av[:46])
            return ap
        h = re.sub(r'<div class="num" style="[^"]*"', hero_en_ligne, h)
        h = re.sub(r'<span class="badge" style="[^"]*"', hero_en_ligne, h)

    # 6. étiquette de la jauge : elle se place sous le curseur, jamais au milieu
    #    (révision 2026-09-18-f). Le gabarit la figeait à left:50 %, position d'un
    #    3,0 ; dix fiches d'Afrique de l'Est sur quatorze en avaient hérité.
    cur = re.search(r'class="sg-cursor" style="left:([\d.]+)%"', h)
    val = re.search(r'<span class="sg-val"( style="[^"]*")?>', h)
    if cur and val:
        voulu = '<span class="sg-val" style="left:%s%%">' % cur.group(1)
        if val.group(0) != voulu:
            h = h.replace(val.group(0), voulu, 1)
            journal.append('jauge, étiquette : placée sous le curseur, à %s %%' % cur.group(1))
    css = re.sub(r'(\.sg-val\{[^}]*?)left:50%;?', r'\1', css)

    # 7. une puce rangée dans une ligne qui n'est pas celle de sa note : on ne la
    #    déplace pas en silence, on le dit (cas du pilier IX érythréen, 2,4 rangé
    #    « sous tension » ; palette.py recolorait sans reclasser).
    LIGNES = {'Solidement ancré': 1, 'Résilient': 2, 'Sous tension': 3, 'Fragile': 4, 'Défaillance': 5, 'En défaillance': 5}
    for lab, corps in re.findall(r'<span class="mx-yn">([^<]+)</span>.*?</div>(.*?)(?=<div class="mx-row|</div></div><div class="pil-hint|$)', h, re.S):
        attendu = next((n for k, n in LIGNES.items() if lab.startswith(k)), None)
        for note in re.findall(r'data-pil="[IVX]+"[^>]*>[^<]*?(\d,\d)</span>', corps):
            if attendu and niveau(float(note.replace(',', '.'))) != attendu:
                journal.append('ATTENTION : puce %s rangée dans la ligne « %s », hors de son niveau' % (note, lab))

    return h, css, journal


if __name__ == '__main__':
    chemin = sys.argv[1]
    d = json.load(open(chemin, encoding='utf-8'))
    h, css, journal = aligner(d)
    for l in journal:
        print(' ', l)
    if '--dry' not in sys.argv:
        d['html'], d['css'] = h, css
        json.dump(d, open(chemin, 'w', encoding='utf-8'), ensure_ascii=False)
        print('fiche alignée sur la palette canonique.')
    reste = sorted(set(re.findall(r'#1A5C2E|#3b6d11|#A32D2D', h)))
    print('anciennes couleurs restant dans le HTML :', reste or 'aucune')
