import re
"""Dérive l’export Elementor du MASTER arrêté au 30 novembre 2026, sans renotation."""
from pathlib import Path
from copy import deepcopy
import sys,json,re,subprocess,os,importlib.util

S=Path('/home/user/skill-ff');sys.path.insert(0,str(S/'scripts'))
from bs4 import BeautifulSoup as BS
from feuille import feuille,accent_du_score
from appels import chaine_html,appels_html
R=Path(__file__).resolve().parent;T=R.parent
source=T/'SAPERE_KOR_Master_2026-11-30.html'
master=BS(source.read_text(),'html.parser');article=master.select_one('article')
props=json.loads((T/'propositions-et-calculs.json').read_text());registry=json.loads((T/'sources/registre-sources.json').read_text());refs={s['id']:s for s in registry}
sections=article.select(':scope > section')[1:];assert len(sections)==14
thesis=master.select_one('.thesis').get_text()
_arret='30 novembre 2026';_revision='30 novembre 2026'
dates='Données arrêtées au '+_arret+('' if _revision==_arret else ', révisé le '+_revision)
rule='Règle commune aux fiches de la série : la note du pilier IX est la moyenne arithmétique des cinq sous-indicateurs, plafonnée à 2,5 dès que deux d’entre eux au moins sont à 2 ou moins.'
# Adaptation éditoriale du dossier source : mêmes données, dates distinctes et littéral canonique.
for textnode in list(article.find_all(string=lambda t:t and 'aucun PUBLIC' in t)):
 textnode.replace_with(str(textnode).replace('aucun PUBLIC','page publique'))
article.select_one('.series-bar').clear();article.select_one('.series-bar').append('SAPERE · Les Forces et les Failles · '+dates)
sub=master.new_tag('div',attrs={'class':'sub sub-thesis'});sub.string=thesis;article.select_one('.hero').append(sub)
for a in article.select('a[href="#10-methodologie-et-legende"]'):a.string='Méthode et légende'
for a in list(article.select('a[download], a[href="propositions-et-calculs.json"], a[href="controles/rapport-controle.md"], a[href="relectures/rapport-revue-briques.md"]')):a.unwrap()
method=article.select_one('[id="10-methodologie-et-legende"]').parent.parent
pad=master.new_tag('p');pad.string=rule+' Pilier IX : A fiscal = 4 ; B exports = 4 ; C sécurité = 3 ; D réserves = 4 ; E décision = 3. Note du pilier IX = 3,6/5. Aucune cote n’est à 2 ou moins : le plafond ne s’applique pas.';method.insert(1,pad)
script=article.find('script');m=re.search(r'const DATA=(\{.*?\});const root',script.string,re.S);data=json.loads(m[1])
for p in props['pillars']:
 d=data[p['pillar']];d['t']=d['t'].split('. ',1)[1];d['p']=p['weight'];d['r']='';d['h']='';d['w']=''
script.string=re.sub(r'const face=.*?const DATA=', 'var DATA = ',script.string,count=1,flags=re.S)
script.string=re.sub(r'var DATA = \{.*?\};const root',lambda m:'var DATA = '+json.dumps(data,ensure_ascii=False)+';const root',script.string,count=1,flags=re.S)
# Relative evidence links resolve from the export subdirectory.
for a in article.select('a[href]'):
 h=a['href']
 if not h.startswith(('#','http')):a['href']='../'+h
masterfile=R/'Claude-Sapere_KOR_Master_2026-11-30.html';masterfile.write_text(str(master))
(R/'kor-fiche.json').write_text(json.dumps({'id':'sapere-kor','html':str(article),'css':master.style.string},ensure_ascii=False,indent=2))
# Citation conversion precedes the shared numbered-source component.
def clean(html):
 d=BS(str(html),'html.parser')
 for a in list(d.select('a[href^="#s"]')):
  key=a['href'][1:].upper()
  if key not in refs:continue
  src=refs[key];a.string=src['title']
  if src['links']:a['href']=src['links'][0]['url']
  else:a.name='em';del a['href']
  span=d.new_tag('span',attrs={'class':'cite'});a.wrap(span)
 for ab in d.select('.sapere-abbr'):ab.unwrap()
 for tag in d.select('[id]'):
  if not tag.find_parent('svg') and tag.name!='svg':del tag['id']
 return str(d).replace('[<span class="cite">','<span class="cite">').replace('</span>]','</span>')
def inner(sec):
 d=deepcopy(sec);d.select_one('.section-head').decompose();return clean(d.decode_contents())
