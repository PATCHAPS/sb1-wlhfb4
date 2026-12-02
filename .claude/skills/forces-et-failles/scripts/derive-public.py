#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Assemble une page à deux volets SAPERE à partir d'une fiche publiée.

Entrées :
  --fiche   JSON {pays, id, url, html, css} produit par l'extraction navigateur
  --volet1  fichier HTML du volet 1 (fragment, sans <style>)
  --css1    feuille de style du volet 1
  --sortie  chemin du fichier final

Le CSS de la fiche est rescopé en #<id>-src avec un vrai parseur (tinycss2),
blocs @media compris, y compris les sélecteurs qui n'ont jamais porté de préfixe.
Quatre ceintures de masquage sont posées sur le volet 2, puis SOIXANTE-SEPT
contrôles mécaniques sont exécutés (mode template) ; le fichier n'est écrit que s'ils passent
tous. Les contrôles ne sont pas décoratifs : chacun est né d'un défaut qui avait
été livré. Ce fichier est la copie UNIQUE de la dérivation — l'atelier et la
skill partagent le même, réunis le 18 septembre 2026 après qu'on eut découvert
que chacun portait des gardes que l'autre ignorait.
"""
import argparse, json, os, re, sys
from pathlib import Path
import tinycss2


def rescope(css, prefixe):
    """Préfixe chaque sélecteur de la feuille, en descendant dans les at-rules."""
    def prefixer_prelude(prelude):
        sel = tinycss2.serialize(prelude).strip()
        parts = []
        for s in sel.split(','):
            s = s.strip()
            if not s:
                continue
            if s.startswith(prefixe):
                parts.append(s)
            elif s in (':root', 'html', 'body'):
                parts.append(prefixe)                      # les variables descendent sur le conteneur
            else:
                parts.append('%s %s' % (prefixe, s))
        return ', '.join(parts)

    def rendre(regles):
        out = []
        for r in regles:
            if r.type == 'qualified-rule':
                out.append('%s{%s}' % (prefixer_prelude(r.prelude), tinycss2.serialize(r.content)))
            elif r.type == 'at-rule':
                nom = r.lower_at_keyword
                prelude = tinycss2.serialize(r.prelude).strip()
                if r.content is None:
                    out.append('@%s %s;' % (nom, prelude))
                elif nom in ('media', 'supports', 'layer', 'container'):
                    inner = tinycss2.parse_rule_list(r.content, skip_whitespace=True)
                    out.append('@%s %s{%s}' % (nom, prelude, rendre(inner)))
                else:  # keyframes, font-face : contenu laissé tel quel
                    out.append('@%s %s{%s}' % (nom, prelude, tinycss2.serialize(r.content)))
            elif r.type == 'error':
                raise SystemExit('CSS illisible : %s' % r.message)
        return '\n'.join(out)

    return rendre(tinycss2.parse_stylesheet(css, skip_whitespace=True))


def selecteurs_nus(css, prefixe):
    nus = []

    def scan(regles):
        for r in regles:
            if r.type == 'qualified-rule':
                for s in tinycss2.serialize(r.prelude).split(','):
                    s = s.strip()
                    if s and not s.startswith(prefixe):
                        nus.append(s)
            elif r.type == 'at-rule' and r.content and r.lower_at_keyword in ('media', 'supports', 'layer', 'container'):
                scan(tinycss2.parse_rule_list(r.content, skip_whitespace=True))

    scan(tinycss2.parse_stylesheet(css, skip_whitespace=True))
    return nus


GARDE = """
<script>
(function(){
  var page=document.getElementById('%(page)s');
  if(!page) return;
  var src=document.getElementById('%(src)s'), nf=document.getElementById('%(nf)s');
  var obs=null, enCours=false;
  function conforme(){
    if(src){
      if(!src.hasAttribute('hidden')) return false;
      if(src.style.display!=='none'||src.style.visibility!=='hidden') return false;
    }
    if(nf&&nf.style.display!=='block') return false;
    return true;
  }
  function tenir(){
    if(enCours||conforme()) return;          // rien à écrire : pas de nouvelle mutation, donc pas de boucle
    enCours=true;
    if(obs) obs.disconnect();                // l'observateur ne s'observe jamais lui-même
    if(src){src.setAttribute('hidden','');src.style.setProperty('display','none','important');
            src.style.setProperty('visibility','hidden','important');}
    if(nf){nf.style.setProperty('display','block','important');}
    if(obs) obs.observe(page,{attributes:true,subtree:true,attributeFilter:['style','hidden','class']});
    enCours=false;
  }
  tenir();
  if(window.MutationObserver){
    obs=new MutationObserver(tenir);
    obs.observe(page,{attributes:true,subtree:true,attributeFilter:['style','hidden','class']});
  }
  var etats=null;
  window.addEventListener('beforeprint',function(){
    etats=[].map.call(nf.querySelectorAll('details'),function(d){var o=d.open;d.open=true;return o;});
  });
  window.addEventListener('afterprint',function(){
    if(!etats) return;
    [].forEach.call(nf.querySelectorAll('details'),function(d,i){d.open=etats[i];});
    etats=null;
  });
})();
</script>
"""


GARDE_IMPRESSION = """
<script>
(function(){
  var nf=document.getElementById('%(nf)s');
  if(!nf) return;
  var etats=null;
  window.addEventListener('beforeprint',function(){
    etats=[].map.call(nf.querySelectorAll('details'),function(d){var o=d.open;d.open=true;return o;});
  });
  window.addEventListener('afterprint',function(){
    if(!etats) return;
    [].forEach.call(nf.querySelectorAll('details'),function(d,i){d.open=etats[i];});
    etats=null;
  });
})();
</script>
"""


MOIS = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet',
        'août', 'septembre', 'octobre', 'novembre', 'décembre']


TENDANCES = {'up': 'en progression', 'down': 'en recul', 'flat': 'stable',
             'mixed': 'contrastée', '': 'non renseignée'}


# Le littéral des piliers se lit tolérant et s'écrit canonique. Une fiche sur
# vingt et une l'écrivait « var DATA={ » sans espaces : la page fonctionnait,
# et c'est le report de substance vers le dossier inerte qui revenait vide,
# sans que rien ne le signale. Un lecteur strict transforme une variation
# d'écriture en perte de matière ; c'est au lecteur d'être large et au
# contrôle d'exiger l'uniformité.
BLOB = re.compile(r'var\s+DATA\s*=\s*(\{.*?\})\s*;', re.S)
BLOB_CANONIQUE = re.compile(r'var DATA = \{')


def substance_piliers(html):
    """Rend en balisage inerte la substance que le littéral « var DATA » porte.

    En mode template, derive.py retire les scripts du dossier : un <template>
    doit être inerte, et la page est injectée dans un site dont on ne maîtrise
    pas le JavaScript. Seulement voilà, les neuf fiches de piliers — le pourquoi
    de chaque note, ce qui tient, ce qui fragilise, la tendance — vivent dans ce
    littéral. Les retirer avec le script, c'est publier un dossier de référence
    amputé de plus d'un quart de sa matière, et parfois d'un chiffre pivot.

    D'où ce report : la même matière, re-déposée en balisage muet, lisible par
    le pipeline des interconnexions, jamais rendue à l'écran. Rien n'est ajouté
    ni reformulé ; on ne fait que changer le véhicule.
    """
    m = BLOB.search(html)
    if not m:
        return ''
    try:
        data = json.loads(m.group(1))
    except ValueError:
        return ''
    out = ['<div hidden data-role="piliers-sapere" '
           'aria-hidden="true">']
    for rang, bloc in data.items():
        out.append('<section data-pilier="%s" data-poids="%s" data-note="%s">'
                   % (rang, bloc.get('p', ''), bloc.get('n', '')))
        out.append('<h4>%s &middot; %s</h4>' % (rang, bloc.get('t', '')))
        for champ, cle in (('pourquoi', 'r'), ('tient', 'h'),
                           ('fragilise', 'w')):
            if bloc.get(cle):
                out.append('<div data-champ="%s">%s</div>' % (champ, bloc[cle]))
        tr = bloc.get('tr', '')
        if tr or bloc.get('trx'):
            out.append('<div data-champ="tendance" data-sens="%s">%s%s</div>'
                       % (tr, TENDANCES.get(tr, tr),
                          (' : ' + bloc['trx']) if bloc.get('trx') else ''))
        out.append('</section>')
    out.append('</div>')
    return '\n'.join(out)


def date_fr(iso):
    """2026-09-12 -> « 12 septembre 2026 », la forme écrite dans les deux volets."""
    if not iso:
        return ''
    an, mo, jo = iso.split('-')
    return '%d %s %s' % (int(jo), MOIS[int(mo) - 1], an)


def _norm(nom):
    import unicodedata
    n = unicodedata.normalize('NFD', nom.lower())
    n = ''.join(c for c in n if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z]', '', n)


def emprises(master, public):
    """Compare les points d'emprise acteur par acteur entre les deux volets.

    Le MASTER les porte dans ses blocs d'influence, le PUBLIC dans la table des
    emprises. Un acteur coté dans les deux doit porter le même nombre de points :
    c'est le contrôle qui manquait le 13 septembre 2026, quand la Russie valait
    quatre points dans le dossier et trois dans la page.
    """
    m = {_norm(n): d for n, d in re.findall(r'<div class="power">([^<]+)</div>\s*<div class="dots"[^>]*>(●+)</div>', master)}
    p = {_norm(n): d for n, d in re.findall(r'<td>([^<]+)</td>\s*<td class="dots"[^>]*>(●+)</td>', public)}
    return [(n, m[n], p[n]) for n in set(m) & set(p) if m[n] != p[n]]


def theses(master, public):
    """La sous-thèse du MASTER et la thèse du PUBLIC doivent dire la même chose.

    Elles sont formulées différemment par construction (l'une pour l'analyste,
    l'autre pour le lecteur) : le contrôle ne compare donc pas les phrases, il
    vérifie qu'elles partagent assez de vocabulaire porteur pour ne pas être deux
    angles éditoriaux distincts. Le 13 septembre 2026, le MASTER défendait encore
    « une influence qui se rétrécit » quand le PUBLIC avait changé d'axe.
    """
    a = re.search(r'class="sub sub-thesis">(?:[^<]*?·\s*)?([^<]+)</div>', master)
    b = re.search(r'<p class="thesis">(.*?)</p>', public, re.S)
    if not a or not b:
        return None, None, 0
    def mots(t):
        t = re.sub(r'<[^>]+>', ' ', t).lower()
        vides = {'dans', 'pour', 'avec', 'plus', 'sans', 'cette', 'leurs', 'elle', 'mais'}
        return {w for w in re.findall(r"[a-zà-ÿ]{5,}", t) if w not in vides}
    ma, mb = mots(a.group(1)), mots(b.group(1))
    return a.group(1).strip(), re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', b.group(1))).strip(), len(ma & mb)


def score_affiche(texte):
    """La note globale telle qu'elle s'affiche, quel que soit le volet."""
    m = (re.search(r'<div class="num"[^>]*>(\d,\d)', texte)
         or re.search(r'class="stamp-score">(\d,\d)', texte))
    return m.group(1) if m else None


def posterieures(texte, arrete, revise=''):
    """Dates en clair postérieures à la fenêtre d'observation déclarée.

    Garde-fou contre l'inverse de l'antidatage : une fiche qui se dit arrêtée en
    juillet ne peut pas citer un fait d'octobre. Les horizons annoncés (« jusqu'en
    août 2026 ») ne sont pas des observations : ils sont écartés.
    """
    if not arrete:
        return []
    # les blocs qui parlent explicitement de l'avenir — points de bascule et
    # trajectoires — ne sont pas des observations : on les retire avant de scanner
    for cls in ('threshold', 'scenario', 'thresholds', 'scenarios'):
        texte = re.sub(r'<div class="%s(?: [^"]*)?">.*?</div>\s*</div>' % cls, ' ', texte, flags=re.S)
    # le MASTER range ses trajectoires dans <section id="scenarios"> : le bloc est
    # prospectif par construction, ses dates ne sont pas des observations
    texte = re.sub(r'<section id="scenarios">.*?</section>', ' ', texte, flags=re.S)
    # Le journal de fabrication porte la date à laquelle la fiche a été corrigée,
    # qui est postérieure à la fenêtre par construction : c'est une observation sur
    # le document, pas sur le pays, au même titre que la date d'un dépôt de presse.
    texte = re.sub(r'<div[^>]*data-role="journal".*?<!--/journal-->', ' ', texte, flags=re.S)
    an0, mo0, jo0 = (int(x) for x in arrete.split('-'))
    revision = date_fr(revise)                         # le bandeau de révision n'est pas une observation
    trouvees = []
    for m in re.finditer(r'(?:(\d{1,2})\s+)?(%s)\s+(\d{4})' % '|'.join(MOIS), texte):
        jour, mois, annee = m.group(1), m.group(2), int(m.group(3))
        rang = (annee, MOIS.index(mois) + 1, int(jour or 1))
        if rang <= (an0, mo0, jo0):
            continue
        import html as _html
        amont = _html.unescape(re.sub(r'<[^>]+>', ' ', texte[max(0, m.start() - 60):m.start()]))
        if re.search(r"jusqu'|jusqu’|d'ici|d’ici|à l'horizon|à l’horizon|prévu\w*\s+(?:pour|en)|attendu\w*\s+(?:pour|en)|expire\w*\s+le|échéance\w*\s+(?:du|le|en)|entrer en service|en vigueur (?:en|le)|entre en vigueur|avant (?:le|fin|mi-)|au plus tard|pas au-delà d|d'ici à|d’ici à|à compter (?:de|du|d['’])|report\w*\s+(?:à|au)|pr[ée]sidera|pr[ée]sidence\s+en|prendra\s+la\s+pr[ée]sidence|[ée]dition dat[ée]e? du|num[ée]ro dat[ée]? du|dat[ée]e? du", amont):
            continue                                   # horizon annoncé, pas une observation
        # La date du DÉPÔT DE PRESSE n'est pas une observation sur le pays : c'est
        # une observation sur le corpus, et c'est elle qui justifie qu'une fenêtre
        # NE SOIT PAS étendue. Une fiche que le dépôt ne nourrit pas doit pouvoir
        # écrire « le dépôt du 14 septembre ne contient que deux sujets » sans que
        # le contrôle y lise un fait postérieur à sa propre fenêtre.
        if re.search(r"(?:d[ée]p[ôo]t(?: de presse)?|corpus|revue de presse|"
                     r"relev[ée]|lot)\s+(?:du|dat[ée]\s+du)\s*$", amont):
            continue
        # Une échéance électorale à venir est un horizon, pas une observation. La garde
        # a bloqué le Cap-Vert sur « élection présidentielle du 15 novembre 2026 » et sur
        # « brigue sa réélection le 15 novembre 2026 », deux formulations légitimes d'un
        # scrutin qui n'a pas eu lieu. Conformément à la doctrine de la série, la garde
        # apprend la formulation au lieu qu'on retire la date ; le contrôle reste entier
        # pour une date d'observation, ce que le jeu d'essai vérifie dans les deux sens.
        if re.search(r"(?:[ÉE]lection|[ée]lection|r[ée][ée]lection|scrutin|[ée]chéance électorale|"
                     r"premier tour|second tour|[Pp]r[ée]sidentielle|[Ll][ée]gislatives|"
                     r"[Mm]unicipales|[Rr][ée]f[ée]rendum)[^.]{0,40}?\b(?:du|de|le|en)\s*$", amont):
            continue
        # La garde ci-dessus lit quarante caractères en AMONT. « Le 5 décembre
        # 2026, presque dix ans jour pour jour après avoir chassé Yahya Jammeh
        # par les urnes, le pays vote de nouveau » place le mot électoral cent
        # trente caractères plus loin, et EN AVAL. On lit donc la PHRASE qui
        # porte la date, des deux côtés : si elle parle d'un scrutin, la date
        # est un horizon. Le contrôle reste entier pour une observation datée
        # d'après la fenêtre, y compris dans la phrase voisine d'une phrase
        # électorale, ce que le jeu d'essai vérifie dans les deux sens.
        nu = re.sub(r'<[^>]+>', ' ', texte)
        pos = len(re.sub(r'<[^>]+>', ' ', texte[:m.start()]))
        deb = max(nu.rfind('.', 0, pos), nu.rfind(';', 0, pos),
                  nu.rfind('!', 0, pos), nu.rfind('?', 0, pos)) + 1
        fin_ = min(x for x in (nu.find('.', pos + len(m.group(0))),
                               nu.find(';', pos + len(m.group(0))),
                               len(nu)) if x != -1)
        phrase = nu[deb:fin_]
        if re.search(r"[ée]lection|r[ée][ée]lection|scrutin|urnes|pr[ée]sidentielle|"
                     r"l[ée]gislatives|municipales|r[ée]f[ée]rendum|suffrage|"
                     r"\bvote\b|\bvotent\b|\bvotera\b|\bvoteront\b|\bvoter\b|"
                     r"campagne [ée]lectorale|[ée]ch[ée]ance [ée]lectorale", phrase, re.I):
            continue
        if revision and m.group(0) == revision:
            continue
        trouvees.append(m.group(0))
    return sorted(set(trouvees))


# Un classement, un indice, un rang : cela se vérifie. Donc cela se lie.
# Motif de citation -> (nom de la source, fragment d'URL qui doit être atteignable).
# Le contrôle porte sur l'URL et non sur le libellé du lien : ce qui compte est
# que le lecteur puisse remonter à la source, quelle que soit la formulation
# choisie pour l'ancre.
CLASSEMENTS = [
    (r'classement RSF|Reporters sans fronti[eè]res|libert[ée] de la presse',
     'Reporters sans frontières', 'rsf.org'),
    (r'indice de perception de la corruption|Transparency',
     'Transparency International', 'transparency.org'),
    (r"indice mondial de l['’]innovation", "OMPI, indice mondial de l'innovation",
     'wipo.int'),
    (r'indice de Gini', 'Banque mondiale, indice de Gini', 'worldbank.org'),
    (r'indice de d[ée]veloppement humain', 'PNUD', 'hdr.undp.org'),
    (r'selon le SIPRI|le SIPRI mesure', 'SIPRI', 'sipri.org'),
    (r'r[ée]serves mondiales (identifi[ée]es )?de phosphate', 'USGS, phosphates',
     'usgs.gov'),
    (r'r[ée]solution 2797', 'Conseil de sécurité des Nations unies', 'un.org'),
]


def classements_sans_source(texte):
    """Classements cités dans TEXTE sans lien vers la source qui les publie."""
    # les liens du littéral « var DATA » portent des guillemets échappés
    liens = ' '.join(re.findall(r'href=\\?"(https?://[^"\\]+)', texte))
    return [src for motif, src, hote in CLASSEMENTS
            if re.search(motif, texte, re.I) and hote not in liens]


def cartes_sans_entrees(texte):
    """Cartes du bloc « Le pouvoir » privées de leur jeu d'entrées.

    Une carte qui n'a que ses paragraphes laisse un vide en regard de celle
    qui porte les factlines : le déséquilibre se voit à l'écran.
    """
    cartes = re.findall(r'<div class="power-card">(.*?)(?=<div class="power-card">|'
                        r'</div>\s*<div class="table-scroll"|</section>)', texte, re.S)
    manques = []
    for c in cartes:
        titre = re.search(r'<h3>([^<]+)</h3>', c)
        if 'q5box' not in c:
            manques.append(titre.group(1) if titre else 'carte sans titre')
    return manques


def notes_piliers(master, public):
    """Notes de piliers qui divergent entre le dossier et la page.

    Le MASTER les porte dans ses puces de matrice, le PUBLIC dans les siennes.
    Une note corrigée d'un côté et pas de l'autre ne se voit pas à l'oeil :
    elle se voit ici.
    """
    m = {n.strip(): s for n, s in re.findall(
        r'data-pil="[IVX]+"[^>]*>([^<0-9]+?)\s*(\d,\d)<', master)}
    p = {n.strip(): s for n, s in re.findall(
        r'<span class="mx-chip[^"]*"><span class="ar">[^<]*</span>([^<]+?) <b>(\d,\d)</b>',
        public)}
    return [(n, m[n], p[n]) for n in set(m) & set(p) if m[n] != p[n]]


def jetons_restants(texte):
    """Jetons de gabarit jamais substitués : __CARTE__, __NF__ et leurs pareils."""
    return sorted(set(re.findall(r'__[A-Z][A-Z0-9_]*__', texte)))


def pivots(chemin):
    """Chiffres qui doivent figurer mot pour mot dans les deux volets.

    Le MASTER est la source canonique : aucune donnée du volet public ne doit
    être plus récente que lui. Corriger un chiffre d'un seul côté est le défaut
    le plus discret de toute la chaîne, parce qu'il ne casse rien à l'écran.
    Le fichier <iso>-pivots.txt le rend bloquant.
    """
    try:
        lignes = open(chemin, encoding='utf-8').read().split('\n')
    except IOError:
        return None
    out = []
    for l in lignes:
        l = l.split('#')[0].strip()
        if l:
            out.append(l)
    return out


def pivots_manquants(liste, master, public):
    """(chiffre, où il manque) pour chaque pivot absent d'un des deux volets."""
    manques = []
    for p in liste:
        ou = []
        if p not in master:
            ou.append('dossier')
        if p not in public:
            ou.append('page')
        if ou:
            manques.append((p, ' et '.join(ou)))
    return manques


