#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Registre des sources cliquables de la série « Les Forces et les Failles ».

Chaque URL a été vérifiée par requête HTTP le 13 septembre 2026 et porte son
code de réponse : 200 = page servie ; 403 = filtre anti-robot du site (FMI,
GAFI, CNUCED, OCP), page publique normale dans un navigateur, URL canonique
conservée. Les adresses injoignables ne sont pas posées en lien : un lien mort
dans une fiche publiée coûte plus cher qu'une source citée en toutes lettres.
"""

# sources communes aux 54 fiches
COMMUN = {
    'gii':          ('https://www.wipo.int/global_innovation_index/fr/', 200),
    'sipri-armes':  ('https://www.sipri.org/databases/armstransfers', 200),
    'sipri-depenses': ('https://www.sipri.org/databases/milex', 200),
    'idh':          ('https://hdr.undp.org/data-center/specific-country-data', 200),
    'csnu':         ('https://www.un.org/securitycouncil/fr/content/'
                     'resolutions-adopted-security-council-2025', 200),
    'minurso':      ('https://minurso.unmissions.org/', 200),
    'usgs':         ('https://www.usgs.gov/centers/national-minerals-information-center/'
                     'phosphate-rock-statistics-and-information', 200),
    'gafi':         ('https://www.fatf-gafi.org/', 403),
    'cci':          ('https://www.trademap.org/', 200),
    'firepower':    ('https://www.globalfirepower.com/', 200),
}

# sources propres à chaque pays
PAYS = {
    'mar': {
        'rsf':      ('https://rsf.org/fr/pays/maroc-sahara-occidental', 200),
        'cpi':      ('https://www.transparency.org/en/countries/morocco', 200),
        'gini':     ('https://data.worldbank.org/indicator/SI.POV.GINI?locations=MA', 200),
        'fmi':      ('https://www.imf.org/fr/countries/mar', 403),
        'stat':     ('https://www.hcp.ma/', 200),
        'change':   ('https://www.oc.gov.ma/', 200),
        'banque':   ('https://www.bkam.ma/', 200),
        'ocp':      ('https://www.ocpgroup.ma/', 403),
    },
    'dza': {
        'rsf':      ('https://rsf.org/fr/pays/algerie', 200),
        'cpi':      ('https://www.transparency.org/en/countries/algeria', 200),
        'gini':     ('https://data.worldbank.org/indicator/SI.POV.GINI?locations=DZ', 200),
        'fmi':      ('https://www.imf.org/fr/countries/dza', 403),
        'tresor':   ('https://www.tresor.economie.gouv.fr/Pays/DZ', 200),
        'freedom':  ('https://freedomhouse.org/country/algeria', 200),
        'sonatrach': ('https://www.sonatrach.com/', 200),
        # 'stat' : www.ons.dz ne répond plus depuis cette machine (échec DNS en
        # moins d'une seconde, alors que mf.gov.dz et aps.dz répondent). Tant
        # que ce n'est pas vérifié depuis un autre réseau, l'Office national des
        # statistiques est cité sans lien.
    },
    'tun': {
        'rsf':      ('https://rsf.org/fr/pays/tunisie', 200),
        'cpi':      ('https://www.transparency.org/en/countries/tunisia', 200),
        'gini':     ('https://data.worldbank.org/indicator/SI.POV.GINI?locations=TN', 200),
        'fmi':      ('https://www.imf.org/fr/Countries/TUN', 403),
        'stat':     ('https://www.ins.tn/', 200),
        'banque':   ('https://www.bct.gov.tn/', 200),
        'bmondiale': ('https://www.banquemondiale.org/fr/country/tunisia', 200),
        'tresor':   ('https://www.tresor.economie.gouv.fr/Pays/TN/indicateurs-et-conjoncture', 200),
        'invest':   ('https://investintunisia.tn/', 200),
    },
}

# Le volet public est injecté dans une page dont on ne maîtrise pas la feuille
# de style : le style du lien est posé en ligne, pour qu'aucune règle de l'hôte
# ne puisse l'effacer. C'est la solution déjà retenue sur la fiche tunisienne.
STYLE = 'color:#8B1A1A!important;text-decoration:underline'


def url(iso, cle):
    d = dict(COMMUN)
    d.update(PAYS.get(iso, {}))
    if cle not in d:
        raise KeyError('%s : source « %s » non déclarée' % (iso, cle))
    return d[cle][0]


def lien(iso, cle, texte):
    """Lien stylé en ligne, pour le volet public."""
    return ('<a href="%s" target="_blank" rel="noopener" style="%s">%s</a>'
            % (url(iso, cle), STYLE, texte))


def lien_nu(iso, cle, texte):
    """Lien nu, pour le volet MASTER qui porte sa propre feuille."""
    return '<a href="%s" target="_blank" rel="noopener">%s</a>' % (url(iso, cle), texte)


if __name__ == '__main__':
    for iso in sorted(PAYS):
        print('##', iso)
        d = dict(COMMUN)
        d.update(PAYS.get(iso, {}))
        for c in sorted(d):
            print('   %-16s %3d  %s' % (c, d[c][1], d[c][0]))