def section(label,title,body):return '<section class="section"><div class="section-head"><div><div class="section-label">'+label+'</div><h2>'+title+'</h2></div></div>'+body+'</section>'
css=feuille('sapere-kor-nf',accent=accent_du_score('3.7'),volet='public');(R/'kor-public.css').write_text(css)
parts=['<article class="sheet"><div class="series-bar">SAPERE · Les Forces et les Failles · '+dates+'</div><header class="hero"><div class="kicker">Asie de l’Est · Corée du Sud</div><div class="country-line"><span class="flag">🇰🇷</span><h1>Corée du Sud</h1></div><p class="thesis">'+thesis+'</p><div class="sapere-stamp"><span class="stamp-key">Robustesse</span><strong class="stamp-score">3,7<span class="stamp-den">/5</span></strong><span class="status n2">Résilient sous contrainte</span><span class="stamp-traj"><span class="stamp-traj-lab">Trajectoire depuis 2020, <span class="abbr" data-tip="Solde des piliers qui progressent et qui reculent depuis 2020, pondérés comme dans le score, sur une échelle de −100 à +100. Il indique une direction, pas l’ampleur des changements." tabindex="0">sur une échelle de −100 à +100</span> :</span><strong class="stamp-traj-num">−9</strong><span class="status traj-status traj-stable">Stable</span></span><span class="stamp-key">Évaluation éditoriale documentée, non mesure statistique</span></div><p class="lede">Cinquante et un millions d’habitants, des usines qui vendent au monde entier leurs puces, leurs voitures et leurs navires, et pourtant de moins en moins d’enfants. En 2025, la Corée du Sud ne compte que 0,80 enfant par femme ; les 65 ans et plus forment déjà un habitant sur cinq. Le rebond des naissances, réel depuis 2024, ne comble pas ce vide. [S01, S06, S47]</p><p class="lede">Le pays consacre 4,9 % de son PIB à la recherche, se classe quatrième au monde pour l’innovation ; au 20 novembre 2026, ses exportations de marchandises dépassent déjà mille milliards de dollars depuis janvier, contre 709 milliards pour toute l’année 2025. Mais son énergie vient presque entièrement de l’extérieur : au début de 2026, environ 70 % du brut importé venait du Moyen-Orient. La fermeture de fait du détroit d’Ormuz a obligé Séoul à puiser dans ses réserves et à chercher du pétrole jusqu’au Congo ; le pays a payé plus cher, sans rationner. [S01, S42, S48, S57, S59]</p></header>']
parts.append('<div class="verdict-grid">'+''.join('<div class="verdict '+c+'"><div class="eyebrow">'+a+'</div><strong>'+b+'</strong><p>'+t+'</p></div>' for c,a,b,t in [('trajectory','Trajectoire','Une industrie qui monte, une relève et une sécurité qui reculent','Depuis 2020, la haute technologie gagne du terrain dans les exportations, mais la fécondité reste sous un enfant par femme et la menace du Nord se durcit : au total, le solde est stable.')])+'</div>')
parts.append(section('Repère historique','De la division à la puissance industrielle','<p>Sous domination japonaise de 1910 à 1945, la Corée est partagée à la fin de la Seconde Guerre mondiale en deux zones d’occupation, soviétique au nord du 38<sup>e</sup> parallèle, américaine au sud. Deux États naissent en 1948. La guerre de 1950-1953 s’achève sur un armistice, sans traité de paix ; un traité de défense mutuelle lie Séoul à Washington dès 1953.</p><p>Partie d’une économie dévastée, la Corée du Sud s’industrialise à marche forcée à partir des années 1960, puis passe à la démocratie à la fin des années 1980.</p>'))
parts.append(section('L’essentiel','Six idées pour comprendre la Corée du Sud','<div class="verdict-grid">'+''.join('<div class="verdict"><div class="eyebrow">'+a+'</div><strong>'+b+'</strong><p>'+t+'</p></div>' for a,b,t in [('01', 'Une industrie au cœur des chaînes mondiales', 'Puces, voitures et navires font sa force, et la rendent sensible au cycle mondial : un retournement du marché des puces toucherait d’un coup exportations, investissement et recettes publiques.'), ('02', 'Une dépendance qui passe par la mer', 'Pouvoir payer ne suffit pas : sans interconnexion électrique avec ses voisins ni gazoduc international, le pays dépend des livraisons maritimes pour son pétrole et son gaz.'), ('03', 'Des naissances qui manqueront longtemps', 'Même un rebond durable de la fécondité ne donnerait pas de nouveaux actifs, contribuables ou soldats avant une vingtaine d’années.'), ('04', 'Une démocratie éprouvée', 'Les institutions ont résisté à une tentative de rupture constitutionnelle, en décembre 2024.'), ('05', 'Une péninsule toujours divisée', 'La menace du Nord et la protection américaine structurent les choix stratégiques.'), ('06', 'Une puissance concentrée', 'Quelques grands groupes industriels et une région capitale dominante rassemblent une part considérable des capacités nationales.')])+'</div>'))
kpis=deepcopy(sections[0].select_one('.kpis'))
for label,value,txt in [('Réserves de change','6,5 mois','Trois mois d’importations sont le repère traditionnel de prudence cité par le FMI. La Corée en couvre 6,5 en 2025, contre 9,4 en 2020. Ce sont des moyens de payer ses achats à l’étranger, pas des stocks : ils n’assurent pas l’arrivée des pétroliers. [S01, S81]<span class="kpi-sub">Fin octobre 2026 : 443 milliards de dollars ; 10<sup>e</sup> réserve mondiale en juin, dernier rang publié par la Banque de Corée. [S44, S82]</span>'),('Recherche et développement','4,9 % du PIB','<svg class="kpi-barres" viewBox="0 0 220 54" role="img" aria-label="Corée 4,9 % ; Japon 3,4 % ; France 2,2 %"><text class="kb-lab" x="0" y="12">Corée</text><rect class="kb-kor" x="62" y="3" width="120.0" height="11" rx="2"/><text class="kb-val" x="187.0" y="12">4,9 %</text><text class="kb-lab" x="0" y="30">Japon</text><rect class="kb-autre" x="62" y="21" width="83.3" height="11" rx="2"/><text class="kb-val" x="150.3" y="30">3,4 %</text><text class="kb-lab" x="0" y="48">France</text><rect class="kb-autre" x="62" y="39" width="53.9" height="11" rx="2"/><text class="kb-val" x="120.9" y="48">2,2 %</text></svg>Près de 5 dollars sur 100 de richesse produite vont à la recherche en 2023, plus du double de l’effort français. Entreprises, universités et laboratoires publics comptent tous : ce n’est pas le seul budget de l’État. [S01, S83, S85]'),('Dépendance énergétique','84,6 %','<svg class="kpi-barres" viewBox="0 0 220 54" role="img" aria-label="Japon 87,3 % ; Corée 84,6 % ; France 47,1 %"><text class="kb-lab" x="0" y="12">Japon</text><rect class="kb-autre" x="62" y="3" width="120.0" height="11" rx="2"/><text class="kb-val" x="187.0" y="12">87,3 %</text><text class="kb-lab" x="0" y="30">Corée</text><rect class="kb-kor" x="62" y="21" width="116.3" height="11" rx="2"/><text class="kb-val" x="183.3" y="30">84,6 %</text><text class="kb-lab" x="0" y="48">France</text><rect class="kb-autre" x="62" y="39" width="64.7" height="11" rx="2"/><text class="kb-val" x="131.7" y="48">47,1 %</text></svg>Importations nettes : sur 100 unités d’énergie utilisées en 2023, près de 85 viennent de l’étranger. Sans interconnexion électrique avec ses voisins, le pays ne peut pas importer leur électricité en cas de difficulté. [S01, S07, S84]'),('Fécondité','0,80','<svg class="kpi-barres" viewBox="0 0 220 72" role="img" aria-label="Seuil 2,1 ; France 1,56 ; Japon 1,14 ; Corée 0,80"><text class="kb-lab" x="0" y="12">Seuil</text><rect class="kb-seuil" x="62" y="3" width="120.0" height="11" rx="2"/><text class="kb-val" x="187.0" y="12">2,1</text><text class="kb-lab" x="0" y="30">France</text><rect class="kb-autre" x="62" y="21" width="89.1" height="11" rx="2"/><text class="kb-val" x="156.1" y="30">1,56</text><text class="kb-lab" x="0" y="48">Japon</text><rect class="kb-autre" x="62" y="39" width="65.1" height="11" rx="2"/><text class="kb-val" x="132.1" y="48">1,14</text><text class="kb-lab" x="0" y="66">Corée</text><rect class="kb-kor" x="62" y="57" width="45.7" height="11" rx="2"/><text class="kb-val" x="112.7" y="66">0,80</text></svg>Enfant par femme en 2025, chiffres nationaux de la même année. Il en faut 2,1 pour que chaque génération remplace la précédente. Même un rebond durable ne donnerait pas d’actifs supplémentaires avant une vingtaine d’années. [S06, S86, S87]')]:
 node=BS('<div class="kpi"><div class="kpi-label">'+label+'</div><div class="kpi-value">'+value+'</div><div class="kpi-text">'+txt+'</div></div>','html.parser');kpis.append(node)
