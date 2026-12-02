"""Réécriture publique de la fiche Corée du Sud (même méthode que Taïwan et le Japon, 30 novembre 2026).
Clés : début du texte d'origine (après l'étiquette en gras éventuelle)."""

TABLE = [
 # Repères
 ('1,88 millier de milliards de dollars', '1,882 Mds $'),
 ('2025, dollars courants, FMI', 'Près de mille neuf cents milliards de dollars : treizième économie mondiale en 2025 selon le FMI, derrière le Brésil et l’Espagne. Montant en dollars courants, au taux de change du marché.'),
 ('3,39 milliers de milliards de dollars internationaux', '3,395 Mds $'),
 ('2025, parité de pouvoir d’achat, même édition', 'Près de trois mille quatre cents milliards de dollars internationaux : quatorzième économie mondiale en 2025 selon le FMI. Calculé en parité de pouvoir d’achat, qui corrige les écarts de prix entre pays, ce montant ne se compare pas au PIB nominal.'),
 ('709,4 milliards de dollars', '2,7 %'),
 ('2025, douanes coréennes, bulletin du 26 janvier', 'Part des exportations mondiales de marchandises en 2025, selon l’OMC ; la Corée était sixième exportateur en 2024. Les douanes coréennes comptent 709,4 milliards de dollars.'),
 ('631,8 milliards de dollars', '2,4 %'),
 ('149 milliards de dollars', '1,6 %'),
 ('Même source et même classement : 2,1 %', 'Part des importations mondiales de services commerciaux en 2025, même source. Les achats de services dépassent les ventes d’environ 34 milliards de dollars.'),
 ('183 milliards de dollars', '2,1 %'),
 ('2025, estimations OMC-CNUCED', 'Part des exportations mondiales de services commerciaux en 2025, estimation de l’OMC et de la CNUCED. La puissance exportatrice coréenne s’affirme davantage dans les marchandises que dans les services.'),
 ('Même édition et même périmètre ; l’excédent', 'Part des importations mondiales de marchandises en 2025, selon l’OMC. La Corée vend plus de marchandises qu’elle n’en achète : l’excédent atteint environ 78 milliards de dollars.'),
 # Commerce
 ('Les tableaux portent sur l’année 2025', 'Montants en milliards de dollars pour 2025, marchandises seules, d’après les douanes coréennes ; l’Union européenne est comptée comme un bloc. La dernière colonne donne le principal produit échangé avec chaque partenaire.'),
 # Réseaux : nombres sans ambiguïté (relectures du 30 novembre 2026)
 ('En 2024, 102,847 km de routes', 'En 2024, près de cent trois mille kilomètres de routes sont revêtus, sur cent sept mille ouverts à la circulation, soit 95,7 % ; les tronçons non encore ouverts sont exclus du calcul. Les autoroutes en forment 5,151 km. En 2020, la part revêtue comparable était de 94,1 %.'),
 ('Korail exploite 4,272 km', 'Korail exploite 4,272 km de lignes en 2024, contre 4,093 en 2020 ; ce périmètre exclut l’opérateur SR. Aucun transit ferroviaire commercial régulier ne relie le Sud au continent par le Nord : pour le commerce, la péninsule fonctionne comme une île.'),
 ('Le port de Busan traite', 'Le port de Busan traite 24,9 millions d’équivalents vingt pieds en 2025, dont 10,8 millions pour les échanges coréens et 14,1 millions en transbordement. Ce rôle de plateforme régionale dépasse le seul commerce national.'),
 ('La commission coréenne de protection des données documente', 'La commission coréenne de protection des données documente en août 2025 une fuite chez SK Telecom touchant plus de 23 millions d’utilisateurs. L’incident révèle une faille de protection des données chez un opérateur national ; il ne dit rien de la fiabilité électrique ni d’un contrôle étranger du réseau.'),
 ('Les notifications d’investissement étranger', 'En 2025, les investisseurs étrangers annoncent 36,1 milliards de dollars de projets en Corée ; 18,0 milliards entrent effectivement. Les États-Unis en annoncent 9,8, l’Union européenne 6,9, le Japon 4,4 et la Chine 3,6. Le stock total d’investissements étrangers n’est pas documenté dans cette fiche.'),
]