# Règle de plafonnement du pilier IX, SAPERE 2.2 : la note est la moyenne
# arithmétique des cinq sous-indicateurs A à E, plafonnée à 2,5 dès que DEUX
# d'entre eux au moins sont à 2 ou moins. Le seuil est le même pour les 54
# fiches ; c'est ce que ce contrôle vérifie, fiche par fiche, plutôt que de
# s'en remettre à la prose. Un plafond appliqué ici et pas là, ou appliqué
# sur un décompte différent, cesserait d'être une règle.
# Les sous-indicateurs s'écrivent au demi-point : « C sécurité = 2,5 ». Lus en
# entier, ils perdent la décimale, et le contrôle conclut alors au plafonnement
# d'une fiche qui n'a pas à l'être : A3 B3 C2,5 D3 E2,5 se lisait « C2 E2 »,
# soit deux sous-indicateurs à 2 ou moins, soit un plafond à 2,5 réclamé contre
# une note juste de 2,8. Les six fiches d'Afrique du Nord n'avaient que des
# entiers ; la Côte d'Ivoire est la première à porter des demis, et c'est elle
# qui a fait tomber le contrôle, à tort.
SOUS_IX = re.compile(r'\b([A-E])\s+[^=<]{0,70}?=\s*([1-5](?:,[0-9])?)(?![0-9,])')
NOTE_IX = re.compile(r'(?:P09|[Nn]ote du pilier IX)\s*=\s*([0-9],[0-9])\s*/\s*5')


def pilier_neuf(fiche):
    """(verdict, détail) sur la règle de plafonnement du pilier IX.

    Renvoie True quand la fiche ne porte pas de bloc de calcul : toutes n'en
    ont pas, et l'absence n'est pas une faute de ce contrôle-ci.
    """
    txt = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', fiche))
    m = re.search(r'Pilier (?:IX|P09).{0,2600}', txt)
    if not m:
        return True, 'pas de bloc de calcul du pilier IX'
    bloc = m.group(0)
    vals = {}
    for k, v in SOUS_IX.findall(bloc):
        vals.setdefault(k, float(v.replace(',', '.')))
    n = NOTE_IX.search(bloc)
    if len(vals) != 5 or not n:
        return False, 'bloc IX incomplet : %d sous-indicateurs, note %s' % (
            len(vals), 'absente' if not n else n.group(1))
    moy = sum(vals.values()) / 5.0
    bas = sum(1 for v in vals.values() if v <= 2)
    attendue = min(moy, 2.5) if bas >= 2 else moy
    affichee = float(n.group(1).replace(',', '.'))
    if abs(float(arrondi_dixieme(attendue)) - affichee) >= 0.05:
        return False, ('%s, moyenne %.2f, %d sous-indicateur(s) a 2 ou moins '
                       '-> attendu %.1f, affiche %.1f'
                       % (''.join('%s%s' % (k, ('%g' % vals[k]).replace('.', ','))
                                     for k in 'ABCDE'),
                          moy, bas, float(arrondi_dixieme(attendue)), affichee))
    return True, ''


REGLE_IX = re.compile(
    r'R[èe]gle commune aux(?: \d+)? fiches de la s[ée]rie\s*:\s*la note du pilier IX est la moyenne '
    r'arithm[ée]tique des cinq sous-indicateurs, plafonn[ée]e [àa] 2,5 d[èe]s que deux '
    r'd(?:&rsquo;|’|\')entre eux au moins sont [àa] 2 ou moins')


def regle_neuf_enoncee(fiche):
    """Une fiche qui calcule le pilier IX énonce la règle dans les termes de la série.

    Le contrôle arithmétique voisin vérifie que le plafond est bien appliqué ;
    celui-ci vérifie qu'il est bien DIT, et dit pareil partout. La fiche
    algérienne énonçait sa propre version, correcte mais particulière : « B et C
    sont tous deux inférieurs ou égaux à 2, ce qui plafonne le pilier ». Elle
    décrivait son cas au lieu d'énoncer la règle, si bien qu'un lecteur ne
    pouvait pas savoir si le plafond était général ou algérien. Rien ne le
    signalait, le calcul étant juste.
    """
    plat = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', fiche)).replace(' ', ' ')
    if not re.search(r'[Pp]ilier (?:IX|P09)', plat):
        return True
    return bool(REGLE_IX.search(plat))


# Le compte annoncé en toutes lettres se recompte sur les MÊMES cinq valeurs que
# le contrôle arithmétique voisin : on ne relit pas le bloc avec un second
# motif, on réutilise pilier_neuf. Le premier jet du 17 septembre 2026 avait
# écrit son propre SOUS_IX, écrasant celui d'au-dessus, et ne reconnaissait la
# forme d'aucune fiche sauf deux : une garde qui ne s'applique presque jamais
# et casse sa voisine est pire que pas de garde du tout.
COMPTE_IX = re.compile(r'[Ii]ci (aucun|un|deux|trois|quatre|cinq) (?:le[s]? sont|l[ae] est)')
_MOTS_IX = {'aucun': 0, 'un': 1, 'deux': 2, 'trois': 3, 'quatre': 4, 'cinq': 5}


def compte_sous_indicateurs(fiche):
    """Le dossier annonce COMBIEN de sous-indicateurs sont à 2 ou moins : on les
    recompte au lieu de le relire.

    Relevé sur la fiche sierra-léonaise le 17 septembre 2026 : A = 2, B = 1,
    C = 3, D = 1, E = 2, soit QUATRE valeurs à 2 ou moins, quand le dossier
    écrivait « trois ». La moyenne, 1,8, était juste ; le plafond ne mordait pas
    davantage ; rien ne se voyait. Seule la phrase qui ÉNONCE la règle la
    contredisait. Le dossier de la génération précédente portait déjà l'erreur,
    et la mise aux normes l'a recopiée au lieu de recompter : un chiffre relu
    plutôt que calculé, ce que cette chaîne existe pour empêcher.

    Renvoie None quand tout concorde OU que la fiche n'annonce pas de compte,
    sinon le couple (mot annoncé, compte réel).
    """
    txt = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', fiche))
    c = COMPTE_IX.search(txt)
    if not c:
        return None
    m = re.search(r'Pilier (?:IX|P09).{0,2600}', txt)
    if not m:
        return None
    vals = {}
    for k, v in SOUS_IX.findall(m.group(0)):
        vals.setdefault(k, float(v.replace(',', '.')))
    if len(vals) != 5:
        return None
    reel = sum(1 for v in vals.values() if v <= 2)
    return None if _MOTS_IX[c.group(1)] == reel else (c.group(1), reel)


MOIS_FR = {'janvier': 1, 'février': 2, 'fevrier': 2, 'mars': 3, 'avril': 4,
           'mai': 5, 'juin': 6, 'juillet': 7, 'août': 8, 'aout': 8,
           'septembre': 9, 'octobre': 10, 'novembre': 11, 'décembre': 12,
           'decembre': 12}
ATTENTE = re.compile(
    r"(attendue?s?|pr[ée]vue?s?|escompt[ée]e?s?)\s+(?:pour\s+|[àa]\s+|en\s+|le\s+)?"
    r"(mi-|d[ée]but\s+|fin\s+|courant\s+)?"
    r"(?:(janvier|f[ée]vrier|mars|avril|mai|juin|juillet|ao[uû]t|septembre|"
    r"octobre|novembre|d[ée]cembre)\s+)?(20\d\d)", re.I)
# Une attente est close de deux façons : elle a eu lieu, ou elle a échoué. Le
# motif ne connaissait que la première. « Depuis l'échec de l'élection
# présidentielle prévue en décembre 2021 » écrit le démenti AVANT la date : le
# futur y est fermé, et plus fermement que par un accomplissement.
RESOLU = re.compile(
    r"livr[ée]|re[çc]u|r[ée]alis[ée]|obtenu|atteint|sur les |vers[ée]|d[ée]caiss"
    r"|[ée]chec d|avort[ée]|annul[ée]|report[ée]|n['\u2019]a (?:jamais )?eu lieu"
    r"|ne s['\u2019]est (?:jamais )?tenue?|jamais tenue?",
    re.I)
_AP = "(?:e |['\u2019])"
QUALIFIE = re.compile(
    "n" + _AP + "(?:est|sont) pas [ée]tabli|non [ée]tabli|[àa] la date d" + _AP + "arr[êe]t"
    "|reste en vigueur|toujours en vigueur|n" + _AP + "est pas confirm|pas intervenu"
    "|demeure en vigueur|sans qu" + _AP + "(?:il|elle) soit [ée]tabli", re.I)


def echeances_depassees(fiche, arrete):
    """Une attente que la date d'arrêt a déjà dépassée, et que rien ne qualifie.

    Relevé sur la fiche nigérienne le 17 septembre 2026 : le dossier écrivait
    QUATRE fois que le remboursement de l'avance chinoise était « attendu
    mi-2026 », pour une fiche arrêtée au 14 septembre 2026. L'attente était donc
    derrière, et la fiche ne disait ni qu'elle s'était réalisée ni qu'elle ne
    s'était pas réalisée. Le lecteur, lui, lisait un futur.

    Ce défaut ne casse rien et ne se voit pas : il apparaît seulement quand la
    fenêtre d'observation avance, c'est-à-dire à chaque révision. Il est donc
    structurel à une série qui reprend ses dossiers.

    Une échéance dépassée reste PARFAITEMENT ÉCRIVABLE, à une condition : dire
    ce qu'on en sait à la date d'arrêt. C'est ce que cherche le contrôle, dans
    les 260 caractères qui suivent l'attente.

    Renvoie la liste des attentes dépassées et non qualifiées.
    """
    if not arrete:
        return []
    an, mo, jo = (int(x) for x in arrete.split('-'))
    # Le texte est DÉSÉCHAPPÉ avant d'être lu : « n&rsquo;est pas établie » est
    # exactement la qualification que le contrôle cherche, et l'entité la lui
    # cachait. Un contrôle qui ne reconnaît pas la formule de son propre
    # correctif signale une faute là où elle vient d'être réparée.
    import html as _html
    plat = _html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', fiche)))
    fautes = []
    for m in ATTENTE.finditer(plat):
        prefixe = (m.group(2) or '').strip().lower()
        mois = MOIS_FR.get((m.group(3) or '').lower().replace('û', 'u'))
        annee = int(m.group(4))
        if mois:
            ref = (annee, mois)
        elif prefixe.startswith('mi'):
            ref = (annee, 7)
        elif prefixe.startswith('d'):
            ref = (annee, 3)
        else:                      # « fin 2026 », « courant 2026 », « 2026 »
            ref = (annee, 12)
        if ref >= (an, mo):
            continue               # l'attente est encore devant
        if QUALIFIE.search(plat[m.end():m.end() + 260]):
            continue               # elle est dépassée, mais la fiche le dit
        # « 46 MW livrés sur 80 ATTENDUS en avril 2025 » n'est pas une attente,
        # c'est une attente DÉJÀ TRANCHÉE dans la même phrase : le résultat est
        # écrit juste avant. Le contrôle ne vise que les futurs restés ouverts.
        if RESOLU.search(plat[max(0, m.start() - 90):m.start()]):
            continue
        # « plus faibles QUE PRÉVU fin 2025 » compare un résultat à une attente :
        # l'attente est close, et c'est même son démenti qui est écrit. Une
        # comparaison n'est jamais un futur ouvert.
        if plat[max(0, m.start() - 5):m.start()].endswith('que '):
            continue
        fautes.append(re.sub(r'\s+', ' ', plat[m.start():m.start() + 90]))
    return sorted(set(fautes))


def sections_equilibrees(volet1):
    """Les sections du volet public ne s'imbriquent pas.

    La légende de l'échelle vit dans un fragment partagé qui se concatène entre
    les piliers et la suite du volet. Si la commande d'assemblage oublie de
    refermer la section des piliers, la suivante s'ouvre à l'intérieur : rien ne
    se voit à l'écran, les marges se décalent d'un cran, et le balisage livré
    est faux. Un <section> dans un <section>, ici, n'est jamais voulu.
    """
    profondeur = maxi = 0
    for m in re.finditer(r'<section\b|</section>', volet1):
        profondeur += 1 if m.group(0) == '<section' else -1
        maxi = max(maxi, profondeur)
        if profondeur < 0:
            return False
    return profondeur == 0 and maxi <= 1


# ---------------------------------------------------------------------------
# Contrôle 32 · le bandeau de classement régional du verdict.
#
# Le rail est la seule mesure du verdict qui ne se lit nulle part ailleurs dans
# la fiche : c'est une comparaison entre plusieurs dossiers, et donc la seule
# qui puisse se périmer sans que rien ne casse à l'écran. Rescorer un pilier
# dans un pays laisse un rail faux dans tous les autres. Les notes sont ici
# recalculées depuis chaque littéral « var DATA », jamais lues dans une prose.
RAIL_E = re.compile(r'<span class="(rang-e(?: ici)?)">\s*<span class="rang-n">([0-9],[0-9])</span>'
                    r'\s*<span class="rang-p">([^<]+)</span>')


# ---- ARITHMÉTIQUE DU SCORE, UNE SEULE FOIS (révision -e, 18 septembre 2026) ----
# Cinq endroits du moteur recalculaient la somme pondérée chacun à sa façon, en
# flottants, et trois arrondissaient avec round() ou '%.1f', qui arrondissent au
# pair : une somme exacte de 2,45 sortait 2,4499999999999997, puis 2,4. Tout
# calcul de score passe désormais ici, en Decimal lu depuis les chaînes.
import decimal as _DEC
POIDS_D = {'I': _DEC.Decimal('13.5'), 'II': _DEC.Decimal('13.5'), 'III': _DEC.Decimal('9'),
           'IV': _DEC.Decimal('9'), 'V': _DEC.Decimal('9'), 'VI': _DEC.Decimal('13.5'),
           'VII': _DEC.Decimal('9'), 'VIII': _DEC.Decimal('13.5'), 'IX': _DEC.Decimal('10')}


def _dec(x):
    """Une note en Decimal, depuis « 2,3 », « 2.3 » ou le flottant 2.3."""
    return _DEC.Decimal(str(x).strip().replace(',', '.'))


def arrondi_dixieme(x):
    """Le dixième le plus proche, 0,05 au dixième supérieur. Jamais round()."""
    return _dec(x).quantize(_DEC.Decimal('0.1'), rounding=_DEC.ROUND_HALF_UP)


def score_pondere(notes):
    """(somme brute, poids documenté, score rapporté), tous en Decimal.

    Pour une fiche à neuf piliers, le poids documenté vaut 100 et le score
    rapporté EST la somme brute : la formule ne change rien aux fiches entières.
    Pour une fiche qui déclare des piliers non notés, le dénominateur est le poids
    réellement documenté (l'Érythrée : 77,5)."""
    poids = sum(POIDS_D[k] for k in notes)
    brute = sum(_dec(v) * POIDS_D[k] for k, v in notes.items()) / 100
    return brute, poids, (brute * 100 / poids if poids else None)


def notes_admises(notes, html):
    """Neuf notes, ou exactement les piliers que la fiche DÉCLARE non notés.

    L'exception vit dans la fiche, jamais dans une liste du code : un dossier à
    qui il manque deux notes par accident n'est pas admis."""
    if len(notes) == 9:
        return True
    if len(notes) < 6:
        return False
    manquants = [r for r in ROMAINS if r not in notes]
    return piliers_non_notes(html) == manquants


def html_master(fichier):
    import json as _json
    with open(_master_path(fichier), encoding='utf-8') as _f:
        return _json.load(_f)['html']


def score_master(chemin):
    """Somme pondérée des neuf piliers, relue au littéral du MASTER visé."""
    try:
        h = json.load(open(_master_path(chemin), encoding='utf-8'))['html']
    except (IOError, ValueError, KeyError):
        return None
    m = BLOB.search(h)
    if not m:
        return None
    try:
        blob = json.loads(m.group(1))
    except ValueError:
        return None
    try:
        notes = {k: b['n'].split('/')[0] for k, b in blob.items()}
    except (KeyError, AttributeError):
        return None
    if not notes_admises(notes, h):
        return None
    return score_pondere(notes)[2]


def table_rangs(chemin='rangs.txt'):
    """(région, iso, pays affiché, MASTER), dans l'ordre déclaré du rail."""
    try:
        lignes = open(chemin, encoding='utf-8').read().split('\n')
    except IOError:
        return None
    out = []
    for l in lignes:
        l = l.split('#')[0].strip()
        if not l:
            continue
        # Tabulations, et elles seules. Découpé sur l'espace, « Afrique de
        # l'Ouest » devenait trois champs et « Côte d'Ivoire » deux : la table
        # se décalait d'une colonne et plus aucun ISO ne se trouvait. Le
        # contrôle disait alors « fiche absente de la table de classement »,
        # ce qui se lit comme une ligne oubliée et non comme un lecteur cassé.
        champs = [x.strip() for x in l.split('\t')]
        if len(champs) < 4:
            return None
        out.append((champs[0], champs[1], champs[2], champs[3]))
    return out


# Les chemins de rangs.txt sont des noms nus. Les MASTER ouest-africains vivent
# dans ouest/, et deux d'entre eux y portent un nom légèrement différent de
# celui que la table déclare : on cherche le fichier au lieu de le supposer.
def _master_path(nom):
    for r in ('.', 'ouest', 'centre', 'nord', 'est', 'australe', 'caucase-asie-centrale', 'asie-sud', 'asie-sud-est', 'asie-est', 'moyen-orient', '..', '../ouest', '../centre', '../nord'):
        c = os.path.join(r, nom)
        if os.path.exists(c):
            return c
    base = os.path.splitext(nom)[0].replace('-', '')
    for r in ('.', 'ouest', 'centre', 'nord', 'est', 'australe', 'caucase-asie-centrale', 'asie-sud', 'asie-sud-est', 'asie-est', 'moyen-orient', '..', '../ouest', '../centre', '../nord'):
        if not os.path.isdir(r):
            continue
        for f in os.listdir(r):
            if f.endswith('.json') and os.path.splitext(f)[0].replace('-', '') == base:
                return os.path.join(r, f)
    return nom


# --- Gouttière du verdict : la cascade rejouée, et non une ligne lue ----------
# Le bloc du verdict est redéclaré par la feuille d'appoint, au premier niveau,
# APRÈS le @media où le gabarit de base pose la gouttière commune. Une propriété
# raccourcie y suffit à effacer les côtés à toutes les largeurs, sans rien casser
# à l'écran : le verdict se retrouve seul collé aux bords, et il porte le titre le
# plus long de la fiche. On rejoue donc la cascade pour deux sélecteurs et deux
# largeurs, et on exige la même gouttière de part et d'autre.
GOUT_REGLE = re.compile(r'([^{}]+)\{([^{}]*)\}')
GOUT_MEDIA = re.compile(r'@media\(max-width:(\d+)px\)\{')


def _gouttiere(decl, courant):
    """Gouttière gauche après application d'un bloc de déclarations."""
    for prop, val in re.findall(r'([a-z-]+)\s*:\s*([^;]+)', decl):
        if prop == 'padding':
            parts = val.split('!')[0].split()
            if len(parts) == 1:
                courant = parts[0].strip()
            elif len(parts) >= 2:
                courant = parts[1].strip()
        elif prop == 'padding-left':
            courant = val.split('!')[0].strip()
    return courant


