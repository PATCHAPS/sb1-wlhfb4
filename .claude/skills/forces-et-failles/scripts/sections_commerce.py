# -*- coding: utf-8 -*-
"""Sections « Commerce » et « Tendances » du volet public.

Les pages publiées les plus récentes (Angola, Sénégal) portent, entre les chiffres
clés et les neuf piliers, deux sections que la liste écrite du contenu public
ignorait : les premiers clients et fournisseurs, et quatre inflexions chiffrées.
Les cinq premières fiches d'Afrique de l'Est ont été livrées sans elles (constaté
le 18 septembre 2026). Ce module est la source unique de leur balisage ; chaque
générateur lui passe les données de SON dossier, rien d'autre.

Règles tenues ici, reprises de la page angolaise :
- les tableaux ne portent que des PARTS déclarées, jamais un montant obtenu en
  multipliant une part par un total : une valeur calculée rangée dans une colonne
  de montants se lit comme une valeur observée ;
- chaque tableau annonce ce qu'il est par une légende, non par un titre ;
- la couleur d'une tendance dit le sens POUR LE PAYS (mieux / moins), non celui
  de la flèche.
Un pays sans statistiques publiées ne reçoit pas de tableau inventé : sa section
Commerce dit ce que l'on sait, et il peut n'avoir aucune section Tendances.
"""

ANCRE = '\n<section class="section">\n<div class="section-head"><div><div class="section-label">Les neuf piliers</div>'

def _tete(iso, label, cle, titre, note):
    return ('<section class="section">\n<div class="section-head"><div><div class="section-label">%s</div><h2 id="%s-%s">%s</h2></div>'
            '<div class="section-note">%s</div></div>\n' % (label, iso, cle, titre, note))

def _table(t):
    cols = t.get('cols', ('Rang', 'Pays', 'Produits', 'Part'))
    larg = t.get('larg', (10, 26, 38, 26))
    tete = ''.join('<th class="num">%s</th>' % c if i == 0 and c == 'Rang' else '<th>%s</th>' % c for i, c in enumerate(cols))
    lignes = ''
    for n, r in enumerate(t['lignes'], 1):
        cel = ([str(n)] if cols[0] == 'Rang' else []) + list(r)
        lignes += '<tr>' + ''.join('<td class="num">%s</td>' % c if (i == 0 and cols[0] == 'Rang') else '<td>%s</td>' % c for i, c in enumerate(cel)) + '</tr>\n'
    return ('<div class="table-scroll">\n<table class="lever-table trade-table">\n<caption>%s</caption>\n<colgroup>%s</colgroup>\n'
            '<thead><tr>%s</tr></thead>\n<tbody>\n%s</tbody>\n</table>\n</div>\n'
            % (t['legende'], ''.join('<col style="width:%d%%">' % w for w in larg), tete, lignes))

def commerce(iso, c):
    h = _tete(iso, 'Commerce', 'commerce', c['titre'], c['note'])
    for bloc in c['blocs']:
        if 'table' in bloc:
            h += _table(bloc['table'])
        for p in bloc.get('notes', ()):
            h += '<div class="trade-note">%s</div>\n' % p
    return h + '</section>\n'

def tendances(iso, t):
    h = _tete(iso, 'Tendances', 'tendances', t['titre'], t.get('note', 'La couleur dit le sens pour le pays, pas celui de la flèche.'))
    h += '<div class="trends">\n'
    for cel in t['cellules']:
        lab, a, b, sens, note = cel
        val = ('<span class="t-a">%s</span><span class="t-fl">→</span>' % a if a else '') + '<span class="t-b %s">%s</span>' % (sens, b)
        h += ('<div class="trend-cell"><div class="trend-lab">%s</div><div class="trend-val">%s</div><div class="trend-note">%s</div></div>\n'
              % (lab, val, note))
    return h + '</div>\n<div class="trend-cle">%s</div>\n</section>\n' % t['cle']

def inserer(html, iso, com=None, ten=None):
    if ANCRE not in html:
        raise SystemExit('sections_commerce : section des neuf piliers introuvable')
    ajout = (commerce(iso, com) if com else '') + ('\n' + tendances(iso, ten) if ten else '')
    return html.replace(ANCRE, '\n' + ajout + ANCRE, 1)