SIGLES = [
 ('PIB nominal', 'Produit intérieur brut mesuré en dollars courants, au taux de change du marché.'),
 ('PIB en PPA', 'PIB en parité de pouvoir d’achat : corrigé des écarts de prix entre pays, il compare ce que l’on peut réellement acheter.'),
 ('PPA', 'Parité de pouvoir d’achat : conversion qui corrige les écarts de prix entre pays.'),
 ('PIB', 'Produit intérieur brut : la valeur de tout ce qui est produit dans le pays en un an.'),
 ('FMI', 'Fonds monétaire international.'),
 ('OMC', 'Organisation mondiale du commerce.'),
 ('CNUCED', 'Conférence des Nations unies sur le commerce et le développement.'),
 ('OMPI', 'Organisation mondiale de la propriété intellectuelle, qui publie chaque année le classement mondial de l’innovation.'),
 ('OCDE', 'Organisation de coopération et de développement économiques, qui réunit trente-huit pays.'),
 ('KEPCO', 'Korea Electric Power Corporation, l’entreprise publique de l’électricité.'),
 ('KNOC', 'Korea National Oil Corporation, l’entreprise publique chargée des réserves pétrolières.'),
 ('Korail', 'Compagnie publique des chemins de fer coréens.'),
 ('Worldometer', 'Site qui compile des statistiques publiques ; il reprend ici les tableaux du FMI sans les produire.'),
 ('Lowy Institute', 'Centre de recherche australien qui mesure chaque année la puissance des pays d’Asie.'),
 ('Institut Lowy', 'Centre de recherche australien qui mesure chaque année la puissance des pays d’Asie.'),
 ('Freedom House', 'Organisation américaine qui note chaque année les libertés politiques et civiles.'),
 ('Arirang', 'Chaîne publique coréenne de télévision internationale, diffusée en anglais.'),
 ('KF-21', 'Avion de combat conçu et produit en Corée du Sud.'),
 ('F414', 'Moteur d’avion de combat de l’américain GE, produit en Corée sous licence.'),
 ('Hanwha', 'Groupe industriel coréen, présent dans la défense, la construction navale et l’énergie.'),
 ('équivalents vingt pieds', 'Unité de mesure des conteneurs : un conteneur standard de vingt pieds, environ six mètres.'),
 ('SJC2', 'Southeast Asia-Japan Cable 2, câble sous-marin entre l’Asie de l’Est et l’Asie du Sud-Est.'),
 ('BOK-Wire+', 'Système de paiement entre banques géré par la Banque de Corée.'),
 ('commandement combiné', 'Commandement des forces coréennes et américaines réunies, dirigé en temps de guerre par un général américain.'),
 ('Fujairah', 'Port émirien sur le golfe d’Oman, hors du détroit d’Ormuz.'),
 ('Yanbu', 'Port saoudien sur la mer Rouge, au bout de l’oléoduc Est-Ouest.'),
 ('Wonsan', 'Port de la côte est de la Corée du Nord.'),
 ('NEC', 'Groupe japonais d’électronique et de télécommunications, constructeur de câbles sous-marins.'),
 ('GE', 'General Electric, groupe américain ; sa branche GE Aerospace fabrique des moteurs d’avion.'),
 ('SK Telecom', 'Premier opérateur coréen de téléphonie mobile, filiale du groupe SK.'),
 ('SK Broadband', 'Opérateur coréen d’internet fixe, filiale du groupe SK.'),
 ('SK hynix', 'Deuxième fabricant coréen de puces mémoire, filiale du groupe SK.'),
 ('chaebols', 'Grands conglomérats familiaux coréens, comme Samsung, Hyundai, SK ou LG.'),
 ('Agence internationale de l’énergie', 'Organisation de pays consommateurs qui coordonne notamment les réserves de pétrole d’urgence.'),
]

