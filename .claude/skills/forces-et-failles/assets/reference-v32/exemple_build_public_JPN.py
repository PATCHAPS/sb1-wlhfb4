"""Dérive l’export Elementor du MASTER arrêté au 30 novembre 2026, sans renotation."""
from pathlib import Path
from copy import deepcopy
import sys,json,re,subprocess,os,importlib.util

S=Path('/home/user/skill-ff');sys.path.insert(0,str(S/'scripts'))
from bs4 import BeautifulSoup as BS
from feuille import feuille,accent_du_score
from appels import chaine_html,appels_html
R=Path(__file__).resolve().parent;T=R.parent
source=T/'SAPERE_JPN_Master_2026-11-30.html'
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
masterfile=R/'Claude-Sapere_JPN_Master_2026-11-30.html';masterfile.write_text(str(master))
(R/'jpn-fiche.json').write_text(json.dumps({'id':'sapere-jpn','html':str(article),'css':master.style.string},ensure_ascii=False,indent=2))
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
css=feuille('sapere-jpn-nf',accent=accent_du_score('3.8'),volet='public');(R/'jpn-public.css').write_text(css)
parts=['<article class="sheet"><div class="series-bar">SAPERE · Les Forces et les Failles · '+dates+'</div><header class="hero"><div class="kicker">Asie de l’Est · Japon</div><div class="country-line"><span class="flag">🇯🇵</span><h1>Japon</h1></div><p class="thesis">'+thesis+'</p><div class="sapere-stamp"><span class="stamp-key">Robustesse</span><strong class="stamp-score">3,8<span class="stamp-den">/5</span></strong><span class="status n2">Résilient sous contrainte</span><span class="stamp-traj"><span class="stamp-traj-lab">Trajectoire depuis 2020, <span class="abbr" data-tip="Solde des piliers qui progressent et qui reculent depuis 2020, pondérés comme dans le score, sur une échelle de −100 à +100. Il indique une direction, pas l’ampleur des changements." tabindex="0">sur une échelle de −100 à +100</span> :</span><strong class="stamp-traj-num">−23</strong><span class="status traj-status traj-baisse">En dégradation</span></span><span class="stamp-key">Évaluation éditoriale documentée, non mesure statistique</span></div><p class="lede">Cent vingt-trois millions d’habitants, une population qui diminue, et pourtant une population active plus nombreuse qu’en 2020. Entre 2020 et 2025, le Japon perd 3,1 millions d’habitants, mais sa population active passe de 69,02 à 70,04 millions. La participation accrue des femmes et des seniors au marché du travail, ainsi que l’apport des travailleurs étrangers, compensent pour l’instant les effets du recul démographique sur la main-d’œuvre. [S03, S05, S40, S41]</p><p class="lede">Le Japon fabrique des voitures, des machines-outils et des équipements que peu d’industries savent égaler ; il finance une dette colossale avec sa propre épargne ; il consacre 3,4 % de son PIB à la recherche. Mais ses usines tournent avec un combustible venu de loin : 94 % du pétrole brut importé en 2025 venait du Moyen-Orient, dont une partie seulement peut éviter le détroit d’Ormuz. L’interruption de fait du transit pétrolier en mars 2026, suivie d’une reprise partielle, a mis cette dépendance à l’épreuve : le pays a payé plus cher, sans rationner. [S37, S39]</p></header>']
parts.append('<div class="verdict-grid">'+''.join('<div class="verdict '+c+'"><div class="eyebrow">'+a+'</div><strong>'+b+'</strong><p>'+t+'</p></div>' for c,a,b,t in [('trajectory','Trajectoire','Une énergie qui progresse, un environnement qui se durcit','Depuis 2020, le pays produit davantage d’énergie lui-même, grâce au retour du nucléaire. Mais les naissances reculent, l’influence diplomatique s’érode et la pression chinoise en mer s’intensifie.')])+'</div>')
parts.append(section('L’essentiel','Six idées pour comprendre le Japon','<div class="verdict-grid">'+''.join('<div class="verdict"><div class="eyebrow">'+a+'</div><strong>'+b+'</strong><p>'+t+'</p></div>' for a,b,t in [('01', 'Une industrie diversifiée', 'Aucune filière ne porte seule le pays : un choc sur l’automobile ou les machines ne paralyse pas l’ensemble.'), ('02', 'Des stocks qui achètent du temps', 'Réserves de pétrole, routes de contournement et fournisseurs de remplacement ont permis de traverser la crise d’Ormuz : ils donnent du temps, pas une production propre.'), ('03', 'Une dette qui coûte plus cher', 'Détenue surtout par des résidents, la dette ne craint pas une fuite des créanciers étrangers ; mais la remontée des taux réduit peu à peu les marges budgétaires.'), ('04', 'Une compensation qui a une limite', 'L’emploi des aînés et des étrangers ne remplacera pas indéfiniment les générations qui ne naissent pas : avec 1,15 enfant par femme, la limite est tracée.'), ('05', 'Une protection organisée', 'Le commandement est japonais ; la dissuasion ultime vient de l’allié américain, qui protège et encadre à la fois.'), ('06', 'Un archipel exposé', 'La pression chinoise autour des Senkaku et le risque d’un grand séisme pèsent sur les routes, les ports et les usines.')])+'</div>'))
kpis=deepcopy(sections[0].select_one('.kpis'))
for label,value,txt in [('Réserves de change','14,0 mois','Trois mois d’importations sont le repère traditionnel de prudence cité par le FMI. Le Japon en couvre 14 en 2025, contre 18,5 en 2020. Ce sont des moyens de payer ses achats à l’étranger, pas des stocks : ils n’assurent pas l’arrivée des pétroliers. [S02, S65]'),('Recherche et développement','3,4 % du PIB','<svg class="kpi-barres" viewBox="0 0 220 72" role="img" aria-label="Israël 6,3 % ; Japon 3,4 % ; Allemagne 3,2 % ; France 2,2 %"><text class="kb-lab" x="0" y="12">Israël</text><rect class="kb-autre" x="62" y="3" width="120.0" height="11" rx="2"/><text class="kb-val" x="187.0" y="12">6,3 %</text><text class="kb-lab" x="0" y="30">Japon</text><rect class="kb-kor" x="62" y="21" width="64.8" height="11" rx="2"/><text class="kb-val" x="131.8" y="30">3,4 %</text><text class="kb-lab" x="0" y="48">Allemagne</text><rect class="kb-autre" x="62" y="39" width="61.0" height="11" rx="2"/><text class="kb-val" x="128.0" y="48">3,2 %</text><text class="kb-lab" x="0" y="66">France</text><rect class="kb-autre" x="62" y="57" width="41.9" height="11" rx="2"/><text class="kb-val" x="108.9" y="66">2,2 %</text></svg>Plus de 3 dollars sur 100 de richesse produite vont à la recherche en 2023, davantage qu’en Allemagne et une fois et demie l’effort français. Entreprises, universités et laboratoires publics comptent tous : ce n’est pas le seul budget de l’État. [S02, S67]'),('Dépendance énergétique','87,3 %','<svg class="kpi-barres" viewBox="0 0 220 54" role="img" aria-label="Japon 87,3 % ; Allemagne 70,5 % ; France 47,1 %"><text class="kb-lab" x="0" y="12">Japon</text><rect class="kb-kor" x="62" y="3" width="120.0" height="11" rx="2"/><text class="kb-val" x="187.0" y="12">87,3 %</text><text class="kb-lab" x="0" y="30">Allemagne</text><rect class="kb-autre" x="62" y="21" width="96.9" height="11" rx="2"/><text class="kb-val" x="163.9" y="30">70,5 %</text><text class="kb-lab" x="0" y="48">France</text><rect class="kb-autre" x="62" y="39" width="64.7" height="11" rx="2"/><text class="kb-val" x="131.7" y="48">47,1 %</text></svg>Importations nettes : sur 100 unités d’énergie utilisées en 2023, plus de 87 viennent de l’étranger. Le retour du nucléaire réduit cette part, sans changer l’ordre de grandeur. [S02, S66]'),('Autosuffisance alimentaire','38 %','Part des calories consommées produites au Japon, exercice 2024. Dans la comparaison du ministère de l’Agriculture, les huit autres pays riches retenus font tous mieux. [S30, S68]')]:
 node=BS('<div class="kpi"><div class="kpi-label">'+label+'</div><div class="kpi-value">'+value+'</div><div class="kpi-text">'+txt+'</div></div>','html.parser');kpis.append(node)