def gouttieres(css, nf):
    """{largeur: {sélecteur: gouttière}} pour .section et .footer-verdict."""
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    etat = {640: {'.section': None, '.footer-verdict': None},
            1100: {'.section': None, '.footer-verdict': None}}
    i, pile = 0, []   # pile des @media ouverts, avec leur borne
    while i < len(css):
        m = GOUT_MEDIA.search(css, i)
        r = GOUT_REGLE.search(css, i)
        if r is None:
            break
        if m is not None and m.start() < r.start():
            pile.append(int(m.group(1)))
            i = m.end()
            continue
        sels = [x.strip() for x in r.group(1).split(',')]
        # une accolade fermante de trop referme le @media courant
        reste = css[r.end():r.end() + 40].lstrip()
        for cible in ('.section', '.footer-verdict'):
            if any(x.endswith('%s %s' % (nf, cible)) or x == '%s %s' % (nf, cible)
                   for x in sels):
                for larg in etat:
                    if all(larg <= b for b in pile):
                        etat[larg][cible] = _gouttiere(r.group(2), etat[larg][cible])
        i = r.end()
        if reste.startswith('}'):
            if pile:
                pile.pop()
            i = css.index('}', r.end()) + 1
    return etat


def gouttiere_verdict(css, nf):
    """Griefs : le verdict doit avoir la gouttière des sections, aux deux largeurs."""
    etat = gouttieres(css, nf)
    griefs = []
    for larg in sorted(etat):
        s_, v_ = etat[larg]['.section'], etat[larg]['.footer-verdict']
        if s_ is None or v_ is None:
            griefs.append((larg, 'gouttière indéterminée (%s / %s)' % (s_, v_)))
        elif s_ != v_:
            griefs.append((larg, 'sections %s, verdict %s' % (s_, v_)))
    return griefs


def rail_perime(volet1, iso_courant):
    """Ce qui, dans le rail du verdict, ne correspond plus aux MASTER.

    Pas de rail : rien à vérifier, et c'est légitime, toutes les fiches de la
    série n'en portent pas encore un. Un rail présent, en revanche, engage les
    six dossiers d'un coup.
    """
    trouve = RAIL_E.findall(volet1)
    if not trouve:
        return []
    table = table_rangs()
    if table is None:
        return [('rangs.txt', 'table de classement introuvable ou illisible')]
    # Le rail compare une fiche à SA région, pas au continent : dès la deuxième
    # région inscrite dans la table, un contrôle qui lit tout la ferait tomber
    # partout. On restreint donc à la région de la fiche courante, et l'absence
    # de cette fiche dans la table est elle-même un grief.
    region = next((r for r, iso, _, _ in table
                   if iso.upper() == iso_courant.upper()), None)
    if region is None:
        return [(iso_courant, 'fiche absente de la table de classement')]
    table = [l for l in table if l[0] == region]
    griefs = []
    attendu, par_iso = {}, {}
    for _, iso, pays, fiche in table:
        # Quatrième point de comparaison d'ISO à rendre insensible à la casse.
        # L'ancienne table écrivait « mar », la nouvelle « MAR » : la région se
        # trouvait, le pays courant non, et le contrôle rendait deux griefs qui
        # décrivaient la fiche comme absente de sa propre table alors qu'elle y
        # était, à une majuscule près.
        par_iso[iso.upper()] = pays
        s = score_master(fiche)
        if s is None:
            griefs.append((pays, 'note illisible dans %s' % fiche))
        else:
            attendu[pays] = s
    if griefs:
        return griefs
    # l'ordre du rail suit les notes décroissantes, celui de la table aussi
    ordre = [p for _, _, p, _ in table]
    if [p for _, _, p in trouve] != ordre:
        griefs.append(('ordre', 'le rail porte %s, la table %s'
                       % (' > '.join(p for _, _, p in trouve), ' > '.join(ordre))))
    pays_courant = par_iso.get(iso_courant.upper(), '')
    for classe, affichee, pays in trouve:
        s = attendu.get(pays)
        if s is None:
            griefs.append((pays, 'absent de la table de classement'))
            continue
        juste = str(arrondi_dixieme(s)).replace('.', ',')
        if affichee != juste:
            griefs.append((pays, 'le rail affiche %s, le MASTER donne %s'
                           % (affichee, juste)))
        ici = classe.endswith('ici')
        if ici != (pays == pays_courant):
            griefs.append((pays, 'jeton « ici » mal placé'))
    if not pays_courant:
        griefs.append((iso_courant, 'fiche absente de la table de classement'))
    elif pays_courant not in [p for _, _, p in trouve]:
        griefs.append((pays_courant, 'la fiche courante ne figure pas dans son propre rail'))
    return griefs


# Bornes de l'échelle, dans l'ordre du bandeau de distribution. Ce sont les
# mêmes que celles de la légende : un niveau se déduit d'une note, jamais
# l'inverse.
BANDE_NIV = [('n1', 4.0, 5.01), ('n2', 3.0, 4.0), ('n3', 2.5, 3.0),
             ('n4', 1.5, 2.5), ('n5', 0.0, 1.5)]
BANDE_E = re.compile(r'<span class="bande-n ([^"]*)"><span class="bande-c">(\d+)</span>')
BANDE_RANG = re.compile(r'<div class="bande-rang"><b>(\d+)(?:re|de|e) sur (\d+)</b>')


# --- contrôle 45 : les superlatifs régionaux se vérifient dans les autres ----
# Une fiche ne peut pas établir seule qu'elle détient un record de la série :
# l'affirmation porte sur les quatorze autres. On va donc les lire.
SUPERLATIF_REGIONAL = re.compile(
    r"(?:la\s+seule\s+fiche[^.<]{0,80}pilier"
    r"|le\s+seul\s+dont\s+un\s+pilier"
    r"|la\s+seule\s+fiche\s+dont\s+l['’]?\s*\w+"
    r"|seule?\s+\w+\s+(?:de\s+la\s+s[ée]rie|des\s+quinze)"
    r"|la\s+plus\s+haute\s+de\s+toute\s+la\s+r[ée]gion"
    r"|le\s+seul\s+pilier[^.<]{0,80}(?:r[ée]gion|s[ée]rie|ouest-africain)"
    r"|seule?\s+\w+\s+des\s+quinze[^.<]{0,60}(?:zone\s+r[ée]siliente|pilier)"
    r"|la\s+plus\s+haute\s+de\s+(?:toute\s+)?la\s+(?:r[ée]gion|s[ée]rie)"
    r"|aucune?\s+autre\s+(?:fiche|pays)[^.<]{0,60}pilier"
    # \u00ab le seul de la s\u00e9rie \u00bb, sans nom commun entre \u00ab seul \u00bb et \u00ab de \u00bb : la
    # tournure existe et le motif \u00e0 \w+ obligatoire la laissait passer.
    # \u00ab le seul de la s\u00e9rie \u00c0 ENTRER EN ZONE R\u00c9SILIENTE \u00bb : la tournure sans nom
    # commun entre \u00ab seul \u00bb et \u00ab de \u00bb existe, et le motif \u00e0 \w+ obligatoire la
    # laissait passer. Mais elle ne se juge QUE si elle porte sur une note : \u00ab le
    # seul de la r\u00e9gion \u00e0 recevoir les plus gros navires \u00bb est un fait de port,
    # pas un rang, et le contr\u00f4le 45 n'a rien \u00e0 en dire.
    r"|le\s+seule?\s+(?:de\s+la\s+(?:s[\u00e9e]rie|r[\u00e9e]gion)|des\s+quinze)"
    r"[^.<]{0,60}(?:pilier|zone\s+r[\u00e9e]siliente|note\s+de)"
    r"|le\s+plus\s+(?:large|grand|fort)\s+[\u00e9e]cart"
    r"|[\u00e9e]cart[^.<]{0,30}le\s+plus\s+(?:large|grand|fort)"
    r"|(?:l[\u2019']\s*)?amplitude\s+(?:interne\s+)?la\s+plus"
    # Le d\u00e9compte : « le plus grand nombre de piliers en progression ». Sans
    # cette alternative la phrase n'atteignait aucune branche, faute d'\u00eatre
    # reconnue comme superlative.
    r"|(?:le\s+plus(?:\s+grand\s+nombre)?|le\s+moins"
    r"|le\s+(?:plus\s+petit|moindre)\s+nombre)\s+(?:de\s+)?piliers?\s+"
    r"(?:en\s+(?:progression|hausse|recul|baisse|repli)|qui\s+\w+))", re.I)

# Une phrase d'AMPLITUDE compare des DIFFÉRENCES, une phrase de NIVEAU
# compare des NOTES. Le même contrôle, deux arithmétiques.
# Les phrases qui prétendent à l'unicité SUR UN PLAFOND : « aucun pilier
# n'atteint la zone résiliente », « aucun ne sort de la zone fragile ». Ce n'est
# NI un niveau atteint, NI une tendance : c'est une BORNE SUPÉRIEURE, et les deux
# branches existantes répondaient à côté. La branche des niveaux testait la
# PRÉSENCE d'un pilier au-dessus d'un seuil, donc l'inverse de la proposition,
# et sur un seuil qui n'était pas celui de la phrase.
PLAFOND = re.compile(
    r"(?:aucun\w*|nul\w*)[^.;:]{0,60}?"
    r"(?:n['\u2019]atteint|ne d[\u00e9e]passe|ne sort|n['\u2019]entre|ne monte jusqu)"
    r"[^.;:]{0,60}?zone\s+(r[\u00e9e]siliente|sous\s+tension|fragile)", re.I)
SEUILS = {'resiliente': 3.0, 'sous tension': 2.5, 'fragile': 1.5}

# Les phrases qui prétendent à l'unicité SUR LE SCORE GLOBAL, et non sur un
# pilier. « La seule fiche dont le score sorte de la bande fragile » se juge
# sur la somme pondérée arrondie de chaque fiche de la région, jamais sur ses
# neuf notes prises une à une. Sans cette branche, la phrase tombait dans
# celle des niveaux de pilier, qui lui répondait exactement.
BANDE_SCORE = re.compile(
    r"(?:le\s+score|la\s+note\s+globale)[^.;:]{0,80}?"
    r"(?:sort\w*|d[\u00e9e]passe\w*|atteign\w*|atteint|reste\w*|entre\w*|tient)"
    r"[^.;:]{0,40}?bande\s+"
    r"(solidement\s+ancr[\u00e9e]e?|r[\u00e9e]siliente?|sous\s+tension|fragile|"
    r"d[\u00e9e]faillance(?:\s+critique)?)", re.I)
# Bornes BASSES des cinq bandes, du haut vers le bas. Une fiche « sort de la
# bande fragile » quand son score arrondi est >= 2,5.
BANDES = [('solidement ancree', 4.0), ('resiliente', 3.0), ('sous tension', 2.5),
          ('fragile', 1.5), ('defaillance', 1.0)]

# Les phrases qui prétendent à l'unicité SUR UNE TENDANCE, et non sur un
# niveau de note. « Aucun pilier ne monte », « rien ne progresse », « aucun ne
# recule » : ce sont des propositions sur le sens du mouvement depuis 2020, et
# elles se vérifient sur les tendances des quinze littéraux, pas sur les notes.
UNICITE_HAUSSE = re.compile(
    r"(?:aucun\w*|rien|nul\w*)[^.;:]{0,45}?"
    r"(?:ne\s+)?(?:monte|progresse|remonte|s['\u2019]am[\u00e9e]liore"
    r"|est\s+en\s+hausse|sont\s+en\s+hausse)", re.I)
UNICITE_RECUL = re.compile(
    r"(?:aucun\w*|rien|nul\w*)[^.;:]{0,45}?"
    r"(?:ne\s+)?(?:recule|baisse|descend|se\s+d[\u00e9e]grade"
    r"|est\s+en\s+(?:recul|baisse)|sont\s+en\s+(?:recul|baisse))", re.I)
# « C'est la seule fiche DANS CE CAS » ne porte pas sa proposition : elle la
# reprend de la phrase précédente. Sans cela, la branche des tendances laisse
# filer la phrase de reprise vers la branche des niveaux, qui la juge à côté.
REPRISE = re.compile(
    r"\bdans ce cas\b|\bde m[\u00eae]me\b|\bidem\b|\bce cas-l[\u00e0a]\b"
    r"|\ble m[\u00eae]me cas\b|\bcelle-l[\u00e0a] non plus\b", re.I)

# Les phrases qui prétendent à l'unicité SUR UN DÉCOMPTE de tendances : « le
# plus grand nombre de piliers en progression de la région », « le moins de
# piliers en recul des dix fiches ». Ce n'est ni un niveau, ni un plafond, ni
# une bande, ni l'unicité d'une tendance : c'est un CLASSEMENT par le nombre,
# et sans cette branche la phrase n'était pas même reconnue comme superlative.
DECOMPTE_TENDANCE = re.compile(
    r"(?P<sens>le\s+plus\s+grand\s+nombre|le\s+plus(?!\s+grand)"
    r"|le\s+moins|le\s+(?:plus\s+petit|moindre)\s+nombre)"
    r"\s+(?:de\s+)?piliers?\s+"
    r"(?:en\s+(?P<quoi>progression|hausse|recul|baisse|repli)"
    r"|qui\s+(?P<verbe>progressent|montent|reculent|baissent|se\s+d[\u00e9e]gradent))",
    re.I)
# Quel bout de l'échelle la tournure désigne, et sur quel sens elle porte.
_DEC_MAX = ('le plus grand nombre', 'le plus')
_DEC_UP = ('progression', 'hausse', 'progressent', 'montent')

# Les propositions qui affirment une PROXIMITÉ ou une ÉGALITÉ de score entre
# cette fiche et une autre. Elles ne se jugent PAS sur la somme non arrondie,
# que la page de lecture n'affiche jamais, mais sur le score AFFICHÉ, qui est
# tout ce que le lecteur a sous les yeux.
QUASI_IDENTITE = re.compile(
    r"aux\s+c[\u00f4o]t[\u00e9e]s\s+d"
    r"|au\s+coude\s+[\u00e0a]\s+coude"
    r"|[\u00e0a]\s+[\u00e9e]galit[\u00e9e]"
    r"|(?:presque|quasi(?:ment)?|pratiquement|[\u00e0a]\s+peu\s+pr[\u00e8e]s)"
    r"\s+(?:identiques?|[\u00e9e]gaux|le\s+m[\u00ea e]me)"
    r"|le\s+m[\u00ea e]me\s+score"
    r"|des\s+scores\s+identiques", re.I)

# Le JOURNAL DE LECTURE DU DÉPÔT : volume lu, décompte des sujets, motifs
# d'écart, arbitrage interne. Il appartient au dossier analytique et non à la
# page de lecture. Le motif ne vise que le registre COMPTABLE du journal, pas la
# provenance d'un fait énoncée pour le lecteur.
JOURNAL_DEPOT = re.compile(
    r"\d{2,4}\s+sujets"
    r"|sujets?\s+(?:[\u00e9e]cart[\u00e9e]s?|vers[\u00e9e]s?|examin[\u00e9e]s?|retenus?|lus?)"
    r"|n['\u2019]a\s+pas\s+[\u00e9e]t[\u00e9e]\s+retenu"
    r"|note\s+[\u00e9e]ditoriale\s+du\s+d[\u00e9e]p[\u00f4o]t"
    r"|lu\s+int[\u00e9e]gralement"
    r"|poids\s+[\u00e9e]ditorial"
    r"|\bbriques?\b", re.I)

ECART_INTERNE = re.compile(
    r"(?:plus\s+(?:large|grand|fort)\s+[\u00e9e]cart"
    r"|[\u00e9e]cart[^.<]{0,30}le\s+plus\s+(?:large|grand|fort)"
    r"|amplitude\s+(?:interne\s+)?la\s+plus)", re.I)


def journal_mal_place(fiche, volet):
    """Le journal de lecture du dépôt : refusé dans la page, exigé dans le dossier.

    Renvoie la liste des griefs. Les deux moitiés tiennent ensemble : couper la
    comptabilité de la page sans l'exiger du dossier ferait d'une règle de
    traçabilité une règle de silence.
    """
    griefs = []
    plat_v = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', volet))
    fautifs = sorted(set(m.group(0).lower() for m in JOURNAL_DEPOT.finditer(plat_v)))
    for f in fautifs:
        i = plat_v.lower().find(f)
        phrase = plat_v[max(0, plat_v.rfind('.', 0, i) + 1):i + 90].strip()
        griefs.append((f, 'journal du d\u00e9p\u00f4t dans la page de lecture : '
                       '\u00ab\u00a0%s\u00a0\u00bb' % re.sub(r'\s+', ' ', phrase)[:110]))
    # L'autre moitié : le dossier doit le porter.
    plat_f = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', fiche))
    if not JOURNAL_DEPOT.search(plat_f):
        griefs.append(('(dossier)', 'le dossier ne porte aucun journal de lecture du '
                       'd\u00e9p\u00f4t : la comptabilit\u00e9 doit changer de place, '
                       'pas dispara\u00eetre'))
    return griefs


# Le bloc commun d'explication des neuf piliers. Comme la légende, il vit dans
# un fragment partagé : oublié dans la commande d'assemblage, il ne casse rien à
# l'œil, et le lecteur perd la clé de lecture de la grille sans que rien ne le
# signale. C'est exactement le défaut qui a livré une carte muette sur mobile.
EXPL_PILIERS = re.compile(r'Ce que mesure chaque pilier')


def explication_piliers(volet1, master):
    """Le bloc d'explication des neuf piliers, présent et complet.

    Les neuf intitulés sont relus dans le LITTÉRAL du dossier, jamais dans une
    liste écrite à la main : un pilier renommé dans la grille et non répercuté
    ici ferait diverger l'explication de ce qu'elle explique.
    """
    if not EXPL_PILIERS.search(volet1):
        return ['bloc d\u2019explication des neuf piliers absent du volet public, ou jeton __PILIERS_EXPL__ non substitu\u00e9']
    m = BLOB.search(master)
    if not m:
        return []
    try:
        blob = json.loads(m.group(1))
    except ValueError:
        return []
    deb = volet1.index('Ce que mesure chaque pilier')
    fin = volet1.index('<!--/commun-->', deb)
    bloc = volet1[deb:fin]
    return ['intitul\u00e9 absent de l\u2019explication : %s' % v['t']
            for v in blob.values() if v['t'] not in bloc]


# ---- contrôle 57 : le bloc commun est commun, et cela se vérifie -------------
# Un fragment servi sur les 54 fiches n'a le droit de nommer ni un pays ni un
# score : il porte le barème, jamais une mesure. Le défaut ne se voit pas sur la
# fiche où on l'écrit, puisqu'il y est vrai ; il se voit sur les cinquante-trois
# autres, où personne ne relit ce bloc parce qu'il est réputé stable.
SCORE_NU = re.compile(r'\d,\d(?!\d*\s*%)')


def grille_concordante(master, public):
    """Une seule grille explicite par volet, identique et reconnue."""
    versions = [{v.lower() for v in re.findall(r'Grille\s+SAPERE\s+(v[23](?:\.\d+)?)\b', texte_brut(h), re.I)} for h in (master, public)]
    return len(versions[0]) == 1 and versions[0] == versions[1]


def pays_connus(chemin='rangs.txt'):
    """Les noms de pays de la table de classement, jamais une liste à la main."""
    noms = set(PAYS_ASIE) | set(PAYS_AFRIQUE)
    for racine in ('.', '..', 'pipeline'):
        c = os.path.join(racine, chemin)
        if not os.path.exists(c):
            continue
        for l in open(c, encoding='utf-8'):
            l = l.split('#')[0].strip()
            ch = [x.strip() for x in l.split('\t')]
            if len(ch) >= 6 and ch[2]:
                noms.add(ch[2])
        break
    return noms


