# Hôpital psychiatrique zombie — guide des références et de reconstruction 3D

> **Mise à jour des références — partie 01 :** les anciennes images des dossiers
> `01_EXTERIEUR/VUE_GLOBALE/`, `02_REZ_DE_CHAUSSEE/HALL_PRINCIPAL/` et
> `V2_REPRISE/02_REZ_DE_CHAUSSEE/HALL_PRINCIPAL/` ont été remplacées. Ces
> dossiers contiennent six premières vues extérieures et trois vues complémentaires
> de l'arrière et des côtés. `11_TOIT_HELIPORT/` contient six concepts montrant
> l'héliport, ses côtés et son accès par l'escalier. Les six vues du hall sont réparties :
> cinq dans le premier dossier du hall et une coupe 3D dans le dossier V2. Le tableau
> maître d'origine est conservé. Les anciens noms de fichiers, inventaires et
> nombres d'images cités plus bas pour ces trois dossiers sont historiques et
> ne décrivent plus leur contenu actuel. Les images sont des concepts non cotés :
> les angles, proportions et positions des éléments restent à harmoniser dans
> une même maquette, et les vues de toiture ou de côté ne sont pas des plans.
> Le hall est fermé par un plafond opaque, sans vue sur les étages supérieurs ;
> le bâtiment conserve ses étages visibles depuis l'extérieur. Les dimensions
> et consignes de la partie 01 sont dans `creation_zone_exterieur_01_interieur.txt`
> à la racine du dépôt.
>
> Des séries de six concepts ont été ajoutées dans `02_REZ_DE_CHAUSSEE/ESCALIERS/`,
> `02_REZ_DE_CHAUSSEE/ASCENSEURS/` et `01_EXTERIEUR/VEHICULES/AMBULANCE/`.
> Pour l'ambulance, la vue de dessus figure sur une planche de plusieurs vues,
> et non sur une image isolée. La vue de dessus des ascenseurs est une coupe
> oblique, pas un plan orthographique. Les images d'une série ne représentent
> pas forcément une géométrie identique : accès, volées, mobilier et proportions
> doivent être harmonisés et confrontés au prompt avant la modélisation.

## 1. État du projet

Ce dossier est une **base de travail incomplète**. Il contient les quatre images
originales de l'archive, six propositions extérieures et deux séries de vues du
rez-de-chaussée. La première série n'a pas de vue gauche des urgences, car sa
génération a expiré ; la reprise V2 en contient une proposition. Une première
série de concepts pour l'étage administratif a été commencée ; les autres
niveaux et les plans techniques restent à produire. Les vues déjà produites
doivent être vérifiées et harmonisées avant utilisation comme modèle commun.

Les images de référence ne sont pas des relevés architecturaux. Elles ne
permettent pas de connaître les dimensions réelles, les plans de tous les
étages ou la position exacte de chaque pièce. Les dimensions et l'organisation
ci-dessous sont donc des **hypothèses de conception**, à valider pendant la
modélisation. Les images générées sont des concepts visuels, pas des plans
cotés ni une garantie de géométrie identique entre les vues.

### Textures du rez-de-chaussée et de l'extérieur

Le dossier `texture/` contient douze matériaux inspirés des images du projet.
Pour chacun : une couleur et des cartes normale, rugosité et occlusion
ambiantes estimées. Les planches `planche_textures_couleur.webp` et
`planche_textures_complete.webp` permettent de les comparer d'un coup d'œil ;
utiliser les fichiers individuels pour les matériaux 3D. Le dossier contient
aussi les images sources, des extraits de comparaison et un README détaillant
les noms, les limites et le branchement des cartes.

Les couleurs sont générées et ne reproduisent pas exactement les photos.
Les cartes PBR sont déduites de la couleur, non mesurées ; elles doivent être
vérifiées et retravaillées pour le rendu final. Les images 2048 × 2048 sont
agrandies et leur répétition sans raccord n'est pas garantie.

### Reprise V2 et escape room

`V2_REPRISE/02_REZ_DE_CHAUSSEE` est une nouvelle série séparée de la première,
qui reste conservée. Elle contient six propositions de vues d'ensemble du
rez-de-chaussée et six vues pour chacune des quatre pièces : hall, attente,
urgences et pharmacie. Chaque pièce dispose aussi d'une variante `07_escape` ;
deux vues de détail illustrent les indices de l'attente et des urgences. Le
premier étage administratif est commencé ; les autres niveaux restent à créer.

### Début de l'étage 1 administratif