diagram='<div class="mapwrap diagramme"><svg viewBox="0 0 820 220" width="820" height="220" role="img" aria-label="Des intrants étrangers à la production japonaise puis aux marchés extérieurs"><defs><marker id="jpn-flux-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L10 5 L0 10 Z" fill="currentColor"/></marker></defs><g fill="none" stroke="currentColor" stroke-width="1.3"><rect x="10" y="35" width="238" height="140" rx="8"/><rect x="292" y="35" width="236" height="140" rx="8"/><rect x="572" y="35" width="238" height="140" rx="8"/><path d="M250 105 H288" marker-end="url(#jpn-flux-arrow)"/><path d="M530 105 H568" marker-end="url(#jpn-flux-arrow)"/></g><g fill="currentColor" text-anchor="middle" font-size="15"><text x="129" y="68" font-weight="800">Intrants étrangers</text><text x="129" y="98">Énergie importée</text><text x="129" y="125" font-weight="800">87,3 %</text><text x="129" y="150">Série internationale, 2023</text><text x="410" y="68" font-weight="800">Production au Japon</text><text x="410" y="100">Machines et automobile</text><text x="410" y="127">Équipements électriques</text><text x="410" y="154">Procédés et chimie</text><text x="691" y="68" font-weight="800">Marchés extérieurs</text><text x="691" y="100">États-Unis : 18,5 %</text><text x="691" y="127">Chine : 17,0 %</text><text x="691" y="154">Des exportations 2025</text></g></svg></div><p class="mapcap">Les flèches suivent le trajet : l’énergie importée alimente les usines, qui vendent à l’étranger. Le premier chiffre mesure une dépendance, les deux autres la part de chaque client dans les exportations. [S02, S04]</p>'
# schéma Mécanisme retiré (Grille SAPERE v3.2, 30/11/2026)
parts.append(section('Repères','Dix chiffres pour lire le modèle',clean(kpis)))
parts.append(section('Tendances','Quatre comparaisons depuis 2020',inner(sections[3])))
# Two distinct ideas on each side of every pillar, all grounded in the source.
holds=[
['Les titres publics sont détenus à 88,1 % par des résidents fin 2024 : la dette se finance d’abord avec l’épargne japonaise.','Les réserves de change équivalent à 14,01 mois d’importations en 2025.'],
['Le matériel de transport, les machines générales et les machines électriques pèsent chacun entre 16 % et 22 % des exportations : aucune filière ne porte seule le pays.','La fabrication représente encore 18,82 % du PIB en 2024.'],
['La population active atteint 70,04 millions en 2025, un million de plus qu’en 2020.','Les travailleurs étrangers qualifiés passent de 0,48 million en 2022 à 0,87 million en 2025.'],
['NHK WORLD-JAPAN peut être reçue par environ 406 millions de foyers dans quelque 160 pays et régions.','Le processus d’Hiroshima sur l’intelligence artificielle, lancé en 2023, est repris par un groupe de pays partenaires.'],
['Les coupures d’électricité ne durent en moyenne que 24 minutes par usager et par an.','L’autosuffisance énergétique nationale passe de 11,3 % à 16,4 % entre 2020 et 2024, avec le retour du nucléaire.'],
['Les avions de chasse décollent 704 fois en un an pour intercepter des appareils approchant l’espace aérien.','La marine conduit une mission d’escorte au large de la Somalie et dans le golfe d’Aden.'],
['Le Japon est 12e au classement mondial de l’innovation en 2025, contre 16e en 2020.','La recherche mobilise 23,79 milliers de milliards de yens en 2024.'],
['La Cour suprême condamne l’État en 2024 pour les stérilisations forcées de l’ancienne loi eugéniste.','Freedom House attribue 96 points sur 100 au Japon en 2026.'],
['Le premier client ne pèse que 18,46 % des exportations en 2025 : la diversification réduit le risque de blocage par un marché unique.']]
risks=[
['La dette brute atteint 206,8 % du PIB en 2025, plus du double de la richesse produite en un an.','Le taux directeur monte à 1,25 % en septembre 2026 : le refinancement des titres arrivant à échéance renchérit progressivement la charge.'],
['Les produits de haute technologie ne font que 17,55 % des exportations manufacturières en 2024 : la force japonaise tient à la profondeur de l’industrie plus qu’aux produits de pointe.','Les puces de 2 nanomètres de Rapidus restent des prototypes ; la production en série visée pour 2027 n’est pas acquise.'],
['Avec 1,15 enfant par femme en 2024, chaque génération remplace à peine plus de la moitié de la précédente.','Le pays perd 3,1 millions d’habitants entre les recensements de 2020 et de 2025.'],
['L’influence diplomatique mesurée par l’Institut Lowy recule de 88,8 à 85,4 entre 2020 et 2025.','Porter un thème à l’agenda ne garantit pas que les autres États adoptent les préférences japonaises.'],
['Les énergies fossiles fournissent 80,1 % de l’énergie primaire en 2024.','En 2025, 94 % du pétrole brut importé venait du Moyen-Orient, avant l’interruption de fait du transit par Ormuz, suivie d’une reprise partielle.'],
['Les garde-côtes chinois sont présents 357 jours en 2025 dans la zone contiguë des Senkaku.','La frappe à distance n’est que partiellement déployée : un premier site depuis mars 2026, les autres et les Tomahawk à venir.'],
['Les éléments retenus ne permettent pas de caractériser ici une fragilité supplémentaire.'],
['Les obstacles au travail des journalistes persistent, selon Freedom House.','L’<a href="https://www.transparency.org/en/countries/japan">indice de perception de la corruption</a>, 71 sur 100 en 2025, place le Japon au 18e rang sur 182.'],
['La dissuasion nucléaire et une partie du renseignement restent fournies par l’allié américain.','L’exemption pour le gaz de Sakhaline-II a dû être négociée avec Washington en 2025.']]
observations=[
"De 2023 à 2025, la croissance n’atteint en moyenne que 0,5 % par an, l’inflation 3,0 % et la dette brute 213,9 % du PIB. Les intérêts prévus au budget 2025 représentent 12,1 % des recettes hors emprunts ; c’est une prévision, pas un résultat. À l’automne 2026, le PIB recule de 0,1 % en rythme annualisé au troisième trimestre, et le commerce reste déficitaire en octobre pour le sixième mois consécutif. [S01, S06, S46, S47]",
"La base industrielle est diversifiée : automobile, machines-outils, équipements électriques, procédés. La haute technologie ne représente toutefois que 17,6 % des exportations industrielles en 2024. Après le séisme de Noto de janvier 2024, environ 90 % des entreprises liées aux chaînes d’approvisionnement avaient repris ou s’apprêtaient à reprendre dix mois plus tard. [S02, S04, S55]",
"Le taux d’emploi des 65 ans et plus passe de 25,2 % en 2022 à 26,0 % en 2025 : 9,43 millions de seniors travaillent. Avec la hausse du nombre de travailleurs étrangers qualifiés, deux signes sur quatre sont favorables. L’espérance de vie atteint 84,0 ans en 2024. [S02, S40, S41]",
"L’alliance américaine, le G7 et les grandes enceintes économiques donnent au Japon une voix au-delà de sa région. NHK WORLD-JAPAN porte cette voix à l’étranger, et le processus d’Hiroshima a mis l’encadrement de l’intelligence artificielle à l’agenda mondial. [S10, S11]",
"87,3 % de l’énergie consommée est importée en 2023. Sur 991,1 TWh d’électricité produits pendant l’exercice 2024, les renouvelables, hydraulique comprise, fournissent 23,1 % et le nucléaire 9,4 %. Les coupures vont de 6 minutes par an à Tokyo à 220 dans le Hokuriku. Depuis l’accident de Fukushima, qui avait arrêté tous les réacteurs en mai 2012, leur remise en service porte la hausse de l’autosuffisance. [S02, S14, S15, S56]",
"Le commandement interarmées créé le 24 mars 2025 est japonais : ce n’est pas une fusion avec les forces américaines. Le pays contrôle tout son territoire administré, sans insurrection. Le 31 mars 2026, un premier missile de frappe à distance, d’une portée d’environ mille kilomètres, devient opérationnel. D’avril à septembre 2026, les avions de chasse décollent 442 fois pour intercepter des appareils, contre 265 un an plus tôt. [S17, S49, S53]",
"Laboratoires financés, brevets et entreprises exportatrices forment une chaîne complète, de la formation à la vente. La recherche atteint 3,4 % du PIB en 2023. [S02, S18]",
"L’alternance est possible, la justice arbitre et la presse est concurrentielle. L’égalité de traitement reste en question : écarts selon le genre, l’origine et le type de contrat de travail. L’<a href=\"https://data.worldbank.org/indicator/SI.POV.GINI?locations=JP\">indice de Gini</a>, qui mesure les inégalités de revenus, vaut 32,3 en 2020 : une donnée trop ancienne pour décrire 2026. [S02, S21]",
"Recettes nationales, débouchés dispersés et réserves préservent les choix. Le commandement reste japonais, tandis que la dissuasion ultime et certains systèmes dépendent de l’allié. [S02, S04, S17]"
]
matrix='<details class="matrix-lite"><summary>Voir les neuf niveaux et trajectoires<span class="mx-chev">+</span></summary><div class="mx-grid mx"><div class="mx-head"><span>Niveau</span><span>Recul</span><span>Stable</span><span>Hausse</span></div>'
for cl,lab in [('n1','Solidement ancré'),('n2','Résilient sous contrainte'),('n3','Sous tension structurelle'),('n4','Fragile et dépendant')]:
 matrix+='<div class="mx-line '+cl+'"><div class="mx-lab">'+lab+'</div>'
 for tr in [-1,0,1]:
  matrix+='<div class="mx-cel" data-tendance="'+{-1:'Recul',0:'Stable',1:'Hausse'}[tr]+'">'+''.join('<span class="mx-chip '+cl+'"><span class="ar">'+{-1:'↘',0:'→',1:'↗'}[tr]+'</span>'+x['pillar']+' · '+data[x['pillar']]['t']+' <b>'+x['note'].replace('.',',')+'</b></span>' for x in sorted(props['pillars'],key=lambda x:float(x['note']),reverse=True) if accent_du_score(x['note'])==cl and x['trajectory']==tr)+'</div>'
 matrix+='</div>'
