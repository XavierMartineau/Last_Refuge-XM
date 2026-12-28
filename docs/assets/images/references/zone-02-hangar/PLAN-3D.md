# Zone 02 — hangar militaire souterrain : cahier de construction 3D

## Objectif

Construire une zone d'escape room militaire souterraine, immense, blindée,
fonctionnelle et intacte malgré la fin du monde à l'extérieur. Elle relie
l'accueil de la zone 01 au bunker de la zone 03. Les images de ce dossier sont
des références d'ambiance générées séparément : leurs portes, véhicules, pièces et
proportions ne constituent pas des vues garanties d'un même modèle. Ce document
fait foi pour la géométrie ; adapter les images au plan et non l'inverse.

Il s'agit d'une **spécification**, pas d'un modèle 3D déjà construit. Les
dimensions ci-dessous sont des propositions de conception, en mètres, à
valider en jeu. Le complexe comprend un grand hangar, 36 pièces numérotées,
trois salles d'aviation supplémentaires, quatre voies de circulation et un
accès souterrain depuis la rue. La route de conduite et la piste 02-B sont des
blocs distincts et ne font pas partie des 36 pièces.

## Repère et enveloppe

- Utiliser un repère horizontal X/Z, le sol fini à Y = 0 ; nord = Z négatif.
- Enveloppe intérieure : X de 0 à 160 m et Z de 0 à 128 m.
- Hangar central : X 24 à 136 m, Z 32 à 96 m, soit **112 × 64 m** ;
  hauteur libre 20 m. Voûte en béton renforcé, nervures d'acier, chemins de
  câbles, conduites, passerelles et ponts roulants.
- Circulations : couloir nord X 8–152, Z 24–32 ; couloir sud X 8–152,
  Z 96–104 ; voie ouest X 8–24, Z 32–96 ; voie est X 136–152, Z 32–96.
  Les quatre se raccordent aux angles et entourent le hangar.
- Une salle d'aviation supplémentaire `37`, plus grande encore, prolonge le
  complexe à l'est : X 160–400 m et Z -16–144 m, soit **240 × 160 m** avec
  55 m de hauteur libre. Elle est reliée à la voie est par une porte de
  service véhicules de 8 × 6 m, centrée sur Z = 64. Un sas horizontal de
  8 m de long traverse la bande X 152–160 m.
- Une seconde salle d'aviation `38` accueille le bombardier : X 160–400 m,
  Z 160–320 m, hauteur
  libre 55 m. Un passage de service de 8 × 6 m relie les salles 37 et 38,
  centré sur X = 280 m, à travers la bande Z 144–160 m.
- Une troisième salle d'aviation `39` accueille les autres aéronefs :
  X 416–656 m, Z 160–320 m, hauteur libre 55 m. Un passage de service de
  8 × 6 m la relie à la salle 38, centré sur Z = 240 m, à travers la bande
  X 400–416 m. Définir les places de stationnement une fois les dimensions des
  avions arrêtées. Les passages de service ne permettent pas le transfert des
  grands avions ; les sorties des salles 38 et 39 restent à concevoir.
- Les pièces occupent deux rangées de part et d'autre : nord extérieur
  Z 0–12, nord intérieur Z 12–24 ; sud intérieur Z 104–116, sud extérieur
  Z 116–128. Chaque rangée comporte neuf cellules de 16 × 12 m :
  colonne 1 X 8–24, colonne 2 X 24–40, etc., jusqu'à colonne 9 X 136–152.
  Hauteur libre des pièces : 5 m ; les épaisseurs de murs et dégagements sont
  à prévoir **à l'intérieur** des cellules, sans modifier l'emprise du plan.
- Au nord, chaque pièce intérieure 10–18 possède une porte vers le couloir
  nord et une porte vers la pièce extérieure 01–09 de la même colonne. Au sud,
  chaque pièce intérieure 19–27 possède une porte vers le couloir sud et une
  porte vers la pièce extérieure 28–36 de la même colonne. Aucun accès ne
  traverse une pièce voisine : 10 relie 01, 11 relie 02, etc. ; 19 relie 28,
  20 relie 29, etc. Les portes intérieures font 1,4 × 2,5 m de passage libre.