TRX = {
 'I': '2020 → 2025 : l’activité se rétablit mais la croissance retombe à 1,1 % en 2025 ; les réserves passent de 9,4 à 6,5 mois d’importations ; l’inflation reste contenue. Stable : les gains compensent les pertes.',
 'II': '2020 → 2024 : la fabrication passe de 25,7 % à 26,6 % du PIB, la haute technologie de 35,6 % à 36,3 % des exportations industrielles. En hausse.',
 'III': '2020 → 2025 : les 65 ans et plus passent de 15,8 % à 20,3 % de la population et la fécondité de 0,84 à 0,80 enfant par femme ; l’espérance de vie progresse légèrement. En recul.',
 'IV': '2020 → 2025 : le score d’influence diplomatique du Lowy Institute passe de 65,7 à 66,5, un gain inférieur aux deux points qui signalent une hausse. Stable.',
 'V': '2020 → 2023 : la part d’énergie importée passe de 84,5 % à 84,6 % ; les coupures restent inférieures à dix minutes par client et par an. Stable. Le choc de 2026 n’a pas encore de bilan annuel comparable.',
 'VI': '2020 → 2026 : la flèche mesure la capacité de protection face aux menaces, pas seulement les moyens militaires. Des tirs de courte portée de 2020, la Corée du Nord passe aux tirs intercontinentaux de 2024, à une coopération militaire avec la Russie et à la salve d’octobre 2026. En recul, sans perte de territoire.',
 'VII': '2020 → 2026 : le pays passe du 10e au 4e rang mondial de l’innovation, un progrès réel, et la recherche de 4,5 % à 4,9 % du PIB (2023). La flèche reste pourtant « stable » : la série ne retient une hausse qu’à partir d’un gain de dix places. Elle traduit le barème, pas une absence de progrès.',
 'VIII': '2020 → 2026 : Freedom House attribue 83 points sur 100 aux deux dates ; la crise de 2024-2025 a été résolue par les institutions. Stable.',
 'IX': '2020 → 2025 : le premier client passe de 25,9 % à 18,4 % des exportations, les réserves de 9,4 à 6,5 mois d’importations ; le commandement de guerre n’est pas transféré. Stable : les gains compensent les pertes.',
}

SIMPLES = [
 ('le pays absorbe un choc sans vaciller', 'capacités éprouvées et amortisseurs importants face aux chocs ; les vulnérabilités résiduelles restent à examiner'),
 ('Capacités prouvées sur la durée. Le pays absorbe les chocs sans risque de basculement.', 'Capacités éprouvées et amortisseurs importants face aux chocs ; les vulnérabilités résiduelles restent à examiner.'),
 (' (arrondi)', ''),
 ('Acteurs décrits sans cote autonome.', 'Acteurs sans cote.'),
 ('Un ouvrage identifié, une fonction modeste', 'Un canal, pas une artère'),
 # Traces de contrôle laissées au MASTER (relectures du 30 novembre 2026)
 (' Note inchangée par la grille v3.1.', ''),
 (' Note retenue par l’auteur le 29 septembre 2026, inchangée par la grille v3.1.', ''),
 (' Arbitrage de l’auteur du 30 novembre 2026 ; l’analyse préparatoire, en grille v3, proposait 2,8 sur la seule croissance de 2025.', ''),
 (' Arbitrage de l’auteur du 30 novembre 2026 ; l’analyse préparatoire proposait 3,2.', ''),
 (' Arbitrage de l’auteur du 30 novembre 2026 ; l’analyse préparatoire, en grille v3, proposait 4,2.', ''),
 ('L’intensité passe de 3, dans l’analyse préparatoire, à 2 en application de la définition commune.', 'L’intensité est de 2, en application de la définition commune.'),
 ('La grille v3.1 ne fait plus', 'La grille ne fait plus'),
 ('Depuis la grille v3.1, le niveau', 'Le niveau'),
 ('Une connexion partagée, des règlements nationaux', 'Des câbles partagés, des paiements nationaux'),
]