matrix+='</div><p>Aucun pilier en défaillance critique. L’énergie porte le niveau le plus bas ; l’économie vient ensuite.</p></details>'
sys.path.insert(0,str(R));from reecriture_jpn import TRX
ONE={'I':'Une dette très lourde, mais financée par l’épargne nationale ; des réserves qui protègent les paiements extérieurs.','II':'Une industrie profonde et diversifiée, plus forte dans la précision que dans la haute technologie.','III':'Le niveau reste élevé grâce aux capacités sanitaires, éducatives et professionnelles ; la baisse traduit l’érosion du renouvellement démographique.'}
PUB={
'I':('La note regarde si la croissance, les prix, la dette et les réserves laissent au pays de quoi encaisser un choc.','La dette publique dépasse deux fois la richesse produite en un an. Mais elle est en yens et détenue à près de 90 % par des résidents, ce qui limite le risque d’une fuite brutale des créanciers étrangers. La difficulté est ailleurs : avec la remontée des taux, la dette coûte plus cher à refinancer et les marges budgétaires se réduisent, alors que la croissance reste faible. [S06, S08]'),
'II':('Une note haute suppose une industrie diversifiée, qui conçoit autant qu’elle fabrique.','Automobile, machines-outils, équipements électriques, procédés : peu de pays égalent cette profondeur industrielle. Le Japon ne monte pas plus haut, car les produits de haute technologie pèsent moins dans ses exportations que chez les spécialistes de la pointe. [S02]'),
'III':('Une note haute suppose un pays qui compense son vieillissement : plus d’actifs âgés, de talents venus d’ailleurs, de productivité.','Le Japon compense en partie son vieillissement par le travail : 9,43 millions de personnes de 65 ans et plus travaillent en 2025, un record, et le nombre de travailleurs étrangers qualifiés a augmenté de 80 % en trois ans. Mais la compensation tient par l’emploi, pas par les naissances : avec 1,15 enfant par femme, elle a une limite. [S05, S40, S41]'),
'IV':('Une note haute suppose un acteur incontournable, des alliances solides et une voix entendue au-delà de ses frontières.','Le Japon siège là où se fixent les règles économiques, s’appuie sur une alliance solide et porte ses sujets au-delà de sa région, de sa télévision internationale à l’encadrement de l’intelligence artificielle. Il ne monte pas plus haut : mettre un sujet à l’agenda ne garantit pas que les autres États adoptent ses préférences. [S10, S11]'),
'V':('La note mesure ce que le pays doit importer pour fonctionner, et ce qui amortit cette dépendance.','Presque toute l’énergie vient de l’extérieur. Des stocks importants, des fournisseurs multiples, des réacteurs remis en service et un réseau très fiable amortissent cette dépendance sans l’effacer : le combustible manquant se paie au prix fort, il ne se produit pas. [S37]'),
'VI':('Une note haute suppose un pays qui contrôle son territoire, commande ses forces et prouve qu’il peut agir par ses propres moyens.','Le Japon en apporte la preuve : sa marine conduit une mission d’escorte au large de la Somalie, et ses avions de chasse interceptent avec leurs propres moyens les appareils qui approchent. La note ne monte pas plus haut, car la frappe à distance n’est que partiellement déployée. La dissuasion nucléaire, fournie par l’allié américain, est examinée avec l’autonomie stratégique. [S17, S49]'),
'VII':('Une note haute suppose une chaîne complète, de la formation à la vente, avec des positions de premier plan mondial.','La chaîne du savoir est complète et ses procédés s’exportent. Le prototype de puces de Rapidus montre que le laboratoire peut revenir vers la fabrication de pointe ; il ne prouve pas encore une production rentable. [S09]'),
'VIII':('Une note haute suppose des institutions qui tiennent ensemble dans la durée : alternance, justice, presse libre, administration qui sert chacun également.','L’alternance est possible, la justice arbitre et la presse enquête. Une question reste ouverte : l’égalité de traitement dans la durée, entre femmes et hommes, selon l’origine ou le type de contrat de travail. C’est ce qui retient le pays juste sous le niveau le plus haut.'),
}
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
for _p in list(_com.find_all('p')):
 if _p.get_text().startswith(('France à l’export','France à l’import')):_p.decompose()