Dans `V2_REPRISE/03_ETAGE_1_ADMINISTRATION` :

| Dossier | Image existante | Contenu |
| --- | --- | --- |
| `VUE_GLOBALE` | `E01_global_05_dessus.webp` | Proposition d'étage étendu, couloir, bureaux, archives, salle informatique, escaliers et noyau d'ascenseurs. |
| `BUREAU_DIRECTEUR` | `E01_directeur_06_perspective.webp` | Bureau du directeur, dossiers, mobilier et porte fermée. |
| `ARCHIVES` | `E01_archives_06_perspective.webp` | Grande salle de rayonnages, catalogue et documents. |
| `SALLE_INFORMATIQUE` | `E01_informatique_06_perspective.webp` | Baies informatiques, câblage et poste de travail. |
| `HALL_ASCENSEURS` | `E01_ascenseurs_01_avant.webp`, `E01_ascenseurs_07_cabine.webp` | Façade de deux ascenseurs fermés et proposition d'intérieur de cabine. |
| `COULOIR_PRINCIPAL` | `E01_couloir_06_perspective.webp` | Couloir, portes et accès aux ascenseurs. |
| `BUREAUX_ADMINISTRATIFS` | `E01_bureaux_06_perspective.webp` | Bureaux du personnel et équipements administratifs. |
| `SALLE_REUNION` | `E01_reunion_06_perspective.webp` | Salle de réunion, table, chaises et accès fermé. |

`V2_REPRISE/10_COUPE_BATIMENT/BATTERIE_ASCENSEURS/BAT_ascenseurs_01_coupe.webp`
illustre une coupe **conceptuelle** de deux gaines reliant deux niveaux.
Les six angles par pièce et par zone ne sont pas encore disponibles pour cet
étage. La vue globale est oblique et les différentes images présentent des
variations de disposition : elles ne constituent pas une maquette vérifiée.

Pour la future intégration des ascenseurs dans le jeu, réserver deux gaines
verticales au même emplacement sur chaque niveau, ainsi qu'un palier accessible
et des portes de cabine et de palier distinctes. Définir les dimensions et les
coordonnées dans un graybox commun, vérifier le passage des personnages et
fauteuils, et prévoir les états d'appel, de déplacement, d'arrêt et d'ouverture
des portes. En coopération, synchroniser la cabine, les portes et les joueurs.
Les inscriptions et nombres générés sur les boutons et afficheurs ne sont pas
une liste fiable d'étages : les remplacer dans les objets du jeu. Ces images ne
contiennent aucun ascenseur fonctionnel et ne constituent pas des plans de
construction réels.

La nouvelle proposition sert de point de départ à un **escape room géant** :
les espaces accueilleront des énigmes intégrées aux équipements de l'hôpital, des
indices lisibles, des points d'interaction et des passages explorables. La
première boucle proposée figure ci-dessous. Les vues V2 sont des concepts ;
leur géométrie et l'emplacement de leurs objets doivent être harmonisés dans
une maquette 3D.

### Proposition de parcours : rez-de-chaussée

- **Format** : exploration semi-ouverte en solo ou en coopératif. Les énigmes
  doivent rester résolubles par une personne seule ; la coopération peut
  accélérer la recherche sans imposer d'actions simultanées.
- **Difficulté** : moyenne. Les solutions demandent de relier deux ou trois
  indices situés dans des espaces différents, mais ne reposent ni sur la
  chance, ni sur des détails minuscules, ni sur des connaissances médicales
  extérieures au jeu.
- **Départ** : hall, attente et urgences accessibles. L'ascenseur et l'accès
  vers l'administration sont hors service ; la pharmacie est verrouillée. Les
  portes des zones accessibles sont fermées mais non verrouillées : le joueur
  peut les ouvrir. « Fermée » ne signifie pas « verrouillée ».
- **Attente** : trouver un premier fusible et un panneau de triage indiquant
  l'ordre de trois symboles distincts. Associer une forme à chaque couleur
  pour que l'indice ne dépende pas uniquement de la perception des couleurs.
- **Urgences** : associer les symboles aux étiquettes des trois lits ; chaque
  étiquette porte aussi un chiffre. Un dossier de triage explique que l'ordre
  du panneau s'applique aux chiffres des lits. Lire ces chiffres dans cet ordre
  pour ouvrir une armoire contenant un deuxième fusible et la clé de pharmacie.
  Exemple à configurer dans la maquette : croix, triangle, cercle ; chiffres
  associés 4, 7, 2 ; combinaison `472`. Ces chiffres sont des données de
  conception, pas des éléments garantis dans les images.
