# Guide des fichiers du projet

Ce guide décrit les fichiers sources et leurs relations. Les chemins sont relatifs à la racine du dépôt. Les descriptions concernent la version actuelle : si un fichier change de rôle, mettre à jour ce guide.

## Avant de modifier

- Utiliser un serveur HTTP local pour les modules JavaScript et les JSON ; les pages 3D chargent Three.js depuis un CDN.
- Les données enregistrées dans le navigateur incluent `lastrefuge.reglages`, `lastrefuge.progress` et `lastrefuge-3d-character`. Préserver la compatibilité des choix déjà enregistrés.
- Le site est écrit en français ; ajouter les textes visibles au dictionnaire `langue.js` pour l'anglais.
- Le Sas 07 n'importe pas chaque fichier de jeu comme un module séparé : `escape-room.js` les rassemble et les exécute dans l'ordre de `FICHIERS`. Leurs déclarations partagent une portée ; l'ordre compte.
- Les paramètres `?v=` des scripts servent à actualiser le cache des navigateurs après une modification.

## Entrées et documentation

| Fichier | Fonction |
|---|---|
| `index.html` | Portail du pénitencier, point de départ du parcours. |
| `404.html` | Page d'erreur et accès au panneau de diagnostic. |
| `README.md` | Lancement, parcours, commandes et organisation générale. |
| `docs/README.md` | Vue d'ensemble des ressources et des dossiers. |
| `documentation/AFTERLOCK-ESCAPE-ROOM-XM.md` | Document de conception du projet. |
| `documentation/AGENTS.md` | Anciennes instructions du créateur ; vérifier leur correspondance avec le code 3D actuel avant de les appliquer. |
| `documentation/ASSETS_MAP.md` | Carte historique des assets du créateur ; vérifier avec les fichiers présents. |
| `.vscode/settings.json` | Préférences locales VS Code du dépôt. |
| `.nojekyll` | Désactive le traitement Jekyll pour le site statique. |
| `a_integrer_avec_ia/creation_zone_exterieur_01_interieur.txt` | Notes de création conservées pour une intégration future. |
| `tests/graphics.test.cjs` | Vérifie que le profil ajusté ne relève pas des réglages déjà réduits. |
| `tests/controller.test.cjs` | Vérifie la reprise de navigation après déconnexion ou changement de manette. |

Lancer les tests ciblés avec `node --test tests\graphics.test.cjs tests\controller.test.cjs`.

## Pages, styles et scripts des menus

Les chemins ci-dessous sont relatifs à `docs/projet/menu-et-accueil/`. Les HTML décrivent la structure, les CSS sa présentation et les scripts les interactions. Les pages chargent aussi des ressources communes ; vérifier leurs balises `<script>` et `<link>` avant de déplacer un fichier.

| Page HTML | Style principal | Script principal | Rôle |
|---|---|---|---|
| `../../../index.html` | `css/accueil/accueil.css` | `js/accueil/index.js` | Accueil, démarrage et confirmation de sortie. |
| `../../../404.html` | `css/404/404.css` | `js/404/index.js` | Erreur 404 et panneau de diagnostic. |
| `html/mode/mode.html` | `css/mode/mode.css` | `js/mode/mode.js` | Choix du mode d'évasion. |
| `html/info/info.html` | `css/info/info.css` | `js/info/info.js` | Parcours solo et étapes de progression. |
| `html/choix-salle/choix-salle.html` | `css/choix-salle/choix-salle.css` | `js/choix-salle/choix-salle.js` | Catalogue et sélection d'une salle. |
| `html/createur-personnage/createur-personnage.html` | `css/createur-personnage/createur-personnage.css` | `js/createur-personnage/createur-personnage.js` | Fiche d'écrou : scène 3D, choix et aperçu du détenu. |
| `html/options/options.html` | `css/options/options.css` | `js/options/index.js` | Héberge la console commune et ouvre le test dans le Sas 07. |
| `html/dev/dev.html` | `css/dev/dev.css` | `js/dev/index.js` | Poste de garde et informations de développement. |
| `html/dev/export-glb.html` | Styles intégrés | Script intégré | Outil manuel d'export des modèles de personnage en GLB. |

### Éléments partagés des menus

