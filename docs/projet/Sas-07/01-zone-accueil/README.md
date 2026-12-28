# Zone 01 — départ Z-17

Cette scène jouable, importée de `z17_monde_depart.zip`, est accessible sur
[GitHub Pages](https://xaviermartineau.github.io/Last_Refuge-XM/docs/projet/Sas-07/01-zone-accueil/).
Three.js est chargé depuis un CDN : une
connexion Internet est nécessaire. Pour développer en local uniquement, lancez
`python -m http.server 8000` depuis la racine du dépôt et ouvrez
`http://localhost:8000/docs/projet/Sas-07/01-zone-accueil/`.

## Fichiers

- `index.html` : entrée de la scène et structure de l'interface.
- `css/index.css` : présentation du HUD et des commandes.
- `js/index.js` : scène, déplacements, collisions, interactions et réglages.
- `js/quete.mjs`, `js/endurance.mjs`, `js/sons.mjs` : quête, sprint et sons.
- `js/zones.mjs` : les deux zones de la salle, l'accueil et le bunker, et la porte qui les relie.
- `js/chargement.mjs`, `css/chargement.css` : écrans de chargement, un par zone.
- `modeles/z17_accueil.glb` et `../02-zone-bunker/modeles/z17_bunker.glb` : modèles
  chargés par le jeu. Pour les refaire, lancez `separer-zones.mjs` (dans
  `outils/optimisation-glb/`), puis mettez à jour `octets` dans `js/zones.mjs`.
- `modeles/z17_monde.glb` : monde réuni, source des deux modèles. Il a été importé, puis optimisé avec `outils/optimisation-glb/`.
  L'archive d'origine, `z17_monde_depart.zip`, a été retirée ; elle reste dans l'historique Git (commit `2669149`).
- `../commun/textures.mjs` : textures dynamiques, partagées par toutes les scènes.
- `three-mesh-bvh` (jsDelivr, déclaré dans l'importmap de `index.html`) :
  accélère les rayons de collision et de visée. Les BVH et les shaders sont
  préparés pendant l'écran de chargement pour éviter une saccade au départ.
- `generateurs/` : scripts Python fournis dans l'archive. Ils ne sont pas
  nécessaires pour jouer et leurs dépendances de génération, dont `build.py`,
  ne sont pas incluses dans l'archive.

## Jouer

Saisissez un nom d'utilisateur, puis choisissez « Commencer » ou « Continuer ».
La position au sol, les portes et la quête sont enregistrées automatiquement
dans ce navigateur, séparément par nom. « Réinitialiser la progression » supprime
la partie du nom saisi après confirmation, sans effacer les autres parties.
Un nom ne constitue pas un compte sécurisé : toute personne qui le connaît sur
ce navigateur peut ouvrir ou supprimer la partie. Les sauvegardes ne sont pas
synchronisées entre appareils et disparaissent si les données du site sont effacées.

Utilisez ensuite WASD, les flèches ou les touches
réaffectées pour vous déplacer et la souris pour regarder. Maj permet de
courir, Espace de sauter et Ctrl ou C de s'accroupir. V alterne entre les vues
à la première et à la troisième personne. Visez une porte ou un
objet à 11,4 m ou moins à l'horizontale et cliquez ou appuyez sur E pour
interagir. La différence de hauteur avec les yeux est limitée à 5 m. Certaines
portes s'ouvrent automatiquement à l'approche. H ouvre l'inventaire et O le
carnet. Échap ouvre les réglages ; cliquez sur la scène pour recapturer la
souris. Les touches de ces actions peuvent être modifiées dans les réglages.

Une manette standard peut aussi être utilisée : sticks pour se déplacer et
regarder, A pour interagir, B pour s'accroupir, L3 pour courir, X pour sauter,
LB pour l'inventaire, RB pour le carnet et R3 pour changer de vue. Le saut à la manette est attribué
à X et n'est pas encore réaffectable. Sur écran tactile, les boutons et le
joystick apparaissent pour les déplacements et les actions, dont le changement
de vue ; glissez sur la
scène pour regarder.

La porte au fond du tunnel de l'accueil ouvre un écran de chargement, puis place
le joueur au point d'arrivée du bunker (`Spawn_Depuis_Lobby`). La même porte
ramène à l'accueil. La zone, les portes et la quête sont sauvegardées.

Le HUD affiche le nom et le portrait provisoire du personnage enregistré,
l'endurance et les objectifs. Après la traversée de la décontamination vers le
bunker, la porte « Niveau suivant » se déverrouille (voyants verts) et devient
l'objectif principal ; l'objectif facultatif est « Explorer le sous-sol ». La
franchir termine la salle : un écran affiche le temps de jeu et propose de
continuer l'exploration, de rejouer ou de quitter. La quête, la fin et le temps
sont sauvegardés. Aucun niveau suivant n'est encore configuré. L'inventaire
est vide : la collecte d'objets reste à développer.

## Échelle

Le personnage mesure 5 m (`TAILLE_PERSO` dans `js/index.js`). Les modèles
Z-17 sont conçus pour un personnage de 1,75 m : le joueur et l'avatar
sont agrandis d'environ 2,86, et ses vitesses, son saut, sa gravité et sa
portée d'interaction suivent ce facteur (marche à 12 m/s, saut d'environ 2,6 m).

Le décor est agrandi séparément (`ECHELLE_DECOR` ≈ 3,24) pour que ses éléments à
hauteur d'étage mesurent de 7 à 10 m (`HAUTEUR_DECOR_MIN` et `HAUTEUR_DECOR_MAX`) :
porte du poste 7 m, portes du bunker 8 m, murs et postes 9,7 à 10 m, clôtures
7,8 m. Les lumières, le brouillard, les portes automatiques (ouverture à 8,1 m),
le scanner et la quête suivent l'échelle du décor. Les sauvegardes plus
anciennes sont converties à l'échelle actuelle au chargement.

## Réglages et limites

La langue FR/EN, le champ de vision, les volumes général et effets, ainsi que
les réglages de commandes pris en charge sont partagés avec le site. Les pas,
les portes et le souffle utilisent les sons du projet ; le souffle ne s'entend
que pendant la course ; il n'y a pas encore de musique
dans cette scène. Les menus et l'inventaire mettent le jeu en pause.

Les profils graphiques du site et leurs réglages de textures, résolution,
halo, luminosité et distance sont appliqués en direct. La scène accepte aussi
`?gfx=moyenne`, `window.Z17_GRAPHISMES.set('basse')` ou un message
`{ type: 'z17_graphismes', niveau: 'potato' }`. Les niveaux de cette API sont
`ultra`, `haute`, `moyenne`, `basse` et `potato`. Une valeur `gfx` dans l'URL
prend priorité au chargement ; une modification des réglages reprend ensuite
la priorité. Les textures sont créées à 512, 720, 1024, 2048 ou 4096 px selon le
réglage, sans jamais agrandir une image : celles de cette zone font au plus
1536 px, donc 2048 et 4096 px y donnent le même rendu que « Originale ».
`window.Z17_GRAPHISMES.textures()` indique la taille et la mémoire estimée.
Les ombres et le test de performance ne sont pas disponibles ici.

La salle est publiée en version finale 01 : lobby Gate 4, Sas-07 et bunker.
Elle est ouverte à tous depuis le dossier SAS-07, sans obligation de terminer la
fiche d'écrou. Les zones suivantes ne sont pas encore disponibles.