_h=[h for h in _com.find_all(['h3','h4']) if h.get_text().startswith('La France et')]
assert len(_h)==1
_n=_h[0]
while _n is not None:
 _s=_n.find_next_sibling()
 _n.decompose()
 _n=_s if _s is not None and _s.name not in ('h2','h3') else None
parts.append(section('Commerce','Des marchés et des produits diversifiés','<p>Premier client : les États-Unis, 18,5 % des exportations en 2025, devant la Chine, 17,0 %. Premier fournisseur : la Chine, 23,6 % des importations. Pour l’énergie, les Émirats fournissent 37,8 % de la valeur du pétrole et des produits pétroliers importés et l’Australie 65,9 % du charbon. [S04, S05]</p><details class="reading-detail"><summary>Afficher le détail du commerce et des capitaux</summary><div class="reading-body">'+str(_com)+'</div></details>'))
parts.append(section('Réseaux','Les fonctions à maintenir',inner(sections[4])))
KEEP=('Force 1 ','Force 2 ','Force 4 ','Force 5 ','Faille 1 ','Faille 2 ','Faille 3 ','Faille 4 ','Faille 6 ')
bal=BS(inner(sections[6]),'html.parser')
for tile in list(bal.select('details.tile')):
 if not tile.h3.get_text().startswith(KEEP):tile.decompose()
