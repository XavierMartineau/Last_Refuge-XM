# Ressources du projet

Les médias restent dans `docs/assets/` :

- `assets/audio/`, `assets/images/` et `assets/svg/` : médias du jeu.
- `assets/creation-personnage/` : modèle de personnage provisoire partagé par le jeu et son aperçu ; anciens modèles archivés dans `a_integrer_avec_ia/dans_le_projet/`.
- `assets/svg/` regroupe les illustrations du site.
- `assets/images/references/` classe les images par thème, dont les concepts du hangar militaire.
- [Archive des références des zones 01 et 02](assets/images/references/references-zones-01-02.zip) : les quatre dossiers et leurs images WebP, stockés avec Git LFS.

Les pages avant le lancement et leurs ressources sont dans `docs/projet/menu-et-accueil/` :

- `css/` : styles des pages et styles partagés dans `commun/`.
- `data/content.json` : textes principaux et commandes des pages publiques.
- `html/` : choix du mode, hub solo, Options, DEV et créateur de personnage.
- `js/` : scripts de ces pages et modules partagés avec le jeu dans `commun/`.

Les fichiers du jeu et du HUD sont dans `docs/projet/Sas-07/`, classés dans `css/`,
`html/` et `js/`. `01-zone-accueil/` est réservé à l'accueil,
`02-zone-hangar/` est réservé au hangar, dont le [plan](assets/images/references/zone-02_hangar/PLAN-3D.md) se trouve avec les références,
`02b-zone-piste/` à la piste de départ, après le hangar,
`02c-zone-piste-bunker/` à la piste d'arrivée et à l'accès au bunker,
`03-zone-bunker/` est réservé au futur bunker. La zone de départ est accessible
en bêta depuis le dossier SAS-07 ; les zones suivantes restent indisponibles.
Dans `js/`, les scripts sont regroupés par rôle : `hud/`, `commandes/`,
`fonctionnement/` et `personnage/`. Le chargeur à la racine
de `js/` conserve leur ordre d'exécution.

Les pages `index.html` et `404.html` restent à la racine.
