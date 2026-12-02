"""Contrôle SAPERE : tout nombre de mille ou plus porte la virgule de séparation des milliers.
Contrôle aussi les milliers séparés par une espace (« 300 000 »).
Exclus : années (1800-2100 hors unité de quantité), numéros de sources, identifiants techniques, URL.
Usage : python3 controle_milliers.py fichier.html [...] ; code de sortie 1 si un cas est trouvé."""
import re, sys
from bs4 import BeautifulSoup
UNITES = r'\s*(km|kilom|tonnes|milliards|millions|milliers|barils|naissances|MW|GW|salari|filiales|entreprises|sociétés|personnes|habitants|morts|wons|dollars|euros|yens|soldats|navires|EVP)'
def cas(texte):
    out = []
    for m in re.finditer(r'(?<![\d,.\w/:#=-])(\d{4,})(?![\d,\w])', texte):
        x = m.group(1); apres = texte[m.end():m.end()+14]
        annee = 1800 <= int(x) <= 2100 and not re.match(UNITES, apres)
        if not annee:
            out.append(texte[max(0, m.start()-40):m.end()+20].replace('\n', ' '))
    # milliers séparés par une espace (ordinaire, insécable ou fine) : « 300 000 » doit s'écrire « 300,000 »
    for m in re.finditer(r'(?<![\d,.\w/:#=-])(\d{1,4})((?:[ \u00a0\u202f]\d{3})+)(?![\d,\w])', texte):
        if len(m.group(1)) == 4:  # « en 2025 500 » : une année suivie d'un autre nombre
            continue
        out.append(texte[max(0, m.start()-40):m.end()+20].replace('\n', ' '))
    return out
def texte_html(chemin):
    s = BeautifulSoup(open(chemin, encoding='utf-8').read(), 'html.parser')
    for t in s(['template', 'script', 'style', 'svg']): t.decompose()
    for a in s.find_all('a', href=True): a['href'] = ''
    return s.get_text(' ')
def controle(chemins):
    tous = []
    for c in chemins:
        t = texte_html(c) if c.endswith('.html') else re.sub(r'\]\([^)]*\)', ']()', open(c, encoding='utf-8').read())
        tous += [(c, x) for x in cas(t)]
    return tous
if __name__ == '__main__':
    r = controle(sys.argv[1:])
    for c, x in r: print(c, '·', repr(x))
    print('séparateur des milliers :', 'conforme' if not r else f'{len(r)} cas')
    sys.exit(1 if r else 0)
