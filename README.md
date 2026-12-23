# LAST-REFUGE-XM

Escape room de survie dans un **pénitencier militaire tombé aux mains des infectés**. Le site permet de préparer l'évasion. Le lancement principal du Sas 07 reste en reconstruction, mais sa zone de départ est jouable séparément.

## Lancer le projet

Le site est hébergé sur GitHub Pages :
[https://xaviermartineau.github.io/Last_Refuge-XM/](https://xaviermartineau.github.io/Last_Refuge-XM/).

Pour développer en local uniquement, lancez `python -m http.server 8000`
depuis la racine du dépôt, puis ouvrez `http://localhost:8000/`. Les modules
3D ne fonctionnent pas en ouvrant les fichiers directement en `file://`.
Three.js est chargé depuis jsDelivr : une connexion Internet est nécessaire.

Après publication de ces modifications, la zone 01 sera accessible directement
sur la [zone de départ en ligne](https://xaviermartineau.github.io/Last_Refuge-XM/docs/projet/Sas-07/01-zone-accueil/).

## Parcours

1. `index.html` — portail du pénitencier.
2. `docs/projet/menu-et-accueil/html/mode/mode.html` — choix du plan d’évasion (solo ; multijoueur à venir).
3. `docs/projet/menu-et-accueil/html/info/info.html` — plan d’évasion en 3 étapes verrouillées :
   - **01 Fiche d’écrou** : aperçu du personnage provisoire ; « Continuer avec le modèle provisoire » débloque l’étape 02 ;
   - **02 Salle d’évasion** : ouvre `docs/projet/menu-et-accueil/html/choix-salle/choix-salle.html` (catalogue classé par difficulté, nombre de salles et durée, avec description et rapport de situation) ;
   - **03 Lancement** : temporairement verrouillé, aucune salle n'étant disponible.
4. `docs/projet/Sas-07/html/escape-room.html` — avis d'indisponibilité du Sas 07 pendant sa reconstruction. L'archive `a_integrer_avec_ia/dans_le_projet/z17_bunker.zip` est conservée.

La [zone 01 importée](docs/projet/Sas-07/01-zone-accueil/README.md) est une
scène jouable autonome ; elle n'est pas encore connectée au lancement du Sas 07.

**Langues :** le site existe en français et en anglais. Le sélecteur FR / EN est en haut du menu principal (et dans Options › Affichage › Langue / Language) ; le choix est mémorisé avec les réglages. La traduction est faite à l’affichage par `docs/projet/menu-et-accueil/js/commun/langue.js` (dictionnaire français → anglais) : pour un nouveau texte, ajoutez sa traduction dans ce fichier.

Autres pages : `docs/projet/menu-et-accueil/html/createur-personnage/createur-personnage.html` (créateur seul), `docs/projet/menu-et-accueil/html/options/options.html` (réglages, bouton ✕ qui ramène à la page d’origine), `docs/projet/menu-et-accueil/html/dev/dev.html` (poste de garde / DEV), `404.html`.

La progression (fiche terminée, salle choisie) est enregistrée dans le navigateur (`lastrefuge.progress`), ainsi que les réglages (`lastrefuge.reglages`) et le détenu (`lastrefuge-3d-character`).

## Réglages et manette

La console commune de réglages est utilisée par le site et par la scène de départ. Dans celle-ci, seules les options actuellement prises en charge sont affichées : langue, champ de vision, graphismes, volumes général et effets, commandes clavier et manette.

Dans la zone 01 : **WASD** pour marcher, souris pour regarder, **Maj** pour courir, **Espace** pour sauter, **Ctrl/C** pour s'accroupir, **E** ou clic pour interagir, **H** pour l'inventaire, **O** pour le carnet et **Échap** pour les réglages. Les touches sont réaffectables. La manette standard et les commandes tactiles sont également prises en charge ; le saut manette est fixé à X. Voir les [commandes et limites de la zone](docs/projet/Sas-07/01-zone-accueil/README.md).

La personnalisation du personnage et des armes est temporairement indisponible pendant leur refonte. Un modèle simple de 1,74 m de haut et 0,62 m de large sert d'aperçu et de personnage jouable ; les anciennes sauvegardes du navigateur ne sont pas modifiées. Les anciens modèles et leur code sont conservés dans [personnages_archive.zip](a_integrer_avec_ia/dans_le_projet/personnages_archive.zip) et [armes_archive.zip](a_integrer_avec_ia/dans_le_projet/armes_archive.zip). Les deux archives contiennent aussi des copies des fichiers communs d'intégration d'origine ; ne pas les écraser aveuglément lors d'une restauration. Dans l'aperçu, la souris ou le stick droit tourne la caméra ; la manette permet de valider ou revenir. Les manettes compatibles avec la disposition standard de l’API Gamepad sont prises en charge ; leur disponibilité dépend du navigateur et de la console.

Le menu des réglages met la partie en pause : le temps, les animations et leurs délais reprennent à sa fermeture.

**Options → Affichage → Graphismes** propose plusieurs profils. Dans la zone 01, les textures, la résolution, le halo, la luminosité et la distance sont réglables en direct ; le mode performance limite les textures et la distance et désactive le halo. Les fichiers d'origine ne sont pas modifiés. Les ombres et le test de performance ne sont pas disponibles dans cette scène.
**Contrainte de conception :** le projet doit rester jouable et fluide sur un PC peu puissant avec le profil Potato PC. Optimiser les nouvelles zones et séquences dès leur conception : limiter géométrie, textures, lumières et objets simultanés, et charger les ressources par zone sans bloquer la progression. Lorsque le jeu sera rétabli, tester notamment les hangars, l'avion, les ascenseurs et les pistes sur une machine représentative : viser au moins 50 FPS en moyenne et au plus 5 % d'images de plus de 50 ms, conformément aux critères du test existant. Consigner le matériel et les résultats ; cette cible ne garantit pas la fluidité sur tous les ordinateurs.
**Affichage → Tester les paramètres** est temporairement indisponible avec le Sas 07. Lorsqu'il sera rétabli, il testera les profils Potato PC, Faible, Normal et Haut pendant 30 secondes de jeu actif, puis enregistrera le profil le plus élevé ayant atteint 50 FPS en moyenne et au plus 5 % d'images lentes (plus de 50 ms). Si aucun profil ne réussit, Potato PC est retenu. En rendu logiciel, seul Potato PC est testé. Le test se met en pause dans les menus et lorsque l’onglet est masqué ; modifier les réglages graphiques l'annule. Il mesure le rendu réel dans les zones visitées, sans garantir une fluidité donnée. Le navigateur peut masquer ou réduire les informations matérielles ; le nom exact du processeur, la mémoire vidéo et la puissance du PC ne sont pas inventés.
Les outils de diagnostic, le compteur FPS et le rapport de crash de l'ancien moteur ne sont pas intégrés à la zone 01 autonome.

Dans la zone 01, la barre d'endurance permet 15 secondes de course effective. Elle se recharge après 3 secondes sans courir ; après épuisement, relâchez puis réactivez le sprint. Les pauses figent la barre.

Les menus proposent une ambiance sonore générée en direct. Si le navigateur bloque la lecture automatique, elle démarre à la première interaction. **Options → Audio → Ambiance des menus** permet de la couper ; les volumes général et musique s’appliquent également.

Les réglages d’accessibilité du site ne sont pas encore reliés à la scène autonome.

Le HUD affiche le portrait provisoire et le nom enregistré du détenu, l'endurance et les objectifs.

Les objets ouvrables sont activables jusqu'à **4 m à l'horizontale**, avec une différence de hauteur maximale de 1,75 m depuis les yeux. La scène ne comporte pas encore de collecte, d'arme ni de combat.

## Ajouter une escape room

Ajoutez une entrée dans `docs/projet/menu-et-accueil/js/commun/escape-rooms.js` (code, nom, difficulté 1–5, nombre de salles, durée, description, narration, `url`). Sans `url`, le dossier s’affiche « en préparation ».

## Organisation

```text
LAST-REFUGE-XM/
├── index.html · 404.html            points d’entrée à la racine
└── docs/
    ├── assets/                       médias et bibliothèque 3D du détenu
    └── projet/
        ├── menu-et-accueil/          pages, styles, données et scripts avant le jeu
        └── Sas-07/
            ├── css/ · html/          interface du jeu
            ├── js/                   hud, commandes, fonctionnement, personnage
            └── 01-zone-accueil/ · 02-zone-hangar/ · 02b-zone-piste/ · 02c-zone-piste-bunker/ · 03-zone-bunker/
```

Les modèles du détenu sont **générés par le code**, ce qui permet toutes les combinaisons de couleurs et de pièces. Les détenus enregistrés restent disponibles dans le navigateur.

L'ancien moteur du Sas 07 charge ses scripts dans une portée commune. La zone 01 autonome utilise ses propres modules dans `01-zone-accueil/js/` ; modifier l'ancien moteur ne modifie pas automatiquement cette scène.

L'interface du site vise les ordinateurs, tablettes et consoles dès 768 px de largeur.

La documentation de conception se trouve dans [documentation/AFTERLOCK-ESCAPE-ROOM-XM.md](documentation/AFTERLOCK-ESCAPE-ROOM-XM.md). Le [guide des fichiers](documentation/GUIDE-FICHIERS.md) décrit les sources et leurs interactions.

## Crédits et références

Références de toilettes utilisées pour le projet :

- [Rote Toilette — Europosters](https://www.europosters.fr/rote-toilette-f134582774)
- [Toilette allongée HOROW — Home Depot Canada](https://www.homedepot.ca/produit/horow-toilette-allongee-21-po-2-pieces-extra-haute-chasse-simple-1-28-gpf-siege-inclus/1001920681)

Images de référence :

- [Moteur diesel V16 fictif à douze turbos](docs/assets/images/references/vehicules/moteur-v16/README.md) : références générées par IA et dimensions proposées pour la modélisation 3D.
- Véhicules militaires et ambulance : **AI generated by Gemini**.
- Hélicoptère Boeing CH-47 Chinook : [photographie de référence — Wikipédia](https://fr.wikipedia.org/wiki/Boeing_CH-47_Chinook#/media/Fichier:CH-47_assigned_to_3rd_General_Support_Aviation_Battalion,_82nd_Combat_Aviation_Brigade.jpg).
- Hangar souterrain, route et matériaux : images générées par IA ; voir le [plan de référence](docs/assets/images/references/zone-02_hangar/PLAN-3D.md).
- Planches de prison et de bunker : références visuelles de salles, couloirs et équipements ; leur source n'est pas précisée.

Textures et modèle 3D provenant de CGTrader :

- Texture de boue (mud) : [hoangduc203 — CGTrader](https://www.cgtrader.com/designers/hoangduc203?utm_source=credit&utm_source=credit_item_page)
- Eau : [zer0eon — CGTrader](https://www.cgtrader.com/designers/zer0eon?utm_source=credit&utm_source=credit_item_page)
- Camion-benne (dump truck) : [vejtasa-vojtech — CGTrader](https://www.cgtrader.com/designers/vejtasa-vojtech?utm_source=credit&utm_source=credit_item_page)

Sons du Sas 07 : effets d'interface, mécanismes, outils et ambiance synthétisés avec Web Audio, puis enregistrés en WAV. La [liste des sons](docs/assets/audio/README.md) décrit chaque fichier.

Modèles 3D réalisés avec **Claude AI Pro**.

Bibliothèques et polices utilisées :

- [Three.js](https://threejs.org/) : GLTFLoader, GLTFExporter et OrbitControls.
- [Google Fonts](https://fonts.google.com/)
