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

## Crédits et références

Références de toilettes utilisées pour le projet :

- [Rote Toilette — Europosters](https://www.europosters.fr/rote-toilette-f134582774)
- [Toilette allongée HOROW — Home Depot Canada](https://www.homedepot.ca/produit/horow-toilette-allongee-21-po-2-pieces-extra-haute-chasse-simple-1-28-gpf-siege-inclus/1001920681)

Références de matériaux et ressources utilisées pour le projet :

- [Three.js](https://threejs.org/)
- [GLTF Loader](https://threejs.org/docs/#examples/en/loaders/GLTFLoader)
- [GLTF Exporter](https://threejs.org/docs/#examples/en/exporters/GLTFExporter)
- [Orbit Controls](https://threejs.org/docs/#examples/en/controls/OrbitControls)
- [dat.GUI](https://github.com/dataarts/dat.gui)

Références de modèles 3D utilisées pour le projet :

- [Sketchfab](https://sketchfab.com/)
- [Poly Haven](https://polyhaven.com/)
- [CGTrader](https://www.cgtrader.com/)
- [TurboSquid](https://www.turbosquid.com/)

Références de textures utilisées pour le projet :

- [Poly Haven Textures](https://polyhaven.com/textures)
- [CC0 Textures](https://cc0textures.com/)

Références de sons utilisées pour le projet :

- [Freesound](https://freesound.org/)
- [ZapSplat](https://www.zapsplat.com/)

Références de polices utilisées pour le projet :

- [Google Fonts](https://fonts.google.com/)

Références de logiciels utilisées pour le projet :

- [Blender](https://www.blender.org/)
- [Visual Studio Code](https://code.visualstudio.com/)
- [Git](https://git-scm.com/)
- [Node.js](https://nodejs.org/)
- [npm](https://www.npmjs.com/)
- [GitHub](https://github.com/)

Références de navigateurs utilisées pour le projet :

- [Google Chrome](https://www.google.com/chrome/)
- [Mozilla Firefox](https://www.mozilla.org/firefox/)
- [Microsoft Edge](https://www.microsoft.com/edge)
- [Safari](https://www.apple.com/safari/)
- [Opera](https://www.opera.com/)

Références de frameworks utilisées pour le projet :

- [Three.js](https://threejs.org/)

références de bibliothèques utilisées pour le projet :

- [Three.js](https://threejs.org/)
- [dat.GUI](https://github.com/dataarts/dat.gui)
- [GLTF Loader](https://threejs.org/docs/#examples/en/loaders/GLTFLoader)
- [GLTF Exporter](https://threejs.org/docs/#examples/en/exporters/GLTFExporter)
- [Orbit Controls](https://threejs.org/docs/#examples/en/controls/OrbitControls)

- [Stats.js](https://github.com/mrdoob/stats.js/)

Références de plugins utilisées pour le projet :

- [Three.js Plugins](https://threejs.org/docs/#manual/en/introduction/Plugins)
- [Three.js Examples](https://threejs.org/examples/)
- [Three.js Extensions](https://threejs.org/docs/#manual/en/introduction/Extensions)

Références de ressources en ligne utilisées pour le projet :

- [MDN Web Docs](https://developer.mozilla.org/)
- [Stack Overflow](https://stackoverflow.com/)
- [Three.js Documentation](https://threejs.org/docs/)

référence dimages utilisées pour le projet :

- [Unsplash](https://unsplash.com/)
- [Pexels](https://www.pexels.com/)
- [Pixabay](https://pixabay.com/)
- [FreeImages](https://www.freeimages.com/)
- [StockSnap](https://stocksnap.io/)
- [Burst](https://burst.shopify.com/)
- [Reshot](https://www.reshot.com/)
- [Flickr](https://www.flickr.com/)
- [Getty Images](https://www.gettyimages.com/)
- [Adobe Stock](https://stock.adobe.com/)
- [Shutterstock](https://www.shutterstock.com/)
- [Depositphotos](https://depositphotos.com/)
- [123RF](https://www.123rf.com/)
- [Alamy](https://www.alamy.com/)