| Fichier | Fonction et dépendances |
|---|---|
| `css/commun/site.css` | Thème partagé, polices, composants et règles générales du site. |
| `css/commun/reglages.css` | Présentation autonome de la console, utilisée aussi par le jeu sans `site.css`. |
| `css/commun/en-correction.css` | Présentation de l'avis pour une page temporairement indisponible. |
| `data/content.json` | Textes et données de contenu consommés par les pages configurées pour les charger. |
| `js/commun/content.js` | Charge le JSON indiqué par les attributs du script, valide les textes et construit le tableau des commandes. |
| `js/commun/ambiance-menu.js` | Ambiance sonore des menus et reprise après interaction si nécessaire. |
| `js/commun/escape-rooms.js` | Catalogue des salles : difficulté, durée, description et URL jouable éventuelle. |
| `js/commun/langue.js` | Choix FR/EN et traduction des textes du site. |
| `js/commun/manette-menus.js` | Détection Gamepad, navigation des menus, symboles et capture des boutons. |
| `js/commun/preferences.js` | Préférences historiques du site et filtre de daltonisme. |
| `js/commun/progression.js` | État partagé du parcours : fiche terminée et salle choisie. |
| `js/commun/reglages.js` | Schéma, stockage et interface des réglages communs au site et au jeu ; profils graphiques et résultat ajusté. |

## Jeu Sas 07

Chemins relatifs à `docs/projet/Sas-07/`. L'HTML fournit les éléments du HUD auxquels les scripts accèdent par identifiant ; ne pas renommer ces identifiants sans adapter les scripts.

| Fichier | Fonction |
|---|---|
| `html/escape-room.html` | Page du jeu, import map Three.js, HUD, menus et écran de chargement. |
| `css/escape-room.css` | Styles du rendu plein écran, du HUD et des fenêtres du jeu. |
| `js/escape-room.js` | Charge les dépendances, assemble les scripts dans `FICHIERS`, prépare puis démarre la partie. |
| `js/rapport-crash.js` | Signale les erreurs et propose le téléchargement d'un rapport local. |
| `js/fonctionnement/01-configuration.js` | Configuration, textes, commandes et minuteries du jeu. |
| `js/fonctionnement/04-moteur.js` | Renderer WebGL, détection GPU, scène et caméra. |
| `js/fonctionnement/05-objets-interactifs.js` | État de partie et mécanismes des objets interactifs. |
| `01-zone-accueil/integration.js` | Intègre le monde Gate 4 / bunker aux commandes, à la caméra et au HUD. |
| `js/fonctionnement/08-camera.js` | Caméra, zoom et transitions. |
| `js/fonctionnement/09-son.js` | Effets WAV et ambiance sonore Web Audio. |
| `js/commandes/10-controles.js` | Regard, déplacements et collisions. |
| `js/fonctionnement/11-lampe-torche.js` | Lampe liée à la caméra. |
| `js/fonctionnement/12-raycasting.js` | Détection des objets visés, survol et interaction. |
| `js/hud/13-hud.js` | Messages, objectif et digicode. |
| `js/hud/15-carnet-mission.js` | Carnet de mission. |
| `js/personnage/17-personnage-joueur.js` | Personnage issu de la fiche, animation et vues du joueur. |
| `js/fonctionnement/18-post-traitement.js` | Composer, halo, filtre de couleurs, résolution adaptative, textures et minuterie du test de performance. |
| `js/fonctionnement/19-boucle.js` | Boucle de jeu, pause et mesure des FPS. |
| `js/hud/20-visionneuse-objets.js` | Aperçu 3D des objets d'inventaire. |
| `js/fonctionnement/21-dev-mode.js` | Outils de test et préparation des ressources avant la partie. |
| `js/commandes/22-reglages-manette.js` | Application des réglages, console en jeu et commandes manette. |

Le test de performance compare les profils pendant 30 secondes de jeu actif ; les menus et l'onglet masqué ne comptent pas. Les images redimensionnables sont réduites en mémoire, sans modifier les fichiers officiels. Les textures techniques non prises en charge restent inchangées.

### Monde et générateurs

Chemins relatifs à `docs/projet/Sas-07/01-zone-accueil/`. Voir aussi [LISEZMOI](../docs/projet/Sas-07/01-zone-accueil/LISEZMOI.md) pour le raccord entre les zones et les commandes de génération.