def bloc_commun_neutre(volet1):
    """Le bloc partagé ne nomme aucun pays et n'affiche aucune note."""
    m = BLOC_COMMUN.search(volet1)
    if not m:
        return []
    bloc = re.sub(r'<[^>]+>', ' ', m.group(0))
    griefs = ['pays nomm\u00e9 dans le bloc commun aux fiches de la série : %s' % n
              for n in sorted(pays_connus())
              if re.search(r'\b%s\b' % re.escape(n), bloc)]
    griefs += ['score dans le bloc commun aux fiches de la série : %s' % v
               for v in sorted(set(SCORE_NU.findall(bloc)))]
    # Les paragraphes de barème sont soumis à la même règle de neutralité, moins
    # la règle des chiffres : « de 4,0 à 5,0 » sont les bornes de l'échelle, pas
    # une note. Seul le paragraphe « Comment on arrive à X,Y » porte un score de
    # fiche, et il n'est justement pas marqué.
    bar = re.sub(r'<[^>]+>', ' ', ' '.join(m.group(0) for m in BLOC_BAREME.finditer(volet1)))
    griefs += ['pays nomm\u00e9 dans le bar\u00e8me commun aux fiches de la série : %s' % n
               for n in sorted(pays_connus())
               if re.search(r'\b%s\b' % re.escape(n), bar)]
    return griefs


# ---- contrôle 58 : la table de classement, recalculée et non relue ----------
# Une table tenue à la main à côté de dossiers qui font foi finit toujours par
# diverger. Le Mali y portait une somme juste et un arrondi faux ; la fiche a été
# livrée en se contredisant elle-même. Les deux colonnes sont donc recalculées.
def table_recalculee(chemin='rangs.txt'):
    """Somme et arrondi de chaque ligne, relus dans le littéral de son dossier."""
    import decimal as _dc
    POIDS = {'I': 13.5, 'II': 13.5, 'III': 9.0, 'IV': 9.0, 'V': 9.0,
             'VI': 13.5, 'VII': 9.0, 'VIII': 13.5, 'IX': 10.0}
    griefs = []
    versions_regionales = {}
    for racine in ('.', '..'):
        c = os.path.join(racine, chemin)
        if os.path.exists(c):
            break
    else:
        return [('rangs.txt', 'table de classement introuvable')]
    for l in open(c, encoding='utf-8'):
        ch = [x.strip() for x in l.split('#')[0].strip().split('\t')]
        if len(ch) < 6:
            continue
        iso, fic, som_txt, aff_txt = ch[1], ch[3], ch[4], ch[5]
        chemin_fic = _master_path(fic)
        if not os.path.exists(chemin_fic):
            chemin_fic = None
        if chemin_fic is None:
            griefs.append((iso, 'dossier introuvable : %s' % fic))
            continue
        versions = {v.lower() for v in re.findall(r'Grille\s+SAPERE\s+(v[23](?:\.\d+)?)\b', texte_brut(html_master(chemin_fic)), re.I)}
        if len(versions) != 1:
            griefs.append((iso, 'version de grille absente ou ambiguë dans le dossier classé'))
        versions_regionales.setdefault(ch[0], set()).update(versions)
        n = notes_master(chemin_fic)
        if not notes_admises(n, html_master(chemin_fic)):
            griefs.append((iso, '%d notes dans le littéral, sans déclaration des '
                           'piliers non notés qui y corresponde' % len(n)))
            continue
        # La somme de la table est le score RAPPORTÉ au poids documenté, au
        # dix-millième : pour une fiche entière, c'est la somme brute exacte.
        brute = score_pondere(n)[2].quantize(_dc.Decimal('0.0001'),
                                             rounding=_dc.ROUND_HALF_UP)
        aff = str(arrondi_dixieme(brute)).replace('.', ',')
        if brute != _dec(som_txt):
            griefs.append((iso, 'somme : la table dit %s, le dossier donne %s'
                           % (som_txt, brute)))
        if aff != aff_txt:
            griefs.append((iso, 'score affiché : la table dit %s, l\u2019arrondi de '
                           '%.4f donne %s' % (aff_txt, brute, aff)))
    for region, versions in versions_regionales.items():
        if len(versions) > 1:
            griefs.append((region, 'classement mêlant des dossiers de grilles différentes : %s' % ', '.join(sorted(versions))))
    return griefs


def quasi_identite(volet, iso_courant):
    """Quasi-identités affirmées entre deux fiches dont l'AFFICHÉ diffère.

    Le lecteur d'une page de lecture n'a que les scores affichés. Une page qui
    lui dit que deux fiches sont « presque identiques » alors qu'elles affichent
    2,5 et 2,4, dans deux bandes différentes, lui demande de croire sur parole
    une proposition dont la preuve, la somme non arrondie, lui est retirée par
    une règle de la maison. Renvoie la liste des griefs.
    """
    import decimal as _dc
    plat = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', volet))
    phrases = [p.strip() for p in re.split(r'(?<=[.;:])\s', plat) if p.strip()]
    vises = [(i, p) for i, p in enumerate(phrases) if QUASI_IDENTITE.search(p)]
    if not vises:
        return []
    table = table_rangs()
    if table is None:
        return [('rangs.txt', 'table de classement introuvable')]
    region = next((r for r, iso, _, _ in table if iso.upper() == iso_courant.upper()), None)
    if region is None:
        return []
    POIDS = {'I': 13.5, 'II': 13.5, 'III': 9.0, 'IV': 9.0, 'V': 9.0,
             'VI': 13.5, 'VII': 9.0, 'VIII': 13.5, 'IX': 10.0}

    def _affiche(fic):
        n = notes_master(fic)
        if not notes_admises(n, html_master(fic)):
            return None
        return float(arrondi_dixieme(score_pondere(n)[2]))

    voisines, moi = {}, None
    for r_, iso_, pays_, fic_ in table:
        if r_ != region:
            continue
        a = _affiche(fic_)
        if iso_.upper() == iso_courant.upper():
            moi = a
        else:
            voisines[pays_] = a
    if moi is None:
        return [('(fiche)', 'score affiché de la fiche courante illisible')]

    griefs = []
    for i, p in vises:
        # La fiche comparée peut être nommée dans la phrase ou juste avant.
        ctx = ' '.join(phrases[max(0, i - 1):i + 1])
        # NOM ENTIER, JAMAIS SOUS-CHAÎNE. « Niger » est contenu dans « Nigeria »,
        # « Guinée » dans « Guinée-Bissau » et « Guinée équatoriale », « Congo »
        # dans « RD Congo » : cherché par sous-chaîne, un voisin se trouve dans le
        # nom du pays de la fiche, et le contrôle compare une fiche à elle-même
        # sous un autre nom. Le nom du pays courant est exclu pour la même raison.
        moi_nom = next((p_ for r_, iso_, p_, _f in table
                        if iso_.upper() == iso_courant.upper()), '')
        def _nomme(q, texte):
            if not q or q == moi_nom:
                return False
            return re.search(r'(?<![\w-])%s(?![\w-])' % re.escape(q), texte) is not None
        nommees = [q for q in voisines if _nomme(q, ctx)]
        if not nommees:
            # HORS CHAMP, ET NON FAUTIF. Ce contr\u00f4le police les comparaisons
            # ENTRE FICHES. Une phrase qui emploie « \u00e0 \u00e9galit\u00e9 » ou
            # « identiques » sans nommer de fiche voisine parle d'autre chose :
            # « les neuf piliers ne comptent pas \u00e0 \u00e9galit\u00e9 » est du
            # fran\u00e7ais juste, et la premi\u00e8re version de cette garde l'a
            # refus\u00e9. Une garde qui force \u00e0 \u00e9viter une tournure normale
            # fait \u00e9crire de travers pour passer : elle se tait ici.
            continue
        for q in nommees:
            a = voisines[q]
            if a is None:
                griefs.append((p[:90], 'score affich\u00e9 illisible pour %s' % q))
            elif abs(a - moi) >= 0.05:
                griefs.append((p[:90],
                               'or les scores AFFICH\u00c9S diff\u00e8rent : %s contre %s '
                               'pour %s. Le lecteur n\u2019a que l\u2019affich\u00e9 ; '
                               'la page dit l\u2019ordre et la classe, le dossier dit '
                               'de combien.'
                               % (('%.1f' % moi).replace('.', ','),
                                  ('%.1f' % a).replace('.', ','), q)))
    return griefs


def superlatifs_regionaux(texte, iso_courant):
    """Superlatifs de note qu'un balayage des littéraux ne confirme pas.

    Renvoie la liste des phrases fautives. Une phrase est fautive quand elle
    prétend à l'unicité sur un pilier et que d'autres fiches de la MÊME région
    portent un pilier au même niveau.
    """
    plat = re.sub(r'<[^>]+>', ' ', texte)
    phrases = [p.strip() for p in re.split(r'(?<=[.;:])\s', plat) if SUPERLATIF_REGIONAL.search(p)]
    if not phrases:
        return []
    phrases_toutes = [q.strip() for q in re.split(r'(?<=[.;:])\s', plat) if q.strip()]
    table = table_rangs()
    if table is None:
        return [('rangs.txt', 'table de classement introuvable')]
    region = next((r for r, iso, _, _ in table if iso.upper() == iso_courant.upper()), None)
    if region is None:
        return []
    # Quand la phrase NOMME un pilier, on compte les fiches dont CE pilier
    # atteint le seuil ; sinon, celles qui en portent au moins un.
    PILIERS = {'I': ('économie', 'économique'), 'II': ('industrie', 'industriel'),
               'III': ('démographie', 'capital humain'), 'IV': ('diplomatie', 'influence'),
               'V': ('énergie', 'énergétique'), 'VI': ('défense', 'sécurité'),
               'VII': ('innovation', 'savoir'), 'VIII': ('gouvernance', 'institution'),
               'IX': ('autonomie', 'stratégique')}
    notes_par_fiche = {}
    for r, iso, pays, fic in table:
        if r != region:
            continue
        notes = notes_master(fic)
        if notes:
            notes_par_fiche[pays] = notes
    nom_courant = next((pays for _, iso, pays, _ in table
                        if iso.upper() == iso_courant.upper()), None)

    griefs = []

    # BRANCHE AMPLITUDE. « Le plus large écart interne » ne se juge pas sur les
    # notes mais sur leur étendue, et ne souffre pas l'égalité : deux fiches à
    # 1,3 point d'amplitude, et aucune des deux n'est « la plus large ».
    ecarts = [p for p in phrases if ECART_INTERNE.search(p)]
    if ecarts:
        amplitudes = {}
        for pays, n in notes_par_fiche.items():
            if len(n) >= 9:
                amplitudes[pays] = max(n.values()) - min(n.values())
        mien = next((a for pays, a in amplitudes.items()
                     if pays == nom_courant), None)
        if mien is None:
            griefs.append((ecarts[0][:90],
                           'amplitude de la fiche courante illisible : %s' % iso_courant))
        else:
            devant = sorted(pays for pays, a in amplitudes.items()
                            if pays != nom_courant and a >= mien - 1e-9)
            if devant:
                griefs += [(p[:90], 'or %d fiches de la région ont un écart interne au '
                            'moins égal aux %.1f point(s) de celle-ci : %s'
                            % (len(devant), mien, ', '.join(devant[:6]))) for p in ecarts]
        phrases = [p for p in phrases if not ECART_INTERNE.search(p)]

    # BRANCHE TENDANCE. « La seule fiche dont aucun pilier ne monte » se juge
    # sur le sens du mouvement, jamais sur le niveau des notes. C'est la branche
    # qui manquait, et son absence faisait répondre celle des niveaux à une
    # question qu'on ne lui avait pas posée.
    def _contexte(phrase):
        """La phrase, augmentée de ce qu'elle reprend.

        Deux phrases en amont, pas une : « Aucun ne progresse. Le balayage des
        quatorze autres dossiers le confirme : c'est la seule fiche dans ce
        cas. » La proposition est à deux rangs de la reprise, la phrase
        intercalaire ne servant qu'à annoncer la vérification.
        """
        if not REPRISE.search(phrase):
            return phrase
        if phrase not in phrases_toutes:
            return phrase
        i = phrases_toutes.index(phrase)
        return ' '.join(phrases_toutes[max(0, i - 2):i + 1])

    tendances = []
    for p in phrases:
        ctx = _contexte(p)
        if UNICITE_HAUSSE.search(ctx):
            tendances.append((p, 'up', 'sans aucun pilier en hausse'))
        elif UNICITE_RECUL.search(ctx):
            tendances.append((p, 'down', 'sans aucun pilier en recul'))
    if tendances:
        lues, illisibles = {}, []
        for r_, iso_, pays_, fic_ in table:
            if r_ != region:
                continue
            tr_ = tendances_master(fic_)
            if len(tr_) == 9 or (tr_ and notes_admises(tr_, html_master(fic_))):
                lues[pays_] = tr_
            else:
                illisibles.append(pays_)
        for p, sens, dit in tendances:
            if illisibles:
                griefs.append((p[:90],
                               'tendances illisibles pour %d fiche(s) de la région : %s'
                               % (len(illisibles), ', '.join(sorted(illisibles)[:6]))))
                continue
            pareilles = sorted(pays_ for pays_, tr_ in lues.items()
                               if not any(v == sens for v in tr_.values()))
            # L'unicité a DEUX conditions, et la seconde manquait : être seul
            # dans ce cas, et y être. Une fiche qui revendique la propriété
            # d'une AUTRE passait le contrôle tant que cette autre était unique.
            if nom_courant not in pareilles:
                griefs.append((p[:90], 'or cette fiche n\u2019est pas %s : %s'
                               % (dit, ', '.join(pareilles) or 'aucune ne l\u2019est')))
            elif len(pareilles) > 1:
                griefs.append((p[:90], 'or %d fiches de la région sont %s : %s'
                               % (len(pareilles), dit, ', '.join(pareilles[:6]))))
        phrases = [p for p in phrases if p not in {q for q, _, _ in tendances}]

    # BRANCHE DÉCOMPTE. Un énoncé qui classe la fiche PAR LE NOMBRE de piliers
    # qui montent ou qui reculent ne se juge ni sur les notes, ni sur l'unicité
    # d'une tendance : il se compte. Et comme les trois branches précédentes,
    # l'unicité a deux conditions : être seul à l'extremum, et y être.
    decomptes = []
    for p in phrases:
        m = DECOMPTE_TENDANCE.search(_contexte(p))
        if m:
            tour = re.sub(r'\s+', ' ', m.group('sens').lower())
            mot = (m.group('quoi') or m.group('verbe') or '').lower()
            sens = 'up' if any(mot.startswith(x[:6]) for x in _DEC_UP) else 'down'
            decomptes.append((p, sens, tour in _DEC_MAX, m.group(0)))
    if decomptes:
        comptes, illisibles_d = {}, []
        for r_, iso_, pays_, fic_ in table:
            if r_ != region:
                continue
            tr_ = tendances_master(fic_)
            if len(tr_) == 9 or (tr_ and notes_admises(tr_, html_master(fic_))):
                comptes[pays_] = tr_
            else:
                illisibles_d.append(pays_)
        for p, sens, cherche_max, dit in decomptes:
            if illisibles_d:
                griefs.append((p[:90],
                               'tendances illisibles pour %d fiche(s) de la région : %s'
                               % (len(illisibles_d), ', '.join(sorted(illisibles_d)[:6]))))
                continue
            n_par_pays = {q: sum(1 for v in t.values() if v == sens)
                          for q, t in comptes.items()}
            if nom_courant not in n_par_pays:
                griefs.append((p[:90], 'fiche courante absente du balayage : %s'
                               % iso_courant))
                continue
            cible = (max(n_par_pays.values()) if cherche_max
                     else min(n_par_pays.values()))
            exaequo = sorted(q for q, n in n_par_pays.items() if n == cible)
            quoi = ('le plus grand' if cherche_max else 'le plus petit') + \
                   ' nombre de piliers en %s' % ('hausse' if sens == 'up' else 'recul')
            if nom_courant not in exaequo:
                griefs.append((p[:90], 'or cette fiche n\u2019a pas %s (%d contre %d) : %s'
                               % (quoi, n_par_pays[nom_courant], cible,
                                  ', '.join(exaequo[:6]))))
            elif len(exaequo) > 1:
                griefs.append((p[:90], 'or %d fiches de la région ont %s : %s'
                               % (len(exaequo), quoi, ', '.join(exaequo[:6]))))
        phrases = [p for p in phrases if p not in {q for q, _, _, _ in decomptes}]

    # BRANCHE PLAFOND. « Aucun pilier n'atteint la zone X » se juge sur le
    # MAXIMUM des neuf notes de chaque fiche, comparé au seuil que la phrase
    # nomme elle-même. Et comme pour la branche des tendances, l'unicité a deux
    # conditions : être seul dans ce cas, et y être.
    plafonds = []
    for p in phrases:
        m = PLAFOND.search(_contexte(p))
        if m:
            cle = re.sub(r'\s+', ' ', m.group(1).lower()).replace('\u00e9', 'e')
            plafonds.append((p, SEUILS.get(cle.strip()), m.group(1)))
    if plafonds:
        for p, seuil, zone in plafonds:
            if seuil is None:
                griefs.append((p[:90], 'zone non reconnue : %s' % zone))
                continue
            sous = sorted(pays_ for pays_, n in notes_par_fiche.items()
                          if n and max(n.values()) < seuil - 1e-9)
            if nom_courant not in sous:
                griefs.append((p[:90],
                               'or cette fiche a un pilier qui atteint la zone %s' % zone))
            elif len(sous) > 1:
                griefs.append((p[:90],
                               'or %d fiches de la r\u00e9gion sont dans ce cas : %s'
                               % (len(sous), ', '.join(sous[:6]))))
        phrases = [p for p in phrases if p not in {q for q, _, _ in plafonds}]

    # BRANCHE SCORE. Une proposition sur le SCORE GLOBAL se juge sur les scores
    # de la région, recalculés depuis les neuf notes de chaque littéral et
    # arrondis comme la série les arrondit. Elle ne se juge jamais sur les
    # piliers : c'est l'erreur que cette branche existe pour empêcher.
    scores = []
    for p in phrases:
        m = BANDE_SCORE.search(_contexte(p))
        if m:
            cle = re.sub(r'\s+', ' ', m.group(1).lower())
            cle = cle.replace('\u00e9', 'e').replace('\u00e8', 'e').strip()
            cle = cle.replace('resiliente', 'resiliente').replace('ancree', 'ancree')
            cle = re.sub(r'^defaillance.*', 'defaillance', cle)
            cle = re.sub(r'^solidement.*', 'solidement ancree', cle)
            cle = re.sub(r'^resilient.*', 'resiliente', cle)
            scores.append((p, cle, m.group(0)))
    if scores:
        import decimal as _dc
        POIDS = {'I': 13.5, 'II': 13.5, 'III': 9.0, 'IV': 9.0, 'V': 9.0,
                 'VI': 13.5, 'VII': 9.0, 'VIII': 13.5, 'IX': 10.0}

        def _bande(notes, fic):
            """La bande du score global arrondi, ou None si les notes manquent."""
            if len(notes) != 9 and not notes_admises(notes, html_master(fic)):
                return None
            a = float(arrondi_dixieme(score_pondere(notes)[2]))
            for nom, bas in BANDES:
                if a >= bas - 1e-9:
                    return nom
            return 'defaillance'

        bandes_lues, illisibles_s = {}, []
        for r_, iso_, pays_, fic_ in table:
            if r_ != region:
                continue
            b_ = _bande(notes_master(fic_) or {}, fic_)
            if b_ is None:
                illisibles_s.append(pays_)
            else:
                bandes_lues[pays_] = b_
        ORDRE = [nom for nom, _ in BANDES]
        for p, cle, dit in scores:
            if illisibles_s:
                griefs.append((p[:90],
                               'scores illisibles pour %d fiche(s) de la région : %s'
                               % (len(illisibles_s), ', '.join(sorted(illisibles_s)[:6]))))
                continue
            if cle not in ORDRE:
                griefs.append((p[:90], 'bande non reconnue : %s' % cle))
                continue
            rang_cle = ORDRE.index(cle)
            # « Sortir de la bande X » veut dire : être dans une bande PLUS
            # HAUTE que X. « Rester dans la bande X » veut dire : y être.
            sortir = bool(re.search(r'sort', dit, re.I))
            if sortir:
                dedans = sorted(q for q, b in bandes_lues.items()
                                if ORDRE.index(b) < rang_cle)
                quoi = 'au-dessus de la bande %s' % cle
            else:
                dedans = sorted(q for q, b in bandes_lues.items() if b == cle)
                quoi = 'dans la bande %s' % cle
            if nom_courant not in dedans:
                griefs.append((p[:90], 'or cette fiche n\u2019est pas %s' % quoi))
            elif len(dedans) > 1:
                griefs.append((p[:90], 'or %d fiches de la région sont %s : %s'
                               % (len(dedans), quoi, ', '.join(dedans[:6]))))
        phrases = [p for p in phrases if p not in {q for q, _, _ in scores}]

    for p in phrases:
        bas = p.lower()
        vise = [k for k, mots in PILIERS.items() if any(m in bas for m in mots)]
        if vise:
            porteurs = [pays for pays, n in notes_par_fiche.items()
                        if any(n.get(k, 0) >= 3.0 for k in vise)]
            quoi = 'sur ce pilier'
        else:
            porteurs = [pays for pays, n in notes_par_fiche.items()
                        if any(v >= 3.0 for v in n.values())]
            quoi = 'au moins un pilier'
        if len(porteurs) > 1:
            griefs.append((p[:90], 'or %d fiches de la région ont %s en zone résiliente : %s'
                           % (len(porteurs), quoi, ', '.join(sorted(porteurs)[:6]))))
    return griefs


