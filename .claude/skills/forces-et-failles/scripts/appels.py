"""Deux composants de la page publique, validés par l’auteur le 27 septembre 2026 (révision 2026-09-27-n).

1. chaine_html(note, observe, regle, jugement, sources='') : la justification d’un pilier en trois
   blocs, « Ce qu’on observe » (faits datés et sourcés), « Ce que dit la règle » (la bande de la grille
   que ces faits ouvrent) et « Le jugement SAPERE » (le dixième retenu, assumé comme appréciation).
   Titre « Pourquoi X,Y ? », que la dérivation rapproche de la note du pilier.

2. appels_html(public, prefixe, section, footer) : remplace chaque <span class="cite">…</span> du volet
   public par un appel numéroté en exposant (<sup class="ref">), numéroté dans l’ordre d’apparition,
   les suites regroupées (« 41-51 »), et insère avant le pied de page une section « Sources » unique,
   numérotée. Le MASTER garde ses citations en ligne : PUBLIC raconte, MASTER démontre.
   À appeler sur la chaîne publique AVANT acronymes() : les sigles ne doivent pas encore couper les liens.
"""
import re


def chaine_html(note, observe, regle, jugement, sources=''):
    step = lambda cls, lab, txt: ('<div class="chain-step %s"><span class="chain-lab">%s</span><p>%s</p></div>'
                                  % (cls, lab, txt))
    return ('<div class="chain"><div class="chain-titre">Pourquoi %s ?</div>' % note
            + step('obs', 'Ce qu’on observe', observe + sources)
            + step('regle', 'Ce que dit la règle', regle)
            + step('jug', 'Le jugement SAPERE', jugement) + '</div>')


def appels_html(public, prefixe, section, footer, titre='Les références, dans l’ordre du texte'):
    ordre, index = [], {}

    def appel(m):
        nums = []
        for url, texte in re.findall(r'<a href="([^"]*)"[^>]*>(.*?)</a>', m.group(1), re.S):
            # Une même source citée sous deux graphies (entités HTML) garde un seul numéro.
            cle = url.replace('&amp;', '&')
            if cle not in index:
                ordre.append((url, texte))
                index[cle] = len(ordre)
            nums.append(index[cle])
        suites = []
        for n in sorted(set(nums)):
            if suites and n == suites[-1][1] + 1:
                suites[-1][1] = n
            else:
                suites.append([n, n])
        liens = ['<a href="#%s-src-%d">%s</a>' % (prefixe, a, str(a) if a == b else '%d-%d' % (a, b)) for a, b in suites]
        return '<sup class="ref">' + ','.join(liens) + '</sup>' if liens else ''

    public = re.sub(r' ?<span class="cite">(.*?)</span>', appel, public, flags=re.S)
    liste = ''.join('<li id="%s-src-%d"><a href="%s" target="_blank" rel="noopener">%s</a></li>'
                    % (prefixe, i + 1, url, texte) for i, (url, texte) in enumerate(ordre))
    bloc = section('Sources', titre, '<ol class="src-list">' + liste + '</ol>')
    if public.count(footer) != 1:
        raise ValueError('pied de page introuvable ou multiple dans le volet public')
    return public.replace(footer, bloc + footer), ordre