diagram='<div class="mapwrap diagramme"><svg viewBox="0 0 820 220" width="820" height="220" role="img" aria-label="Des intrants étrangers à la production coréenne puis aux marchés extérieurs"><defs><marker id="kor-flux-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L10 5 L0 10 Z" fill="currentColor"/></marker></defs><g fill="none" stroke="currentColor" stroke-width="1.3"><rect x="10" y="35" width="238" height="140" rx="8"/><rect x="292" y="35" width="236" height="140" rx="8"/><rect x="572" y="35" width="238" height="140" rx="8"/><path d="M250 105 H288" marker-end="url(#kor-flux-arrow)"/><path d="M530 105 H568" marker-end="url(#kor-flux-arrow)"/></g><g fill="currentColor" text-anchor="middle" font-size="15"><text x="129" y="68" font-weight="800">Intrants étrangers</text><text x="129" y="98">Énergie importée</text><text x="129" y="125" font-weight="800">84,6 %</text><text x="129" y="150">Série internationale, 2023</text><text x="410" y="68" font-weight="800">Production en Corée</text><text x="410" y="100">Puces et électronique</text><text x="410" y="127">Voitures et navires</text><text x="410" y="154">Acier et raffinage</text><text x="691" y="68" font-weight="800">Marchés extérieurs</text><text x="691" y="100">Chine : 18,4 %</text><text x="691" y="127">États-Unis : 17,3 %</text><text x="691" y="154">Des exportations 2025</text></g></svg></div><p class="mapcap">L’énergie importée alimente les usines, qui vendent à l’étranger. Le premier chiffre mesure une dépendance, les deux autres la part de chaque client. [S01, S04]</p>'
# schéma Mécanisme retiré à la demande de l’auteur (30/11/2026)
#parts.append(section('Mécanisme','L’usine tourne avec un combustible venu d’ailleurs',diagram))
parts.append(section('Repères','Dix chiffres pour lire le modèle',clean(kpis)))
_tend=re.sub(r'<tr>\s*<td>Fécondité</td>.*?</tr>','',inner(sections[3]),count=1,flags=re.S)
_tend=_tend.replace(' L’industrie se renforce pendant que la relève démographique s’amincit : c’est le paradoxe central du pays.','')
assert 'Fécondité</td>' not in _tend
parts.append(section('Tendances','Quatre comparaisons depuis 2020',_tend+'<div class="mapwrap diagramme"><svg viewBox="0 0 820 250" width="820" height="250" role="img" aria-label="Fécondité en Corée du Sud comparée au seuil de renouvellement des générations"><g font-family="inherit" font-size="13" fill="currentColor"><text x="0" y="18" font-weight="700" font-size="14">Le rebond des naissances ne suffit pas encore</text><text x="0" y="38" fill="#55524C" font-size="12">Nombre moyen d’enfants par femme</text><text x="0" y="74">Renouvellement</text><rect x="150" y="58" width="560" height="22" rx="3" fill="#B9B4AA"/><text x="718" y="74" font-weight="700">2,10</text><text x="0" y="108">2020</text><rect x="150" y="92" width="224" height="22" rx="3" fill="#4D7A85"/><text x="382" y="108" font-weight="700">0,84</text><text x="0" y="142">2023</text><rect x="150" y="126" width="192" height="22" rx="3" fill="#4D7A85"/><text x="350" y="142" font-weight="700">0,72</text><text x="0" y="176">2025</text><rect x="150" y="160" width="213" height="22" rx="3" fill="#4D7A85"/><text x="371" y="176" font-weight="700">0,80</text><text x="0" y="210">3e trimestre 2026</text><rect x="150" y="194" width="240" height="22" rx="3" fill="#7FA3AC"/><text x="398" y="210" font-weight="700">0,90</text></g></svg></div><p>Le dernier chiffre est trimestriel, les précédents sont annuels. Dans le même temps, la part des 65 ans et plus passe de 15,8 % de la population en 2020 à 20,3 % en 2025. [S01, S06, S47]</p>'))
# Two distinct ideas on each side of every pillar, all grounded in the source.
holds=[
['Les réserves de change atteignent 443 milliards de dollars fin octobre 2026.','La dette des administrations publiques reste modérée : 49,8 % du PIB en 2024.'],
['La fabrication pèse 26,6 % du PIB en 2024, contre 25,7 % en 2020.','La haute technologie représente 36,3 % des exportations industrielles en 2024.'],
['L’espérance de vie atteint 83,6 ans en 2024.','Les naissances augmentent de 14,3 % sur les neuf premiers mois de 2026.'],
['La déclaration de Séoul de 2024 réunit plusieurs gouvernements autour de la sécurité de l’intelligence artificielle.','La chaîne internationale Arirang annonce une diffusion dans 134 pays. [S13]'],
['Les coupures d’électricité ne durent que 9,3 minutes par client en 2025.','Le nucléaire fournit environ 31 % de l’électricité.'],
['Le premier avion de combat KF-21 de série est livré en septembre 2026.','Le projet de budget 2027 prévoit une hausse de 8,2 % pour la défense.'],
['La Corée du Sud est 4e au classement mondial de l’innovation en 2025 et en 2026.','La recherche mobilise 4,9 % du PIB en 2023.'],
['La Cour constitutionnelle destitue en 2025 le président qui avait proclamé la loi martiale.','Freedom House attribue 83 points sur 100 en 2026.'],
['Le premier client ne pèse que 18,4 % des exportations en 2025 : la diversification réduit le risque de blocage par un marché unique.']]
risks=[
['La croissance tombe à 1,1 % en 2025, avant le rebond de 2026.','Le taux directeur remonte à 3,25 % en novembre 2026 : le financement renchérit pour des ménages très endettés. [S40]'],
['Les puces font près de la moitié des exportations au début de novembre 2026 : un retournement du marché toucherait tout le pays.','Les usines coréennes en Chine dépendent depuis 2025 de licences américaines pour leurs équipements.'],
['Avec 0,80 enfant par femme en 2025, la fécondité n’atteint pas 40 % du seuil de remplacement des générations.','Les 65 ans et plus forment 20,3 % de la population en 2025, contre 15,8 % en 2020.'],
['L’influence diplomatique mesurée par l’Institut Lowy ne progresse que de 0,8 point entre 2020 et 2025.'],
['84,6 % de l’énergie consommée est importée en 2023.','Environ 70 % du brut importé venait du Moyen-Orient au début de 2026, avant la fermeture de fait du détroit d’Ormuz.'],
['En temps de guerre, les forces affectées au commandement combiné passent sous la direction d’un général américain ; le transfert n’est pas fait.','La Corée du Nord tire une salve d’une dizaine de missiles le 29 octobre 2026.'],
['Les éléments retenus ne permettent pas de caractériser ici une fragilité supplémentaire.'],
['Une tentative de rupture constitutionnelle a eu lieu en décembre 2024.','Il a fallu 95 jours pour rétablir les 709 systèmes publics touchés par l’incendie de 2025. [S27]'],
['La dissuasion nucléaire et le commandement de guerre restent liés à l’allié américain.','L’accord de novembre 2025 lie l’accès au marché américain à un engagement d’investissement de 350 milliards de dollars aux États-Unis.']]
observations=[
"De 2023 à 2025, l’inflation n’atteint en moyenne que 2,7 % et les réserves couvrent 6,3 mois d’importations. La dette des administrations publiques vaut 49,8 % du PIB en 2024. La croissance, 1,1 % en 2025, rebondit en 2026 : +3,4 % sur un an au troisième trimestre. Les ménages, eux, sont très endettés : leur dette atteint 89,3 % du PIB au troisième trimestre 2025. [S01, S05, S41, S61]",
"La fabrication pèse 26,6 % du PIB en 2024 ; la haute technologie, 36,3 % des exportations industrielles. Les semi-conducteurs font 24,7 % des exportations en 2025, devant les voitures et les navires. Cette puissance repose sur de grands groupes industriels, dont les conglomérats familiaux appelés chaebols, comme Samsung, Hyundai, SK ou LG : ils mobilisent vite le capital, mais concentrent les décisions. [S01, S04, S64]",
"La fécondité tombe à 0,72 enfant par femme en 2023, puis remonte à 0,80 en 2025 et à 0,90 au troisième trimestre 2026. L’OCDE relève un taux de suicide supérieur à la moyenne de ses membres. [S01, S06, S30, S47]",
"En 2024, la Corée coorganise avec le Royaume-Uni la déclaration de Séoul sur la sécurité de l’intelligence artificielle. [S12]",
"84,6 % de l’énergie consommée est importée en 2023. Le charbon fournit environ un tiers de l’électricité, le nucléaire 31 %, les renouvelables 8,6 %. Le réseau n’est relié à aucun voisin. Pour mai à juillet 2026, les volumes annoncés fin mai ramènent la part du Moyen-Orient à 48,5 % du brut importé, contre 69,1 % un an plus tôt. [S01, S07, S50]",
"Les forces sont nombreuses et contrôlent tout le territoire. En temps de paix, elles sont sous commandement coréen ; en temps de guerre, les forces affectées au commandement combiné passent sous la direction d’un général américain. Séoul veut fixer d’ici décembre 2026 l’année du transfert. [S14, S52]",
"Recherche, brevets et entreprises exportatrices forment une chaîne complète. La recherche atteint 4,9 % du PIB en 2023 ; l’OMPI classe le pays 4e sur 139 en 2026, premier d’Asie. [S01, S48]",
"La justice a destitué, puis condamné en première instance, un président qui avait proclamé la loi martiale. Les élections locales de juin 2026 restent disputées : l’opposition garde Séoul avec 48,9 % des voix. [S15, S17, S54, S55]",
"Recettes nationales, débouchés dispersés et réserves préservent les choix. La dissuasion ultime et le commandement de guerre dépendent de l’allié. [S01, S04, S14]"
]
matrix='<details class="matrix-lite"><summary>Voir les neuf niveaux et trajectoires<span class="mx-chev">+</span></summary><div class="mx-grid mx"><div class="mx-head"><span>Niveau</span><span>Recul</span><span>Stable</span><span>Hausse</span></div>'
for cl,lab in [('n1','Solidement ancré'),('n2','Résilient sous contrainte'),('n3','Sous tension structurelle'),('n4','Fragile et dépendant')]:
 matrix+='<div class="mx-line '+cl+'"><div class="mx-lab">'+lab+'</div>'
 for tr in [-1,0,1]:
  matrix+='<div class="mx-cel" data-tendance="'+{-1:'Recul',0:'Stable',1:'Hausse'}[tr]+'">'+''.join('<span class="mx-chip '+cl+'"><span class="ar">'+{-1:'↘',0:'→',1:'↗'}[tr]+'</span>'+x['pillar']+' · '+data[x['pillar']]['t']+' <b>'+x['note'].replace('.',',')+'</b></span>' for x in sorted(props['pillars'],key=lambda x:float(x['note']),reverse=True) if accent_du_score(x['note'])==cl and x['trajectory']==tr)+'</div>'
 matrix+='</div>'