for col in bal.select('.balance-col'):
 lab=col.select_one('.balance-title');n=len(col.select('details.tile'));lab.string=lab.get_text().split(' · ')[0]+' · '+str(n)
for intro in list(bal.find_all('p',recursive=False)):intro.decompose()
parts.append(section('Forces et failles','Les mécanismes qui comptent',str(bal)))
parts.append(section('Les verrous','Ce qui peut empêcher le pays de mobiliser ses forces',inner(sections[7])))
emp=BS(inner(sections[5]),'html.parser')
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
box=('<div class="fr-bloc" id="france"><div class="fr-label">'+_FLAG+'La France et le Japon</div><h3 class="fr-titre">Des liens denses, sans pouvoir de blocage démontré</h3>'
'<p class="fr-intro">La France pèse peu dans le commerce japonais, à peine 1,6 % de ses achats. Elle y compte davantage par ses capitaux et ses entreprises installées sur place, et par une coopération ancienne sur l’atome.</p><ul class="fr-vignettes">'
+_vign('M7 7h11l-3-3M17 17H6l3 3','Échanges de biens, 2025','17,8','milliards d’euros','Déficit de 980 millions d’euros pour la France, contre 436 millions en 2024. La France est le 4<sup>e</sup> fournisseur européen du Japon, après l’Allemagne, l’Italie et la Suisse ; elle lui vend d’abord du cuir et de la maroquinerie, des avions et des boissons. [S61]')
+_vign('M3 21h18M5 21V10l7-5 7 5v11M9 21v-6h6v6','Investissements français, fin 2024','15,9','milliards d’euros','Stock investi au Japon selon la Banque de France, 20 % de moins qu’en 2020. Tokyo classe pourtant la France 5<sup>e</sup> investisseur étranger du pays. Dans l’autre sens, les entreprises japonaises ont investi 13,4 milliards d’euros en France. [S29, S62]')
+_vign('M4 21V8l5-3v16M9 21V3l6 3v15M15 21v-9l5 2v7','Entreprises françaises, 2023','465','filiales','Près de 57,000 salariés et 28 milliards d’euros de chiffre d’affaires au Japon. [S62]')
+'</ul><div class="fr-sous">Ce qui relie les deux pays</div><ul class="fr-lignes">'
+_ligne('M10 14a4 4 0 0 0 5.66 0l3-3a4 4 0 0 0-5.66-5.66l-1 1M14 10a4 4 0 0 0-5.66 0l-3 3a4 4 0 0 0 5.66 5.66l1-1','Une coopération : l’atome et la défense.','Le 1<sup>er</sup> avril 2026, à Tokyo, les deux pays prévoient des études communes sur le retraitement du combustible nucléaire usé et sur les réacteurs de nouvelle génération. Le même jour, ils signent une feuille de route sur la défense ; un officier japonais rejoint le Commandement de l’espace français à partir de juillet 2026. [S63, S64]')
+_ligne('M12 3l7 3v6c0 4-3 7-7 9-4-2-7-5-7-9V6l7-3Z','Une inquiétude commune : les minerais critiques.','Les deux pays se disent préoccupés par les restrictions d’exportation de minerais critiques et signent une feuille de route pour diversifier leurs approvisionnements, notamment en terres rares. Aucune rivalité de premier plan n’est documentée entre eux. [S63]')
+_ligne('M12 3v18M5 7h14M5 7l-3 7a4 4 0 0 0 6 0L5 7Zm14 0-3 7a4 4 0 0 0 6 0l-3-7Z','Ce que le Japon pèse pour la France : un partenaire de premier rang en Asie.','12<sup>e</sup> partenaire commercial de la France, il est son 2<sup>e</sup> client et son 2<sup>e</sup> fournisseur en Asie-Océanie, et reçoit 1,4 % des exportations françaises. [S62]')
+'</ul><p class="fr-lecture">Ces liens sont réels, mais les sources consultées ne montrent pas que la France puisse bloquer une fonction vitale japonaise. Elle n’est donc pas cotée à part de l’Union européenne, qui la comprend.</p></div>')
EMP_PUB={'États-Unis': 'Les États-Unis protègent le Japon, entretiennent une partie de ses armes et restent son premier client : ils peuvent peser à la fois sur sa sécurité et sur ses ventes. En février 2026, les premiers projets d’un vaste programme d’investissement japonais aux États-Unis montrent que ces leviers se négocient ensemble. L’armée japonaise reste pourtant commandée par Tokyo, et le montant promis n’est pas un montant versé. [S04, S17, S24]', 'Chine': 'Premier fournisseur, avec près d’un quart des importations, et deuxième client, la Chine peut gêner certaines chaînes d’approvisionnement, et sa pression en mer renchérit les choix de défense. Ses contrôles sur les terres rares en sont l’exemple le plus suivi. Mais un gros volume d’échanges ne prouve pas que tout ce qu’elle vend est irremplaçable, et une menace de restriction n’est pas une rupture. [S04, S17]', 'Émirats arabes unis': 'Les Émirats livrent plus du tiers de la valeur du pétrole et des produits pétroliers importés par le Japon en 2025. Ce pétrole se remplace pourtant, plus cher et avec délai, par d’autres producteurs et par les stocks, qui couvrent 201 jours de consommation au 17 novembre 2026. Le vrai danger vient du détroit d’Ormuz, examiné avec les verrous ; une partie du brut émirien sort d’ailleurs par un port situé hors du détroit. [S04, S38, S39, S60]', 'Australie': 'L’Australie fournit les deux tiers du charbon et plus du tiers du gaz achetés par le Japon. Pendant la crise de 2026, elle a fait partie des fournisseurs de remplacement. Elle pèse par ce qu’il faudrait remplacer, sans avoir jamais exercé de pression politique. [S04, S39]'}
EMP_PARA=[('Qui arme', '<strong>Qui arme, munitionne et entretient ?</strong> Le Japon dispose de sa propre industrie de défense, mais une partie de ses systèmes dépend de l’entretien américain. Les stocks de munitions et les délais de remplacement ne sont pas documentés. [S17]'), ('Qui remplit', '<strong>Qui remplit l’assiette ?</strong> Le Japon produit 38 % des calories qu’il consomme : presque tout son riz, mais seulement 16 % de son blé. Les États-Unis fournissent près de 60 % de ses céréales importées. L’origine des engrais, des semences et des médicaments n’est pas documentée. [S04, S05, S30]'), ('Guichet', '<strong>Qui tient les finances et les réseaux ?</strong> Le Japon ne dépend d’aucun prêt du FMI, et aucun opérateur étranger ne contrôle un réseau national vital.')]
for _p in list(emp.find_all('p')):
 if _p.get_text().startswith(('L’intensité, de 1 à 5', 'Intensités de 1 à 5')):_p.decompose()
