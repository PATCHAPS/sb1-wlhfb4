"""Gabarit public « Grille SAPERE v3.2 » : point d'entrée unique (fiche de référence : Corée du Sud, 30/11/2026).

Deux fonctions, à appeler depuis le build_public du pays, juste avant la dérivation :

    from gabarit_v32 import appliquer, controler
    public = appliquer(public,
        chapeau=[('III', 'Titre carte 1'), ('V', 'Titre carte 2')],         # deux cartes du chapeau
        idees=['puce', 'goutte', 'personnes', 'balance', 'bouclier', 'reseau'],  # pictos des six idées
        histoire=('Titre du repère historique', 'Texte, passé seulement.'),
        note_services='<strong>Périmètre des services commerciaux.</strong> …')
    erreurs = controler(public, css)   # liste vide = conforme ; derive-public l'appelle aussi

Ordre appliqué (ne pas le changer) : retrait du schéma « Mécanisme », chapeau en cartes, repères en
cartes avec note de périmètre, six idées en cartes, trajectoire et repère historique, sommaire (avec
France si l'encadré existe), habillage ivoire (fond ivoire de l'introduction, verdict sur fond vert
profond), verrous en étapes, bascules en cartes. Chaque étape déjà faite est sautée (idempotent).

CLI de contrôle : python3 gabarit_v32.py PUBLIC.html  → « conforme » ou la liste des écarts, code 1.
"""
import re
import sys

from chapeau_nav import (chapeau_cartes, menu, reperes_cartes, six_idees_cartes, trajectoire_cartes,
                         ivoire, verrous_etapes, bascules_cartes)

def retirer_section(public, label):
    """Supprime une section entière repérée par son étiquette (ex. « Mécanisme »)."""
    return re.sub(r'<section class="section"[^>]*>(?:(?!<section).)*?<div class="section-label">' + re.escape(label)
                  + r'</div>.*?</section>', '', public, flags=re.S)


def appliquer(public, chapeau, idees, histoire, note_services=None):
    public = retirer_section(public, 'Mécanisme')
    if 'class="nav"' not in public:  # le chapeau en cartes précède toujours la pose du sommaire
        public = chapeau_cartes(public, chapeau)
    if 'kpi-head' not in public:
        public = reperes_cartes(public, note_services)
    if 'class="idees' not in public:
        public = six_idees_cartes(public, idees)
    if 'Repère historique' not in public.split('id="essentiel"')[0]:
        public = trajectoire_cartes(public, histoire)
    if 'class="nav"' not in public:
        public = menu(public)
    if 'id="france"' in public and '<a href="#france">' not in public:
        public = public.replace('<a href="#emprises">Emprises</a>', '<a href="#emprises">Emprises</a><a href="#france">France</a>', 1)
    if 'sheet ivoire' not in public:
        public = ivoire(public)
    if 'verrou-etapes' not in public:
        public = verrous_etapes(public)
    if 'scenarios-duo' not in public:
        public = bascules_cartes(public)
    return public


def _section(public, label):
    m = re.search(r'<div class="section-label">' + re.escape(label) + r'</div>(.*?)</section>', public, re.S)
    return m.group(1) if m else ''


def controler(public, css=None):
    """Écarts au gabarit v3.2. `public` : volet 1 ou page PUBLIC entière ; `css` : feuille du volet 1."""
    v = public.split('<template')[0]
    e = []
    def exiger(cond, msg):
        if not cond:
            e.append(msg)
    exiger('>Mécanisme<' not in v, 'le schéma « Mécanisme » est présent (supprimé depuis la v3.2)')
    exiger('Position française' not in v, 'l’ancien encart « Position française » est présent')
    exiger(re.search(r'<article class="sheet ivoire', v), 'habillage ivoire absent : pas de fond ivoire à l’introduction ni de verdict sur fond vert (appeler ivoire())')
    exiger('class="hero-titre"' in v, 'bandeau titre ivoire (.hero-titre) absent')
    exiger('id="verdict"' in v, 'section Verdict sans ancre #verdict : le fond vert profond ne s’applique pas')
    n_kpi = len(re.findall(r'<div class="kpi[ "]', v))
    exiger(n_kpi == 10, 'repères : %d vignettes au lieu de 10 (PIB ×2, marchandises ×2, services ×2, quatre situations)' % n_kpi)
    exiger('Exportations de services commerciaux' in v and 'Importations de services commerciaux' in v, 'vignettes de services commerciaux absentes')
    exiger(v.count('class="kpi-verdict') >= 4, 'pastilles qualificatives des quatre vignettes de situation absentes')
    exiger('class="kpi-note"' in v, 'note de périmètre des services (kpi-note) absente')
    exiger('kpi-head' in v, 'repères non passés en cartes (reperes_cartes)')
    exiger('class="idees' in v, 'six idées non passées en cartes')
    exiger('class="nav"' in v and '<a href="#tendances">' in v and '<a href="#france">' in v, 'sommaire incomplet (Tendances et France attendus)')
    exiger('class="fr-bloc" id="france"' in v, 'encadré « La France et [le pays] » absent')
    exiger('emp-autres' in v, 'carte « Autres dépendances » absente des emprises')
    exiger('verrou-etapes' in v, 'verrous non passés en étapes numérotées')
    exiger('scenarios-duo' in v and 'alerte-ligne' in v, 'bascules non passées en deux scénarios et une ligne d’alerte')
    com = _section(v, 'Commerce')
    exiger(not re.search(r'France à l’(export|import)|La France et ', com), 'la France apparaît dans le commerce (un seul endroit : l’encadré)')
    exiger('La règle commune de la dette' in _section(v, 'Méthode'), 'méthode sans « La règle commune de la dette »')
    bar = re.search(r'class="series-bar">([^<]*)', v)
    if bar:
        d = re.findall(r'(\d{1,2}|1er) (\w+) (\d{4})', bar.group(1))
        exiger(not (len(d) == 2 and d[0] == d[1]), 'bandeau : date de révision identique à la date d’arrêt (une seule date)')
    exiger('Grille SAPERE v3.2' in v, 'signature « Grille SAPERE v3.2 » absente')
    if css is not None:
        exiger(re.search(r'\.ivoire #verdict\{background:var\(--vert-profond\)', css), 'feuille sans le fond vert du verdict : socle-ff.css antérieur au 30/11/2026')
        exiger(re.search(r'\.ivoire \.hero-titre\{background:var\(--ivoire\)', css), 'feuille sans le fond ivoire de l’introduction : socle-ff.css antérieur au 30/11/2026')
    return e


if __name__ == '__main__':
    page = open(sys.argv[1], encoding='utf-8').read()
    css = '\n'.join(re.findall(r'<style[^>]*>(.*?)</style>', page.split('<template')[0], re.S))
    r = controler(page, css)
    for x in r:
        print('ÉCART', x)
    print('gabarit v3.2 :', 'conforme' if not r else '%d écart(s)' % len(r))
    sys.exit(1 if r else 0)