matrix+='</div><p>Aucun pilier en défaillance critique. L’énergie porte le niveau le plus bas ; la démographie vient ensuite.</p></details>'
sys.path.insert(0,str(R));from reecriture_kor import TRX
# Lecture grand public (relecture du 30 novembre 2026) : la règle et le jugement en langue simple ; seuils et décimales restent au MASTER.
PUB={
'I':('La note regarde si la croissance, les prix, la dette et les réserves laissent au pays de quoi encaisser un choc.','La dette publique reste sous le seuil de fragilité retenu par la série ; les réserves et l’inflation ne signalent pas de crise de financement. La faible croissance de 2025 ne s’accompagne donc pas des signaux de crise de financement retenus par SAPERE. L’endettement élevé des ménages reste néanmoins une fragilité intérieure, aggravée par le renchérissement du crédit. [S01, S05, S61]'),
'II':('Une note haute suppose une industrie diversifiée, qui conçoit autant qu’elle fabrique.','La Corée remplit ces deux conditions, et largement. Elle ne monte pas plus haut : les machines qui fabriquent ses puces viennent en partie du Japon, d’Europe et des États-Unis, et le poids d’une seule filière transmet ses cycles à toute l’économie.'),
'III':('Une note haute suppose un pays qui compense son vieillissement : plus d’actifs âgés, de talents venus d’ailleurs, de productivité.','Le niveau de formation est très élevé : en 2025, environ sept personnes de 25 à 34 ans sur dix sont diplômées du supérieur. On vit aussi de plus en plus longtemps. Les données réunies ici ne permettent toutefois pas d’établir que la formation, l’emploi et l’immigration compensent les effets du vieillissement ; le rebond des naissances engagé en 2024 est réel, il ne comble pas le vide laissé par les générations précédentes. [S01, S06, S47, S68]'),
'IV':('Une note haute suppose un acteur incontournable, des alliances solides et une voix entendue au-delà de ses frontières.','Séoul dispose de relais et porte des sujets à l’agenda international avec d’autres ; il ne fixe pas seul les termes des grands rapports de force. Le succès mondial de sa musique et de ses séries fait aimer le pays ; il ne suffit pas à faire une diplomatie.'),
'V':('La note mesure ce que le pays doit importer pour fonctionner, et ce qui amortit cette dépendance.','Presque toute l’énergie vient de l’extérieur. Le nucléaire, la diversité des sources et un réseau électrique très fiable retiennent la note au milieu de sa catégorie. Le choc d’Ormuz l’a confirmé : le pays a payé, puisé dans ses stocks et changé de fournisseurs, sans rationner. [S01, S49]'),
'VI':('Une note haute suppose un pays qui contrôle son territoire et commande seul ses forces en cas de guerre.','Les forces sont nombreuses et l’industrie livre ses propres avions de combat. Mais en temps de guerre, les forces affectées au commandement combiné passeraient sous la direction d’un général américain. Le transfert de ce commandement, qui ne touche pas à la souveraineté militaire du pays, est engagé, pas réalisé. [S14, S52]'),
'VII':('Une note haute suppose une chaîne complète, de la formation à la vente, avec des positions de premier plan mondial.','La chaîne est complète et durable, bien au-delà d’un succès passager. Reste à voir si la réussite des grands groupes gagne les petites entreprises et les services.'),
'VIII':('Une note haute suppose des institutions qui tiennent ensemble dans la durée : alternance, justice, presse libre, administration qui fonctionne.','Le Parlement, les juges et les électeurs ont tenu face au chef de l’État lui-même : peu de démocraties ont surmonté une telle épreuve par la procédure. Mais une tentative de rupture a eu lieu, la polarisation reste vive et l’incendie d’un centre de données a révélé la fragilité numérique de l’administration. [S27]'),
}
ONE={'III':'Une population très qualifiée, mais des générations de moins en moins nombreuses.','IV':'Une influence réelle dans la culture et les technologies, mais une marge diplomatique limitée par les grandes puissances.','V':'Un réseau électrique remarquablement fiable, alimenté en grande partie par des ressources importées.','VI':'Une armée et une industrie de défense solides, mais une protection encore liée à l’allié américain.','VII':'Un pays qui investit massivement dans la recherche et transforme ses inventions en produits industriels.','VIII':'Des institutions qui ont résisté à une crise majeure, malgré une polarisation politique persistante.','I':'Des réserves importantes et une dette publique modérée donnent des marges, malgré l’endettement des ménages.','II':'Une industrie puissante et diversifiée, dont les puces concentrent une part croissante des exportations.'}
body=matrix+'<div class="pillar-list">' 
for i,p in enumerate(props['pillars']):
 roman=p['pillar'];d=data[roman];frag=BS(d['body'],'html.parser');paras=frag.find_all('p',recursive=False)
 obs=[];reg='';jug=''
 for para in paras[1:]:
  txt=para.get_text()
  if txt.startswith('Ce que dit la règle.'):reg=clean(para.decode_contents()).replace('<strong>Ce que dit la règle.</strong>','');continue
  if txt.startswith('Le jugement SAPERE.'):jug=clean(para.decode_contents()).replace('<strong>Le jugement SAPERE.</strong>','');continue
  if txt.startswith('Trajectoire'):continue
  if not reg:obs.append(clean(para.decode_contents()).replace('<strong>Ce qu’on observe.</strong>',''))
 if roman=='IX':
  obs=[clean(frag.decode_contents().split('<p><strong>Trajectoire')[0])];reg=rule;jug='Recettes fiscales, débouchés et réserves obtiennent 4 sur 5 ; la sécurité, qui repose en partie sur l’allié, et la liberté de décision, encadrée par l’alliance, obtiennent 3. La moyenne donne 3,6/5. Aucune cote n’est à 2 ou moins : le plafond ne s’applique pas.'
 if roman in PUB:reg,jug=PUB[roman]
 note=p['note'].replace('.',',');cl=accent_du_score(p['note']);lab={'n1':'Solidement ancré','n2':'Résilient sous contrainte','n3':'Sous tension structurelle','n4':'Fragile et dépendant'}[cl]
 icon=str(sections[1].find('h3',id=re.compile('^'+roman.lower()+'-')).svg) if sections[1].find('h3',id=re.compile('^'+roman.lower()+'-')) else ''
 # The existing headings use a period-normalized roman prefix.
 if not icon:icon=str(sections[1].find_all('h3')[i].svg)
 body+='<details class="pillar" data-pilier="'+roman+'"><summary><span class="pillar-name">'+icon+roman+' · '+d['t']+'</span><span class="status '+cl+'">'+note+'/5 · '+lab+'</span><span class="trend '+d['tr']+'">'+{'up':'↗','flat':'→','down':'↘'}[d['tr']]+'</span><span class="pillar-one">'+ONE.get(roman,holds[i][0])+'</span><span class="chev">+</span></summary>'
 body+='<div class="pillar-more">'+''.join('<div class="micro '+kind+'"><div class="micro-title">'+title+'</div>'+''.join('<div class="idea-line">'+x+'</div>' for x in ideas)+'</div>' for kind,title,ideas in [('hold','Ce qui tient',holds[i]),('frag','Ce qui fragilise',risks[i])])+'</div>'
 chain=chaine_html(note,observations[i],reg,jug)
 body+=chain+'<div class="pillar-trend"><strong>Trajectoire depuis 2020.</strong> '+TRX[roman]+' '+re.search(r'Sources? S\d\d.*$',p['trx']).group(0)+'</div></details>'