def tendances_master(fichier):
    """Les neuf tendances d'un MASTER, lues dans son littéral « var DATA ».

    Renvoie {} quand le littéral est absent ou illisible, et l'appelant DOIT
    traiter ce {} comme une fiche non lue, pas comme une fiche qui ne dément
    rien. Le balisage muet du dossier inerte ne porte pas data-tr : il n'y a
    donc pas de repli, et c'est voulu.
    """
    import json as _json
    with open(_master_path(fichier), encoding='utf-8') as _f:
        h = _json.load(_f)['html']
    m = re.search(r'var\s+DATA\s*=\s*(\{.*?\})\s*;', h, re.S)
    if not m:
        return {}
    try:
        d = _json.loads(m.group(1))
    except Exception:
        return {}
    return {k: v.get('tr', '') for k, v in d.items()}


def notes_master(fichier):
    """Les neuf notes d'un MASTER, lues dans son littéral ou son balisage muet."""
    import json as _json
    # Pas de filet sur l'ouverture : une panne de lecture doit se voir. Un
    # contrôle qui répond {} quand il n'a pas pu lire acceptera tout.
    with open(_master_path(fichier), encoding='utf-8') as _f:
        h = _json.load(_f)['html']
    m = re.search(r'var\s+DATA\s*=\s*(\{.*?\})\s*;', h, re.S)
    if m:
        try:
            d = _json.loads(m.group(1))
            # Un « n.d. » explicitement déclaré ne supprime pas les notes voisines.
            # Une valeur non numérique non déclarée reste une erreur de lecture.
            non_notes = piliers_non_notes(h)
            return {k: float(v['n'].split('/')[0].replace(',', '.'))
                    for k, v in d.items()
                    if not (k in non_notes and v.get('n') == 'n.d.')}
        except Exception:
            return {}
    out = {}
    for rang, note in re.findall(r'data-pilier="([IVX]+)"[^>]*data-note="([0-9],[0-9])', h):
        out[rang] = float(note.replace(',', '.'))
    return out


# --- contrôle 46 : un scénario décrit un chemin, il ne note pas -------------
# Les blocs prospectifs des deux volets. Le MASTER range ses trajectoires dans
# <section id="scenarios">, le volet public dans .scenarios et .thresholds.
BLOCS_PROSPECTIFS = (
    r'<section id="scenarios">.*?</section>',
    r'<div class="scenarios">.*?(?=<div class="footer-verdict"|</section>)',
    r'<div class="thresholds">.*?</section>',
)
SCORE_PROSPECTIF = re.compile(
    r"(?:[Ss]core\s+SAPERE\s+potentiel"
    r"|[Ss]core\s+(?:projet[ée]|potentiel|attendu|estim[ée])"
    r"|note\s+(?:projet[ée]e|potentielle|attendue|estim[ée]e)"
    # Une fourchette de NOTE : un chiffre, une virgule, un chiffre, des deux
    # côtés. La forme « à » autant que le tiret : c'est elle qui est passée.
    r"|\b[1-5],[0-9]\s*(?:à|-|\u2013)\s*[1-5],[0-9]\b)")


def scores_prospectifs(textes):
    """Notes chiffrées trouvées dans un bloc de scénarios ou de bascules."""
    trouves = []
    for texte in textes:
        for motif in BLOCS_PROSPECTIFS:
            for bloc in re.findall(motif, texte, re.S):
                plat = re.sub(r'<[^>]+>', ' ', bloc)
                for m in SCORE_PROSPECTIF.finditer(plat):
                    trouves.append(plat[max(0, m.start() - 40):m.start() + 40].strip())
    return sorted(set(trouves))


def bande_perimee(volet1, iso_courant):
    """Ce qui, dans la bande de distribution, ne correspond plus aux MASTER.

    Au-delà de six pays, le verdict ne porte plus un rail de jetons mais une
    bande : combien de fiches de la région à chaque niveau de l'échelle, et le
    rang du pays. Ce sont des mesures, et des mesures qui se lisent ailleurs
    que dans la fiche : elles se périment donc exactement comme le rail, sans
    que rien casse à l'écran. Le contrôle du rail, lui, ne voit rien quand il
    n'y a pas de rail. C'est le trou que celui-ci ferme.
    """
    cases = BANDE_E.findall(volet1)
    if not cases:
        return []
    table = table_rangs()
    if table is None:
        return [('rangs.txt', 'table de classement introuvable ou illisible')]
    region = next((r for r, iso, _, _ in table
                   if iso.upper() == iso_courant.upper()), None)
    if region is None:
        return [(iso_courant, 'fiche absente de la table de classement')]
    table = [l for l in table if l[0] == region]
    notes, griefs = [], []
    for _, iso, pays, fic in table:
        s = score_master(fic)
        if s is None:
            griefs.append((pays, 'note illisible dans %s' % fic))
        else:
            # (iso, note AFFICHÉE, somme NON ARRONDIE) : la première sert aux
            # cases de la bande, la seconde au rang. Les confondre fabrique des
            # ex aequo que la table de classement ne connaît pas.
            notes.append((iso, float(arrondi_dixieme(s)), float(s)))
    if griefs:
        return griefs
    if len(cases) != len(BANDE_NIV):
        return [('bande', 'la bande porte %d niveaux, l\'échelle en compte %d'
                 % (len(cases), len(BANDE_NIV)))]
    moi = next((n for i, n, _ in notes if i.upper() == iso_courant.upper()), None)
    brut = next((b for i, _, b in notes if i.upper() == iso_courant.upper()), None)
    if moi is None:
        return [(iso_courant, 'fiche absente de la table de classement')]
    for (classe, affiche), (cle, bas, haut) in zip(cases, BANDE_NIV):
        dedans = [n for _, n, _ in notes if bas <= n < haut]
        if cle not in classe.split():
            griefs.append((cle, 'la case porte la classe « %s »' % classe))
        if int(affiche) != len(dedans):
            griefs.append((cle, 'la bande affiche %s, les MASTER en donnent %d'
                           % (affiche, len(dedans))))
        ici = 'ici' in classe.split()
        if ici != (bas <= moi < haut):
            griefs.append((cle, 'jeton « ici » mal placé'))
    r = BANDE_RANG.search(volet1)
    if not r:
        griefs.append(('rang', 'la bande ne dit pas le rang du pays'))
    else:
        juste = sum(1 for _, _, b in notes if b > brut) + 1
        if int(r.group(1)) != juste or int(r.group(2)) != len(notes):
            griefs.append(('rang', 'la bande annonce %s sur %s, la table donne %d sur %d'
                           % (r.group(1), r.group(2), juste, len(notes))))
    return griefs


# --- contrôles 68 à 70 : ce que la page publique ne peut pas omettre ----------
# Les pages publiées de l'Angola et du Sénégal portent, entre les chiffres clés
# et les piliers, une section Commerce et une section Tendances ; la liste écrite
# du contenu public les ignorait, et les cinq premières fiches d'Afrique de l'Est
# sont sorties sans elles le 18 septembre 2026 sans qu'aucun contrôle ne bronche.
# Une règle que seule la documentation porte peut être oubliée ; celle-ci ne le
# peut plus. De même pour le rail de jetons, que la feuille elle-même déclare
# illisible au-delà de six pays et qui était resté sur quatorze.
def commerce_absent(volet1):
    """Vrai si le volet public n'a pas de section Commerce (tableau ou texte)."""
    return 'section-label">Commerce<' not in volet1


def tendances_absentes(fiche, volet1):
    """Vrai si le MASTER a des tendances structurelles et que le volet public n'en porte pas.
    Un pays sans tendance chiffrée officielle n'est pas bloqué : il n'en a pas."""
    if not re.search(r'tendances\s+structurelles', fiche, re.I):
        return False
    return 'section-label">Tendances<' not in volet1


def rail_au_dela_de_six(volet1, iso_courant):
    """Vrai si la région compte plus de six fiches et que le verdict porte le rail
    au lieu de la bande de distribution."""
    table = table_rangs()
    if table is None:
        return False
    region = next((r for r, iso, _, _ in table if iso.upper() == iso_courant.upper()), None)
    n = sum(1 for r, _, _, _ in table if r == region)
    if n <= 6:
        return False
    return 'class="rang-rail"' in volet1 or 'class="bande"' not in volet1


# Dans SAPERE 2.2, QUATRE piliers partagent la pondération maximale de 13,5 %
# (I, II, VI et VIII). Aucun pilier n'est donc jamais « le plus lourd », « le
# plus pondéré » ni « le plus coûteux » : le superlatif est faux par
# construction de la grille, pour les 54 fiches et sans exception. Le verdict
# ivoirien écrivait « le seul qui recule est celui qui pèse le plus lourd »
# à propos du pilier VIII, qui pèse autant que trois autres.
SUPERLATIF_POIDS = re.compile(
    r'(pilier|p[èe]se\w*|pond[ée]r\w+)[^.<]{0,140}le plus (lourd|pond[ée]r[ée]|co[ûu]teux|pesant)'
    r'|le plus (lourd|pond[ée]r[ée]|co[ûu]teux|pesant)[^.<]{0,140}(pilier|p[èe]se\w*|pond[ée]r\w+)',
    re.I)


def superlatif_de_poids(texte):
    """Affirmations qu'un pilier serait le plus pondéré de la grille."""
    plat = re.sub(r'<[^>]+>', ' ', texte)
    return sorted(set(m.group(0).strip()[:90] for m in SUPERLATIF_POIDS.finditer(plat)))


SCEN_MASTER = re.compile(r'Sc[ée]nario\s+(favorable|central|d[ée]favorable)', re.I)
SCEN_PUBLIC = re.compile(r'<div class="eyebrow">(Favorable|Central|D[ée]favorable)</div>', re.I)


def scenarios_apparies(master, public):
    """Le volet public ne porte pas de trajectoire absente de son MASTER.

    Le principe de la série va du dossier vers la page : tout ce que le lecteur
    voit doit exister, plus détaillé, dans la source. La fiche ivoirienne a
    tenu trois jours dans l'état inverse, trois scénarios rendus contre deux
    dans le MASTER, et rien ne s'en voyait : les deux fichiers se rendaient
    parfaitement, chacun de son côté. Un écart de substance entre les deux
    volets ne se manifeste jamais à l'écran, seulement à la lecture croisée.
    D'où ce contrôle, qui compare les jeux de trajectoires et non leur nombre :
    deux scénarios de part et d'autre passent, un scénario central rendu sans
    source ne passe pas.
    """
    m = set(x.lower().replace('é', 'e') for x in SCEN_MASTER.findall(master))
    p = set(x.lower().replace('é', 'e') for x in SCEN_PUBLIC.findall(public))
    return sorted(p - m)


# Le FMI a retiré ses pages pays francophones : /fr/countries/<iso> rend un 404
# depuis 2026. Un lien mort ne casse rien à la fabrication et se voit seulement
# quand un lecteur clique. Le contrôle porte sur la forme d'URL, la seule chose
# qu'une chaîne hors ligne peut vérifier.
LIENS_MORTS = re.compile(r'https?://(?:www\.)?imf\.org/(?:fr/countries|external/datamapper/profile)/', re.I)


def liens_de_forme_morte(texte):
    return sorted(set(m.group(0) for m in LIENS_MORTS.finditer(texte)))


CART_SERIE = re.compile(
    r'[Dd]onnées arrêtées au (?:1er|\d{1,2}) \w+ \d{4}(?:, révisé le (?:1er|\d{1,2}) \w+ \d{4})?(?![\w,])')  # révision affichée seulement si elle diffère de l’arrêt (choix de l’auteur, 30/11/2026)
CART_ZONE = re.compile(r'<div class="(?:head|series-bar)">.{0,300}?</div>', re.S)


def cartouche_hors_serie(master, public):
    """Le bandeau de tête des deux volets est écrit à la forme unique de la série.

    Relevé sur les six fiches nord-africaines : trois formulations pour six
    dossiers. « Données arrêtées au X » seul, « Arrêté au X · Révisé le Y », et
    la forme de la série. Deux d'entre elles portaient même la seconde date
    dans le MASTER et pas dans le volet public, si bien que les deux moitiés
    d'un même dossier ne se dataient pas pareil. Rien ne se voyait : chaque
    page était cohérente avec elle-même, et il fallait les ouvrir côte à côte.

    Le contrôle ne lit que les bandeaux, pas le corps du texte, où « arrêté »
    a ses emplois ordinaires.
    """
    manque = []
    for nom, t in (('MASTER', master), ('PUBLIC', public)):
        zones = [z for z in CART_ZONE.findall(t) if 'Les Forces et les Failles' in z]
        if not zones:
            manque.append('%s sans bandeau' % nom)
        elif not any(CART_SERIE.search(z) for z in zones):
            manque.append('%s : %s' % (nom, re.sub(r'<[^>]+>', '', zones[0])[:90]))
    return manque


def mots_rendus(t, tables=True):
    """Mots effectivement lus à l'écran. `tables=False` retire les cellules."""
    t = re.sub(r'<(script|style|svg)\b.*?</\1>', ' ', t, flags=re.S)
    if not tables:
        t = re.sub(r'<table\b.*?</table>', ' ', t, flags=re.S)
    return len(re.sub(r'<[^>]+>', ' ', t).split())


def pourquoi_desaccorde(master):
    """Les piliers dont l'amorce « Pourquoi X,Y ? » contredit leur propre note.

    Renvoie [(pilier, note_du_litteral, note_de_l_amorce)]. Liste vide quand
    tout concorde, et liste vide aussi quand le littéral est absent : ce contrôle
    ne juge que ce qu'il a lu.
    """
    m = BLOB.search(master)
    if not m:
        return []
    try:
        blob = json.loads(m.group(1))
    except ValueError:
        return []
    ecarts = []
    for k, v in blob.items():
        note = (v.get('n') or '').split('/')[0].strip()
        am = re.search(r'Pourquoi\s+(\d,\d)\s*\?', v.get('r', '') or '')
        if note and am and am.group(1) != note:
            ecarts.append((k, note, am.group(1)))
    # Le dossier inerte reporte les mêmes textes en balisage muet : on les lit
    # aussi, car une fiche peut porter l'un sans l'autre.
    for pil, note, corps in re.findall(
            r'<section data-pilier="([IVX]+)"[^>]*data-note="(\d,\d)/5"[^>]*>(.{0,900}?)</section>',
            master, re.S):
        am = re.search(r'Pourquoi\s+(\d,\d)\s*\?', corps)
        if am and am.group(1) != note and (pil, note, am.group(1)) not in ecarts:
            ecarts.append((pil, note, am.group(1)))
    return ecarts


def score_hors_arrondi(master, volet):
    """Le score affiché n'est pas l'arrondi arithmétique de la somme des neuf notes.

    Renvoie (affiche, somme, attendu) en cas d'écart, sinon None. L'arrondi est
    arithmétique — la méthodologie de la série l'écrit — donc 1,7440 donne 1,7 et
    non 1,8. On n'utilise PAS round() de Python, dont la règle est le pair le plus
    proche : round(2.5) vaut 2, ce qui ferait passer une fiche fausse sur deux.
    """
    m = BLOB.search(master)
    if not m:
        return None
    try:
        blob = json.loads(m.group(1))
    except ValueError:
        return None
    poids = {'I': 13.5, 'II': 13.5, 'III': 9.0, 'IV': 9.0, 'V': 9.0,
             'VI': 13.5, 'VII': 9.0, 'VIII': 13.5, 'IX': 10.0}
    try:
        notes = {k: blob[k]['n'].split('/')[0] for k in blob}
        brute, _, rapportee = score_pondere(notes)
    except (KeyError, ValueError, _DEC.InvalidOperation):
        return None
    # Rapporté au poids documenté si la fiche déclare ses piliers non notés ;
    # sinon la somme brute, et substance_complete() dit ce qui manque.
    somme = rapportee if notes_admises(notes, master) else brute
    attendu = str(arrondi_dixieme(somme)).replace('.', ',')
    for texte in (master, volet):
        aff = score_affiche(texte)
        if aff and aff != attendu:
            return (aff, somme, attendu)
    return None


def css_abime_par_derivation(css_fiche, iso, dossier='.'):
    """Identifiants CSS que la substitution du code pays a détruits.

    Le principe : une propriété qui n'apparaît que dans UNE feuille de la série
    est suspecte, parce que les vingt et une feuilles sortent du même gabarit.
    Le contrôle ne tranche pas seul : il ne signale que les propriétés dont le
    code pays courant est un morceau, et nomme la propriété voisine dont elles
    dérivent quand il la retrouve ailleurs.
    """
    import glob as _g
    import os as _o
    props = lambda c: set(re.findall(r'[;{]\s*(-{0,2}[a-zA-Z][a-zA-Z0-9-]*)\s*:', c))
    mien = props(re.sub(r'/\*.*?\*/', '', css_fiche, flags=re.S))
    ailleurs = set()
    voisines = 0
    for f in sorted(set(_g.glob(_o.path.join(dossier, '*-volet1.css')) +
                        _g.glob(_o.path.join(dossier, '*-public.css')))):
        if _o.path.basename(f).startswith(iso.lower() + '-'):
            continue
        try:
            with open(f, encoding='utf-8') as _fh:
                ailleurs |= props(re.sub(r'/\*.*?\*/', '', _fh.read(), flags=re.S))
            voisines += 1
        except OSError:
            continue
    # Une nouvelle série peut n'avoir aucun autre pays produit. Le gabarit
    # fourni est alors la référence indépendante, jamais une copie de la fiche.
    # Sa présence et sa lisibilité sont exigées : on conserve un contrôle réel.
    if voisines < 3:
        canonique = Path(__file__).resolve().parents[1] / 'assets' / 'feuille-publique.css.tpl'
        try:
            reference = props(re.sub(r'/\*.*?\*/', '', canonique.read_text(encoding='utf-8'), flags=re.S))
        except (OSError, UnicodeError) as exc:
            return [('(comparaison impossible)', 'gabarit canonique illisible : %s' % exc)]
        if not reference:
            return [('(comparaison impossible)', 'gabarit canonique sans propriétés CSS')]
        ailleurs |= reference
    griefs = []
    for p in sorted(mien - ailleurs):
        if iso.lower() not in p.lower():
            continue          # une propriété propre à la fiche, non une propriété abîmée
        # La propriété voisine est celle qui ne diffère qu'À L'ENDROIT DU CODE
        # PAYS : « contaimli-type » et « container-type » ont la même longueur
        # mais le fragment retiré n'est pas un sous-mot de l'autre. On remplace
        # donc le code pays par un joker plutôt que de le supprimer.
        _motif = re.compile('^' + re.escape(p.lower()).replace(
            re.escape(iso.lower()), '.{1,8}') + '$')
        origine = [q for q in sorted(ailleurs) if _motif.match(q.lower())]
        griefs.append((p, ('probablement %s' % origine[0]) if origine
                       else 'aucune propri\u00e9t\u00e9 voisine ne lui correspond'))
    return griefs