emp.insert(0,BS('<p>Une emprise ne se mesure pas au volume des échanges, mais à la difficulté de se passer d’un partenaire. Un fournisseur important peut être remplacé ; une technologie indispensable ou une garantie militaire le sont beaucoup moins facilement.</p>','html.parser'))
for _li in emp.select('li.emp-carte'):
 _nom=_li.select_one('.emp-nom').get_text()
 if _nom in EMP_PUB:
  _q=_li.select_one('p.emp-meca');_q.clear();_q.append(BS(EMP_PUB[_nom],'html.parser'))
  for _l in _li.select('p.emp-limite'):_l.decompose()
_vus=0
for _p in emp.find_all('p'):
 for _k,_v in EMP_PARA:
  if _p.get_text().startswith(_k):_p.clear();_p.append(BS(_v,'html.parser'));_vus+=1
assert _vus==len(EMP_PARA),_vus
for _n in emp.select('p.emp-note'):_n.decompose()
_autres=[_p for _p in emp.find_all('p') if _p.get_text().startswith(('Qui arme','Qui remplit','Qui tient les finances'))]
assert len(_autres)==3,len(_autres)
_li=BS('<li class="emp-carte emp-autres"><div class="emp-tete"><span class="emp-autres-picto">'+_ic('M4 6h16M4 12h16M4 18h10','fr-picto')+'</span><strong class="emp-nom">Autres dépendances</strong></div><ul aria-label="Domaines" class="emp-domaines"><li>Défense</li><li>Alimentation</li><li>Finances et réseaux</li></ul></li>','html.parser')
for _p in _autres:
 _p.extract();_p['class']=['emp-meca'];_li.li.append(_p)
emp.select_one('ol.emp-grille, ul.emp-grille').append(_li)
for _fc in emp.select('figcaption.emp-legende'):
 _fc.string='Emprises extérieures · estimations de l’analyse, de 1 à 5'
assert sum(1 for _k in EMP_PUB if _k in str(emp))==len(EMP_PUB)
emp.select_one('figure.emp').insert_after(BS(box,'html.parser'))
parts.append(section('Emprises extérieures','Qui dispose d’un levier',str(emp).replace('Un fournisseur de pétrole','Pétrole')))
parts.append(section('Voisinage','La proximité pèse sur les choix','<div class="mapwrap">'+(R/'carte-voisinage.svg').read_text()+'</div><p class="mapcap">Contours Natural Earth, projection Equal Earth. Les plus petites îles n’apparaissent pas toutes ; ces contours ne valent pas délimitation juridique.</p>'+inner(sections[8])))
scen=inner(sections[9]);scen=re.sub(r'<p>Aucune automatisation.*?</p>','',scen,flags=re.S)
parts.append(section('Bascules','Ce qui changerait la donne',scen))
verdoc=BS(inner(sections[10]),'html.parser')
for node in list(verdoc.find_all('p')):
  if node.get_text().startswith(('Les arbitrages du 30 novembre','Ce qui reste n.d.')):node.decompose()