body+='</div>'+(S/'assets/legende-echelle.html').read_text()
parts.append(section('Neuf piliers','Ce qui tient, ce qui fragilise',body))
_com=BS(inner(sections[2]),'html.parser')
_h=[h for h in _com.find_all(['h3','h4']) if h.get_text().startswith('La France et')]
assert len(_h)==1
_n=_h[0]
while _n is not None:
 _s=_n.find_next_sibling()
 _n.decompose()
 _n=_s if _s is not None and _s.name not in ('h2','h3') else None
parts.append(section('Commerce','Des marchés diversifiés, une filière dominante','<p>Premier client : la Chine, 18,4 % des exportations en 2025, devant les États-Unis, 17,3 %. Premier fournisseur : la Chine encore, 22,5 % des importations. [S04]</p><details class="reading-detail"><summary>Afficher le détail du commerce et des capitaux</summary><div class="reading-body">'+str(_com)+'</div></details>'))
parts.append(section('Réseaux','Les fonctions à maintenir',inner(sections[4])))
KEEP=('Force 1 ','Force 2 ','Force 3 ','Force 4 ','Faille 1 ','Faille 2 ','Faille 3 ','Faille 4 ','Faille 5 ')
bal=BS(inner(sections[6]),'html.parser')
for tile in list(bal.select('details.tile')):
 if not tile.h3.get_text().startswith(KEEP):tile.decompose()
for col in bal.select('.balance-col'):
 lab=col.select_one('.balance-title');n=len(col.select('details.tile'));lab.string=lab.get_text().split(' · ')[0]+' · '+str(n)
for intro in list(bal.find_all('p',recursive=False)):intro.decompose()
parts.append(section('Forces et failles','Les mécanismes qui comptent',str(bal)))
parts.append(section('Les verrous','Ce qui peut empêcher le pays de mobiliser ses forces',inner(sections[7])))
emp=BS(inner(sections[5]),'html.parser')
for _p in list(emp.find_all('p')):
 if _p.get_text().startswith(('L’intensité, de 1 à 5','France : présence suivie','Intensités de 1 à 5')):_p.decompose()
emp.insert(0,BS('<p>Une emprise ne se mesure pas au volume des échanges, mais à la difficulté de se passer d’un partenaire. Un fournisseur important peut être remplacé ; une technologie indispensable ou une garantie militaire le sont beaucoup moins facilement.</p>','html.parser'))
for li in emp.select('li.emp-carte'):
 if 'France' in li.get_text():li.decompose()
for g in emp.select('svg g.emp-noeud'):
 if 'France' in g.get_text():g.decompose()
for ln in emp.select('svg line.emp-lien.s1'):ln.decompose()
desc=emp.select_one('svg desc')
if desc:desc.string=desc.get_text().split(' ; France')[0]+'.'
def _ic(d,c='fr-picto'): return '<svg class="'+c+'" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="'+d+'"/></svg>'
def _vign(icon,lab,chiffre,unite,txt): return '<li class="fr-vign"><div class="fr-vtete">'+_ic(icon)+'<span class="fr-vlab">'+lab+'</span></div><div class="fr-chiffre">'+chiffre+'<span class="fr-unite"> '+unite+'</span></div><p>'+txt+'</p></li>'
def _ligne(icon,titre,txt): return '<li class="fr-ligne"><span class="fr-lpicto">'+_ic(icon)+'</span><div><strong>'+titre+'</strong> '+txt+'</div></li>'
_FLAG='<svg class="fr-drapeau" viewBox="0 0 30 20" aria-hidden="true" focusable="false"><rect class="fr-b" width="10" height="20"/><rect class="fr-w" x="10" width="10" height="20"/><rect class="fr-r" x="20" width="10" height="20"/></svg>'
box=('<div class="fr-bloc" id="france"><div class="fr-label">'+_FLAG+'La France et la Corée du Sud</div><h3 class="fr-titre">Des liens solides, sans pouvoir de blocage démontré</h3>'
'<p class="fr-intro">La France ne figure ni parmi les premiers clients de la Corée ni parmi ses premiers fournisseurs. Elle y pèse par ce qu’elle vend de rare, avions, uranium enrichi, luxe, et par ses entreprises installées sur place.</p><ul class="fr-vignettes">'
+_vign('M7 7h11l-3-3M17 17H6l3 3','Échanges de biens, 2024','13,7','milliards d’euros','Presque à l’équilibre : +72 millions d’euros pour la France, son premier excédent depuis 2020. La France est le 21<sup>e</sup> client de la Corée et son 17<sup>e</sup> fournisseur, le 3<sup>e</sup> d’Europe après l’Allemagne et les Pays-Bas. [S18]')
+_vign('M3 21h18M5 21V10l7-5 7 5v11M9 21v-6h6v6','Investissements français, fin 2024','5,2','milliards d’euros','Stock investi en Corée selon la Banque de France : 29<sup>e</sup> destination des capitaux français, pour près de moitié dans la finance et l’assurance. Dans l’autre sens, les entreprises coréennes ont investi 1,1 milliard d’euros en France. [S18]')
+_vign('M4 21V8l5-3v16M9 21V3l6 3v15M15 21v-9l5 2v7','Entreprises françaises, fin 2025','+220','filiales','Près de 33,000 salariés, dont 38 % dans le luxe et les cosmétiques, et 13 milliards d’euros de chiffre d’affaires en 2023. Premiers employeurs : Dior-LVMH, Valeo, Renault. [S70]')
+'</ul><div class="fr-sous">Ce qui relie les deux pays</div><ul class="fr-lignes">'
+_ligne('M10 14a4 4 0 0 0 5.66 0l3-3a4 4 0 0 0-5.66-5.66l-1 1M14 10a4 4 0 0 0-5.66 0l-3 3a4 4 0 0 0 5.66 5.66l1-1','Une coopération : le ciel et l’atome.','Airbus travaille depuis vingt ans avec KAI sur les hélicoptères militaires et civils coréens, dont Safran motorise l’un ; Orano fournit de longue date l’uranium enrichi des centrales. En 2024, l’aéronautique devient le premier poste des ventes françaises en Corée, 982 millions d’euros, presque tout en avions livrés, dont de nombreux Airbus. [S18, S70]')
+_ligne('M13 3 4 14h7l-1 7 9-11h-7l1-7Z','Une rivalité : le nucléaire à l’export.','En juillet 2024, Prague préfère KHNP à EDF pour agrandir la centrale de Dukovany. EDF juge l’offre coréenne intenable sans aide publique et saisit la justice tchèque ; le contrat est signé le 4 juin 2025, et le tribunal de Brno rejette le recours le 25 juin. [S71, S72]')
+_ligne('M12 3v18M5 7h14M5 7l-3 7a4 4 0 0 0 6 0L5 7Zm14 0-3 7a4 4 0 0 0 6 0l-3-7Z','Ce que la Corée pèse pour la France : un marché qui monte.','Elle est le 17<sup>e</sup> débouché des exportations françaises en 2024, contre le 20<sup>e</sup> un an plus tôt, avec des ventes record de 6,9 milliards d’euros. [S18]')
+'</ul><p class="fr-lecture">Ces liens sont réels, mais les sources consultées ne montrent pas que la France puisse bloquer une fonction vitale coréenne. Elle n’est donc pas cotée à part de l’Union européenne, qui la comprend.</p></div>')
EMP_PUB={
'États-Unis':'Washington protège la Corée, dirige en cas de guerre le commandement des forces réunies des deux pays et reste son deuxième client : il peut peser à la fois sur sa sécurité, ses ventes et ses technologies. En novembre 2025, la baisse des droits de douane sur les voitures coréennes a été obtenue contre un engagement d’investissement de 350 milliards de dollars aux États-Unis ; la même année, les usines coréennes de puces installées en Chine ont dû obtenir une autorisation américaine. Séoul n’est pas désarmé pour autant : son industrie et ses réserves lui donnent de quoi négocier. [S14, S33]',
'Chine':'Premier client et premier fournisseur, la Chine peut gêner à la fois les ventes coréennes et l’arrivée de composants. En octobre 2025, elle sanctionne cinq filiales américaines du chantier naval Hanwha Ocean, avant de suspendre la mesure un mois plus tard. Une pression ciblée : rien ne montre qu’elle puisse arrêter seule l’industrie coréenne. [S04, S34]',
'Japon':'Le Japon vend aux usines de puces coréennes des produits et des machines dont elles ont besoin : 6,4 milliards de dollars d’équipements de fabrication en 2025. En 2019, Tokyo restreint l’exportation de trois produits chimiques indispensables aux puces et aux écrans, et ne revient en arrière qu’en 2023. Depuis, la Corée en produit une partie elle-même, ce qui réduit la menace. [S04, S58]',
'Union européenne':'L’Europe vend à la Corée des machines indispensables à ses puces : 8,8 milliards de dollars en 2025. Parmi ces équipements, les machines de lithographie impriment les motifs des circuits : le néerlandais ASML les fournit, avec des optiques de l’allemand ZEISS et, pour l’ultraviolet extrême, un laser de l’allemand TRUMPF. Samsung prévoit d’adopter sa version la plus avancée pour ses mémoires d’ici 2028. Les règles d’exportation sont européennes, mais chaque État délivre ses autorisations : en 2024, La Haye a restreint une licence visant des clients chinois. Rien de tel n’est documenté contre la Corée. [S04, S73, S76, S78, S80]',
'Arabie saoudite':'Premier fournisseur de pétrole brut, l’Arabie saoudite livre un tiers du brut importé au début de 2026. Ce pétrole se remplace pourtant, plus cher et avec délai : pour mai à juillet 2026, les achats annoncés par la compagnie pétrolière publique coréenne portent la part des Amériques à 35,6 %, contre 23,1 % un an plus tôt. Le vrai danger vient du détroit d’Ormuz, examiné avec les verrous, plus que de Riyad. [S04, S50, S59]',
}
for _li in emp.select('li.emp-carte'):
 _nom=_li.select_one('.emp-nom').get_text()
 if _nom in EMP_PUB:
  _p=_li.select_one('p.emp-meca');_p.clear();_p.append(BS(EMP_PUB[_nom],'html.parser'))
  for _l in _li.select('p.emp-limite'):_l.decompose()