- **Pharmacie** : ouvrir la porte avec la clé. Un inventaire indique le symbole
  de la boîte de maintenance contenant le troisième fusible ; repérer ce même
  symbole parmi plusieurs rangements accessibles. L'inventaire et les boîtes
  sont à créer dans le modèle.
- **Hall** : installer les trois fusibles dans le tableau de commande, ce qui
  rétablit l'accès à l'étage administratif. Les joueurs peuvent visiter attente
  et urgences dans l'ordre de leur choix ; la pharmacie constitue une branche
  débloquée par l'énigme des urgences.

Cette séquence est un **concept de jeu**, non un mécanisme déjà implémenté.
Les images `07_escape` illustrent les emplacements envisagés ; les fusibles,
chiffres, serrures et indices ne sont pas tous représentés de manière fiable
ou lisible. Les ajouter et les vérifier explicitement dans la maquette 3D.
En particulier, dans `RDC_urgences_08_detail_enigme.webp`, les chiffres affichés
sur la serrure et le tableau de codes sont des artefacts de génération et ne
correspondent pas à la solution proposée. Les remplacer lors de la création des
accessoires 3D ; le document de conception, et non ce texte généré, fait foi.
Prévoir une signalisation discrète, un retour d'état sur les interactions, des
points de sauvegarde et des collisions qui ne bloquent pas le joueur. Les clés
et objets de progression doivent rester accessibles à tous les joueurs en
coopération. Proposer des indices facultatifs progressifs : d'abord indiquer
la pièce à examiner, puis la relation entre les indices, et enfin la méthode
de résolution. Éviter les pénalités irréversibles, les codes aléatoires sans
indice et les éléments interactifs qui se confondent avec les décors.

## 2. Inventaire des images existantes

| Fichier | Contenu observé | Utilisation |
| --- | --- | --- |
| `00_MASTER_REFERENCE_BOARD/Gemini_Generated_Image_su0odtsu0odtsu0o.webp` | Extérieur de nuit : grand hôpital dégradé, véhicules médicaux, aérodrome et avions abandonnés. | Silhouette, proportions générales, façade, environnement et ambiance. |
| `00_MASTER_REFERENCE_BOARD/Gemini_Generated_Image_su0odtsu0odtsu0o (1).webp` | Grande salle médicale abandonnée, brancards, sacs de sable, fenêtres hautes et poutres apparentes. | Traitement des grands volumes, lumière et mobilier médical. L'affectation précise de la salle n'est pas connue. |
| `00_MASTER_REFERENCE_BOARD/Gemini_Generated_Image_su0odtsu0odtsu0o (2).webp` | Couloir d'isolement, portes métalliques, brancards et éclairage d'alarme rouge. | Couloirs sécurisés, portes, dégradation et ambiance. L'étage exact n'est pas connu. |
| `00_MASTER_REFERENCE_BOARD/Gemini_Generated_Image_su0odtsu0odtsu0o (3).webp` | Salle médicale carrelée avec table métallique, matériel et escalier visible. | Salle d'autopsie ou espace médical comparable ; matériaux et équipements. L'étage exact n'est pas connu. |
| `01_EXTERIEUR/VUE_GLOBALE/EXT_global_01_avant.webp` | Proposition de façade d'entrée vue de face. | Forme générale et accès principal ; à vérifier par rapport aux autres vues. |
| `01_EXTERIEUR/VUE_GLOBALE/EXT_global_02_arriere.webp` | Proposition de façade arrière et d'accès de service. | Étude d'une face non visible dans la référence originale. |
| `01_EXTERIEUR/VUE_GLOBALE/EXT_global_03_gauche.webp` | Proposition demandée comme vue de gauche. | Ambiance uniquement : la façade ressemble à une façade longue, pas à une élévation latérale validée. |
| `01_EXTERIEUR/VUE_GLOBALE/EXT_global_04_droite.webp` | Proposition demandée comme vue de droite. | Ambiance uniquement : la façade ressemble à une façade longue, pas à une élévation latérale validée. |
| `01_EXTERIEUR/VUE_GLOBALE/EXT_global_05_dessus.webp` | Vue aérienne haute montrant la toiture. | Étude de la toiture ; la caméra est inclinée, ce n'est pas un plan vertical. |
| `01_EXTERIEUR/VUE_GLOBALE/EXT_global_06_perspective.webp` | Proposition de vue aérienne oblique du complexe, avec toiture et héliport. | Point de départ extérieur ; angle approximatif, pas une vue mesurée. |
| `V2_REPRISE/02_REZ_DE_CHAUSSEE/VUE_GLOBALE/RDC_global_01_avant.webp` à `RDC_global_06_perspective.webp` | Six propositions de coupes aériennes du rez-de-chaussée. | Études d'ensemble indicatives ; les angles sont majoritairement obliques et certaines salles changent de forme ou de place entre images. |

