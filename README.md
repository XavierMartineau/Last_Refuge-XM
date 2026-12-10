# LAST-REFUGE-XM

Escape room de survie dans un **pénitencier militaire tombé aux mains des infectés** (thème prison / bunker / zombie post-apocalyptique). Le site permet de préparer l’évasion ; le lancement du jeu est temporairement indisponible pendant la reconstruction du Sas 07.

## Lancer le projet

Les pages 3D (créateur, escape room) utilisent des modules JavaScript et chargent des données JSON : ouvrez le projet avec un **serveur HTTP local**, pas en `file://`.
Ouvrer ou cliquer sur le lien suivant pour accéder au projet :
[Accéder au projet](https://xaviermartineau.github.io/Last_Refuge-XM/)

three.js est chargé depuis le CDN jsDelivr (connexion Internet requise).

## Parcours

1. `index.html` — portail du pénitencier.
2. `docs/projet/menu-et-accueil/html/mode/mode.html` — choix du plan d’évasion (solo ; multijoueur à venir).
3. `docs/projet/menu-et-accueil/html/info/info.html` — plan d’évasion en 3 étapes verrouillées :
   - **01 Fiche d’écrou** : aperçu du personnage provisoire ; « Continuer avec le modèle provisoire » débloque l’étape 02 ;
   - **02 Salle d’évasion** : ouvre `docs/projet/menu-et-accueil/html/choix-salle/choix-salle.html` (catalogue classé par difficulté, nombre de salles et durée, avec description et rapport de situation) ;
   - **03 Lancement** : temporairement verrouillé, aucune salle n'étant disponible.
4. `docs/projet/Sas-07/html/escape-room.html` — avis d'indisponibilité du Sas 07 pendant sa reconstruction. L'archive `a_integrer_avec_ia/dans_le_projet/z17_bunker.zip` est conservée.

La [zone 01 importée](docs/projet/Sas-07/01-zone-accueil/README.md) dispose
d'une visionneuse autonome accessible séparément ; elle n'est pas encore
connectée au lancement du Sas 07.

**Langues :** le site existe en français et en anglais. Le sélecteur FR / EN est en haut du menu principal (et dans Options › Affichage › Langue / Language) ; le choix est mémorisé avec les réglages. La traduction est faite à l’affichage par `docs/projet/menu-et-accueil/js/commun/langue.js` (dictionnaire français → anglais) : pour un nouveau texte, ajoutez sa traduction dans ce fichier.

Autres pages : `docs/projet/menu-et-accueil/html/createur-personnage/createur-personnage.html` (créateur seul), `docs/projet/menu-et-accueil/html/options/options.html` (réglages, bouton ✕ qui ramène à la page d’origine), `docs/projet/menu-et-accueil/html/dev/dev.html` (poste de garde / DEV), `404.html`.

La progression (fiche terminée, salle choisie) est enregistrée dans le navigateur (`lastrefuge.progress`), ainsi que les réglages (`lastrefuge.reglages`) et le détenu (`lastrefuge-3d-character`).

## Réglages et manette

`docs/projet/menu-et-accueil/js/commun/reglages.js` + `docs/projet/menu-et-accueil/css/commun/reglages.css` forment la console de réglages commune à la page Options et au menu Échap du jeu : affichage, audio, clavier & souris, manette, accessibilité (et « Partie » en jeu). Toutes les touches clavier et tous les boutons de manette sont **réaffectables** ; les indices du jeu affichent les touches choisies.

Par défaut : **WASD** pour marcher, **Espace** pour faire un petit saut lorsque le personnage est au sol, souris pour regarder (un clic initial autorise la capture du curseur, puis il n’est plus nécessaire de maintenir le clic ; Échap libère le curseur). Le saut est désactivé accroupi et pendant les pauses ; sa touche est modifiable dans Options → Clavier & souris. F allume ou éteint la lampe. Le navigateur doit autoriser le verrouillage du pointeur. À la manette : sticks pour marcher / regarder, A interagir, B s’accroupir, Y lampe, L3 courir, LB inventaire, RB carnet, R3 vue, Menu réglages. `docs/projet/menu-et-accueil/js/commun/manette-menus.js` gère la navigation des menus à la manette.

La personnalisation du personnage et des armes est temporairement indisponible pendant leur refonte. Un modèle simple de 1,74 m de haut et 0,62 m de large sert d'aperçu et de personnage jouable ; les anciennes sauvegardes du navigateur ne sont pas modifiées. Les anciens modèles et leur code sont conservés dans [personnages_archive.zip](a_integrer_avec_ia/dans_le_projet/personnages_archive.zip) et [armes_archive.zip](a_integrer_avec_ia/dans_le_projet/armes_archive.zip). Les deux archives contiennent aussi des copies des fichiers communs d'intégration d'origine ; ne pas les écraser aveuglément lors d'une restauration. Dans l'aperçu, la souris ou le stick droit tourne la caméra ; la manette permet de valider ou revenir. Les manettes compatibles avec la disposition standard de l’API Gamepad sont prises en charge ; leur disponibilité dépend du navigateur et de la console.

Le menu des réglages met la partie en pause : le temps, les animations et leurs délais reprennent à sa fermeture.

**Options → Affichage → Graphismes** propose les profils Personnalisé, Haut, Normal, Faible, Potato PC et Preset ajusté. Modifier un réglage individuel sélectionne Personnalisé. La taille maximale des textures redimensionne les images utilisables en mémoire sans modifier les fichiers officiels ; les textures techniques non redimensionnables restent intactes. La résolution maximale, le halo, les ombres et la distance sont également réglables. Le mode performance réduit davantage la résolution, limite les textures à 512 px et la distance à 60 m, et désactive les ombres et le halo ; le désactiver rétablit les réglages précédents.
**Contrainte de conception :** le projet doit rester jouable et fluide sur un PC peu puissant avec le profil Potato PC. Optimiser les nouvelles zones et séquences dès leur conception : limiter géométrie, textures, lumières et objets simultanés, et charger les ressources par zone sans bloquer la progression. Lorsque le jeu sera rétabli, tester notamment les hangars, l'avion, les ascenseurs et les pistes sur une machine représentative : viser au moins 50 FPS en moyenne et au plus 5 % d'images de plus de 50 ms, conformément aux critères du test existant. Consigner le matériel et les résultats ; cette cible ne garantit pas la fluidité sur tous les ordinateurs.
**Affichage → Tester les paramètres** est temporairement indisponible avec le Sas 07. Lorsqu'il sera rétabli, il testera les profils Potato PC, Faible, Normal et Haut pendant 30 secondes de jeu actif, puis enregistrera le profil le plus élevé ayant atteint 50 FPS en moyenne et au plus 5 % d'images lentes (plus de 50 ms). Si aucun profil ne réussit, Potato PC est retenu. En rendu logiciel, seul Potato PC est testé. Le test se met en pause dans les menus et lorsque l’onglet est masqué ; modifier les réglages graphiques l'annule. Il mesure le rendu réel dans les zones visitées, sans garantir une fluidité donnée. Le navigateur peut masquer ou réduire les informations matérielles ; le nom exact du processeur, la mémoire vidéo et la puissance du PC ne sont pas inventés.
Le test affiche le moteur WebGL, la taille maximale des textures et, lorsqu'ils sont communiqués, le nombre de cœurs logiques et la mémoire RAM approximative (valeur arrondie et limitée par le navigateur). Le compteur **FPS** s’affiche dès le lancement avec une indication de fluidité ; le bouton **FPS** en jeu ou **Échap → Partie → Compteur FPS** permet de le masquer temporairement.
En cas d’erreur non gérée, d’échec de chargement ou de perte du contexte WebGL, le jeu tente de télécharger localement `crash.txt` avec les détails disponibles ; un lien permet de le télécharger si le navigateur bloque l’opération automatique. Vérifiez son contenu avant de le partager. Un arrêt complet du navigateur ou de la console ne permet pas de produire ce rapport.
Le moteur demande au navigateur un GPU haute performance. Le choix du GPU reste toutefois contrôlé par le navigateur et le système.

**Options → Affichage → Mode d’affichage du jeu** propose Fenêtré, Plein écran et Sans bordure. Sur le Web, Sans bordure utilise le même plein écran du navigateur : une véritable fenêtre native sans bordure n'est pas accessible au site. Le mode Automatique demande le plein écran sur Xbox lorsque la console est identifiable, sinon il reste fenêtré. Le navigateur peut refuser le plein écran ou exiger une interaction ; au lancement direct, choisissez « Démarrer en plein écran » ou « Continuer en fenêtre ». Échap peut quitter le plein écran selon le navigateur.

Dans le Sas 07, la marche est à 3,3 m/s et le sprint à 4,95 m/s. Le saut atteint environ 0,40 m en conditions idéales, et moins sous un plafond. Maintenez Maj ou le bouton tactile de sprint, ou activez L3 à la manette : la barre d'endurance permet 15 secondes de course effective. Elle se recharge en 5 secondes après 3 secondes sans courir ; après épuisement, relâchez puis réactivez le sprint. La course immobile, contre un mur ou accroupi ne consomme pas d'endurance. Les pauses figent la barre. La respiration et les autres effets respectent les volumes et la coupure du son.

Les menus proposent une ambiance sonore générée en direct. Si le navigateur bloque la lecture automatique, elle démarre à la première interaction. **Options → Audio → Ambiance des menus** permet de la couper ; les volumes général et musique s’appliquent également.

Les réglages d’accessibilité proposent une correction ou une simulation des couleurs et une intensité ajustable. Les planches proposées sont des repères visuels, pas un test médical.

Le HUD affiche le portrait et le nom du détenu, avec la police, la couleur et le style choisis.

Un objet n’est activable (clic, E ou A) que si le corps du détenu est à moins de **3 m** de lui (`CONFIG.interactReach`) ; plus loin, l’indice affiche « Approchez-vous ». À portée, il indique la touche d’interaction configurée.

En première personne, les mains reprennent l'apparence et les accessoires du personnage. Le Sas 07 ne comporte ni arme ni combat.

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

Les fichiers du Sas 07 partagent la même portée : `escape-room.js` les lit dans l’ordre de sa liste `FICHIERS` et les exécute comme un seul script. Pour ajouter du code au jeu, placez-le dans le dossier correspondant sous `docs/projet/Sas-07/js/` et ajoutez son chemin à cette liste.

L’interface vise les ordinateurs, tablettes et consoles dès 768 px de largeur ; les animations respectent le réglage « Animations » et la préférence système de réduction du mouvement.

La documentation de conception se trouve dans [documentation/AFTERLOCK-ESCAPE-ROOM-XM.md](documentation/AFTERLOCK-ESCAPE-ROOM-XM.md). Le [guide des fichiers](documentation/GUIDE-FICHIERS.md) décrit les sources et leurs interactions.

## Crédits et références

Références de toilettes utilisées pour le projet :

- [Rote Toilette — Europosters](https://www.europosters.fr/rote-toilette-f134582774)
- [Toilette allongée HOROW — Home Depot Canada](https://www.homedepot.ca/produit/horow-toilette-allongee-21-po-2-pieces-extra-haute-chasse-simple-1-28-gpf-siege-inclus/1001920681)

Images de référence :

- Véhicules militaires et ambulance : **AI generated by Gemini**.
- Hélicoptère Boeing CH-47 Chinook : [photographie de référence — Wikipédia](https://fr.wikipedia.org/wiki/Boeing_CH-47_Chinook#/media/Fichier:CH-47_assigned_to_3rd_General_Support_Aviation_Battalion,_82nd_Combat_Aviation_Brigade.jpg).
- Hangar souterrain, route et matériaux : images générées par IA ; voir le [plan de référence](docs/assets/images/references/zone-02_hangar/PLAN-3D.md).
- Planches de prison et de bunker : références visuelles de salles, couloirs et équipements ; leur source n'est pas précisée.

Sons du Sas 07 : effets d'interface, mécanismes, outils et ambiance synthétisés avec Web Audio, puis enregistrés en WAV. La [liste des sons](docs/assets/audio/README.md) décrit chaque fichier.

Modèles 3D réalisés avec **Claude AI Pro**.

Bibliothèques et polices utilisées :

- [Three.js](https://threejs.org/) : GLTFLoader, GLTFExporter et OrbitControls.
- [Google Fonts](https://fonts.google.com/)