for node in list(verdoc.select('ul')):node.decompose()
ver=str(verdoc);ver=re.sub(r' Il compense la rareté.*?fournisseurs de remplacement\.',' Ses compensations, le travail des aînés, l’alliance américaine, les stocks de pétrole, ont un coût et une durée.',ver,count=1,flags=re.S)
assert 'Ses compensations' in ver
parts.append(section('Verdict','Payer ne suffit pas à faire passer un détroit',ver+'<p class="thesis">La question japonaise n’est pas celle de la disparition de sa puissance, mais de la durée pendant laquelle elle pourra entretenir les conditions de son exercice.</p>'))
met=(S/'assets/methode-bareme.html').read_text()+ '<p><b>Comment on arrive à 3,8/5.</b> Les neuf notes sont pondérées selon la Grille SAPERE v3.2, dont les règles de notation sont celles de la v3.1 ; une comparaison avec une fiche notée en v3 doit le signaler. '+rule+' Les notes sont I 3,2 ; II 3,9 ; III 3,8 ; IV 4,2 ; V 2,7 ; VI 4,1 ; VII 4,5 ; VIII 3,9 ; IX 3,6. Aucun classement régional n’est encore publié pour l’Asie de l’Est.</p><p><b>La règle commune de la dette.</b> Depuis le 30 novembre 2026, une dette publique supérieure à 70 % du PIB reste un signal de fragilité dans toutes les fiches, mais sa gravité est atténuée si la dette est en monnaie nationale, détenue surtout par des résidents et finançable sans tension. Les seuils chiffrés de ces trois conditions sont encore provisoires. Elle joue pour le Japon : sa dette dépasse 200 % du PIB, mais elle est libellée en yens et ses titres sont détenus à près de 90 % par des résidents. Sans cette modulation, le pilier Économie serait noté 2,8 au lieu de 3,2.</p><p><b>Les limites du score et les verrous.</b> Le score est une moyenne pondérée : une bonne note peut en compenser une mauvaise, et le calcul ne mesure pas les dépendances entre piliers. Chaque fiche recherche donc les verrous documentés qui empêchent ou pourraient empêcher le pays de mobiliser ses forces, et les moyens dont il dispose pour les desserrer. Ce diagnostic éclaire le score sans le modifier. En l’absence de verrou démontré, la fiche le dit.</p>'+(S/'assets/methode-piliers.html').read_text()
met+='<p>'+next(x for x in sections[11].find_all('p',recursive=False) if x.get_text().startswith('Comment lire la trajectoire')).decode_contents()+'</p>'
parts.append(section('Méthode','Comprendre les deux chiffres','<details class="reading-detail"><summary>Méthodologie et limites</summary><div class="reading-body">'+met+'</div></details>'))
footer='<footer class="section"><div class="sapere-stamp signature">Grille SAPERE v3.2 · '+dates+'</div></footer>'
parts.append(footer+'</article>');public=''.join(parts)
sys.path.insert(0,'/home/user/ffpub');import reecriture as RW;from reecriture_jpn import TABLE,SIGLES,SIMPLES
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
public,ordered=appels_html(public,'jpn',section,footer)
# Ancres de plages scindées ; sources regroupées affichées en entier.
public=re.sub(r'<a href="#jpn-src-(\d+)">(\d+)-(\d+)</a>',lambda m:'<a href="#jpn-src-'+m[2]+'">'+m[2]+'</a>-<a href="#jpn-src-'+m[3]+'">'+m[3]+'</a>',public)
_multi={src['links'][0]['url']:src['links'][1:] for src in registry if len(src.get('links') or [])>1}
def _complete(m):
 extra=_multi.get(m[2])
 if not extra:return m[0]
 return m[0][:-5]+''.join(' · <a href="'+l['url']+'" target="_blank" rel="noopener">'+l['label']+'</a>' for l in extra)+'</li>'
public=re.sub(r'<li id="(jpn-src-\d+)"><a href="([^"]*)"[^>]*>.*?</a></li>',_complete,public)
public=re.sub(r'</sup>(\s*)<sup class="ref">','</sup>,<sup class="ref">',public)
_RANGS={'PIB nominal': '4', 'PIB en PPA': '5'}
for _lab,_r in _RANGS.items():
 public=re.sub(r'(<div class="kpi-label">(?:<span[^>]*>)?'+re.escape(_lab)+r'(?:</span>)?</div>)<div class="kpi-text"><strong>(.*?)</strong></div>',r'\1<div class="kpi-value">\2</div>',public,count=1)
 public=re.sub(r'(<div class="kpi-label">(?:<span[^>]*>)?'+re.escape(_lab)+r'(?:</span>)?</div><div class="kpi-value">.*?</div>)',lambda m:m[1]+'<div class="kpi-rank">'+_r+'<sup>e</sup> rang mondial</div>',public,count=1)
_LIGNES={'Exportations de marchandises': '738 Mds $ · 6<sup>e</sup> exportateur mondial', 'Importations de marchandises': '757 Mds $ · 8<sup>e</sup> importateur mondial', 'Exportations de services commerciaux': '243 Mds $ · 11<sup>e</sup> exportateur mondial', 'Importations de services commerciaux': '266 Mds $ · 10<sup>e</sup> importateur mondial'}
for _lab,_l in _LIGNES.items():
 public=re.sub(r'(<div class="kpi-label">'+re.escape(_lab)+r'</div>)<div class="kpi-text"><strong>(.*?)</strong></div>',r'\1<div class="kpi-value">\2</div>',public,count=1)
 public=re.sub(r'(<div class="kpi-label">'+re.escape(_lab)+r'</div><div class="kpi-value">.*?</div>)',lambda m:m[1]+'<div class="kpi-rank">'+_l+'</div>',public,count=1)
_QUALIF={'Réserves de change':('v-bon','Très confortable','Plus de quatre fois le seuil de 3 mois'),'Recherche et développement':('v-bon','Un effort soutenu','Devant l’Allemagne et la France'),'Dépendance énergétique':('v-alerte','Une dépendance très élevée','Bien au-delà de l’Allemagne'),'Autosuffisance alimentaire':('v-alerte','La plus faible des pays comparés','Dernier des neuf pays riches comparés par Tokyo')}
for _lab,(_c,_q,_r) in _QUALIF.items():
 public,_n=re.subn(r'(<div class="kpi-label">'+re.escape(_lab)+r'</div><div class="kpi-value">.*?</div>)',lambda m:m[1]+'<div class="kpi-rank"><span class="kpi-verdict '+_c+'">'+_q+'</span> '+_r+'</div>',public,count=1)
 assert _n==1,_lab