def reserves_violees(fiche, volet, iso, dossier='.'):
    """Les réserves déclarées que l'un des deux volets contredit.

    Lit « <iso>-reserves.txt » : sujet | motif interdit | raison, une par ligne,
    lignes vides et commentaires ignorés. Renvoie une liste de griefs ; liste
    vide quand tout est propre OU quand aucune réserve n'est déclarée, ce qui
    n'est pas une faute : toutes les fiches n'en ont pas.

    Un fichier présent mais illisible, ou une ligne mal formée, est un GRIEF et
    non un silence : un contrôle qui avale sa propre panne est pire que pas de
    contrôle du tout.
    """
    import os as _o
    chemin = _o.path.join(dossier, '%s-reserves.txt' % iso.lower())
    if not _o.path.exists(chemin):
        return []
    try:
        with open(chemin, encoding='utf-8') as _f:
            lignes = _f.read().splitlines()
    except OSError as e:
        return [('(fichier)', 'r\u00e9serves illisibles : %s' % e)]

    # Les entités HTML doivent tomber AVANT la recherche : le MASTER écrit
    # « l&rsquo;a montré » et le motif cherche « l'a montré ». Sans cette
    # ligne, le contrôle ne voyait que les résidus du volet public et laissait
    # passer ceux du dossier, c'est-à-dire précisément la moitié qu'on ne
    # relit pas. C'est la même correction que le contrôle 47 a exigée.
    import html as _html
    plat = re.sub(r'\s+', ' ', _html.unescape(
        re.sub(r'<[^>]+>', ' ', fiche + ' ' + volet)))
    griefs = []
    declarees = 0
    enonces = []
    for num, ligne in enumerate(lignes, 1):
        ligne = ligne.strip()
        if not ligne or ligne.startswith('#'):
            continue
        # Le séparateur est la TABULATION, pas la barre verticale : les motifs
        # sont des expressions régulières, et « | » y est l'alternation. Le
        # premier jet coupait sur « | » et déclarait mal formée chaque réserve
        # qui proposait plusieurs formulations, c'est-à-dire toutes.
        champs = [c.strip() for c in ligne.split('\t') if c.strip() != '']
        if len(champs) not in (3, 4) or not all(champs[:2]):
            griefs.append(('ligne %d' % num, 'r\u00e9serve mal form\u00e9e : %s' % ligne[:60]))
            continue
        sujet, motif, raison = champs[0], champs[1], champs[2]
        # Quatrieme champ facultatif : le motif qui, dans la fiche, ATTESTE que
        # la reserve est enoncee au lecteur. Sans lui, on retombe sur la liste
        # generique plus bas. Une reserve peut se dire autrement que « rapporte,
        # non etabli » : un controle qui n'accepte qu'une formule oblige a
        # ecrire cette formule meme la ou elle sonne faux.
        if len(champs) == 4 and champs[3]:
            enonces.append((sujet, champs[3]))
        declarees += 1
        try:
            rx = re.compile(motif, re.I)
        except re.error as e:
            griefs.append((sujet, 'motif illisible (%s)' % e))
            continue
        for m in rx.finditer(plat):
            deb = plat.rfind('.', 0, m.start()) + 1
            fin = plat.find('.', m.end())
            phrase = plat[deb:fin if fin > 0 else m.end() + 60].strip()
            griefs.append((sujet, '%s \u2014 « %s »' % (raison, phrase[:110])))
    # Une reserve doit etre ENONCEE, pas seulement opposable. Sans cela, le
    # lecteur recoit un fait sans savoir qu'il est reserve.
    GENERIQUE = (r'rapport[\u00e9e]e?s?(?:,| et| mais)? non [\u00e9e]tabli'
                 r'|insuffisamment recoup|sans [\u00eae]tre [\u00e9e]tabli'
                 r'|selon les r[\u00e9e]cits disponibles')
    if enonces:
        # Chaque reserve qui declare son enonce est verifiee sur LE SIEN.
        for _sujet, _motif in enonces:
            try:
                _rx = re.compile(_motif, re.I)
            except re.error as e:
                griefs.append((_sujet, 'motif d\u2019\u00e9nonc\u00e9 illisible (%s)' % e))
                continue
            if not _rx.search(plat):
                griefs.append((_sujet,
                               'r\u00e9serve d\u00e9clar\u00e9e mais jamais '
                               '\u00e9nonc\u00e9e au lecteur'))
    elif declarees and not re.search(GENERIQUE, plat, re.I):
        griefs.append(('(\u00e9nonc\u00e9)',
                       '%d r\u00e9serve(s) d\u00e9clar\u00e9e(s) et aucune '
                       '\u00e9nonc\u00e9e au lecteur' % declarees))
    return griefs


def somme_annoncee(master):
    """La somme NON ARRONDIE que la prose annonce, et celle que le littéral donne.

    Un dossier annonce son total dans la méthodologie : « la somme pondérée de
    ces notes : 2,3200 ». Ce nombre est saisi à la main et ne sert à rien
    d'autre, donc rien ne le contredit quand il est faux. La fiche guinéenne
    annonçait 2,310 pour un littéral à 2,3200, et l'écart a traversé la
    publication sans être vu : l'affichage arrondi, 2,3, était juste dans les
    deux cas.

    Renvoie (annoncée, recalculée) ou (None, recalculée) si la prose ne cite
    aucune somme, ce qui n'est pas une faute : toutes les fiches ne l'écrivent
    pas. Les deux graphies de la série sont admises, trois ou quatre décimales.
    """
    m = BLOB.search(master)
    if not m:
        return None, None
    try:
        blob = json.loads(m.group(1))
    except ValueError:
        return None, None
    poids = {'I': 13.5, 'II': 13.5, 'III': 9.0, 'IV': 9.0, 'V': 9.0,
             'VI': 13.5, 'VII': 9.0, 'VIII': 13.5, 'IX': 10.0}
    try:
        notes = {k: blob[k]['n'].split('/')[0] for k in blob}
        brute, _, rapportee = score_pondere(notes)
    except (KeyError, ValueError, _DEC.InvalidOperation):
        return None, None
    calc = float(rapportee if notes_admises(notes, master) else brute)
    a = re.search(r'somme pond[ée]r[ée]e de ces notes\s*:\s*(\d,\d{3,4})', master)
    if not a:
        return None, calc
    return float(a.group(1).replace(',', '.')), calc


def carte_muette_sur_mobile(volet1, css1):
    """La carte a-t-elle de quoi parler sous 640 px ?

    Renvoie une raison lisible, ou None. La condition est conditionnelle, et
    c'est le point : elle ne se déclenche que si la feuille MASQUE bien les
    cartouches sous 640 px et que la carte en porte. Une carte sans cartouche,
    ou une feuille qui ne les masque pas, n'ont rien à remplacer.
    """
    if 'mapnotes' not in volet1:
        return None
    masque = re.search(r'@media\s*\(max-width:\s*640px\)[^@]{0,4000}?'
                       r'\.mapnotes\s*\{[^}]*display\s*:\s*none', css1, re.S)
    if not masque:
        return None
    if 'class="mapmini"' in volet1:
        return None
    # CE QUI RESTE QUAND LE MASQUE A FAIT SON EFFET. La couche « mapmini » est un
    # remède, pas la condition : une carte dont les noms sont posés à même les
    # polygones, hors du groupe des cartouches, continue de parler sous 640 px.
    # Six cartes de la série sont dans ce cas. On compte donc les survivants.
    # LE COMPTE SE FAIT DANS LA CARTE, PAS DANS LA PAGE. Une fiche porte plusieurs
    # SVG — la carte du voisinage ET le schéma des dépendances. Compter les textes
    # de tous ferait passer une carte muette parce qu'un schéma voisin est bavard :
    # c'est l'erreur exacte que cette garde vient de commettre sur le Maroc.
    # On ne regarde donc que le SVG qui porte les cartouches masquées.
    survivants = None
    for _svg in re.findall(r'<svg\b.*?</svg>', volet1, re.S):
        if 'class="mapnotes"' not in _svg:
            continue
        _nu = re.sub(r'<g class="mapnotes".*?</g>', ' ', _svg, flags=re.S)
        # Un texte ne « survit » que s'il reste lisible une fois le SVG ramené à
        # 0,47 : corps 20 au moins. Compter les noms en corps 10 laissait passer
        # des cartes muettes sur téléphone (Afrique de l'Est, 18 septembre 2026).
        _n = len([t for f, t in re.findall(r'<text[^>]*font-size="([\d.]+)"[^>]*>([^<]*)</text>', _nu)
                  if t.strip() and float(f) >= 20])
        survivants = _n if survivants is None else min(survivants, _n)
    if survivants is None:
        return None
    if survivants >= 3:
        return None
    return ('la feuille masque les cartouches sous 640 px et il ne reste que %d '
            'texte(s) sur la carte : ni couche « mapmini », ni noms pos\u00e9s '
            '\u00e0 m\u00eame les polygones' % survivants)


# Les fragments PARTAGÉS par les 54 fiches, marqués `data-serie="commun"`, sont
# du mobilier et non de l'analyse : ils n'affirment rien sur le pays de la fiche.
# Les compter dans la densité ferait dépasser le plafond sans qu'une ligne
# d'analyse ait été écrite, et pousserait à couper de l'analyse pour faire place
# à de l'explication de barème.
# La borne de fin d'un <div> ne se trouve pas par expression régulière : le
# bloc commun se referme donc sur un marqueur explicite.
BLOC_COMMUN = re.compile(r'<div[^>]*data-serie="commun".*?<!--/commun-->', re.S)

# Le journal de fabrication vit dans le dossier, et il y est du mobilier : il
# raconte comment la fiche a été faite, jamais ce que le pays est. Deux mesures
# doivent donc l'ignorer, la densité et la garde d'antidatage.
BLOC_JOURNAL = re.compile(r'<div[^>]*data-role="journal".*?<!--/journal-->', re.S)

# Le barème est le troisième mobilier de la page : trois paragraphes identiques
# sur les 54 fiches, qui énoncent ce que le score mesure, l'échelle et le poids
# des piliers. Ils n'affirment rien sur le pays. Marque distincte de `commun`,
# parce que le paragraphe d'échelle porte neuf bornes à la virgule que le
# contrôle 57 refuse dans un bloc commun, et qui ne sont pas des notes.
BLOC_BAREME = re.compile(r'<p[^>]*data-serie="bareme".*?</p>', re.S)


def sans_blocs_communs(texte):
    return BLOC_BAREME.sub(' ', BLOC_JOURNAL.sub(' ', BLOC_COMMUN.sub(' ', texte)))


# LES DÉROGATIONS AU PLAFOND DE DENSITÉ. Une par ligne, avec sa borne, sa date
# et son motif — jamais une exception muette. La borne est la valeur mesurée le
# jour de l'arbitrage, arrondie au dixième supérieur : la fiche est admise telle
# qu'elle est, et un gonflement ultérieur la fait refuser de nouveau.
DEROGATIONS_DENSITE = {
    'mar': (72.3,
            u'arbitrage du 18 septembre 2026 · la fiche marocaine est la plus '
            u'pleine de la série relativement à son dossier, et elle l\'était '
            u'déjà sous l\'ancienne mesure (~77 % pour un plafond de 75) : ce '
            u'n\'est pas un effet du recalibrage. Plafond de la série inchangé.'),
}


def densite_admise(iso, d):
    """Le plafond, et la seule porte qui s'ouvre à côté — pour qui est nommé."""
    if d < 50.0:
        return False, None
    if d <= 72.0:
        return True, None
    haut, motif = DEROGATIONS_DENSITE.get(iso, (None, None))
    if haut is not None and d <= haut:
        return True, motif
    return False, None


def _densite_mesuree(iso, d):
    """Le couple (libellé, verdict) du contrôle de densité.

    Le libellé porte la dérogation quand elle joue : un contrôle qui passe grâce
    à une exception doit le DIRE, sinon l'exception devient la règle par usure.
    """
    ok, motif = densite_admise(iso, d)
    lib = 'la page publique pèse entre 50 et 72 %% de la prose de son dossier (%.2f %%)' % d
    if motif:
        lib += '\n        DÉROGATION · %s' % motif
    return (lib, ok)


def densite(master, public):
    """Poids de la page publique en prose, rapporté à celui de son dossier.

    La bande retenue est 50 à 72 % de l'analyse, mobilier retiré des deux côtés
    (plancher abaissé de 59 à 50 le 27 septembre 2026 : PUBLIC raconte, MASTER démontre)
    (62 à 75 % dans l'ancienne mesure, qui comptait le barème). En dessous, la page devient télégraphique :
    elle énumère des constats sans le mécanisme qui les relie, et la première
    fiche de la série, à 61 %, se lisait ainsi. Au-dessus, le principe de la
    série se retourne : la page cesse d'être une porte d'entrée et devient un
    doublon, le dossier perdant ce qui le justifie, l'appareil de preuve. Le cas
    extrême a existé, une fiche dont la page portait PLUS de prose que sa source,
    et rien ne le signalait, chaque fichier se rendant parfaitement de son côté.

    La mesure porte sur la PROSE seule. « Suisse · Or, cacao · ~2,7 Mds $ »
    compte pour huit mots et ne se lit pas comme une phrase : compter les
    cellules avec le reste ferait passer l'ajout d'une table chiffrée pour un
    relâchement de l'écriture, et pousserait à couper du texte pour compenser
    une donnée. Côté dossier, la substance des neuf piliers vit dans le littéral
    « var DATA » et non dans le balisage : elle est réintégrée, faute de quoi le
    dossier paraîtrait plus léger que la page qu'il alimente.
    """
    supp = 0
    m = BLOB.search(master)
    if m:
        try:
            blob = json.loads(m.group(1))
            supp = sum(mots_rendus(str(v.get(c, '')))
                       for v in blob.values() for c in ('r', 'h', 'w', 'trx'))
        except ValueError:
            pass
    mas = mots_rendus(sans_blocs_communs(master), tables=False) + supp
    pub = mots_rendus(sans_blocs_communs(public), tables=False)
    return (100.0 * pub / mas) if mas else 0.0, mas, pub


def legende_complete(volet1):
    """La légende de l'échelle à cinq niveaux doit accompagner les notes.

    Elle vit dans un fragment partagé par les 54 fiches, `legende.html`, qui se
    concatène entre les piliers et la suite du volet. Un fragment oublié dans la
    commande d'assemblage ne casse rien à l'œil : la page se rend, les notes
    s'affichent, et le lecteur n'a plus de quoi les interpréter. D'où ce
    contrôle : les cinq niveaux, et rien de moins.
    """
    if 'legend-scale' not in volet1:
        return False
    niveaux = re.findall(r'<span class="status n([1-5])"', volet1)
    return set(niveaux) == set('12345')


def blob_data_valide(texte):
    """Le littéral « var DATA » du dossier doit rester du JSON rechargeable.

    Poser un lien à guillemets nus dans ce blob casse silencieusement toutes
    les fenêtres de piliers du MASTER, sans rien changer à l'affichage.
    """
    m = BLOB.search(texte)
    if not m:
        return True
    try:
        json.loads(m.group(1))
        return True
    except ValueError:
        return False


# ---------------------------------------------- arbitrages du 18 septembre 2026
# Le mobilier d'une page : ce qui se répète à l'identique d'une fiche à l'autre ou
# qui relève de la fabrication, et qui n'est donc pas de l'analyse.
MOBILIER = (('data-serie', 'commun'), ('data-serie', 'bareme'), ('data-role', 'journal'))

PAYS_AFRIQUE = [
    'Afrique du Sud', 'Algérie', 'Angola', 'Bénin', 'Botswana', 'Burkina Faso', 'Burundi',
    'Cabo Verde', 'Cap-Vert', 'Cameroun', 'Centrafrique', 'République centrafricaine',
    'Comores', 'Congo', 'Côte d\'Ivoire', 'Djibouti', 'Égypte', 'Érythrée', 'Eswatini',
    'Éthiopie', 'Gabon', 'Gambie', 'Ghana', 'Guinée', 'Guinée-Bissau', 'Guinée équatoriale',
    'Kenya', 'Lesotho', 'Liberia', 'Libéria', 'Libye', 'Madagascar', 'Malawi', 'Mali', 'Maroc',
    'Maurice', 'Mauritanie', 'Mozambique', 'Namibie', 'Niger', 'Nigeria', 'Nigéria', 'Ouganda',
    'Rwanda', 'Sao Tomé', 'São Tomé', 'Sénégal', 'Seychelles', 'Sierra Leone', 'Somalie',
    'Soudan', 'Soudan du Sud', 'Tanzanie', 'Tchad', 'Togo', 'Tunisie', 'Zambie', 'Zimbabwe',
]

PAYS_ASIE = [p['nom'] for r in json.loads((Path(__file__).resolve().parents[1] / 'references/pays-asie.json').read_text(encoding='utf-8'))['regions'] for p in r['pays']]


def blocs(html, attr, valeur):
    """Contenu de chaque élément portant attr="valeur", balise fermante appariée.

    On compte les ouvertures et fermetures de la MÊME balise : une expression
    non gourmande s'arrêterait au premier </div> rencontré, DANS le bloc."""
    out = []
    for m in re.finditer(r'<(\w+)\b[^>]*\b%s="%s"[^>]*>' % (re.escape(attr), re.escape(valeur)), html):
        tag, prof, i = m.group(1), 1, m.end()
        motif = re.compile(r'<(/?)%s\b[^>]*?(/?)>' % tag, re.I)
        while prof and i < len(html):
            n = motif.search(html, i)
            if not n:
                break
            if n.group(1):
                prof -= 1
            elif not n.group(2):
                prof += 1
            i = n.end()
        out.append(html[m.start():i])
    return out


def texte_brut(html):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', html))


def pays_cites(texte):
    t = texte_brut(texte)
    return sorted({p for p in pays_connus()
                   if re.search(r'(?<![\w-])%s(?![\w-])' % re.escape(p), t)})


def ecarts_de_score(texte):
    """Ordre et classe, jamais l'écart.

    DEUX ÉCRITURES DE CETTE GARDE ONT ÉTÉ ESSAYÉES SUR LES VINGT-TROIS FICHES
    LIVRÉES, ET LES DEUX ONT ÉCHOUÉ AVANT CELLE-CI. La première refusait toute
    forme « 0,0xx » : elle prenait « Exportations de biens · poids mondial
    ~0,005 % » dans six fiches de l'Ouest. La seconde exigeait le vocabulaire du
    classement dans la même PHRASE : dans un tableau, le texte à plat n'a pas de
    ponctuation, la phrase fait trois cents mots, et « 121e rang mondial » se
    retrouvait voisin de « 3,314 $ par habitant ». Dix-sept fiches refusées.

    CE QUE L'ARBITRAGE INTERDIT n'est pas le millième, c'est le REGISTRE DE
    TABLEUR : un écart de score au millième, une quasi-identité posée sur deux
    pays que le score affiché sépare. La garde lit donc au plus près : un
    millième suivi d'une unité (%, $, Mds) est une donnée et passe ; un millième
    voisin de « point », « score », « note », « écart » est un écart de score et
    ne passe pas. La quasi-identité exige en plus qu'un pays de la série soit
    nommé dans la phrase.
    """
    t = texte_brut(texte)
    fautes = []
    # LA FORME NE DIT RIEN : « 1,800 tonnes » est mille huit cents tonnes, la
    # série écrivant ses milliers à l'anglaise. Seul le VOISINAGE distingue un
    # millier d'un millième, et une unité qui suit le chiffre le tranche.
    UNITE = (r'\s*(?:%|\$|Mds?|M\$|milliards?|millions?|habitants?|dollars?|euros?'
             r'|km|tonnes?|t\b|barils?|MW|GW|TWh|points? de base)')
    PRES = r'\bpoints?\b|\bscores?\b|\bnotes?\b|\b[ée]carts?\b|\bsomme pond|/\s*5\b'
    for m in re.finditer(r'\b\d,\d{3,4}\b', t):
        if re.match(UNITE, t[m.end():m.end() + 14]):
            continue
        # « 1,418,517 habitants » : un nombre à plusieurs groupes de milliers n'est
        # jamais un millième (faux positif constaté sur le Timor le 27 septembre 2026)
        if re.match(r',\d{3}\b', t[m.end():m.end() + 5]):
            continue
        fen = t[max(0, m.start() - 60):m.end() + 60]
        if re.search(PRES, fen, re.I):
            fautes.append(fen.strip()[:110])
    for m in re.finditer(r'au milli[èe]me', t, re.I):
        fautes.append(t[max(0, m.start() - 60):m.end() + 40].strip()[:110])
    for ph in re.split(r'(?<=[.!?;])\s+', t):
        if re.search(r'aux côtés d[eu’\']|aux côtés des|presque identiques?|quasi[- ]identiques?', ph, re.I) \
           and re.search(r'/\s*5\b|\bscores?\b|\bnotes?\b|\bbande\b|\bclassement\b|\brang\b', ph, re.I) \
           and pays_cites(ph):
            fautes.append(ph[:110])
    return fautes