Dans `V2_REPRISE/02_REZ_DE_CHAUSSEE`, les fichiers `RDC_hall_01_avant.webp`
à `RDC_hall_06_perspective.webp` montrent les six angles proposés pour le hall ;
les fichiers `RDC_attente_01_avant.webp` à `RDC_attente_06_perspective.webp`
montrent ceux de la salle d'attente. De même, les séries
`RDC_urgences_01_avant.webp` à `RDC_urgences_06_perspective.webp` et
`RDC_pharmacie_01_avant.webp` à `RDC_pharmacie_06_perspective.webp` présentent
ces deux pièces. Les vues de dessus V2 sont obliques et non des plans cotés ;
certaines vues latérales sont également des perspectives.
Les variantes `RDC_hall_07_escape.webp`, `RDC_attente_07_escape.webp`,
`RDC_urgences_07_escape.webp` et `RDC_pharmacie_07_escape.webp`, dans leurs
dossiers respectifs, proposent des éléments de la boucle d'escape room.
`RDC_attente_08_detail_indice.webp` montre le panneau des trois symboles et
`RDC_urgences_08_detail_enigme.webp` les lits avec leurs étiquettes et une
armoire à combinaison ; ce sont des détails complémentaires, pas de nouveaux
angles architecturaux.

### Images du rez-de-chaussée

Chaque fichier ci-dessous se trouve dans le sous-dossier de la pièce indiqué.
Le numéro `01` correspond à la face avant, `02` à l'arrière, `03` à gauche,
`04` à droite, `05` au dessus et `06` à la perspective. Les fichiers `07` et
`08` sont des variantes de perspective, pas des angles supplémentaires.

| Pièce et dossier | Images présentes | Contenu et repère d'échelle |
| --- | --- | --- |
| Hall, `02_REZ_DE_CHAUSSEE/HALL_PRINCIPAL` | `RDC_hall_01_avant.webp`, `RDC_hall_02_arriere.webp`, `RDC_hall_03_gauche.webp`, `RDC_hall_04_droite.webp`, `RDC_hall_05_dessus.webp`, `RDC_hall_06_perspective.webp`, `RDC_hall_07_variante.webp`, `RDC_hall_08_detaillee.webp`. | Entrée, ascenseurs, réception et sécurité ; portes et fauteuils roulants. La variante `08` enrichit le décor. |
| Attente, `02_REZ_DE_CHAUSSEE/SALLE_ATTENTE` | `RDC_attente_01_avant.webp`, `RDC_attente_02_arriere.webp`, `RDC_attente_03_gauche.webp`, `RDC_attente_04_droite.webp`, `RDC_attente_05_dessus.webp`, `RDC_attente_06_perspective.webp`, `RDC_attente_07_detaillee.webp`. | Sièges, guichet et circulation ; portes et fauteuil roulant. La variante `07` enrichit le décor. |
| Urgences, `02_REZ_DE_CHAUSSEE/URGENCES` | `RDC_urgences_01_avant.webp`, `RDC_urgences_02_arriere.webp`, `RDC_urgences_04_droite.webp`, `RDC_urgences_05_dessus.webp`, `RDC_urgences_06_perspective.webp`, `RDC_urgences_07_detaillee.webp`. | Triage, lits et équipements de soins ; lits et portes comme échelle. **Vue `03_gauche` manquante.** |
| Pharmacie, `02_REZ_DE_CHAUSSEE/PHARMACIE` | `RDC_pharmacie_01_avant.webp`, `RDC_pharmacie_02_arriere.webp`, `RDC_pharmacie_03_gauche.webp`, `RDC_pharmacie_04_droite.webp`, `RDC_pharmacie_05_dessus.webp`, `RDC_pharmacie_06_perspective.webp`, `RDC_pharmacie_07_detaillee.webp`. | Comptoir vitré, médicaments et bureau ; porte comme repère d'échelle. La variante `07` enrichit le décor. |

