"""Couche de réécriture publique des fiches Forces et Failles.

Le MASTER garde le texte de contrôle ; la page publique reçoit une langue plus
directe. Trois passes, appliquées au volet public déjà assemblé :
1. remplacement de paragraphes repérés par leur début (les appels de source
   <sup class="ref"> et l'étiquette en gras de tête sont conservés) ;
2. nombres : décimales limitées (pourcentages à une décimale, autres valeurs
   à deux au plus), de sorte qu'une virgule suivie de trois chiffres signifie
   toujours un millier, selon la convention de la série ;
3. infobulles sur les sigles et termes techniques (classe .abbr du socle).
"""
import re
from copy import copy
from decimal import Decimal, ROUND_HALF_UP
from bs4 import BeautifulSoup as BS, NavigableString

CANDIDATS = 'p, div.idea-line, div.kpi-text, div.factline > span, li, div.vg-texte, td'


def _arrondi(txt, n):
    q = Decimal(1).scaleb(-n)
    v = Decimal(txt.replace(',', '.')).quantize(q, rounding=ROUND_HALF_UP)
    return str(v).replace('.', ',')


def remplacer(html, table, rapport):
    """table : liste de (début du texte d'origine, nouveau HTML)."""
    d = BS(html, 'html.parser')
    faits = set()
    for el in d.select(CANDIDATS):
        if el.find_parent('svg') or el.find_parent('template'):
            continue
        if el.find(['p', 'div', 'li', 'ul', 'ol', 'table']):
            continue
        # repérage sur une copie : un élément non visé reste intact
        probe = copy(el)
        for s in probe.select('sup.ref, span.cite'):
            s.extract()
        lab = None
        kids = [k for k in probe.contents if not (isinstance(k, NavigableString) and not k.strip(' ,'))]
        if kids and getattr(kids[0], 'name', None) in ('strong', 'b'):
            lab = kids[0]
        full = probe.get_text(' ', strip=True).replace('\xa0', ' ').replace('\u202f', ' ')
        rest = full[len(lab.get_text(' ', strip=True)):].strip() if lab else full
        table = [(k.replace('\xa0', ' '), v) for k, v in table]
        hit = None
        for i, (debut, neuf) in enumerate(table):
            if rest.startswith(debut) or full.startswith(debut):
                hit = i
                break
        if hit is None:
            continue
        faits.add(hit)
        refs = [s.extract() for s in el.select('sup.ref, span.cite')]
        if lab is not None:
            lab = next(k for k in el.contents if getattr(k, 'name', None) in ('strong', 'b'))
        neuf = table[hit][1]
        garder = lab is not None and rest and not full.startswith(table[hit][0])
        if lab is not None and not rest:
            # valeur entièrement en gras (repères chiffrés)
            el.clear()
            st = d.new_tag(lab.name)
            st.append(BS(neuf, 'html.parser'))
            el.append(st)
        else:
            lab_copy = lab.extract() if garder else None
            el.clear()
            if lab_copy is not None:
                el.append(lab_copy)
                el.append(' ')
            if neuf:
                el.append(BS(neuf, 'html.parser'))
        for r in refs:
            el.append(r)
        _recoller(el)
        if not el.get_text(strip=True):
            el.decompose()
    for i, (debut, _) in enumerate(table):
        if i not in faits:
            rapport.append('non trouvé : ' + debut[:60])
    return str(d)


def _recoller(el):
    """Les appels successifs sont séparés par une virgule, comme à l'origine."""
    sups = el.select('sup.ref, span.cite')
    for a, b in zip(sups, sups[1:]):
        if a.next_sibling is b:
            a.insert_after(', ' if a.name == 'span' else ',')


def nombres(html):
    d = BS(html, 'html.parser')
    for t in list(d.find_all(string=True)):
        if t.find_parent(['svg', 'template', 'script', 'style', 'a']):
            continue
        # montants des vignettes écrits volontairement au milliard près (« 4,435 Mds $ » = 4 435 milliards)
        if t.find_parent('div', class_='kpi-value') and re.fullmatch(r'\s*\d{1,3},\d{3} Mds \$\s*', str(t)):
            continue
        s = str(t)
        # pourcentages : une décimale
        # un taux directeur se lit au centième (1,25 %) : on ne l'arrondit pas
        s2 = re.sub(r'(?<![\d,])(\d+,\d{2,})(\s?%)',
                    lambda m: m.group(0) if 'directeur' in s[max(0, m.start() - 80):m.start()]
                    else _arrondi(m.group(1), 1) + m.group(2), s)
        # 0,ddd : deux décimales
        s2 = re.sub(r'(?<![\d,])(0,\d{3,})(?![\d,])', lambda m: _arrondi(m.group(1), 2), s2)
        # « 198,258 milliards » : un millième de milliard est un décimal, arrondi à une décimale
        s2 = re.sub(r'(?<![\d,])(\d{1,3},\d{3})(?![\d,])(\s+(?:milliards?|millions?|Mds))',
                    lambda m: _arrondi(m.group(1), 1) + m.group(2), s2)
        s2 = re.sub(r'(?<![\d,])(\d{1,3},\d{3})(?![\d,])(\s+(?:minutes?|ans|jours|mois|enfants?))',
                    lambda m: _arrondi(m.group(1), 1) + m.group(2), s2)
        s2 = re.sub(r'(?<![\d,])(\d{1,3},\d{3})(\s+à\s+\d+,\d+\s+(?:milliards?|millions?))',
                    lambda m: _arrondi(m.group(1), 1) + m.group(2), s2)
        if s2 != s:
            t.replace_with(s2)
    # tableaux commerciaux en milliards : cellules nues à trois décimales
    tds = [td for sec in d.select('section') if 'milliards' in (sec.select_one('p') or sec).get_text()
           for td in sec.select('table td')]
    for td in tds:
        x = td.get_text(strip=True)
        if re.fullmatch(r'\d{1,3},\d{3}', x):
            td.string = _arrondi(x, 1)
    return str(d)


def infobulles(html, sigles):
    """sigles : liste de (motif littéral, définition). Première occurrence par section."""
    d = BS(html, 'html.parser')
    exclus = ['svg', 'template', 'a', 'script', 'style', 'summary', 'h1', 'h2', 'h3', 'sup']
    for sec in d.select('section, header'):
        for motif, tip in sigles:
            rx = re.compile(r'(?<![\w-])' + re.escape(motif) + r'(?![\w-])')
            for t in sec.find_all(string=rx):
                if t.find_parent(exclus) or t.find_parent(class_='abbr'):
                    continue
                s = str(t)
                m = rx.search(s)
                span = d.new_tag('span', attrs={'class': 'abbr', 'data-tip': tip, 'tabindex': '0'})
                span.string = m.group(0)
                avant = NavigableString(s[:m.start()])
                apres = NavigableString(s[m.end():])
                t.replace_with(avant)
                avant.insert_after(span)
                span.insert_after(apres)
                break
    return str(d)


def renumeroter(html):
    """Forces et failles numérotées de 1 à n dans la page publique."""
    d = BS(html, 'html.parser')
    for kind in ('Force', 'Faille'):
        n = 0
        for h in d.select('details.tile h3'):
            m = re.match(kind + r' \d+ · ', h.get_text())
            if m:
                n += 1
                h.string = kind + ' ' + str(n) + ' · ' + h.get_text()[m.end():]
    return str(d)
