# LAST-REFUGE-XM

Escape room de survie dans un **pénitencier militaire tombé aux mains des infectés** (thème prison / bunker / zombie post-apocalyptique). Le site prépare l’évasion (fiche d’écrou 3D, choix de la salle) puis lance l’escape room 3D en immersion complète, jouable au **clavier / souris** et à la **manette Xbox**.

## Lancer le projet

Les pages 3D (créateur, escape room) utilisent des modules JavaScript et chargent des données JSON : ouvrez le projet avec un **serveur HTTP local**, pas en `file://`.
Ouvrer ou cliquer sur le lien suivant pour accéder au projet :
[Accéder au projet](https://xaviermartineau.github.io/Last_Refuge-XM/)

three.js est chargé depuis le CDN jsDelivr (connexion Internet requise).

## Parcours

1. `index.html` — portail du pénitencier.
2. `docs/html/mode/mode.html` — choix du plan d’évasion (solo ; multijoueur à venir).
3. `docs/html/info/info.html` — plan d’évasion en 3 étapes verrouillées :
   - **01 Fiche d’écrou** : créateur 3D intégré ; son dernier bouton « Trouver sa salle d’évasion » débloque l’étape 02 ;
   - **02 Salle d’évasion** : ouvre `docs/html/choix-salle/choix-salle.html` (catalogue classé par difficulté, nombre de salles et durée, avec description et rapport de situation) ;
   - **03 Lancement** : débloquée quand une salle est choisie, prépare le bunker avant de lancer le jeu dans toute la fenêtre du navigateur.
4. `docs/html/escape-room/Sas-07/escape-room.html` — escape room 3D « Sas 07 » : le jeu démarre à la **Gate 4** (lobby en surface), on ouvre le porte-coffre, on traverse le tunnel et on descend dans le **bunker souterrain** ; au fond du couloir principal, la porte mène au **complexe Z-17** (voir `docs/assets/z17/README.md`). Niveau de départ : `docs/js/escape-room/Sas-07/07c-monde-z17.js`, carte `docs/assets/z17/monde/z17_monde.glb`. Les anciennes salles 1 à 6 ont été supprimées en vue d’une refonte (dernière version dans git : commit `649b3ed`). Le complexe est un parcours de quêtes : chacun des 7 boîtiers électriques s’active après sa propre chaîne d’énigmes (générateur, disjoncteurs, leviers d’émission, batterie de la salle forte, parabole, badge médical, session de l’ordinateur central pour le code de l’armurerie, carte SILO) — logique dans `docs/js/escape-room/Sas-07/07b-quetes-z17.js`.

## Partie 01 — Prompt Claude : commencer le modèle 3D de l’hôpital

Copiez le prompt ci-dessous dans Claude avec le dépôt ouvert comme espace de travail. Il lui demande de repartir de zéro pour le modèle de l’hôpital, tout en réutilisant l’infrastructure du jeu, et de privilégier le réalisme, la variété et la cohérence plutôt que la répétition d’éléments.

```text
Tu travailles dans le dépôt Last_Refuge-XM. Ta tâche est de créer, en partant de zéro, le modèle 3D explorable d’un grand hôpital psychiatrique abandonné, dans l’univers de Last Refuge. Lis les fichiers et le code pertinents avant de modifier quoi que ce soit, puis implémente réellement une première version dans le projet : ne te limite pas à une proposition, une image ou un plan écrit.

Le niveau de réalisme visé est un rendu aussi crédible que possible à l’échelle humaine, comme un vrai lieu photographié : architecture plausible, proportions vérifiées, matériaux avec relief et usure, objets détaillés, éclairage naturel et dégâts localisés. « 100 % réaliste » est un objectif artistique, pas une garantie technique : ne prétends pas l’avoir atteint sans vérification visuelle dans le jeu.

Repars de zéro pour la géométrie et les accessoires de l’hôpital : ne réutilise pas un ancien modèle d’hôpital ni des salles préfabriquées comme résultat final. Tu peux réutiliser les contrôles, le chargeur, les collisions, les outils de génération et les conventions d’intégration déjà présents dans le dépôt, ainsi que consulter les images et textures fournies comme références. Ne confonds pas « modèle créé de zéro » avec « réécrire le moteur du jeu ».

## Objectif de cette première partie

Construire une base 3D jouable et cohérente pour l’hôpital : volumes extérieurs principaux, structure et circulation verticale du bâtiment, graybox complet des niveaux, puis **une première salle très détaillée : le hall principal d’entrée**. Fais ensuite des autres pièces du rez-de-chaussée (salle d’attente, urgences, pharmacie) des espaces cohérents mais moins détaillés pour cette première livraison. Prépare les autres niveaux avec des volumes et des accès cohérents, sans prétendre qu’ils sont décorés ou terminés s’ils ne le sont pas. Le résultat doit pouvoir être chargé et parcouru dans l’application existante.

## Avant de coder

1. Inspecte la structure du dépôt, les conventions de la scène 3D existante, son chargement d’assets, ses contrôles, ses collisions, son éclairage et ses scripts de génération éventuels. Réutilise les mécanismes déjà en place ; ne crée pas un second moteur ou un viewer isolé.
2. Lis `a_integrer_avec_ia/claude_en_ligne/images-references/hopital_2.0/HOPITAL_PSYCHIATRIQUE_ZOMBIE_REFERENCE_MASTER/README.md` et `.../texture/README.md`.
3. Examine les références visuelles, en particulier `00_MASTER_REFERENCE_BOARD/`, `01_EXTERIEUR/VUE_GLOBALE/`, `02_REZ_DE_CHAUSSEE/` et `V2_REPRISE/02_REZ_DE_CHAUSSEE/`. Compare plusieurs vues d’une même zone. Les images sont des concepts parfois contradictoires, pas des plans cotés : ne déduis pas une géométrie exacte d’une image isolée.
4. Examine les textures individuelles dans `texture/`. Les planches de textures sont des aperçus et ne doivent pas être appliquées comme des atlas. Les cartes normale, rugosité et AO sont estimées : contrôle leur résultat visuel, leur échelle et leur convention avant utilisation.
5. Pour l’extérieur et les véhicules, tu es autorisé à consulter des références visuelles supplémentaires, notamment des ambulances et véhicules hospitaliers réels. Compare plusieurs photos (avant, côtés, arrière et détails) pour respecter des proportions, équipements, roues, portes et marquages plausibles. Choisis des sources consultables et note leurs liens dans le compte rendu. Utilise-les comme références pour créer tes propres modèles ; n’intègre pas de modèles 3D ou de textures tiers sans vérifier leur licence.
6. Repère les limites et confirme le format, le point d’entrée et les étapes nécessaires pour lancer et vérifier le niveau dans le projet.

## Échelle et architecture — exigences non négociables

- Utilise les mètres comme unités, X pour la largeur de façade, Y pour la profondeur et Z pour la hauteur. Établis une origine et une orientation uniques, puis documente-les.
- La proposition initiale du guide est d’environ 72 m × 24 m. Pour ce projet, l’hôpital doit être nettement plus grand : prends environ **108 m de large × 36 m de profondeur** comme emprise de départ (soit 1,5 fois plus large ET 1,5 fois plus profond). C’est une hypothèse de graybox à ajuster aux références, pas une mesure réelle.
- Prévois un sous-sol, le rez-de-chaussée, les étages 1 à 4 et le toit. Ils doivent être plus hauts que les niveaux suggérés dans le guide : vise environ **4,8 m entre planchers** et au moins **4,2 m de hauteur libre** dans les espaces principaux. Vérifie que cette hauteur est respectée après déduction des dalles, poutres et plafonds. Ajuste proprement les cotes si nécessaire, sans rendre les escaliers impraticables.
- Garde une structure institutionnelle massive : ailes, longues façades, baies rectangulaires, toit plat, dalles, poteaux, murs en béton et maçonnerie. Place des escaliers clairement lisibles près des deux extrémités latérales du bâtiment, en plus des circulations verticales réellement prévues par le plan, et représente leurs cages, paliers, portes, rampes, garde-corps et raccords de niveaux. Place aussi un noyau de deux ascenseurs au même endroit à chaque niveau. Réserve les gaines, paliers, portes, couloirs et accès de service sur des coordonnées alignées verticalement. N’ajoute pas un escalier « décoratif » qui ne mène nulle part.
- Distribution de départ : sous-sol technique et morgue ; RDC avec entrée, hall, attente, urgences et pharmacie ; étage 1 administratif ; étage 2 psychiatrie générale ; étage 3 haute sécurité et isolement ; étage 4 expérimentation, laboratoire, autopsie et quarantaine ; toit avec locaux techniques et héliport. La morgue du sous-sol et la salle d’autopsie de l’étage 4 sont deux salles distinctes.
- Fais d’abord les volumes, ouvertures et cheminements. Les joueurs doivent pouvoir circuler sans se coincer ; prévois portes, escaliers, ascenseurs, brancards et passages à une échelle crédible. N’ajoute pas de dégâts qui coupent les itinéraires essentiels.

## Direction artistique et matériaux réalistes

- Ambiance de nuit post-apocalyptique, froide et lisible : gris bleuté, béton, peinture verte désaturée, crème défraîchi, rouille et rares accents rouges d’urgence. État abandonné avancé, mais architecture et objets importants restent identifiables.
- Utilise des matériaux PBR distincts et à une échelle plausible : béton fissuré et taché, brique, enduit écaillé, carrelage, métal peint/rouillé, verre sale ou brisé, bois et vinyle usés. Combine les matériaux par géométrie ou masques ; ne simule pas toute l’architecture avec une image plaquée sur un seul mur.
- Commence par les cartes fournies si elles conviennent : `sol_damier`, `sol_hall_terrazzo`, `mur_vert`, `mur_creme`, `mur_beton_gris`, `plafond_beton`, `facade_brique`, `facade_beton`, `sol_exterieur`, `porte_metal_peint`, `bois_comptoir` et `vinyle_banc`, avec leurs cartes individuelles couleur, normale, rugosité et AO quand elles existent.
- N’invente pas de fausses cartes PBR mesurées : celles fournies sont provisoires. Corrige les raccords visibles, l’orientation et le tiling ; évite une répétition évidente à grande échelle. Si une carte est inadaptée, utilise un matériau simple crédible et signale ce qui reste à produire.
- Modélise les équipements qui donnent leur fonction aux salles : réception et contrôle d’accès, sièges, brancards/lits, chariots, armoires, pharmacie, signalétique, caméras, conduites, éclairage et mobilier. Garde des noms d’objets compréhensibles et des éléments réutilisables.
- Évite l’effet « copier-coller » : ne répète pas le même objet, la même tache, le même débris, le même motif d’usure ou le même groupe de végétation à intervalles réguliers. Varie les formes, rotations, états d’usure et compositions de façon crédible ; garde les motifs architecturaux répétitifs seulement quand ils sont logiques (fenêtres alignées, carreaux, structure).
- Crée un **catalogue de 500 éléments distincts** utilisables dans la première salle, le hall principal : mobilier d’accueil, matériel médical et administratif, signalétique, éclairage, objets personnels, déchets, débris, dégâts, détails architecturaux et végétation visible depuis les entrées. Organise le catalogue par catégories et donne à chaque entrée un nom précis, une fonction ou description, un état/variante et une indication d’emplacement pertinent. Les 500 entrées doivent représenter de vrais éléments différents, pas le même objet renommé ou des doublons artificiels. Enregistre le catalogue dans un format structuré adapté au projet (par exemple JSON), séparé de la scène.
- Sélectionne ensuite dans ce catalogue uniquement les éléments utiles pour le hall et compose la salle avec intention : zones d’accueil, circulation, points focaux, traces d’abandon et détails racontant l’histoire du lieu. Ne déverse pas les 500 objets dans la pièce et ne la surcharge pas. Le catalogue est un choix de possibilités ; le hall doit rester crédible, lisible, explorable et performant. Si le temps ou les outils empêchent de modéliser les 500 entrées, livre le catalogue structuré et crée d’abord un sous-ensemble soigné de modèles réellement distincts ; indique exactement ce qui reste à produire, sans maquiller des doublons en assets uniques.
- Ajoute davantage de verdure que dans les références les plus dépouillées : herbes hautes dans les fissures, mousses, plantes grimpantes et arbustes autour du bâtiment, végétation aux endroits où l’eau et la lumière peuvent réellement les faire pousser, et quelques plantes mortes ou tombées à l’intérieur près des ouvertures. Varie les espèces, tailles, densités et états ; évite un tapis uniforme ou des copies visibles. Ne bouche pas les portes, escaliers, fenêtres importantes, itinéraires jouables ou repères visuels.
- Modélise aussi des véhicules extérieurs convaincants, dont une ou plusieurs ambulances abandonnées. Respecte les références réelles consultées : dimensions et silhouette, carrosserie, roues et pneus, vitres, portes arrière et latérales, feux, rétroviseurs, poignées, détails de cabine, matériel visible et usure cohérente. Ajoute d’autres véhicules seulement s’ils servent la scène. Les véhicules doivent reposer au sol, avoir une échelle crédible et présenter des dégâts individualisés ; ne les remplace pas par des boîtes génériques ou des modèles identiques dupliqués.

## Éclairage et sol — contrainte prioritaire

L’éclairage doit créer une ambiance, mais **les lumières ne doivent pas se refléter sur le sol**. Les surfaces de sol ne doivent afficher ni reflets de néons, ni points lumineux spéculaires, ni longues traînées brillantes.

- Donne aux sols une rugosité élevée (en général 0,9 à 1,0) et un matériau non métallique. Désactive ou évite les réflexions de sol, le plan miroir, le screen-space reflection et tout shader qui produit des reflets spéculaires au sol.
- Ne rends pas les carrelages ou l’asphalte brillants pour signifier qu’ils sont sales ou humides. Pour une flaque nécessaire, crée un élément local distinct, discret et mat par défaut ; pas de grandes surfaces miroir.
- Les lumières doivent éclairer les pièces et les objets sans produire de reflet sur le sol. Teste les luminaires depuis plusieurs angles et réduis le spéculaire au besoin au niveau du matériau ou du shader, pas en supprimant arbitrairement tout l’éclairage de la scène.
- Utilise une lumière froide venant des fenêtres, quelques lumières d’urgence rouges très localisées, des ombres lisibles et un peu de poussière si le moteur le permet sans coût excessif. N’obscurcis pas les détails nécessaires à la navigation.

## Intégration, performance et qualité

- Intègre le niveau dans le parcours ou le chargeur existant conformément aux conventions du dépôt. Si tu produis un GLB, conserve des noms de nœuds utiles, des matériaux embarqués compatibles, l’échelle correcte et des collisions séparées des détails décoratifs. Si le projet génère sa géométrie par code, suis son générateur et n’ajoute pas de fichier binaire généré inutilement.
- Organise la scène par bâtiment, niveau et pièce. Réutilise les modules (murs, portes, fenêtres, colonnes, dalles, luminaires) et partage les matériaux au lieu de dupliquer inutilement géométrie et textures.
- Limite les textures et la géométrie à un niveau adapté au WebGL déjà utilisé par le projet. Ne sacrifie pas la lisibilité ou la stabilité des collisions pour ajouter des détails coûteux.
- Ne modifie pas les systèmes sans rapport (menus, création de personnage, réglages, progression ou autres salles). Ne supprime et ne remplace aucune référence originale. Garde les modifications ciblées et compatibles avec les changements déjà présents dans le dépôt.
- Pas de faux résultat : si une étape dépend d’un outil ou d’un asset indisponible, explique le blocage et laisse un niveau lançable dans l’état atteint.

## Plan de travail demandé

1. Résume brièvement les conventions 3D existantes et choisis le chemin d’intégration le plus naturel.
2. Construis l’emprise agrandie et le graybox complet des niveaux, avec les hauteurs, dalles, circulations, noyaux verticaux et accès alignés.
3. Crée le catalogue de 500 éléments distincts, puis choisis les accessoires du hall avec soin au lieu de remplir la salle automatiquement.
4. Modélise en détail le hall principal, sa réception, ses portes et ses vues vers l’extérieur ; garde l’attente, les urgences et la pharmacie comme volumes de graybox cohérents pour la suite.
5. Ajoute les escaliers latéraux fonctionnels et les circulations alignées ; modélise les véhicules et ajoute la végétation de façon variée et contextuelle.
6. Ajoute les matériaux réalistes fournis et l’éclairage d’ambiance, en vérifiant explicitement l’absence de reflets lumineux sur les sols.
7. Branche le niveau au jeu ; vérifie visuellement le chargement, l’échelle, les collisions, les passages, les escaliers, les textures, le caractère non répétitif de la scène et les performances par les commandes ou tests disponibles dans le dépôt.
8. Termine par un compte rendu concis : fichiers changés, manière de lancer le niveau, références externes des véhicules, vérifications effectuées, limites connues et prochaines étapes. N’affirme pas qu’un test a réussi s’il n’a pas été exécuté.

Commence maintenant par l’inspection du dépôt, puis implémente cette première partie sans attendre une validation intermédiaire. Quand une décision architecturale n’est pas fixée par les références, choisis une solution cohérente, note-la clairement comme hypothèse et garde-la facile à ajuster.
```

**Langues :** le site existe en français et en anglais. Le sélecteur FR / EN est en haut du menu principal (et dans Options › Affichage › Langue / Language) ; le choix est mémorisé avec les réglages. La traduction est faite à l’affichage par `docs/js/commun/langue.js` (dictionnaire français → anglais) : pour un nouveau texte, ajoutez sa traduction dans ce fichier.

Autres pages : `docs/html/createur-personnage/createur-personnage.html` (créateur seul), `docs/html/options/options.html` (réglages, bouton ✕ qui ramène à la page d’origine), `docs/html/dev/dev.html` (poste de garde / DEV), `404.html`.

La progression (fiche terminée, salle choisie) est enregistrée dans le navigateur (`lastrefuge.progress`), ainsi que les réglages (`lastrefuge.reglages`) et le détenu (`lastrefuge-3d-character`).

## Réglages et manette

`docs/js/commun/reglages.js` + `docs/css/commun/reglages.css` forment la console de réglages commune à la page Options et au menu Échap du jeu : affichage, audio, clavier & souris, manette, accessibilité (et « Partie » en jeu). Toutes les touches clavier et tous les boutons de manette sont **réaffectables** ; les indices du jeu affichent les touches choisies.

Par défaut : **WASD** pour marcher, souris pour regarder (un clic initial autorise la capture du curseur, puis il n’est plus nécessaire de maintenir le clic ; Échap libère le curseur). F allume ou éteint la lampe. Le navigateur doit autoriser le verrouillage du pointeur. À la manette : sticks pour marcher / regarder, A interagir, B s’accroupir, Y lampe, L3 courir, LB inventaire, RB carnet, R3 vue, Menu réglages. `docs/js/commun/manette-menus.js` gère la navigation des menus à la manette.

Dans le créateur, « Continuer » déverrouille l’étape suivante ; les étapes déjà visitées restent accessibles. La croix ou le stick gauche navigue entre les choix, A valide, B revient et le stick droit tourne l’aperçu. Les manettes compatibles avec la disposition standard de l’API Gamepad sont prises en charge ; leur disponibilité dépend du navigateur et de la console.

Si le jeu ralentit, le contour lumineux des objets peut être temporairement désactivé avant de réduire la résolution ; le cadre de sélection reste visible.

Le menu des réglages met la partie en pause : le temps, les animations et leurs délais reprennent à sa fermeture.

**Options → Affichage → Mode PC peu puissant** adapte la résolution et réduit la distance d’affichage, les lumières ; il désactive les ombres, le halo et le contour 3D en jeu. La sélection des objets reste visible ; désactiver ce mode rétablit les réglages graphiques précédents.
Le compteur **FPS** s’affiche dès le lancement ; le bouton **FPS** en jeu ou **Échap → Partie → Compteur FPS** permet de le masquer temporairement.
En cas d’erreur non gérée, d’échec de chargement ou de perte du contexte WebGL, le jeu tente de télécharger localement `crash.txt` avec les détails disponibles ; un lien permet de le télécharger si le navigateur bloque l’opération automatique. Vérifiez son contenu avant de le partager. Un arrêt complet du navigateur ou de la console ne permet pas de produire ce rapport.
Le moteur demande au navigateur un GPU haute performance. Le choix du GPU reste toutefois contrôlé par le navigateur et le système.

Les menus proposent une ambiance sonore générée en direct. Si le navigateur bloque la lecture automatique, elle démarre à la première interaction. **Options → Audio → Ambiance des menus** permet de la couper ; les volumes général et musique s’appliquent également.

Les réglages d’accessibilité proposent une correction ou une simulation des couleurs et une intensité ajustable. Les planches proposées sont des repères visuels, pas un test médical. Les coiffures longues se balancent pendant les mouvements du personnage ; cet effet est réduit avec la préférence de réduction des animations.

Le HUD affiche le portrait et le nom du détenu, avec la police, la couleur et le style choisis.

Un objet n’est activable (clic, E ou A) que si le corps du détenu est à moins de **3 m** de lui (`CONFIG.interactReach`) ; plus loin, l’indice affiche « Approchez-vous » et le cadre de sélection devient gris. Le cadre suit l’objet visé en douceur.

En première personne, les mains reprennent l'apparence et les accessoires du personnage. Le Sas 07 ne comporte ni arme ni combat.

## Ajouter une escape room

Ajoutez une entrée dans `docs/js/commun/escape-rooms.js` (code, nom, difficulté 1–5, nombre de salles, durée, description, narration, `url`). Sans `url`, le dossier s’affiche « en préparation ».

## Organisation

```text
LAST-REFUGE-XM/
├── index.html · 404.html            points d’entrée à la racine
└── docs/
    ├── assets/
    │   ├── creation-personnage/      bibliothèque 3D du détenu (partagée créateur + jeu)
    │   ├── z17/                      complexe Z-17 (.glb compressés), arène (à venir), générateur Python
    │   │   ├── personnage_armes.js   point d’entrée unique
    │   │   ├── donnees/              palettes.json, données, sélection/validation
    │   │   ├── outils/ · materiaux/ · tete/ · visage/ · cheveux/ · barbes/
    │   │   ├── lunettes/ · couvre-chefs/ · details-visage/ · especes/
    │   │   ├── corps/ · tenues/ · pantalons/ · bottes/ · gants/ · bras/
    │   │   ├── equipement/ · sacs-a-dos/ · armes/ · assemblage/
    │   └── svg/                      illustrations (pénitencier, enceinte, bloc cellulaire, bunker, favicon)
    ├── css/      commun/ (site.css, reglages.css) + une feuille par page ; escape-room/Sas-07/
    ├── data/     content.json (textes des pages)
    ├── html/     une page par dossier ; escape-room/Sas-07/
    └── js/
        ├── commun/                   préférences, contenu, progression, catalogue des salles, réglages, manette
        ├── createur-personnage/      scène et interface du créateur
        └── escape-room/Sas-07/       chargeur escape-room.js + fichiers du jeu dans l’ordre
            └── z17/                  modules du complexe Z-17 ; arena/ = arène zombies (pas encore branchée)
```

Les modèles du détenu sont **générés par le code**, ce qui permet toutes les combinaisons de couleurs et de pièces. Les détenus enregistrés restent disponibles dans le navigateur.

Les fichiers du Sas 07 partagent la même portée : `escape-room.js` les lit dans l’ordre de sa liste `FICHIERS` et les exécute comme un seul script. Pour ajouter du code au jeu, créez un fichier dans `docs/js/escape-room/Sas-07/` et ajoutez-le à cette liste.

L’interface vise les ordinateurs, tablettes et consoles dès 768 px de largeur ; les animations respectent le réglage « Animations » et la préférence système de réduction du mouvement.

La documentation de conception se trouve dans [documentation/AFTERLOCK-ESCAPE-ROOM-XM.md](documentation/AFTERLOCK-ESCAPE-ROOM-XM.md).