Les variantes détaillées peuvent modifier certains accessoires par rapport aux
autres angles. Les images générées séparément ne constituent pas une géométrie
garantie : comparer fenêtres, portes, mobilier, colonnes et dimensions dans une
maquette avant de les considérer comme définitifs. Les vues d'ensemble du
rez-de-chaussée de cette première série restent à produire.

`RDC_REFERENCES_PROVISOIRES.zip` contient les images actuellement disponibles
du rez-de-chaussée, organisées par pièce. C'est un lot de test incomplet, et
non une validation finale de l'étage. Les autres étages seront fournis
séparément, chacun dans son propre ZIP.
`RDC_V2_ESCAPE_PROVISOIRE.zip` contient la reprise V2 du rez-de-chaussée, avec
ses portes de circulation représentées fermées. Les références originales et
la première série restent inchangées.

Conserver les originaux intacts. Ne pas attribuer arbitrairement une pièce ou
un étage aux images originales lorsque cette information n'est pas visible.
Les six fichiers extérieurs sont des propositions et non un jeu de projections
cohérentes et mesurées : les côtés, le dessus, les étages et les dégâts doivent
être revérifiés dans une maquette commune avant toute reconstruction fidèle.

## 3. Direction artistique à respecter

- **Architecture** : hôpital institutionnel massif, plusieurs niveaux,
  longues façades régulières, grandes baies rectangulaires et toits plats.
- **Structure** : dalles et poteaux en béton, maçonnerie et briques visibles
  sous les revêtements abîmés, poutres métalliques et conduites apparentes.
- **Matériaux** : béton fissuré, enduit écaillé, carrelage sale, acier rouillé,
  verre brisé et tissus médicaux usés.
- **État** : abandon avancé, effondrements localisés, débris et végétation
  envahissante. Préserver une structure suffisamment lisible pour la
  reconstruction. Ne pas ajouter de sacs de sable ou de barricades improvisées
  dans les nouvelles images, même si les originaux en contiennent.
- **Palette** : gris bleuté, noir, vert désaturé et brun rouille ; petits accents
  rouges d'alarme et orange provenant d'éclairages lointains.
- **Lumière** : nuit nuageuse, lumière froide traversant les ouvertures,
  faisceaux visibles dans la poussière, quelques éclairages d'urgence. Les
  vues techniques doivent rester assez éclairées pour lire les formes.
- **Mobilier et équipements** : brancards, lits, chariots, lampes médicales,
  armoires, tuyauteries, portes métalliques et signalisation.
  Remplir les lieux avec des équipements adaptés à leur fonction : postes
  d'accueil et de garde, caméras de surveillance, écrans, radios, contrôles
  d'accès, éclairage, horloges, extincteurs et mobilier hospitalier.
- **Extérieur** : cour et revêtement fissurés, véhicules médicaux abandonnés,
  aérodrome et avions à proximité, comme dans la référence.

Éviter de transformer le bâtiment en laboratoire futuriste propre, en château
gothique ou en ruine totalement effondrée. Éviter les variations de style et de
matériaux entre les pièces. Dans les nouvelles références, représenter les
portes de circulation fermées, sans les murer ni les barricader ; elles restent
ouvrables en jeu selon la progression.

## 4. Organisation des dossiers

Chaque sous-dossier de pièce ou de zone doit recevoir ses six vues. Les dossiers
parents peuvent également recevoir six vues d'ensemble de leur propre zone,
sans y placer d'images appartenant à un autre étage.