assert public.count('kpi-rank">')==10
_n=public.count('<li id="'+'jpn'+'-src-')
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
public=chapeau_cartes(public,[('III','Moins d’habitants, plus d’actifs'),('V','Des usines d’excellence, un pétrole lointain')])
_ref12=re.search(r'Les achats de services dépassent.*?(<sup class="ref">.*?</sup>)',public).group(1)
public=reperes_cartes(public,'<strong>Périmètre des services commerciaux.</strong> Les rangs comptent les États membres de l’Union européenne séparément, échanges intra-européens inclus. Le déficit des services n’est pas additionné au déficit douanier des marchandises pour calculer un solde total.'+_ref12)
for _q in ('Qui arme, munitionne et entretient ?','Qui remplit l’assiette ?'):
 assert public.count('<p class="emp-meca">'+_q)==1,_q
 public=public.replace('<p class="emp-meca">'+_q,'<p class="emp-meca"><strong>'+_q+'</strong>')
public=six_idees_cartes(public,['puce','horloge','billet','personnes','bouclier','vague'])
public=trajectoire_cartes(public,('Du Meiji à l’alliance américaine','Ouvert de force au commerce occidental au milieu du XIX<sup>e</sup> siècle, le Japon se modernise à marche forcée à partir de 1868, puis se lance dans l’expansion coloniale et la guerre. Vaincu en 1945, occupé par les États-Unis jusqu’en 1952, il adopte en 1947 une constitution qui renonce à la guerre et lie sa sécurité à Washington par le traité de 1951, révisé en 1960. Sa reconstruction en fait la deuxième économie mondiale de 1968 à 2010.'))
public=menu(public)
assert public.count('<a href="#emprises">Emprises</a>')==1
public=public.replace('<a href="#emprises">Emprises</a>','<a href="#emprises">Emprises</a><a href="#france">France</a>')
public=ivoire(public)
_o='<p>Rupture extérieure constatée selon les sources du dossier, mais aucun verrou systémique intérieur matérialisé à la date d’observation : les amortisseurs nationaux ont jusqu’ici préservé la continuité des approvisionnements.</p>'
assert public.count(_o)==1
public=public.replace(_o,'<p><strong>Un choc venu de l’extérieur, aucun blocage intérieur.</strong> La fermeture d’Ormuz a été subie et amortie par les stocks ; rien, à l’intérieur du pays, n’empêche pour l’instant de mobiliser ses forces.</p>')
public=verrous_etapes(public)
_o='<p><strong>Ce qui changerait la donne.</strong> Un retour durable'
assert public.count(_o)==1
public=public.replace(_o,'<p>Un retour durable')
public=bascules_cartes(public)
for _a,_b in [('mais le système tient par ses propres moyens.','mais le système dispose de moyens suffisants pour faire face à ses principales contraintes.'),('Il cède si elle cède.','Sa continuité peut être compromise si cette dépendance est interrompue.'),('le pays tient par une béquille, et cède si elle cède','le pays tient par une béquille, et sa continuité peut être compromise si elle est interrompue')]:
 assert _a in public,_a
 public=public.replace(_a,_b)
public=RW.renumeroter(RW.infobulles(RW.nombres(public),SIGLES)).replace('<details class="tile','<details open class="tile')
import gabarit_ff as GF
# pilier parent de chaque carte, dans la numérotation publique
PILIERS_FF={'Force 1':'II','Force 2':'III','Force 3':'I','Force 4':'VI','Faille 1':'V','Faille 2':'III','Faille 3':'I','Faille 4':'VI','Faille 5':'V'}
public=GF.appliquer(public,PILIERS_FF)
_g=GF.controler(public);print('gabarit Forces et failles : '+('conforme' if not _g else ' ; '.join(_g)))
assert not [x for x in _g if not x.startswith('plage :')],_g
# La source du classement du PIB porte ses deux liens : nominal et PPA (relecture du 30 novembre 2026)
_nom='https://www.worldometers.info/gdp/gdp-by-country/?year=2025&amp;region=worldwide'
_ppa='https://www.worldometers.info/gdp/gdp-by-country/?metric=ppp&amp;region=worldwide&amp;year=2025'
_m=re.search(r'(<li id="jpn-src-\d+"><a href="'+re.escape(_nom)+r'"[^>]*>[^<]*</a>)',public)
assert _m and public.count(_m[1])==1
public=public.replace(_m[1],_m[1]+' ; <a href="'+_ppa+'" rel="noopener noreferrer" target="_blank">PIB en PPA 2025</a>')
(R/'jpn-volet1.html').write_text(public)
(R/'rangs.txt').write_text('# Aucun pays classé : série en cours, aucun classement publié.\n')
(R/'jpn-pivots.txt').write_text('3,8\n206,8\n88,1\n1,15\n70,04\n704\n')
env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONPATH='')
cmd=[sys.executable,str(S/'scripts/derive-public.py'),'--fiche','jpn-fiche.json','--volet1','jpn-volet1.html','--css1','jpn-public.css','--sortie','Claude-Sapere_JPN_Public_2026-11-30.html','--volet2','template','--arrete','2026-11-30','--revise','2026-11-30']
run=subprocess.run(cmd,cwd=R,env=env,capture_output=True,text=True);(R/'controles/derivation.txt').write_text(run.stdout+'\n'+run.stderr);print(run.stdout+run.stderr);run.check_returncode()
subprocess.run([sys.executable,str(S/'scripts/apercu-export.py'),'--public',str(R/'Claude-Sapere_JPN_Public_2026-11-30.html'),'--sortie',str(R/'Apercu-Japon.html'),'--titre','Japon'],env=env,check=True)

preview=R/'Apercu-Japon.html'
preview.write_text(preview.read_text().replace('</head>','<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&amp;display=swap"></head>'))

import sys as _sys
_sys.path.insert(0,'/home/user/skill-ff/scripts')
from controle_milliers import controle as _ctl_milliers
_cm=_ctl_milliers([str(R/'Claude-Sapere_JPN_Public_2026-11-30.html'),str(R.parent/'SAPERE_JPN_Master_2026-11-30.md')])
assert not _cm, _cm
print('séparateur des milliers : conforme')