def levier_pour_pilier(texte):
    """« Pilier », jamais « levier », pour désigner la grille. « Levier » reste
    juste pour la prise d'un acteur (table des emprises, « levier politique »)."""
    return re.findall(r'\b(?:neuf|9)\s+leviers\b|\blevier\s+(?:[IVX]{1,4}|n°\s*\d)\b'
                      r'|\bleviers?\s+(?:de la grille|pondérés?|SAPERE|de robustesse)\b'
                      r'|\bleviers?\s+(?:à|a)\s+13,5\s*%', texte_brut(texte))


def promesses_de_duree(texte):
    """SAPERE ne mesure pas combien de temps un pays tient. La phrase qui le DIT
    (négation dans les 40 caractères qui précèdent) passe."""
    t, fautes = texte_brut(texte), []
    for m in re.finditer(r'combien de temps|\btiendr(?:a|ait|ont|aient)\b|\bpeut (?:encore )?tenir\b'
                         r'|\btenir (?:encore )?(?:\d+|quelques|plusieurs|des) (?:ans|années|mois)\b'
                         r'|\bdurée de (?:vie|survie|résistance)\b', t, re.I):
        if not re.search(r'\b(?:ne|n\')\b[^.]{0,30}\bpas\b|\bjamais\b|\bsans\b',
                         t[max(0, m.start() - 40):m.start()]):
            fautes.append(t[max(0, m.start() - 30):m.end() + 30])
    return fautes


def notes_dites_calculees(texte):
    """Seul le score global est calculé ; les notes de pilier sont des appréciations."""
    return re.findall(r'chaque pilier re[çc]oit une note au dixième près'
                      r'|notes? (?:de|des|du) piliers?[^.]{0,40}\bcalculée?s?\b(?! que)',
                      texte_brut(texte), re.I)


ROMAINS = ('I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX')
NON_NOTES = re.compile(
    r'\b(?:les\s+piliers|le\s+pilier)\b([^.;]{0,240}?)'
    r'(?:ne\s+sont\s+pas|n[e\u2019\']\s?est\s+pas)\s+not[ée]s?', re.I)
NUMERAL = re.compile(r'(?<![\w\u00c0-\u017f])(?:VIII|VII|VI|IV|IX|V|III|II|I)(?![\w\u00c0-\u017f])')


def piliers_non_notes(texte):
    """Les piliers qu'une fiche DÉCLARE, en toutes lettres, ne pas noter.

    L'ÉRYTHRÉE EST LE CAS QUI A IMPOSÉ CETTE FONCTION. Sa page ne note que sept
    piliers sur neuf et le dit : « les piliers I (Économie et finance) et VII
    (Innovation et savoir) ne sont pas notés faute de données primaires
    suffisantes », avec un encadré « n.d. » à la place de chaque note et un score
    rapporté aux 77,5 % réellement documentés. Ce n'est pas une fiche abîmée,
    c'est une fiche honnête sur ce qu'elle ignore.

    La garde ne peut donc pas exiger neuf piliers partout. Mais elle ne peut pas
    non plus accepter sept piliers en silence : une fiche à qui il manque deux
    notes par accident ressemble exactement à celle-ci. D'où la règle : une fiche
    peut noter moins de neuf piliers À LA CONDITION de dire lesquels, et les
    piliers qu'elle déclare absents doivent être EXACTEMENT ceux que son littéral
    ne porte pas. L'exception vit dans la fiche, pas dans une liste du code.

    DEUXIÈME ÉCRITURE (révision -e). La première ne lisait qu'une tournure : rien
    avec des noms de piliers longs, et, lisant les chiffres romains sans égard à
    la casse, un pilier I fantôme dans « Innovation ». Celle-ci retire les
    parenthèses, puis ne retient que des chiffres romains ISOLÉS et en capitales.
    """
    out = set()
    for m in NON_NOTES.finditer(texte_brut(texte)):
        clause = re.sub(r'\([^)]*\)', ' ', m.group(1))
        out.update(NUMERAL.findall(clause))
    return sorted(out, key=ROMAINS.index)


def substance_complete(master, fiche_inerte, volet1):
    """Neuf piliers, ou le compte exact de ce que la fiche déclare ne pas noter."""
    if 'var DATA' not in master:
        return None
    poses = re.findall(r'<section data-pilier="([^"]+)"', fiche_inerte)
    if len(poses) == 9:
        return None
    declares = piliers_non_notes(volet1) or piliers_non_notes(master)
    if not declares:
        return ('le dossier porte %d piliers et non neuf, sans que la fiche dise '
                'lesquels manquent' % len(poses))
    manquants = [r for r in ROMAINS if r not in poses]
    if sorted(declares, key=ROMAINS.index) != manquants:
        return ('la fiche déclare non notés %s, mais son littéral n\'en porte pas %s'
                % (', '.join(declares), ', '.join(manquants)))
    return None


def premier_ecart(a, b):
    n = min(len(a), len(b))
    i = next((k for k in range(n) if a[k] != b[k]), n)
    return i, a[max(0, i - 40):i + 40], b[max(0, i - 40):i + 40]


# ---- révision 2026-09-18-f : ce qui se recopiait de page en page ------------
# Trois textes de méthode, la feuille publique et l'étiquette de jauge n'avaient
# pas de source dans la skill : chaque fiche les reprenait sur une page déjà
# publiée, défauts compris. Ils vivent désormais dans assets/ ; ces gardes
# vérifient que la page les porte, et chacune dit OÙ elle lit.

def methode_commune(volet1):
    """Zone lue : le barème (data-serie="bareme") et la page pour l'exception IX.

    Le barème partagé (assets/methode-bareme.html) doit porter la règle des
    données manquantes et l'exception du pilier IX. Et nulle part la page ne
    peut dire les notes « non le produit d'une formule » sans l'exception : la
    phrase recopiée du Maroc et du Sénégal était fausse pour le pilier IX."""
    griefs = []
    bar = texte_brut(' '.join(m.group(0) for m in BLOC_BAREME.finditer(volet1)))
    if 'Quand une donnée manque' not in bar:
        griefs.append('barème sans la règle des données manquantes (assets/methode-bareme.html)')
    if 'Les notes de pilier' not in bar:
        griefs.append('barème sans le paragraphe « Les notes de pilier » (assets/methode-bareme.html)')
    plat = texte_brut(volet1)
    for m in re.finditer(r"non le produit d.une formule", plat):
        if 'pilier IX' not in plat[m.end():m.end() + 40]:
            griefs.append('« non le produit d\u2019une formule » sans l\u2019exception du pilier IX')
    return griefs


def jauge_desaccordee(master):
    """Zone lue : la jauge du hero du MASTER. L'étiquette porte la position du curseur."""
    cur = re.search(r'class="sg-cursor" style="left:([\d.]+)%"', master)
    val = re.search(r'<span class="sg-val"([^>]*)>', master)
    if not cur or not val:
        return None
    pos = re.search(r'left:([\d.]+)%', val.group(1))
    if not pos:
        return 'étiquette de jauge sans position : la feuille la place au milieu, curseur à %s %%' % cur.group(1)
    if pos.group(1) != cur.group(1):
        return 'étiquette de jauge à %s %%, curseur à %s %%' % (pos.group(1), cur.group(1))
    return None


def chapeau_sans_lede(volet1):
    """Zone lue : le hero, entre le cartouche du score et le verdict en trois volets.
    Sans .lede, les paragraphes du chapeau prennent la typographie du thème."""
    m = re.search(r'<div class="sapere-stamp">.*?</div>(.*?)<div class="verdict-grid">', volet1, re.S)
    if not m:
        return []
    return re.findall(r'<p\b(?![^>]*class="[^"]*\blede\b)[^>]*>', m.group(1))


def schemas_sans_diagramme(volet1):
    """Zone lue : chaque .mapwrap qui porte un SVG. Un schéma (sans cartouches
    de carte) doit défiler sur mobile, donc porter la classe diagramme."""
    griefs = []
    for cls, svg in re.findall(r'<div class="(mapwrap[^"]*)">\s*(<svg\b.*?</svg>)', volet1, re.S):
        if 'mapnotes' not in svg and 'diagramme' not in cls.split():
            griefs.append(re.search(r'aria-label="([^"]*)"', svg).group(1) if 'aria-label' in svg else 'schéma sans titre')
    return griefs


def feuille_incomplete(css1, nf):
    """Zone lue : la feuille du volet public. Elle vient d'assets/feuille-publique.css.tpl."""
    manque = []
    if not re.search(r'#%s \.item p\+p\{margin-top' % re.escape(nf), css1):
        manque.append('espacement des paragraphes de la balance')
    racine = re.search(r'@media\s*print\s*\{[^@]*?#%s\{([^}]*)\}' % re.escape(nf), css1, re.S)
    if not (racine and 'max-width:none!important' in racine.group(1)
            and re.search(r'width:(auto|100%)!important', racine.group(1))):
        manque.append('pleine largeur du conteneur racine à l\u2019impression')
    return manque


# --- Socle graphique (révision 2026-09-27-m) ----------------------------------
# La feuille d'une fiche vient d'UN fichier, assets/socle-ff.css, par
# scripts/feuille.py. Le générateur n'y ajoute rien : une règle propre à une fiche
# est une règle qui manque au socle, et c'est au socle qu'on l'ajoute. Ce contrôle
# refuse aussi que le socle lui-même se remette à raconter ses correctifs :
# sélecteur redéfini, second bloc pour un même point de rupture, couleur écrite en
# dur hors des jetons, !important hors de ce qu'Elementor écrase.
SOCLE_MARQUE = 'socle graphique'
IMPORTANT_ADMIS = {'font-family', 'font-size', 'font-weight', 'font-style', 'line-height', 'letter-spacing',
                   'word-spacing', 'text-transform', 'color', 'margin', 'margin-top', 'margin-bottom',
                   'margin-left', 'margin-right', 'padding', 'padding-top', 'padding-bottom',
                   'padding-left', 'padding-right'}
IMPORTANT_COMPOSANTS = re.compile(r'\.abbr|\.lever-table|\[hidden\]')


def styles_en_ligne(volet1):
    """Attributs style="…" hors SVG et hors largeurs de colonnes : la présentation vit au socle."""
    v = re.sub(r'<svg\b.*?</svg>', '', volet1, flags=re.S)
    v = re.sub(r'<template\b.*?</template>', '', v, flags=re.S)
    return ['<%s style="%s">' % (m.group(1), m.group(2)[:50]) for m in re.finditer(r'<(\w+)\b[^>]*?\sstyle="([^"]*)"', v)
            if not re.fullmatch(r'\s*width:\s*[\d.]+%\s*;?\s*', m.group(2))][:8]


def socle_non_conforme(css1, nf, volet='public'):
    """None pour une feuille héritée (hors socle) ; sinon la liste des écarts."""
    if SOCLE_MARQUE not in css1:
        return None
    ecarts = []
    acc = re.search(r'--accent:(#[0-9A-Fa-f]{3,6})', css1)
    try:
        import importlib.util
        _sp = importlib.util.spec_from_file_location('feuille', Path(__file__).resolve().parent / 'feuille.py')
        _f = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(_f)
        if css1 != _f.feuille(nf, accent=acc.group(1) if acc else '#1E5C99', volet=volet):
            ecarts.append('la feuille diffère du socle : une règle a été ajoutée ou retouchée hors d\u2019assets/socle-ff.css')
    except Exception as e:  # le contrôle ne doit jamais masquer une feuille illisible
        ecarts.append('socle illisible : %s' % e)
    vus, blocs = {}, {}
    def parcourir(regles, ctx):
        for r in regles:
            if r.type == 'qualified-rule':
                pre = re.sub(r'\s+', ' ', tinycss2.serialize(r.prelude).strip())
                for sel in [x.strip() for x in pre.split(',')]:
                    vus[(ctx, sel)] = vus.get((ctx, sel), 0) + 1
                    if not sel.startswith('#' + nf):
                        ecarts.append('règle sans portée, qui fuirait sur la page Elementor : %s' % sel[:60])
                racine = pre == '#' + nf and not ctx
                for d in tinycss2.parse_declaration_list(r.content, skip_whitespace=True, skip_comments=True):
                    if d.type != 'declaration' or d.lower_name.startswith('--'):
                        continue
                    val = tinycss2.serialize(d.value)
                    if not racine and re.search(r'#[0-9A-Fa-f]{3,8}\b|rgba?\(', val) and not re.search(r'var\(', val) and d.lower_name not in ('fill', 'stroke'):
                        if not re.search(r'#fff\b', val, re.I):
                            ecarts.append('couleur hors jeton : %s { %s }' % (pre[:60], d.lower_name))
                    if d.important and d.lower_name not in IMPORTANT_ADMIS and not racine \
                            and not IMPORTANT_COMPOSANTS.search(pre) and 'print' not in ctx:
                        ecarts.append('!important hors règle : %s { %s }' % (pre[:60], d.lower_name))
            elif r.type == 'at-rule' and r.lower_at_keyword in ('media', 'container'):
                cle = r.lower_at_keyword + ' ' + re.sub(r'\s+', '', tinycss2.serialize(r.prelude))
                blocs[cle] = blocs.get(cle, 0) + 1
                parcourir(tinycss2.parse_rule_list(r.content, skip_whitespace=True, skip_comments=True), cle)
    parcourir(tinycss2.parse_stylesheet(css1, skip_whitespace=True, skip_comments=True), '')
    ecarts += ['sélecteur défini %d fois : %s%s' % (n, s, (' (%s)' % c) if c else '') for (c, s), n in vus.items() if n > 1]
    ecarts += ['%d blocs pour « @%s »' % (n, c) for c, n in blocs.items() if n > 1]
    return ecarts


# --- Trajectoire depuis 2020 (révision 2026-09-26-g) ---------------------------
# Second chiffre officiel de la fiche, à côté de la robustesse : le solde pondéré
# des flèches des neuf piliers depuis 2020, de −100 à +100. La garde ne s'éveille
# que si une page AFFICHE « Trajectoire depuis 2020 : N » : les fiches publiées
# avant cette révision, qui ne portent pas le chiffre, ne sont pas touchées.
# Elle refait le calcul depuis les champs « tr » du littéral du MASTER, vérifie le
# libellé, exige une justification « trx » pour chaque flèche comptée (une
# tendance inconnue n'est jamais « stable » par défaut), refuse « % » et
# « points » accolés au chiffre, et compare les deux volets.
TRAJ_AFFICHE = re.compile(
    r"Trajectoire depuis 2020\s*:?\s*([+−\-]?\s?\d{1,3})\s*(%|points?\b)?"
    r"\s*(?:·\s*)?(En nette amélioration|En amélioration|Stable|Contrasté"
    r"|En nette dégradation|En dégradation)?", re.I)
TRAJ_SENS = {'up': 1, 'flat': 0, 'down': -1, '+': 1, '=': 0, '-': -1,
             '−': -1, 'hausse': 1, 'stable': 0, 'baisse': -1}


def trajectoire_calculee(master):
    """(valeur entière, libellé, flèches non justifiées) depuis le littéral, ou None."""
    import html as _html
    m = BLOB.search(master)
    if not m:
        return None
    try:
        data = json.loads(m.group(1))
    except ValueError:
        return None
    num = _DEC.Decimal(0)
    den = _DEC.Decimal(0)
    hausses = baisses = 0
    sans_preuve = []
    for rang in ROMAINS:
        bloc = data.get(rang) or {}
        sens = TRAJ_SENS.get(str(bloc.get('tr', '')).strip().lower())
        if sens is None:
            continue                      # flèche inconnue : exclue, jamais « stable »
        if not str(bloc.get('trx', '')).strip():
            sans_preuve.append(rang)
        num += POIDS_D[rang] * sens
        den += POIDS_D[rang]
        hausses += sens > 0
        baisses += sens < 0
    if den == 0:
        return None
    val = int((num / den * 100).quantize(_DEC.Decimal('1'), rounding=_DEC.ROUND_HALF_UP))
    if val >= 50:
        lib = 'En nette amélioration'
    elif val >= 15:
        lib = 'En amélioration'
    elif val > -15:
        lib = 'Contrasté' if (hausses >= 2 and baisses >= 2) else 'Stable'
    elif val > -50:
        lib = 'En dégradation'
    else:
        lib = 'En nette dégradation'
    return val, lib, sans_preuve