| Dossier | Contenu attendu |
| --- | --- |
| `00_MASTER_REFERENCE_BOARD` | Références générales d'ensemble : quatre originaux présents ; deux vues de synthèse restent à produire si six images sont souhaitées ici aussi. |
| `01_EXTERIEUR/VUE_GLOBALE` | Six propositions de silhouette et d'environnement extérieur ; projections techniques à corriger et valider. |
| `02_REZ_DE_CHAUSSEE` | `HALL_PRINCIPAL`, `SALLE_ATTENTE`, `URGENCES`, `PHARMACIE`. |
| `03_ETAGE_1_ADMINISTRATION` | `BUREAU_DIRECTEUR`, `ARCHIVES`, `SALLE_INFORMATIQUE`. |
| `04_ETAGE_2_PSYCHIATRIE_GENERALE` | `COULOIR_PRINCIPAL`, `CHAMBRE_PATIENT_STANDARD`, `SALLE_COMMUNE`, `SALLE_THERAPIE`. |
| `05_ETAGE_3_HAUTE_SECURITE` | `COULOIR_SECURISE`, `CELLULE_ISOLEMENT`, `POSTE_SURVEILLANCE`. |
| `06_ETAGE_4_EXPERIMENTATION` | `LABORATOIRE_BIOLOGIQUE`, `SALLE_AUTOPSIE`, `CHAMBRE_QUARANTAINE`. |
| `07_SOUS_SOL` | `MORGUE`, `GENERATEURS`, `TUNNEL_SERVICE`, `RESERVOIR_EAU`. |
| `08_ZONES_SPECIALES` | `CHAPELLE_ABANDONNEE`, `CAFETERIA`, `SALLE_SPORT_THERAPEUTIQUE`, `BIBLIOTHEQUE_PSYCHIATRIQUE`, `CENTRE_COMMANDEMENT_SURVIVANTS`. |
| `09_PLANS_ARCHITECTURAUX` | Plans des six niveaux ; aucun plan présent. |
| `10_COUPE_BATIMENT` | Coupes du bâtiment et circulations verticales ; une coupe conceptuelle des ascenseurs est présente dans `V2_REPRISE`. |
| `11_TOIT_HELIPORT` | Deux concepts de toiture : vue de dessus de l'héliport et accès depuis une cage d'escalier. Dimensions, emplacement et dégagements à vérifier dans une maquette commune. |
| `12_VUES_TECHNIQUES_3D` | Vues orthographiques, axonométries et vues éclatées ; aucune image présente. |

Les dossiers parents et les dossiers de pièces sont actuellement vides, sauf
les images décrites dans l'inventaire. Aucun fichier vide ne doit être ajouté
pour faire croire qu'une vue existe.

### Équipements à prévoir selon les espaces

Les éléments ci-dessous sont des propositions pour les prochaines images, pas
un inventaire d'objets déjà présents. Leur disposition doit rester cohérente
entre les six vues de chaque pièce.

| Zone | Équipements et détails proposés |
| --- | --- |
| Hall et attente | Comptoir d'accueil, poste de garde, caméras, écrans, radio, contrôle d'accès, bancs, fauteuils roulants, signalisation et extincteurs. |
| Urgences et pharmacie | Brancards, chariots, équipements de soins, postes infirmiers, armoires et rayonnages ; contrôle d'accès à la pharmacie. |
| Administration | Bureaux, classeurs, dossiers, téléphones, ordinateurs, baie informatique et mobilier de bureau dégradé. |
| Psychiatrie générale | Lits, rangements, mobilier de salle commune et de thérapie, poste infirmier et surveillance appropriée des circulations. |
| Haute sécurité | Poste de garde avec écrans, caméras, interphones, portes renforcées et contrôle d'accès ; cellule dotée d'un mobilier adapté. |
| Expérimentation | Paillasses, rangements, lampes, instruments médicaux, sas et surveillance aux accès ; conserver une apparence hospitalière réaliste. |
| Sous-sol | Tables et rangements de morgue, générateurs, tableaux électriques, tuyaux, pompes, vannes, éclairage de service et accès techniques. |
| Zones spéciales | Mobilier adapté à la chapelle, à la cafétéria, au gymnase et à la bibliothèque ; cartes, radios et écrans au centre de commandement. |

Conserver des passages praticables et éviter que les meubles cachent les portes,
escaliers, ascenseurs ou structures à étudier. Placer les caméras et les postes
de surveillance là où ils sont crédibles plutôt que d'en ajouter uniformément
dans chaque pièce.

## 5. Les six vues à produire

Pour chaque pièce ou zone, créer six **images distinctes** :

Nommer les nouveaux fichiers `[ETAGE]_[piece]_[numero]_[vue].webp`, par exemple
`RDC_hall_01_avant.webp` ou `SS_morgue_03_gauche.webp`. Les quatre images de
référence initiales conservent leurs noms, avec l'extension WebP.

| Suffixe | Vue attendue |
| --- | --- |
| `01_avant.webp` | Face avant, caméra perpendiculaire au mur de référence. |
| `02_arriere.webp` | Face opposée, caméra perpendiculaire au mur arrière. |
| `03_gauche.webp` | Face gauche de la pièce par rapport à la vue avant. |
| `04_droite.webp` | Face droite de la pièce par rapport à la vue avant. |
| `05_dessus.webp` | Vue verticale du dessus, toiture ou plafond masqué si nécessaire. |
| `06_perspective.webp` | Vue oblique montrant la profondeur et au moins deux faces. |