- Entre hangar et circulations : deux portes piétonnes sur chacun des quatre
  côtés ; placer leurs ouvertures à au moins 4 m des angles. Une porte
  véhicules de 8 × 6 m relie le hangar à chacune des voies est et ouest.
  Aucune ouverture ne doit tomber sur une colonne ou un rayonnage.

## Carte schématique

Cartes en images : [ensemble des hangars](17-cartes/01-carte-generale-hangars.webp)
et [détail des 36 pièces](17-cartes/02-carte-detaillee-36-pieces.webp).
Ces schémas simplifiés ne remplacent pas les coordonnées et accès ci-dessus.
La [vue aérienne d'ambiance](17-cartes/03-vue-aerienne-concept-hangars.webp)
illustre l'échelle recherchée, mais ne respecte pas la disposition des salles.

```text
                         NORD : Z = 0
 X=8   | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 | X=152
       | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 |
       +---------------- COULOIR NORD -----------------+ Z=24–32
       | VOIE |                                   | VOIE |
       | OUEST|       00 GRAND HANGAR             | EST  |── 37 AVIATION
       |      |       112 × 64 × 20 m             |      |
       +---------------- COULOIR SUD ------------------+ Z=96–104
       | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 | 27 |
       | 28 | 29 | 30 | 31 | 32 | 33 | 34 | 35 | 36 |
                         SUD : Z = 128
```

Le schéma ne représente pas les épaisseurs, portes ou détails. L'origine et
les coordonnées ci-dessus déterminent les positions. Prévoir des plaques
numérotées lisibles dans le jeu et une carte avec légende, sans considérer les
textes générés dans les images comme une signalétique fiable.

```text
                 37 : GIGA-AVION SEUL
                           |
                   passage de service
                           |
                 38 : BOMBARDIER  ── passage ──  39 : AUTRES AVIONS
```

Le hangar de véhicules 00 est distinct de ces trois salles. Les images
« vide » et « avec avion » de chaque salle sont des paires de concepts, pas
des plans cotés ni une garantie de correspondance exacte avec la géométrie.

## Inventaire des espaces

Dans chaque ligne du tableau, les deux pièces sont superposées dans la même
colonne ; la seconde s'ouvre sur le couloir et donne accès à la première.

| Col. | Extérieur nord | Intérieur nord, accès au couloir | Usage et éléments à construire |
|---|---|---|---|
| 1 | 01 Stock blindé | 10 Réception du matériel | Rayonnages, caisses fermées, table de contrôle et lecteur de badge. |
| 2 | 02 Réserve d'équipement | 11 Atelier de maintenance | Établis, outils de décor, armoires et chaises ; accès depuis le hangar. |
| 3 | 03 Réserve sécurisée | 12 Armurerie | Armoires verrouillées et caisses militaires fermées ; accès contrôlé. |
| 4 | 04 Réserve de combinaisons | 13 Vestiaire de protection | Casier vitré, mannequin et combinaison spéciale, bancs, rangements. |
| 5 | 05 Filtration | 14 Sas de décontamination | Deux portes étanches, grilles de sol, conduites, commandes de décor. |
| 6 | 06 Salle de serveurs | 15 Poste de surveillance | Racks, consoles, sièges et écrans montrant les accès. |
| 7 | 07 Archives | 16 Salle de commandement | Consoles, chaises, tableau et appareils radio. |
| 8 | 08 Réserve de documents | 17 Salle de briefing | Table, chaises, écran et carte du complexe. |
| 9 | 09 Réserve technique | 18 Contrôle de sécurité | Comptoir, lecteur de badge, caméras et rangement. |

| Col. | Intérieur sud, accès au couloir | Extérieur sud | Usage et éléments à construire |
|---|---|---|---|
| 1 | 19 Atelier véhicules | 28 Magasin de pièces | Établis, roues, armoires et caisse ; accès par le couloir sud. |
| 2 | 20 Salle électrique | 29 Batteries de secours | Armoires, chemins de câbles, grilles de sol et éclairage de service. |
| 3 | 21 Centrale de contrôle | 30 Générateurs | Groupes industriels, gaines, garde-corps et passage de maintenance. |
| 4 | 22 Poste ventilation | 31 Filtres et ventilateurs | Grandes gaines, filtres, ventilateurs et panneaux de contrôle. |
| 5 | 23 Poste de pompage | 32 Réservoirs d'eau | Pompes, tuyaux, réservoirs et voies d'entretien. |
| 6 | 24 Infirmerie du personnel | 33 Réserve médicale | Lit, chaise, casiers et matériel de secours non abandonné. |
| 7 | 25 Réfectoire | 34 Cuisine et réserves | Tables, chaises, comptoir, rangements et équipement utilitaire. |
| 8 | 26 Salle commune | 35 Dortoir | Table, sièges, lits superposés et casiers personnels. |
| 9 | 27 Poste d'accès au bunker | 36 Sas vers zone 03 | Consoles, deux portes de sécurité et transition vers le bunker. |

Dans la pièce 36, placer la sortie vers la zone 03 au sud, à travers le mur
extérieur. Cette ouverture est une exception au schéma général des portes.

## Départ du joueur et accès depuis la rue

- En zone 01, le joueur commence dans une chambre personnelle protégée :
  lit, bureau, chaise, casier, éclairage et porte vers un couloir. Le couloir
  rejoint un petit hangar distinct, où le véhicule blindé apparaît au début.
  Prévoir un chemin piéton continu et une porte véhicules vers la rue.
  Les dimensions et l'emplacement exacts de cette zone restent à définir.
- Le monde extérieur est ravagé : bâtiments détruits au loin, épaves de
  voitures et avions écrasés au-delà du périmètre militaire. Les structures
  sécurisées et les itinéraires nécessaires à la progression restent intacts.
- Voir les références séparées dans [`zone-01-spawn`](../zone-01-spawn/).

- À la surface, la rue de la zone 01 mène à une entrée militaire protégée :
  portail, poste de garde, éclairage, caméras et début de la rampe couverte.
  La rue se poursuit en pente dans la terre ; aucun saut ni coupure entre la
  route extérieure et le tunnel.
- Prendre la rue comme altitude affichée 0 m et le sol du hangar comme Y = 0
  dans le repère du modèle ; l'altitude affichée vaut donc Y − 1 000 m.
  Prévoir une rampe droite de 25 m de longueur horizontale, large de 8 m,
  descendant de 3 m (pente de 12 %), puis un palier horizontal avant l'ascenseur.
  Béton, murs de soutènement, câbles, drainage et lampes de sécurité ; hauteur
  libre minimale de 6 m.
- Au pied de la rampe, un **ascenseur pour véhicules** part de −3 m et descend
  jusqu'à −1 000 m, soit une course de 997 m jusqu'au niveau du hangar.
  Afficher dans la cabine l'altitude en mètres pendant toute la descente,
  y compris −3 m au départ et −1 000 m à l'arrivée. Cabine utile 18 × 8 m, hauteur libre
  7 m, portes blindées de passage libre 8 × 6 m sur ses deux niveaux. Prévoir
  espace pour un véhicule à chenilles, circulation piétonne protégée, rails,
  commandes, voyants, portes palières et éclairage. L'ascenseur est un élément
  de décor et de jeu fictif ; sa mécanique devra être conçue et testée pour le
  moteur 3D, sans prétendre fournir un plan d'ingénierie réel.
- La descente appartient à la scène 01. À l'arrivée à −1 000 m, devant la
  porte blindée d'entrée du complexe, charger la scène 02 hangar et conserver
  le joueur, le véhicule et leur orientation au point d'arrivée.
- En bas, le tunnel blindé horizontal rejoint la voie ouest. Maintenir une
  largeur libre d'au moins 8 m et une hauteur libre d'au moins 6 m sur tout le
  trajet véhicule. Les emprises de la rampe et de la gaine d'ascenseur sont
  extérieures au rectangle de la carte ; ajuster leur tracé au terrain de la
  zone 01 sans modifier les coordonnées du hangar.

## Hangar et transitions

- Relier l'ascenseur à la voie ouest par un tunnel blindé. Son raccordement
  entre dans la voie à X = 8, centré en Z = 64, avec un passage de 8 × 6 m.
  Continuer une voie de circulation dégagée jusqu'à la porte véhicules ouest
  du hangar. Positionner cette dernière dans le mur X = 24, centrée en Z = 64.
- Placer la porte véhicules est dans le mur X = 136, centrée en Z = 64. La voie
  est reste praticable et rejoint le couloir nord et le couloir sud.
- Réserver dans le hangar une allée de 10 m de large entre les deux portes
  véhicules, centrée en Z = 64. Sur les côtés : véhicules militaires intacts,
  rangements de caisses fermées, zone de maintenance, grues, garde-corps,
  caméras et zones de stationnement. Ne pas obstruer les accès aux pièces.
- Placer au moins deux ponts roulants et une passerelle technique sécurisée ;
  les rampes et escaliers doivent laisser les voies de circulation libres.
- À l'extrémité est, la salle `37` est réservée au seul giga-avion à **12 moteurs :
  six sous chaque aile**, avec échelles, plateformes d'entretien et engins de
  service. Pour la maquette : longueur 120 m, envergure 120 m, hauteur 25 m ;
  prévoir les dégagements de circulation et modéliser les moteurs comme des
  objets séparés. Le design exact reste fictif et à harmoniser avant production.
- Le transport est un avion de survie fictif, armé, fortement blindé et renforcé.
  Son intérieur est explorable à pied : rampe arrière et accès latéral, soute
  immense, couloirs, escaliers, cockpit, quartiers d'équipage, atelier et
  réserves. Relier les espaces sans traverser de murs et adapter leurs volumes
  à l'enveloppe extérieure. La représentation de l'armement reste décorative
  tant que les mécaniques associées ne sont pas définies.
- La salle d'aviation est intacte et très sécurisée : postes de garde, caméras,
  clôtures, barrières, lampes rouges, passerelles, projecteurs et béton blindé.
  Une porte blindée monumentale de 140 × 40 m occupe le mur est X = 400,
  centrée sur Z = 64. Son débouché et sa liaison avec la surface restent à
  concevoir : ne pas représenter cette porte comme une sortie déjà praticable.
  Ne pas inventer d'accès aérien direct à travers la salle du hangar principal.
- Un deuxième grand avion de type bombardier est stocké dans la salle 38,
  distinct du transport à 12 moteurs. Prévoir son cockpit, les sièges
  d'équipage, les couloirs et une soute explorable ; les dimensions du
  bombardier et ses accès sont à fixer avant la modélisation. Les images
  intérieures sont des propositions séparées et doivent être harmonisées avec
  son enveloppe extérieure.
- La salle 39 est réservée aux autres aéronefs ; elle est indépendante des
  salles du giga-avion et du bombardier.
- Dans la salle 37, une plateforme élévatrice de **220 × 150 m** occupe
  X 170–390 et Z -11–139. Elle monte verticalement de Y = 0 à Y = 1 000, avec
  l'avion entier, vers la zone **02-B-piste** à la surface. Prévoir une
  ouverture de toiture adaptée à l'envergure et à la hauteur, des rails,
  protections et voyants rouges ; sécuriser les bords et les accès en jeu.
  C'est un dispositif fictif à réaliser et tester dans le moteur, pas un plan
  d'ingénierie validé.
- En surface, relier la plateforme à une piste de décollage intacte par une
  aire de transition. Pour le graybox, réserver une piste de 4 000 × 200 m
  partant vers l'est à X = 400, centrée sur Z = 64, à Y = 1 000 ; le raccord
  de 10 m entre la plateforme et la piste doit rester libre et au même niveau.
  Placer les épaves et les immeubles détruits hors de la piste ; leur aspect
  ne doit pas compromettre l'accès ni le décollage. La faisabilité aéronautique
  du dispositif fictif n'est pas garantie par ces dimensions.
- Références de la plateforme et de la piste : [`zone-02b-piste`](../zone-02b-piste/).
- La sortie du sas 36 rejoint le bunker de la zone 03 ; le raccord et
  l'aménagement de ce dernier restent à concevoir séparément.
- Le bloc de conduite est une **transition distincte à définir** : longue
  route blindée, épaves de voitures brûlées et véhicule militaire réaliste à
  chenilles. Laisser un parcours praticable. Les images ne fixent pas encore
  son emplacement exact dans la succession des zones.

## Quêtes et commandes à construire

Ces étapes sont une proposition de jeu pour la reconstruction : elles ne sont
pas encore implémentées et le Sas 07 reste indisponible.

1. **Alimentation et accès** : rétablir l'alimentation depuis les pièces 20 et
   30, puis obtenir l'autorisation au poste de sécurité 18. Le journal indique
   l'objectif, la salle et l'état de chaque étape.
2. **Salle 37 — giga-avion** : vérifier les réserves de carburant et faire le
   plein au point de ravitaillement ; une jauge confirme le plein. Vérifier la
   plateforme et libérer l'accès à la rampe d'embarquement. L'accès à bord
   n'est déverrouillé qu'après ces préparatifs.
3. **Montée vers la piste** : dans le cockpit, le bouton « Au prochain niveau »
   active le levier du monte-charge. Une fois les accès sécurisés, la plateforme
   monte avec l'avion entier et le joueur à bord, jusqu'à la piste. Signaler
   clairement toute condition manquante et empêcher une deuxième activation
   pendant le trajet.
4. **Décollage** : sur la piste, afficher au centre un tableau de six commandes,
   chacune activant une paire de moteurs symétriques, soit les 12 moteurs.
   Le bouton « Démarrer » reste indisponible tant que les six paires ne sont
   pas activées, que l'avion n'est pas à la piste ou que sa rampe arrière et sa
   porte latérale d'embarquement ne sont pas entièrement fermées. Des boutons à
   bord permettent de les fermer et indiquent leur état. Une fois validé, jouer le
   son des moteurs et du décollage et lancer la séquence de départ de l'avion.
    La destination est la [piste 02C](../../../../projet/apocalitpic/02c-zone-piste-bunker/README.md) :
    atterrissage, roulage, descente de l'avion et accès piéton au bunker Z-17.
5. **Salle 38 — bombardier** : restaurer son alimentation, inspecter son état
   et confirmer le carburant avant de déverrouiller sa porte d'accès. Sa sortie
   vers la surface reste à concevoir ; ne pas la présenter comme praticable.
6. **Salle 39 — autres aéronefs** : contrôler l'inventaire et l'état de chaque
   appareil, puis autoriser individuellement l'accès après vérification de son
   carburant. Leurs sorties restent à concevoir.

Les contrôles et objectifs doivent rester accessibles au clavier, à la souris
et à la manette ; les sons respectent les réglages audio du jeu.

## Matériaux et réglage des textures

Les images de référence ne sont pas des textures 3D prêtes à l'emploi. Pour la
reconstruction, créer de vrais matériaux adaptés aux surfaces et leurs cartes
nécessaires (couleur, normales et rugosité notamment), avec des raccords
vérifiés. Le réglage existant « Taille maximale des textures » propose 512,
1 024, 2 048, 4 096 px ou la taille originale : appliquer cette limite aux
textures compatibles, sans modifier les fichiers sources, puis vérifier le
résultat et les performances dans le jeu lorsque celui-ci sera rétabli.

## Modélisation et vérifications

1. Construire d'abord la maquette grise à l'échelle, sol, murs, plafonds et
   toutes les ouvertures ; identifier `00` et `01` à `36`.
2. Vérifier les 18 accès aux couloirs et les 18 portes vers les pièces
   extérieures, les huit
   portes piétonnes du hangar, les deux portes véhicules et les deux
   transitions. Vérifier que les portes ne se superposent pas aux murs.
3. Tester le chemin chambre → petit hangar → rue → rampe → ascenseur → tunnel
   → hangar → couloir sud → 27 → 36 → bunker, l'accès hangar → voie est →
   salles d'aviation 37 → 38 → 39, et la montée de la plateforme vers la piste,
   les rayons de circulation et le dégagement du véhicule. Les verrouillages
   d'énigme ne doivent pas empêcher définitivement la progression.
4. Ajouter ensuite les réseaux, mobilier, véhicules, éclairage et détails
   d'après les images. Béton, acier peint, signalisation jaune, éclairage
   industriel lisible : l'installation principale reste intacte.
5. Produire une vue de dessus légendée et vérifier la concordance avec le
   modèle réel. Les images de face, de côté et de dos de la combinaison ou du
   véhicule sont des variantes de concept, **pas** des plans orthographiques
   cohérents ; choisir un seul design et établir ses cotes avant modélisation.
