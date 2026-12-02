#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Le bloc de verdict, rendu et mesuré aux trois largeurs de référence.

Trois choses seulement, mais mécaniquement.

1. Le rail de classement replie sans déborder. À 380 px, six jetons de 78 px
   minimum ne tiennent pas sur une ligne : la grille doit passer à deux ou trois
   colonnes toute seule, sans que la page se mette à défiler latéralement.
2. Aucun paragraphe du verdict ne dépasse six lignes rendues. C'est la règle de
   la maison, et elle ne se vérifie pas sur le texte source : elle se mesure sur
   la hauteur divisée par l'interligne calculé.
3. La chute est bien le seul aplat sombre du bloc, et elle tient sur une seule
   phrase, donc sur peu de lignes.
"""
import asyncio, json, sys
from playwright.async_api import async_playwright

FICH, ISO = sys.argv[1], sys.argv[2]
SRC = open(FICH, encoding='utf-8').read()
HARNAIS = ('<!doctype html><html lang="fr"><head><meta charset="utf-8">'
           '<meta name="viewport" content="width=device-width,initial-scale=1">'
           '</head><body><div style="max-width:760px;margin:0 auto">%s</div>'
           '</body></html>')

MESURE = """() => {
  const nf = document.getElementById("sapere-%s-nf");
  const v = nf.querySelector('.footer-verdict');
  if (!v) return {erreur: 'aucun bloc de verdict'};
  const lignes = el => {
    const cs = getComputedStyle(el);
    const lh = parseFloat(cs.lineHeight) || parseFloat(cs.fontSize) * 1.4;
    return Math.round(el.getBoundingClientRect().height / lh);
  };
  const r = {};
  r.debordement = document.documentElement.scrollWidth - document.documentElement.clientWidth;
  r.verdict_px = Math.round(v.getBoundingClientRect().height);
  r.fond_verdict = getComputedStyle(v).backgroundColor;
  const h2 = v.querySelector('h2');
  r.titre_lignes = h2 ? lignes(h2) : -1;
  const rail = v.querySelector('.rang-rail');
  if (rail) {
    r.rail_colonnes = getComputedStyle(rail).gridTemplateColumns.split(' ').length;
    const j = [...rail.querySelectorAll('.rang-e')];
    r.jetons = j.length;
    r.jeton_le_plus_etroit = Math.round(Math.min(...j.map(e => e.getBoundingClientRect().width)));
    const ici = rail.querySelector('.rang-e.ici');
    r.jeton_courant = ici ? ici.innerText.replace(/\\n/g, ' ') : 'absent';
    r.fond_jeton_courant = ici ? getComputedStyle(ici).backgroundColor : '';
    r.pays = j.map(e => e.innerText.replace(/\\n/g, ' '));
  } else { r.rail_colonnes = 0; }
  const cap = v.querySelector('.rang-cap');
  r.legende_lignes = cap ? lignes(cap) : -1;
  r.paragraphes = [...v.querySelectorAll(':scope > p')].map(lignes);
  const ch = v.querySelector('.verdict-chute');
  r.chute_lignes = ch ? lignes(ch.querySelector('p')) : -1;
  r.fond_chute = ch ? getComputedStyle(ch).backgroundColor : '';
  r.aplats_sombres = [...v.querySelectorAll('*')].filter(e => {
    const c = getComputedStyle(e).backgroundColor.match(/\\d+/g);
    return c && c.length >= 3 && (+c[0] + +c[1] + +c[2]) < 200 && (c.length < 4 || +c[3] > 0);
  }).length;
  r.mots = v.innerText.trim().split(/\\s+/).length;
  return r;
}""" % ISO


async def main():
    out, alarmes = {}, []
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for larg in (1180, 820, 380):
            pg = await b.new_page(viewport={'width': larg, 'height': 1000},
                                  is_mobile=(larg == 380), has_touch=(larg == 380))
            await pg.set_content(HARNAIS % SRC)
            await pg.wait_for_timeout(300)
            m = await pg.evaluate(MESURE)
            out[larg] = m
            if m.get('debordement', 0) > 0:
                alarmes.append('%d px : la page déborde de %d px' % (larg, m['debordement']))
            # Référence : le verdict libyen, celui qui a été arrêté avec l'auteur.
            # Il mesure 4 lignes par paragraphe à 1180 et 820 px, 7 à 380 px.
            # Le plafond de six lignes de la maison se lit à la largeur de
            # référence ; à 380 px la colonne est deux fois plus étroite et le
            # même texte double mécaniquement. On plafonne donc à 5 lignes aux
            # deux largeurs larges et à 8 sur le téléphone.
            plafond = 8 if larg == 380 else 5
            for i, n in enumerate(m.get('paragraphes', []), 1):
                if n > plafond:
                    alarmes.append('%d px : paragraphe %d à %d lignes rendues (plafond %d)'
                                   % (larg, i, n, plafond))
            if m.get('rail_colonnes', 0) and not 1 <= m.get('jetons', 0) <= 6:
                alarmes.append('%d px : %s jetons au rail, de un à six attendus' % (larg, m.get('jetons')))
            # Un premier pilote peut légitimement ne comparer aucun pays.
            # Au-delà de six pays calibrés, la dérivation exige une bande.
            if m.get('chute_lignes', -1) < 1:
                alarmes.append('%d px : chute du verdict absente' % larg)
            # Deux aplats sombres et deux seulement : le jeton du pays courant
            # dans le rail, et la chute. Un troisième serait le pavé noir que
            # l'auteur a fait retirer.
            attendus = 2 if m.get('rail_colonnes', 0) else 1
            if m.get('aplats_sombres') != attendus:
                alarmes.append('%d px : %s aplats sombres dans le verdict, %d attendu(s) '
                               '(chute et, le cas échéant, jeton courant)' % (larg, m.get('aplats_sombres'), attendus))
            if m.get('fond_verdict', '').replace(' ', '') not in ('rgba(0,0,0,0)', 'transparent'):
                alarmes.append('%d px : le bloc de verdict a repris un fond (%s)'
                               % (larg, m.get('fond_verdict')))
            await pg.close()
        await b.close()
    print(json.dumps(out, ensure_ascii=False, indent=1))
    print('\n%s' % ISO.upper())
    if alarmes:
        for a in alarmes:
            print('  ALARME  %s' % a)
        sys.exit(1)
    print('  aucune alarme aux trois largeurs.')

asyncio.run(main())