| Fichier | Fonction |
|---|---|
| `index.html` | Visionneuse autonome du monde réuni. |
| `z17_monde.glb` | Monde 3D combiné chargé par le jeu et la visionneuse. |
| `lobby/index.html` | Visionneuse autonome du lobby. |
| `lobby/lobby_gate4_meta.json` | Métadonnées du lobby généré. |
| `bunker/index.html` | Visionneuse autonome du bunker. |
| `bunker/bunker_z17_meta.json` | Métadonnées du bunker généré. |
| `src/z17_autodoors.js` | Portes automatiques et logique de réarmement. |
| `generateur/glb.py` | Écriture GLB et primitives géométriques. |
| `generateur/textures.py` | Textures et signalisation procédurales du hall. |
| `generateur/arena_tex.py` | Textures procédurales de l'arène. |
| `generateur/comms_tex.py` | Textures des communications et de l'extérieur. |
| `generateur/build.py` | Génération du hall principal. |
| `generateur/lobby_build.py` | Génération du lobby et de ses métadonnées. |
| `generateur/bunker_build.py` | Génération du bunker et de ses métadonnées. |
| `generateur/merge_world.py` | Raccord des modèles du lobby et du bunker en un monde. |

Les visionneuses autonomes et le jeu sont des entrées différentes : une modification de l'une ne change pas automatiquement les autres.

## Bibliothèque du personnage 3D

Chemins relatifs à `docs/assets/creation-personnage/`. `personnage_armes.js` est le point d'entrée partagé par le créateur et le jeu. Les modules construisent les modèles par code ; leurs indices et données de sélection doivent rester compatibles avec les personnages enregistrés.

| Fichier | Fonction |
|---|---|
| `personnage_armes.js` | Exporte l'API commune de données, validation, personnage et armes. |
| `donnees/donnees.js` | Charge les palettes et définit les choix, noms, valeurs par défaut et étapes. |
| `donnees/palettes.json` | Palettes et données utilisées par le créateur. |
| `donnees/selection.js` | Règles de sélection, validation et noms des choix. |
| `assemblage/personnage.js` | Assemble un personnage complet à partir de son état. |
| `outils/outils-3d.js` | Primitives, outils de construction, textures et aléatoire reproductible. |
| `materiaux/materiaux.js` | Matériaux procéduraux de peau, tissu, cuir, métal et autres surfaces. |
| `corps/corps.js` | Torse, cou, bras, mains et jambes. |
| `tete/tete.js` | Forme de la tête et coques adaptées au crâne. |
| `tete/decalques.js` | Décalques et marques peints sur le visage. |
| `visage/yeux.js` | Yeux et paupières. |
| `visage/nez.js` | Variantes de nez. |
| `visage/bouche.js` | Variantes de bouche. |
| `visage/sourcils.js` | Variantes de sourcils. |
| `visage/oreilles.js` | Oreilles humaines et non humaines. |
| `barbes/barbes.js` | Barbes et moustaches. |
| `cheveux/cheveux.js` | Coiffures du personnage. |
| `details-visage/details-visage.js` | Cicatrices, masques et autres détails du visage. |
| `couvre-chefs/couvre-chefs.js` | Chapeaux et autres couvre-chefs. |
| `lunettes/lunettes.js` | Lunettes et visières. |
| `bras/details-bras.js` | Bandages, brassards, montres et détails des bras. |
| `gants/gants.js` | Mains et gants. |
| `tenues/hauts.js` | Hauts et tenues. |
| `pantalons/pantalons.js` | Pantalons et jambes. |
| `bottes/bottes.js` | Bottes et chaussures. |
| `equipement/equipement.js` | Ceintures, holsters, sangles et harnais. |
| `sacs-a-dos/sacs-a-dos.js` | Sacs à dos. |
| `especes/especes.js` | Particularités associées aux styles d'espèces. |
| `especes/particularites.js` | Géométrie des ailes, cornes, queues et marques spéciales. |
| `armes/donnees-armes.js` | Choix et propriétés des armes et pièces. |
| `armes/modeles-armes.js` | Modèles des armes et accessoires. |
| `armes/prise-en-main.js` | Construction de l'arme tenue et poses des bras. |

## Ressources non textuelles

- `docs/assets/creation-personnage/**/modeles/` : exports GLB classés par catégorie ; ils sont distincts des modules qui génèrent les modèles.
- `docs/assets/audio/` : ambiances et effets WAV ; [sa notice](../docs/assets/audio/README.md) décrit leur organisation.
- `docs/assets/images/references/` : images de référence classées par thème. Les guides de l'hôpital et de ses textures se trouvent dans ce dossier.
- `docs/assets/svg/` : illustrations et favicon du site.
- `a_integrer_avec_ia/dans_le_projet/` : archives et éléments conservés pour une intégration ultérieure.
- Les fichiers `.gitkeep` conservent les dossiers réservés vides. Les formats binaires (GLB, WebP, WAV, ZIP) ne permettent pas d'ajouter des commentaires comme les fichiers source.