Définir **une seule orientation avant** par zone avant de créer les vues.
« Gauche » et « droite » sont les côtés de la pièce vus depuis l'avant ;
pour voir ces côtés, placer la caméra à l'extérieur ou utiliser une coupe
propre. Pour les intérieurs, masquer temporairement le mur proche de la caméra
plutôt que déplacer les portes ou les meubles.

Sur les six images d'une même zone, maintenir exactement les mêmes dimensions
proposées, portes, fenêtres, colonnes, escaliers, dégâts fixes et équipements
majeurs. Éviter le recadrage excessif, les focales très grand-angle et les
objets qui masquent la géométrie. Un rendu généré séparément peut néanmoins
inventer ou déplacer des éléments : vérifier chaque image avant usage.

Les catégories générales, la toiture et les vues techniques doivent aussi
recevoir six images représentatives de leur propre sujet. Dans
`09_PLANS_ARCHITECTURAUX`, la priorité est d'obtenir un plan lisible pour chacun
des six niveaux : un plan de dessus n'est pas interchangeable avec les vues de
face et de côté. Dans `10_COUPE_BATIMENT`, employer des coupes complémentaires
clairement identifiées. Les quatre originaux du tableau maître sont conservés
tels quels et ne forment pas un jeu de six angles d'une même pièce.

## 6. Proposition architecturale de départ

Cette proposition sert à créer un graybox cohérent ; elle n'est pas déduite
avec précision des images d'origine.

### Échelle et repères

- Unités : mètres. Axe X : largeur de façade ; axe Y : profondeur ; axe Z :
  hauteur. Façade principale orientée vers le sud, vue extérieure de référence.
- Emprise initiale à ajuster : environ 72 m × 24 m, avec une trame de 6 m.
  La silhouette, les ailes et les retraits doivent être ajustés pour retrouver
  la vue extérieure générée, sans considérer cette emprise comme une mesure.
- Niveau fini du rez-de-chaussée : Z = 0 m. Sous-sol : Z = −4,2 m.
  Premier étage : Z = 4,2 m ; deuxième : Z = 7,8 m ; troisième : Z = 11,4 m ;
  quatrième : Z = 15,0 m ; toiture principale : Z = 18,6 m.
- Prévoir un couloir principal d'environ 3 m et vérifier le passage des
  brancards. Épaisseur des dalles, hauteur libre, escaliers et façades doivent
  être modélisés séparément et vérifiés dans la maquette.
- Installer deux cages d'escalier aux extrémités et un noyau de deux gaines
  d'ascenseurs proche du centre, alignés verticalement. Prévoir un accès de service au sous-sol et
  un accès sécurisé au toit. La position définitive doit être établie sur les
  plans, puis conservée à chaque étage.
- Les zones effondrées restent localisées. Les ruptures de dalle, les murs
  détruits et les percements doivent correspondre entre coupes et vues
  extérieures.

### Distribution proposée

| Niveau | Fonctions principales | Points de cohérence |
| --- | --- | --- |
| Sous-sol | Morgue, générateurs, tunnel technique, réserve d'eau. | Accès vertical, réseaux techniques, livraisons et alimentation du bâtiment. |
| Rez-de-chaussée | Entrée, hall, attente, urgences, pharmacie. | Connexion visible avec la cour, les circulations et l'ascenseur. |
| Étage 1 | Direction, archives, informatique. | Bureaux reliés au couloir et aux mêmes noyaux verticaux. |
| Étage 2 | Psychiatrie générale, chambres, salle commune et thérapie. | Chambres répétables, surveillance et fenêtres cohérentes avec la façade. |
| Étage 3 | Haute sécurité, couloir contrôlé, isolement, surveillance. | Portes renforcées et contrôle des accès compatibles avec les escaliers. |
| Étage 4 | Expérimentation, laboratoire, autopsie, quarantaine. | Séparation fonctionnelle, accès contrôlé et réseaux techniques. |
| Toit | Héliport, locaux techniques, accès depuis les circulations. | Charges, garde-corps, accès et continuité de la structure à vérifier. |

La morgue du sous-sol et la salle d'autopsie de l'étage 4 sont deux espaces
distincts. Les zones spéciales restent à placer dans les plans : leur
classification dans `08_ZONES_SPECIALES` est thématique et ne détermine pas
leur étage. Choisir et noter leur emplacement définitif avant le détail 3D.

### Décisions à figer avant les images multiples

1. Dessiner l'emprise du bâtiment, la façade d'entrée et les ailes.
2. Positionner les escaliers, l'ascenseur et le couloir principal sur tous les
   niveaux, avec les mêmes coordonnées.