def trajectoire_desaccordee(master, public):
    """Liste des écarts ; [] quand tout concorde ou qu'aucune page n'affiche le chiffre."""
    import html as _html
    vus = {}
    for nom, t in (('MASTER', master), ('PUBLIC', public)):
        brut = _html.unescape(texte_brut(t))
        trouves = TRAJ_AFFICHE.findall(brut)
        if trouves:
            vus[nom] = trouves
    if not vus:
        return []
    calc = trajectoire_calculee(master)
    if calc is None:
        return ['trajectoire affichée mais littéral « var DATA » du MASTER illisible']
    val, lib, sans_preuve = calc
    ecarts = []
    if sans_preuve:
        ecarts.append('flèche sans justification datée (trx) : ' + ', '.join(sans_preuve))
    for nom, trouves in vus.items():
        for brut_val, unite, libelle in trouves:
            v = int(brut_val.replace('−', '-').replace(' ', ''))
            if unite:
                ecarts.append('%s : « %s » accolé au chiffre' % (nom, unite))
            if v != val:
                ecarts.append('%s affiche %+d, le calcul donne %+d' % (nom, v, val))
            if libelle and libelle.lower() != lib.lower():
                ecarts.append('%s : libellé « %s », attendu « %s »' % (nom, libelle, lib))
            if not libelle:
                ecarts.append('%s : chiffre sans libellé (attendu « %s »)' % (nom, lib))
    return ecarts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--fiche', required=True)
    ap.add_argument('--volet1', required=True)
    ap.add_argument('--css1', required=True)
    ap.add_argument('--sortie', required=True)
    ap.add_argument('--arrete', default='',
                    help="date d'ARRÊT DES DONNÉES, au format AAAA-MM-JJ : jusqu'où court la fenêtre "
                         "d'observation. Ne bouge que si la fiche a réellement été réactualisée.")
    ap.add_argument('--revise', default='',
                    help="date de RÉVISION ÉDITORIALE, au format AAAA-MM-JJ : quand le document a été "
                         "corrigé ou reformaté, sans que la fenêtre d'observation soit étendue.")
    ap.add_argument('--gabarit-anterieur', action='store_true',
                    help='fiche arrêtée depuis le 30/11/2026 mais pas encore migrée au gabarit v3.2 : '
                         'les écarts au gabarit deviennent des avertissements (à justifier au registre)')
    ap.add_argument('--comparer', default='',
                    help="page PUBLIÉE à laquelle le résultat doit être égal au caractère près : "
                         "prouve qu'une fiche déjà livrée se reconstruit depuis ses fragments.")
    ap.add_argument('--volet2', choices=['complet','markup','template'], default='template',
                    help="complet : la fiche avec son CSS et son script ; markup : le balisage seul, sans script ni feuille de style")
    a = ap.parse_args()

    d = json.load(open(a.fiche, encoding='utf-8'))
    ident = d['id']                      # ex. sapere-tun
    src, nf, page = ident + '-src', ident + '-nf', ident + '-page'
    prefixe = '#' + src

    fiche = d['html']
    # Le dossier intégral, blob « var DATA » compris. Le retrait des scripts qui
    # suit sert au rendu et à la garde de dates ; il ne doit pas soustraire au
    # contrôle des chiffres pivots la matière que portent les fiches de piliers.
    fiche_integrale = fiche
    if a.volet2 in ('markup', 'template'):
        report = substance_piliers(fiche)
        fiche = re.sub(r'<script\b[^>]*>.*?</script>', '', fiche, flags=re.S)
        if report:
            # après le dernier </article>, avant la fermeture du conteneur
            coupe = fiche.rfind('</article>')
            fiche = (fiche[:coupe] + report + '\n' + fiche[coupe:]) if coupe > 0 else fiche + report
    css_src = rescope(d['css'], prefixe) if a.volet2 == 'complet' else ''
    restants = selecteurs_nus(css_src, prefixe)
    if restants:
        sys.exit('ÉCHEC : %d sélecteurs nus après rescopage : %s' % (len(restants), restants[:5]))

    masque = ('%s{display:none!important;visibility:hidden!important}' % prefixe)
    css1 = open(a.css1, encoding='utf-8').read()
    if a.volet2 != 'template':
        css1 = '#%s %s\n' % (page, masque) + css1    # ceinture 3 ; inutile face à un <template>
    volet1 = open(a.volet1, encoding='utf-8').read()

    # Le fragment téléchargé doit aussi être décodé correctement seul.
    doc = ['<meta charset="utf-8">']
    doc.append('<div id="%s">' % page)
    if a.volet2 == 'template':
        doc.append('<style>%s</style>' % css1)
        doc.append('<div id="%s">' % nf)
        doc.append(volet1)
        doc.append('</div>')
        # Le commentaire ne promet une interface que si elle existe : une source
        # canonique ne documente pas des attributs que la fiche ne porte pas.
        _rupture = ('  interconnexions a besoin pour relever les attributs data-rupture.\n'
                    if 'data-rupture=' in fiche else
                    '  interconnexions a besoin. Ce dossier ne porte AUCUN attribut data-rupture :\n'
                    '  le registre externe n\'a pas été intégré à cette production.\n')
        doc.append('<!--\n  SAPERE MASTER — dossier analytique complet de la fiche.\n'
                   '  Données arrêtées au %s ; révision éditoriale du %s.\n'
                   '  Deux dates distinctes, et c\'est voulu : la première dit jusqu\'où court la fenêtre\n'
                   '  d\'observation, la seconde quand le document a été corrigé ou reformaté. Corriger une\n'
                   '  formulation ne réactualise rien : n\'avancer la première qu\'après une vraie reprise\n'
                   '  des sources. Le volet public ci-dessus porte exactement les deux mêmes dates ;\n'
                   '  si elles divergent, la dérivation n\'a pas été rejouée (rejouer derive.py, ne pas\n'
                   '  éditer ici).\n'
                   '  Contenu inerte : un <template> n\'est ni rendu, ni exécuté, ni stylé.\n'
                   '  Il reste lisible dans le HTML servi par l\'API, ce dont le pipeline des\n'
                   '%s'
                   '  NE PAS SUPPRIMER : c\'est la source de référence de la page publique.\n-->'
                   % (date_fr(a.arrete) or 'date non renseignée',
                      date_fr(a.revise) or 'date non renseignée', _rupture))
        doc.append('<template id="%s-master" data-role="dossier-analytique-sapere" data-donnees-arretees="%s" data-revision="%s">'
                   % (ident, a.arrete or '', a.revise or ''))
        doc.append(fiche)
        doc.append('</template>')
        doc.append(GARDE_IMPRESSION % {'nf': nf})
        doc.append('</div>')
        final = '\n'.join(doc)
        iso = ident.split('-')[-1]
        lp = pivots('%s-pivots.txt' % iso)
        commun = blocs(volet1, 'data-serie', 'commun')
        bareme = blocs(volet1, 'data-serie', 'bareme')
        controles = [
            ('le volet public est le seul contenu rendu', '<template' in final and final.index('id="%s"' % nf) < final.index('<template')),
            ('le dossier analytique est inerte (aucun script)', '<script' not in fiche),
            ('aucune feuille de style du dossier n\'est chargée', css_src == ''),
            ('les identifiants de rupture survivent',
             re.findall(r'data-rupture="[^"]+"', d['html']) == re.findall(r'data-rupture="[^"]+"', fiche)),
            ('aucune mention du dossier dans le volet public',
             not re.search(r'fiche (détaillée|source|complète)|cette page est dérivée', volet1, re.I)),
            ('la même version de grille est indiquée dans les deux volets',
             grille_concordante(fiche, volet1)),
            ('la trajectoire depuis 2020 affichée est celle des neuf flèches du dossier',
             not trajectoire_desaccordee(fiche_integrale, volet1)),
            ('les deux dates sont déclarées', bool(a.arrete) and bool(a.revise)),
            ('le dossier analytique porte les deux dates',
             all(date_fr(x) in fiche for x in (a.arrete, a.revise)) if a.arrete and a.revise else False),
            ('le volet public porte exactement les deux mêmes dates',
             all(date_fr(x) in volet1 for x in (a.arrete, a.revise)) if a.arrete and a.revise else False),
            ('la fenêtre d\'observation n\'est pas antidatée par une donnée plus récente',
             not posterieures(fiche + volet1, a.arrete, a.revise)),
            ('aucun autre millésime ne traîne dans le dossier',
             not [d_ for d_ in re.findall(r'[Aa]rrêtées? au ([^<·,]{4,25})', fiche) if date_fr(a.arrete) not in d_]),
            ('le score affiché est le même dans les deux volets',
             score_affiche(fiche) is not None and score_affiche(fiche) == score_affiche(volet1)),
            ('les points d\'emprise concordent entre les deux volets', not emprises(fiche, volet1)),
            ('les deux volets défendent la même thèse', theses(fiche, volet1)[2] >= 2),
            ('aucune quasi-exclusivité attribuée à un fournisseur chiffré',
             not re.search(r'(presque exclusivement|quasi[- ]exclusi\w*)[^.]{0,70}(russe|moscou|chinois|turc)'
                           r'|(russe|moscou|chinois|turc)[^.]{0,70}(presque exclusivement|quasi[- ]exclusi\w*)',
                           fiche + volet1, re.I)),
            ('aucun cadratin dans le volet public', not re.search(r'[–—]', volet1)),
            # Le MASTER n'est pas qu'un dossier inerte logé dans le volet public : ouvert
            # seul, c'est une page rendue. Ses cadratins sont donc du texte rendu, et la
            # règle qui vaut pour le volet vaut pour lui. On excepte les commentaires
            # HTML, dont l'en-tête identique aux fiches de la série, que nul ne lit à l'écran.
            ('aucun cadratin dans le corps du dossier',
             not re.search(r'[–—]', re.sub(r'<!--.*?-->', '', fiche_integrale, flags=re.S))),
            ('séparateurs de milliers au format SAPERE dans le volet public',
             not re.findall(r'(?<![\d.])\d{1,3} \d{3}(?![\d])|(?<![\d.])\d{1,3} \d{3}(?=\s*(?:km|kilom|habitants|tonnes|MW|m³|\w*\s*\$))', volet1)),
            ('tout classement cité dans le volet public renvoie à sa source',
             not classements_sans_source(volet1)),
            ('tout classement cité dans le dossier renvoie à sa source',
             not classements_sans_source(fiche)),
            ('le volet public porte un bloc de sources cliquables',
             len(re.findall(r'<a [^>]*href="https?://', volet1)) >= 8),
            ('les deux cartes du bloc « Le pouvoir » portent leurs entrées',
             not cartes_sans_entrees(volet1)),
            ('le littéral « var DATA » du dossier reste rechargeable',
             blob_data_valide(fiche)),
            ('une seule section de méthode dans le dossier',
             fiche.count('Méthodologie') <= 1 and fiche.count('A fiscal =') <= 1),
            ('aucun jeton de gabarit non substitué',
             not jetons_restants(volet1) and not jetons_restants(fiche)),
            ('les notes de piliers concordent entre les deux volets',
             not notes_piliers(fiche, volet1)),
            ('des chiffres pivots sont déclarés pour ce pays', lp is not None),
            ('chaque chiffre pivot figure dans les deux volets',
             lp is not None and not pivots_manquants(lp, fiche_integrale, volet1)),
            ("la légende de l'échelle est présente et complète",
             legende_complete(volet1)),
            # Le littéral « var DATA » ne franchit pas le <template> : son report
            # en balisage muet est ce qui garde au dossier inerte la substance des
            # neuf piliers. Un report muet, ça ne se voit pas manquer.
            ('le dossier porte ses neuf piliers, ou dit lesquels il ne note pas',
             substance_complete(fiche_integrale, fiche, volet1) is None),
            ('la regle de plafonnement du pilier IX est celle des fiches de la série',
             pilier_neuf(fiche_integrale)[0]),
            ('les sections du volet public ne s\'imbriquent pas',
             sections_equilibrees(volet1)),
            ('le classement régional du verdict est à jour des neuf notes de chaque MASTER',
             not rail_perime(volet1, iso)),
            ('le verdict garde la gouttière des sections aux deux largeurs',
             not gouttiere_verdict(css1, nf)),
            ('le littéral des piliers est écrit à la graphie de la série',
             ('var DATA' not in fiche_integrale)
             or len(BLOB_CANONIQUE.findall(fiche_integrale)) == 1),
            ('la bande de distribution du verdict est à jour des notes de la région',
             not bande_perimee(volet1, iso)),
            ('le volet public porte une section Commerce',
             not commerce_absent(volet1)),
            ('le volet public porte une section Tendances quand le MASTER en a',
             not tendances_absentes(fiche_integrale, volet1)),
            ('au-delà de six pays, le verdict porte la bande et non le rail',
             not rail_au_dela_de_six(volet1, iso)),
            ('aucun superlatif régional que les autres fiches démentent',
             not superlatifs_regionaux(fiche + volet1, iso)),
            ('aucune note chiffrée dans les scénarios ni dans les bascules',
             not scores_prospectifs((fiche, volet1))),
            ('aucun pilier n\'est présenté comme le plus pondéré de la grille',
             not superlatif_de_poids(volet1) and not superlatif_de_poids(fiche_integrale)),
            ('aucune trajectoire du volet public n\'est absente du MASTER',
             not scenarios_apparies(fiche_integrale, volet1)),
            ('aucun lien de forme périmée vers le FMI',
             not liens_de_forme_morte(fiche_integrale + volet1)),
            ('le bandeau de tête des deux volets porte les deux dates de la série',
             not cartouche_hors_serie(fiche_integrale, volet1)),
            ('la règle du pilier IX est énoncée dans les termes de la série',
             regle_neuf_enoncee(fiche_integrale)),
            ('le compte des sous-indicateurs du pilier IX est celui de ses cinq valeurs',
             compte_sous_indicateurs(fiche_integrale) is None),
            ('aucune échéance annoncée n\'est déjà dépassée sans être qualifiée',
             not echeances_depassees(fiche_integrale + volet1, a.arrete)),
            ('la carte du voisinage garde des noms lisibles sous 640 px',
             carte_muette_sur_mobile(volet1, css1) is None),
            ('la somme non arrondie annoncée par le dossier est celle de ses neuf notes',
             somme_annoncee(fiche_integrale)[0] is None
             or abs(somme_annoncee(fiche_integrale)[0]
                    - somme_annoncee(fiche_integrale)[1]) < 5e-5),
            # FOURCHETTE RÉEXPRIMÉE, PAS ASSOUPLIE. Le barème, ~215 mots identiques
            # sur les 54 fiches, est sorti du numérateur : toutes les densités ont
            # baissé d'environ trois points sans qu'une ligne d'analyse ait bougé.
            # 62-75 de l'ancienne mesure = 59-72 de celle-ci ; plancher porté à 50 le
            # 27 septembre 2026 (PUBLIC raconte, MASTER démontre).
            _densite_mesuree(iso, densite(fiche_integrale, volet1)[0]),
            ('chaque « Pourquoi X,Y ? » porte la note de son propre pilier',
             not pourquoi_desaccorde(fiche_integrale)),
            ('le score affiché est l\'arrondi arithmétique de la somme des neuf notes',
             score_hors_arrondi(fiche_integrale, volet1) is None),
            ('aucun identifiant CSS abîmé par la dérivation du code pays',
             not css_abime_par_derivation(css1, iso)),
            ('aucune réserve déclarée n\'est contredite ailleurs dans la fiche',
             not reserves_violees(fiche_integrale, volet1, iso)),
            ('aucune quasi-identité affirmée entre deux scores affichés différents',
             not quasi_identite(volet1, iso)),
            ('le journal de lecture du dépôt est au dossier, pas dans la page',
             not journal_mal_place(fiche_integrale, volet1)),
            ('le volet public explique les neuf piliers, et les nomme tous',
             not explication_piliers(volet1, fiche_integrale)),
            ('le bloc commun à la série ne nomme ni pays ni score',
             not bloc_commun_neutre(volet1)),
            ('la table de classement dit la somme et l\u2019arrondi de chaque dossier',
             not table_recalculee()),
            # ---- arbitrages du 18 septembre 2026, venus de la copie de la skill.
            # Chacune dit OÙ elle lit : le bloc commun, le barème, ou la page.
            ('le mobilier est marqué : bloc commun et barème',
             bool(commun) and bool(bareme)),
            ('le bloc commun écrit « Ce qui est regardé », jamais « On regarde »',
             bool(commun) and not re.search(r'\bon regarde\b', texte_brut(' '.join(commun)), re.I)),
            ('ordre et classe, jamais l\'écart entre deux scores',
             not ecarts_de_score(volet1)),
            ('« pilier », jamais « levier », pour désigner la grille',
             not levier_pour_pilier(volet1)),
            ('aucune promesse de durée',
             not promesses_de_duree(volet1)),
            ('les notes de pilier ne sont pas présentées comme calculées',
             not notes_dites_calculees(volet1)),
            # ---- révision 2026-09-18-f : sources partagées dans assets/
            ('le barème porte la règle des données manquantes et l\u2019exception du pilier IX',
             not methode_commune(volet1)),
            ('l\u2019étiquette de la jauge est placée sous son curseur',
             jauge_desaccordee(fiche_integrale) is None),
            ('les paragraphes du chapeau portent la classe lede',
             not chapeau_sans_lede(volet1)),
            ('tout schéma défile sur mobile (classe diagramme)',
             not schemas_sans_diagramme(volet1)),
            ('la feuille publique est celle de la série (balance, impression)',
             not feuille_incomplete(css1, nf)),
            ('aucun style en ligne : la présentation vit au socle (largeurs de colonnes et SVG exceptées)',
             socle_non_conforme(css1, nf) is None or not styles_en_ligne(volet1)),
            ('la feuille vient du socle graphique, sans règle ajoutée ni redéfinie' if socle_non_conforme(css1, nf) is not None
             else 'feuille héritée, hors socle graphique : migration à la prochaine relivraison',
             not socle_non_conforme(css1, nf)),
        ]
        # GABARIT v3.2 (30/11/2026) : toute fiche arrêtée depuis le 30 novembre 2026 ou signée v3.2
        # doit suivre la fiche de référence (Corée du Sud). Contrôle bloquant : Mécanisme absent,
        # dix repères dont les services, fonds ivoire et vert, encadré France, verrous et bascules en cartes.
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import gabarit_v32 as _G32
        _v32_requis = ('Grille SAPERE v3.2' in volet1) or (a.arrete or '') >= '2026-11-30'
        _ecarts_v32 = _G32.controler(volet1, css1) if _v32_requis else []
        if _ecarts_v32 and getattr(a, 'gabarit_anterieur', False):
            for _x in _ecarts_v32:
                print('  AVERT  gabarit v3.2 non appliqué (--gabarit-anterieur) : ' + _x)
            _ecarts_v32 = []
        controles.append(('gabarit public v3.2 conforme à la fiche de référence (gabarit_v32.controler)', not _ecarts_v32))
        # LA PREUVE DU CAP-VERT. Une fiche qu'on ne sait pas reconstruire depuis
        # ses fragments est une fiche qu'on ne sait pas corriger : on s'en est
        # aperçu quand la réassemblée en avait douze blocs de moins que la publiée.
        if a.comparer:
            publiee = open(a.comparer, encoding='utf-8').read()
            controles.append(('la fiche se reconstruit à l\'identique de la page publiée',
                              final == publiee))
            if final != publiee:
                _i, _x, _y = premier_ecart(final, publiee)
                print('  premier écart au caractère %d (%d contre %d caractères)\n'
                      '    reconstruit : %r\n    publiée     : %r' % (_i, len(final), len(publiee), _x, _y))
        echecs = [n for n, ok in controles if not ok]
        _detail = {
            'Pourquoi': ['pilier %s : note %s, amorce « Pourquoi %s ? »' % e
                         for e in pourquoi_desaccorde(fiche_integrale)],
            'arrondi arithm': (lambda r: ['affiché %s, somme %.4f, attendu %s' % r] if r else [])(
                score_hors_arrondi(fiche_integrale, volet1)),
            'identifiant CSS': ['%s (%s)' % g for g in css_abime_par_derivation(css1, iso)],
            'réserve déclarée': ['%s : %s' % g
                                 for g in reserves_violees(fiche_integrale, volet1, iso)],
            'quasi-identité': ['%s — %s' % g for g in quasi_identite(volet1, iso)],
            'journal de lecture': ['%s : %s' % g
                                   for g in journal_mal_place(fiche_integrale, volet1)],
            'explique les neuf': explication_piliers(volet1, fiche_integrale),
            'bloc commun': bloc_commun_neutre(volet1),
            'table de classement': ['%s : %s' % g for g in table_recalculee()],
            'données manquantes': methode_commune(volet1),
            'étiquette de la jauge': [x for x in [jauge_desaccordee(fiche_integrale)] if x],
            'classe lede': chapeau_sans_lede(volet1),
            'classe diagramme': schemas_sans_diagramme(volet1),
            'feuille publique': feuille_incomplete(css1, nf),
            'socle graphique': socle_non_conforme(css1, nf) or [],
            'style en ligne': styles_en_ligne(volet1),
            'trajectoire depuis 2020': trajectoire_desaccordee(fiche_integrale, volet1),
            'gabarit public v3.2': _ecarts_v32,
        }
        for n, ok in controles:
            print(('  ok   ' if ok else '  ÉCHEC') + '  ' + n)
            if not ok:
                for _cle, _lignes in _detail.items():
                    if _cle in n:
                        for _l in _lignes:
                            print('           · ' + _l)
        if echecs:
            sys.exit('%d contrôle(s) en échec — fichier non écrit.' % len(echecs))
        open(a.sortie, 'w', encoding='utf-8').write(final)
        print('écrit : %s (%d octets, dont %d de dossier analytique inerte)' % (a.sortie, len(final), len(fiche)))
        return
    doc.append('<style>%s</style>' % css1)
    doc.append('<div id="%s">' % nf)
    doc.append(volet1)
    doc.append('</div>')
    doc.append('<style>%s\n%s</style>' % (masque, css_src))   # ceinture 2 en tête
    doc.append('<div id="%s" hidden style="display:none">' % src)  # ceinture 1
    doc.append(fiche)
    doc.append('</div>')
    doc.append(GARDE % {'page': page, 'src': src, 'nf': nf})      # ceinture 4
    doc.append('</div>')
    final = '\n'.join(doc)

    # ---------------------------------------------------------------- contrôles
    controles = [
        ('volet 1 placé avant le volet 2', final.index('id="%s"' % nf) < final.index('id="%s"' % src)),
        ('ceinture 1 : attribut hidden + display inline', 'id="%s" hidden style="display:none"' % src in final),
        ('ceinture 2 : masque en tête de la feuille du volet 2', ('<style>' + masque) in final),
        ('ceinture 3 : masque dans la feuille du volet 1', ('#%s %s' % (page, masque)) in final),
        ('ceinture 4 : garde JS présente', 'MutationObserver' in final),
        ('zéro sélecteur nu dans le CSS rescopé', not restants),
        ('la fiche embarquée est intacte' if a.volet2 == 'complet' else 'le balisage de la fiche est intact',
         (d['html'] in final) if a.volet2 == 'complet' else (fiche in final and '<script' not in fiche)),
        ('les identifiants de rupture survivent',
         re.findall(r'data-rupture="[^"]+"', d['html']) == re.findall(r'data-rupture="[^"]+"', fiche)),
        ('aucune mention de la fiche source dans le volet 1',
         not re.search(r'fiche (détaillée|source|complète)|cette page est dérivée', volet1, re.I)),
    ]
    echecs = [n for n, ok in controles if not ok]
    for n, ok in controles:
        print(('  ok   ' if ok else '  ÉCHEC') + '  ' + n)
    if echecs:
        sys.exit('%d contrôle(s) en échec — fichier non écrit.' % len(echecs))

    open(a.sortie, 'w', encoding='utf-8').write(final)
    print('écrit : %s (%d octets, dont %d de volet 2 en mode %s)' % (a.sortie, len(final), len(fiche)+len(css_src), a.volet2))


if __name__ == '__main__':
    main()