assert all(k in str(emp) for k in ['Washington protège','Premier client et premier fournisseur, la Chine'])
for _p in emp.find_all('p'):
 _t=_p.get_text()
 if _t.startswith('Qui arme'):
  _p.clear();_p.append(BS('<strong>Qui arme, munitionne et entretient ?</strong> Le pays fabrique l’essentiel de ses armes ; le moteur de son avion de combat KF-21 est toutefois d’origine américaine, produit sous licence en Corée. Sa dépendance pour les pièces, les munitions et les logiciels n’est pas documentée. [S32]','html.parser'))
 elif _t.startswith('Qui remplit'):
  _p.clear();_p.append(BS('<strong>Qui remplit l’assiette ?</strong> Les États-Unis fournissent la moitié du blé importé, 2,2 millions de tonnes pour la campagne 2024-2025 ; le riz obéit à une autre logique. L’origine des engrais, des semences et des médicaments n’est pas documentée. [S26]','html.parser'))
for _p in list(emp.find_all('p')):
 if _p.get_text().startswith(('La chaîne de la lithographie','Qui autorise une vente','Ce qui reste à documenter')):_p.decompose()
_autres=[_p for _p in emp.find_all('p') if _p.get_text().startswith(('Qui arme','Qui remplit'))]
assert len(_autres)==2
_li=BS('<li class="emp-carte emp-autres"><div class="emp-tete"><span class="emp-autres-picto">'+_ic('M4 6h16M4 12h16M4 18h10','fr-picto')+'</span><strong class="emp-nom">Autres dépendances</strong></div><ul aria-label="Domaines" class="emp-domaines"><li>Défense</li><li>Alimentation</li></ul></li>','html.parser')
for _p in _autres:
 _p.extract();_p['class']=['emp-meca'];_li.li.append(_p)
emp.select_one('ol.emp-grille, ul.emp-grille').append(_li)
emp.select_one('figure.emp').insert_after(BS(box,'html.parser'))
parts.append(section('Emprises extérieures','Qui dispose d’un levier',str(emp).replace('Un fournisseur de pétrole','Pétrole')))
parts.append(section('Voisinage','La proximité pèse sur les choix','<div class="mapwrap">'+(R/'carte-voisinage.svg').read_text()+'</div><p class="mapcap">Contours Natural Earth, projection Equal Earth. Les plus petites îles n’apparaissent pas toutes ; ces contours ne valent pas délimitation juridique.</p>'+inner(sections[8])))
scen=inner(sections[9]);scen=re.sub(r'<p>Aucune automatisation.*?</p>','',scen,flags=re.S)
parts.append(section('Bascules','Ce qui changerait la donne',scen))
verdoc=BS(inner(sections[10]),'html.parser')
for node in list(verdoc.find_all('p')):
  if node.get_text().startswith(('Les arbitrages du 30 novembre','Ce qui reste n.d.')):node.decompose()