3. Affecter chaque salle et zone spéciale à un niveau et à un emplacement.
4. Fixer pour chaque pièce ses dimensions, son orientation, les ouvertures et
   les éléments qui ne doivent jamais changer entre les vues.
5. Valider un plan de dessus par niveau et au moins une coupe longitudinale et
   une coupe transversale avant de détailler les six angles.

## 7. Ordre de production des images manquantes

1. Compléter le tableau maître avec des vues de synthèse sans remplacer les
   quatre références originales.
2. Définir les six plans de niveaux et les coupes, puis les comparer à
   l'extérieur proposé et aux références.
3. Compléter les vues extérieures, la toiture et les vues techniques du
   bâtiment entier.
4. Générer les pièces, une à la fois, en utilisant le plan validé et les
   références appropriées. Produire les six angles de la même pièce avant de
   passer à la suivante.
5. Compléter les vues d'ensemble de chaque dossier parent en ne montrant que
   son étage ou sa zone.
6. Contrôler chaque série : géométrie, ouvertures, proportions, destruction,
   matériaux et lumière. Refaire les vues contradictoires.

Pour chaque génération, préciser la pièce, son niveau, ses dimensions de
graybox, l'emplacement des portes et fenêtres, l'orientation de la caméra et
les éléments fixes. Utiliser les originaux et la vue de référence de la pièce
comme images de référence. Les images IA ne remplacent pas la validation d'un
modèle 3D commun.

## 8. Reconstruction dans Blender

1. Créer un nouveau fichier et choisir les unités métriques ; enregistrer le
   projet dans un emplacement de travail séparé des références.
2. Importer les images en références et établir le nord, l'origine et l'échelle
   du projet. Les valeurs de la section 6 sont des valeurs initiales modifiables.
3. Construire le graybox avec des volumes simples : emprise, dalles, murs,
   cages d'escalier, ascenseur, couloirs et accès de service.
4. Superposer les niveaux et contrôler l'alignement vertical. Réserver les
   ouvertures de portes et fenêtres avant de placer le mobilier.
5. Construire les pièces avec des éléments modulaires réutilisables : murs,
   sols, plafonds, portes, fenêtres, colonnes, conduites et mobilier.
6. Vérifier les circulations avec un mannequin à échelle humaine et un volume
   de brancard ; corriger les espaces avant d'ajouter les détails.
7. Ajouter les dommages structurels cohérents avec les vues, puis les
   matériaux, les débris et la végétation. Garder les accès importants lisibles.
8. Recréer les six caméras par zone et comparer leurs rendus aux références.
   Une même géométrie doit servir à toutes les caméras.
9. Organiser les collections par étage et par pièce, nommer les objets et
   enregistrer régulièrement des versions du projet.

## 9. Passage vers Unreal Engine 5 ou Unity

- Finaliser et tester d'abord les dimensions, accès et collisions dans le
  graybox. Vérifier l'échelle et l'orientation à l'import : les conventions
  d'axes et d'unités diffèrent entre Blender et les moteurs.
- Exporter des éléments modulaires avec pivots cohérents ; choisir un format
  compatible avec le pipeline du projet, par exemple FBX ou glTF selon les
  outils effectivement utilisés.
- Vérifier les normales, les matériaux, les UV, les collisions et les ouvertures
  après import. Ne pas supposer que les lumières ou les shaders se transfèrent
  à l'identique.
- Assembler les étages dans le moteur, tester les cheminements et ajuster
  l'éclairage avant d'ajouter les détails coûteux.
- Tester les performances, le niveau de détail et l'occlusion selon la cible.
  Préserver la lisibilité du level design malgré l'ambiance sombre.

## 10. Contrôle final

- [ ] Six images distinctes par dossier de pièce ou zone, avec les six angles
      demandés et une orientation stable.
- [ ] Six images représentatives pour chaque dossier parent, sans mélanger les
      étages ; références initiales conservées au format WebP dans le tableau maître.
- [ ] Six plans de niveaux et coupes montrant l'alignement des accès.
- [ ] Toit, héliport, extérieurs et vues techniques documentés.
- [ ] Portes, fenêtres, escaliers, ascenseurs et passages techniques cohérents.
- [ ] Dimensions et emplacement de chaque zone spéciale consignés dans les
      plans validés.
- [ ] Contrôle des six caméras sur une seule maquette 3D et correction des
      contradictions entre images.
- [ ] Export et test d'échelle, matériaux et collisions dans le moteur cible.

Ces cases représentent du travail restant, pas des tâches déjà réalisées.