for node in list(verdoc.select('ul')):node.decompose()
ver=str(verdoc);ver=re.sub(r' Elle compense l’insuffisance.*?servir dans l’armée\.',' Cet équilibre a ses conditions : le combustible doit franchir un détroit, la protection se négocie, et les générations appelées à faire tourner les usines, payer les retraites et servir dans l’armée ne sont pas nées.',ver,count=1,flags=re.S)
assert 'Cet équilibre' in ver
parts.append(section('Verdict','Ni le pétrole ni la relève ne se fabriquent',ver+'<p class="thesis">La question coréenne n’est pas celle de sa capacité à produire, mais de savoir qui, demain, fera tourner les usines, et avec quelle énergie.</p>'))
met=(S/'assets/methode-bareme.html').read_text()+ '<p><b>Comment on arrive à 3,7/5.</b> Les neuf notes sont pondérées selon la Grille SAPERE v3.2, dont les règles de notation sont celles de la v3.1 ; une comparaison avec une fiche notée en v3 doit le signaler. '+rule+' Les notes sont I 3,4 ; II 4,4 ; III 3,0 ; IV 3,8 ; V 2,7 ; VI 3,9 ; VII 4,5 ; VIII 3,7 ; IX 3,6. Aucun classement régional n’est encore publié pour l’Asie de l’Est.</p><p><b>La règle commune de la dette.</b> Depuis le 30 novembre 2026, une dette publique supérieure à 70 % du PIB reste un signal de fragilité dans toutes les fiches, mais sa gravité est atténuée si la dette est en monnaie nationale, détenue surtout par des résidents et finançable sans tension. Les seuils chiffrés de ces trois conditions sont encore provisoires. Ils ne pèsent pas sur la note de la Corée du Sud : sa dette reste sous 70 % du PIB, et la règle ne joue qu’au-delà.</p><p><b>Les limites du score et les verrous.</b> Le score est une moyenne pondérée : une bonne note peut en compenser une mauvaise, et le calcul ne mesure pas les dépendances entre piliers. Chaque fiche recherche donc les verrous documentés qui empêchent ou pourraient empêcher le pays de mobiliser ses forces, et les moyens dont il dispose pour les desserrer. Ce diagnostic éclaire le score sans le modifier. En l’absence de verrou démontré, la fiche le dit.</p>'+(S/'assets/methode-piliers.html').read_text()
met+='<p>'+next(x for x in sections[11].find_all('p',recursive=False) if x.get_text().startswith('Comment lire la trajectoire')).decode_contents()+'</p>'
parts.append(section('Méthode','Comprendre les deux chiffres','<details class="reading-detail"><summary>Méthodologie et limites</summary><div class="reading-body">'+met+'</div></details>'))
footer='<footer class="section"><div class="sapere-stamp signature">Grille SAPERE v3.2 · '+dates+'</div></footer>'
parts.append(footer+'</article>');public=''.join(parts)
sys.path.insert(0,'/home/user/ffpub');import reecriture as RW;from reecriture_kor import TABLE,SIGLES,SIMPLES
_rap=[];public=RW.remplacer(public,TABLE,_rap);print('\n'.join(_rap) or 'réécriture : tout trouvé')
# Convert plain source IDs from the shared trajectory registry and thematic KPIs.
def cite_ids(m):
 ids=re.findall(r'S\d\d',m.group(0));links=[]
 if '-' in m.group(0) and len(ids)==2:ids=['S%02d'%x for x in range(int(ids[0][1:]),int(ids[1][1:])+1)]
 for key in ids:
  src=refs[key];links.append('<a href="'+src['links'][0]['url']+'">'+src['title']+'</a>' if src['links'] else '<em>'+src['title']+'</em>')
 return '<span class="cite">'+', '.join(links)+'</span>'
public=re.sub(r'\[S\d\d(?:, S\d\d)*\]|Sources? S\d\d(?:[-,] ?S\d\d)*\.',cite_ids,public)
public=re.sub(r'<!--.*?-->','',public,flags=re.S) if False else public
public,ordered=appels_html(public,'kor',section,footer)
# Ancres de plages scindées ; sources regroupées affichées en entier.
public=re.sub(r'<a href="#kor-src-(\d+)">(\d+)-(\d+)</a>',lambda m:'<a href="#kor-src-'+m[2]+'">'+m[2]+'</a>-<a href="#kor-src-'+m[3]+'">'+m[3]+'</a>',public)
_multi={src['links'][0]['url']:src['links'][1:] for src in registry if len(src.get('links') or [])>1}
def _complete(m):
 extra=_multi.get(m[2])
 if not extra:return m[0]
 return m[0][:-5]+''.join(' · <a href="'+l['url']+'" target="_blank" rel="noopener">'+l['label']+'</a>' for l in extra)+'</li>'
public=re.sub(r'<li id="(kor-src-\d+)"><a href="([^"]*)"[^>]*>.*?</a></li>',_complete,public)
public=re.sub(r'</sup>(\s*)<sup class="ref">','</sup>,<sup class="ref">',public)
_RANGS={'PIB nominal': '13', 'PIB en PPA': '14'}
for _lab,_r in _RANGS.items():
 public=re.sub(r'(<div class="kpi-label">(?:<span[^>]*>)?'+re.escape(_lab)+r'(?:</span>)?</div>)<div class="kpi-text"><strong>(.*?)</strong></div>',r'\1<div class="kpi-value">\2</div>',public,count=1)
 public=re.sub(r'(<div class="kpi-label">(?:<span[^>]*>)?'+re.escape(_lab)+r'(?:</span>)?</div><div class="kpi-value">.*?</div>)',lambda m:m[1]+'<div class="kpi-rank">'+_r+'<sup>e</sup> rang mondial</div>',public,count=1)
_LIGNES={'Exportations de marchandises': '709 Mds $ · 9<sup>e</sup> exportateur mondial', 'Importations de marchandises': '632 Mds $ · 12<sup>e</sup> importateur mondial', 'Exportations de services commerciaux': '149 Mds $ · 18<sup>e</sup> exportateur mondial', 'Importations de services commerciaux': '183 Mds $ · 12<sup>e</sup> importateur mondial'}
for _lab,_l in _LIGNES.items():
 public=re.sub(r'(<div class="kpi-label">'+re.escape(_lab)+r'</div>)<div class="kpi-text"><strong>(.*?)</strong></div>',r'\1<div class="kpi-value">\2</div>',public,count=1)
 public=re.sub(r'(<div class="kpi-label">'+re.escape(_lab)+r'</div><div class="kpi-value">.*?</div>)',lambda m:m[1]+'<div class="kpi-rank">'+_l+'</div>',public,count=1)
_QUALIF={'Réserves de change':('v-bon','Confortable, mais s’amincit','Plus du double du seuil de 3 mois'),'Recherche et développement':('v-bon','Dans le peloton de tête mondial','2<sup>e</sup> de l’OCDE, derrière Israël'),'Dépendance énergétique':('v-alerte','Une dépendance très élevée','Au niveau du Japon'),'Fécondité':('v-alerte','Très loin du renouvellement','Moins de 40 % du seuil de 2,1')}
for _lab,(_c,_q,_r) in _QUALIF.items():
 public,_n=re.subn(r'(<div class="kpi-label">'+re.escape(_lab)+r'</div><div class="kpi-value">.*?</div>)',lambda m:m[1]+'<div class="kpi-rank"><span class="kpi-verdict '+_c+'">'+_q+'</span> '+_r+'</div>',public,count=1)
 assert _n==1,_lab
assert public.count('kpi-rank">')==10
_n=public.count('<li id="'+'kor'+'-src-')
public=re.sub(r'(<ol class="src-list">.*?</ol>)',lambda m:'<details class="reading-detail"><summary>Afficher les '+str(_n)+' sources</summary><div class="reading-body">'+m.group(1)+'</div></details>',public,count=1,flags=re.S)
# Restore the source marker expected by the shared explanation guard; normalize typography.
public=public.replace('—',':').replace('–','-')
public=public.replace('Le dossier','L’analyse').replace('le dossier','l’analyse')
doc=BS(public,'html.parser')
for table in doc.select('table'):
 table['class']='lever-table trade-table' if table in doc.select('section')[1].select('table') else 'lever-table'
 if not table.find('colgroup'):
  group=doc.new_tag('colgroup')
  for _ in table.select('thead tr')[0].find_all('th') if table.select('thead tr') else []:group.append(doc.new_tag('col'))
  table.insert(0,group)
 if not table.find_parent(class_='table-scroll'):table.wrap(doc.new_tag('div',attrs={'class':'table-scroll','tabindex':'0'}))
for a in doc.select('a[href^="http"]'):a['target']='_blank';a['rel']='noopener noreferrer'
public=str(doc)
SIMPLES=SIMPLES+[('Emprises extérieures · propositions de travail, 1 à 5','Emprises extérieures · estimations de l’analyse, de 1 à 5')]
for _a,_b in SIMPLES:public=public.replace(_a,_b)
import sys as _sys;_sys.path.insert(0,'/home/user/skill-ff/scripts')
from chapeau_nav import chapeau_cartes,menu,reperes_cartes,six_idees_cartes,trajectoire_cartes,ivoire,verrous_etapes,bascules_cartes
public=chapeau_cartes(public,[('III','Des usines pleines, des berceaux vides'),('V','Le savoir chez soi, l’énergie ailleurs')])
_ref12=re.search(r'Les achats de services dépassent.*?(<sup class="ref">.*?</sup>)',public).group(1)
public=reperes_cartes(public,'<strong>Périmètre des services commerciaux.</strong> Les rangs comptent les États membres de l’Union européenne séparément, échanges intra-européens inclus. Le déficit des services n’est pas soustrait à l’excédent douanier de marchandises pour calculer un solde total.'+_ref12)
public=six_idees_cartes(public,['puce','goutte','personnes','balance','bouclier','reseau'])
public=trajectoire_cartes(public,('De la division à la puissance industrielle','Colonie japonaise de 1910 à 1945, la péninsule est coupée en deux en 1945 ; la guerre de 1950-1953 s’achève sur un armistice, sans traité de paix, et l’alliance avec Washington date de 1953. Le Sud s’industrialise à marche forcée dès les années 1960 et devient une démocratie à la fin des années 1980.'))
public=menu(public)
assert public.count('<a href="#emprises">Emprises</a>')==1
public=public.replace('<a href="#emprises">Emprises</a>','<a href="#emprises">Emprises</a><a href="#france">France</a>')
public=ivoire(public)
_o='<p><strong>Rupture extérieure constatée, aucun verrou systémique intérieur matérialisé.</strong> Ce qui peut empêcher le pays de mobiliser ses forces.</p>'
assert public.count(_o)==1
public=public.replace(_o,'<p><strong>Un choc venu de l’extérieur, aucun blocage intérieur.</strong> La fermeture d’Ormuz a été subie et absorbée ; rien, à l’intérieur du pays, n’empêche pour l’instant de mobiliser ses forces.</p>')
public=verrous_etapes(public)
for _o,_n in [('<p><strong>Ce qui changerait la donne.</strong> Un transfert effectif','<p>Un transfert effectif'),('changerait la flèche VIII.','changerait l’évaluation de la gouvernance.')]:
 assert public.count(_o)==1,_o
 public=public.replace(_o,_n)
public=bascules_cartes(public)
_barre=('<svg class="vg-barre" viewBox="0 0 300 46" role="img" aria-label="Répartition des 24,9 millions d’EVP de Busan en 2025 : 10,8 millions pour les échanges coréens, 14,1 millions en transbordement">'
 '<rect x="0" y="0" width="130" height="14" fill="#234B43"/><rect x="133" y="0" width="167" height="14" fill="#6B7A72"/>'
 '<text x="0" y="30" font-size="10" fill="#55524C">Échanges coréens</text><text x="0" y="43" font-size="10" font-weight="700" fill="#111">10,8 M EVP</text>'
 '<text x="133" y="30" font-size="10" fill="#55524C">Transbordement</text><text x="133" y="43" font-size="10" font-weight="700" fill="#111">14,1 M EVP</text></svg>')
_k='<h3 class="vg-titre">Busan organise aussi le transit des autres</h3>'
assert public.count(_k)==1
public=public.replace(_k,_k+_barre)
for _a,_b in [('mais le système tient par ses propres moyens.','mais le système dispose de moyens suffisants pour faire face à ses principales contraintes.'),('Il cède si elle cède.','Sa continuité peut être compromise si cette dépendance est interrompue.'),('le pays tient par une béquille, et cède si elle cède','le pays tient par une béquille, et sa continuité peut être compromise si elle est interrompue')]:
 assert _a in public,_a
 public=public.replace(_a,_b)
public=re.sub(r'<p><strong>France à l’export\.</strong>.*?</p>','',public,count=1,flags=re.S)
public=re.sub(r'<strong>France à l’import\.</strong>.*?(?=L’agrégat européen)','',public,count=1,flags=re.S)
public=public.replace('L’agrégat européen du tableau inclut déjà la France.','L’agrégat européen du tableau inclut la France.')
public=re.sub(r'(?<![\w/])n\.d\.(?=\s+[A-ZÀ-Ý])','non documenté.',public)
public=re.sub(r'(?<![\w/])n\.d\.(?!\w)','non documenté',public)
public=RW.renumeroter(RW.infobulles(RW.nombres(public),SIGLES)).replace('<details class="tile','<details open class="tile')
import gabarit_ff as GF
# pilier parent de chaque carte, dans la numérotation publique
PILIERS_FF={'Force 1':'II','Force 2':'VIII','Force 3':'VI','Force 4':'I','Faille 1':'III','Faille 2':'V','Faille 3':'VI','Faille 4':'IX','Faille 5':'II'}
public=GF.appliquer(public,PILIERS_FF)
_g=GF.controler(public);print('gabarit Forces et failles : '+('conforme' if not _g else ' ; '.join(_g)))
assert not [x for x in _g if not x.startswith('plage :')],_g
# La source du classement du PIB porte ses deux liens : nominal et PPA (relecture du 30 novembre 2026)
# La source du classement du PIB porte ses deux liens : nominal et PPA
_nom='https://www.worldometers.info/gdp/gdp-by-country/?year=2025&amp;region=worldwide'
_ppa='https://www.worldometers.info/gdp/gdp-by-country/?metric=ppp&amp;region=worldwide&amp;year=2025'
if 'metric=ppp' not in public:
 _m=re.search(r'(<li id="kor-src-\d+"><a href="'+re.escape(_nom)+r'"[^>]*>[^<]*</a>)',public)
 assert _m and public.count(_m[1])==1
 public=public.replace(_m[1],_m[1]+' ; <a href="'+_ppa+'" rel="noopener noreferrer" target="_blank">PIB en PPA 2025</a>')
(R/'kor-volet1.html').write_text(public)
(R/'rangs.txt').write_text('# Aucun pays classé : série en cours, aucun classement publié.\n')
(R/'kor-pivots.txt').write_text('3,7\n0,80\n443,16\n22,46\n9,32\n')
env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONPATH='')
cmd=[sys.executable,str(S/'scripts/derive-public.py'),'--fiche','kor-fiche.json','--volet1','kor-volet1.html','--css1','kor-public.css','--sortie','Claude-Sapere_KOR_Public_2026-11-30.html','--volet2','template','--arrete','2026-11-30','--revise','2026-11-30']
run=subprocess.run(cmd,cwd=R,env=env,capture_output=True,text=True);(R/'controles/derivation.txt').write_text(run.stdout+'\n'+run.stderr);print(run.stdout+run.stderr);run.check_returncode()
subprocess.run([sys.executable,str(S/'scripts/apercu-export.py'),'--public',str(R/'Claude-Sapere_KOR_Public_2026-11-30.html'),'--sortie',str(R/'Apercu-Coree-du-Sud.html'),'--titre','Corée du Sud'],env=env,check=True)

preview=R/'Apercu-Coree-du-Sud.html'
preview.write_text(preview.read_text().replace('</head>','<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&amp;display=swap"></head>'))
import sys as _sys
_sys.path.insert(0,'/home/user/skill-ff/scripts')
from controle_milliers import controle as _ctl_milliers
_cm=_ctl_milliers([str(R/'Claude-Sapere_KOR_Public_2026-11-30.html'),str(R.parent/'SAPERE_KOR_Master_2026-11-30.md')])
assert not _cm, _cm
print('séparateur des milliers : conforme')
