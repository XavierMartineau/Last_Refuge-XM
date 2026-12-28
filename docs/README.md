# Ressources du projet

# A CORRIGER

- Le README doit être mis à jour pour refléter la structure actuelle du projet et les ressources disponibles.
- Les chemins relatifs doivent être vérifiés pour s'assurer qu'ils correspondent à la structure actuelle des dossiers.
- Vérifier que les sections décrivent correctement les dossiers et fichiers actuels du projet.
- Vérifier que les liens vers les médias et les références sont corrects et accessibles.
  La salle principale du jeu est organisée en différentes zones, chacune correspondant à un environnement spécifique à explorer et à interagir.
- corrige que le bunker sois le "zone bunker" et non l'entrée du bunker.

Les médias restent dans `docs/assets/` :

- `assets/audio/`, `assets/images/` et `assets/svg/` : médias du jeu.
- `assets/creation-personnage/` : modèle de personnage provisoire partagé par le jeu et son aperçu ; anciens modèles archivés dans `a_integrer_avec_ia/dans_le_projet/`.
- `assets/svg/` regroupe les illustrations du site.
- `assets/images/references/` classe les images par thème, dont les concepts du hangar militaire.

Les pages avant le lancement et leurs ressources sont dans `docs/projet/menu-et-accueil/` :

- `css/` : styles des pages et styles partagés dans `commun/`.
- `data/content.json` : textes principaux et commandes des pages publiques.
- `html/` : choix du mode, hub solo, Options, DEV et créateur de personnage.
- `js/` : scripts de ces pages et modules partagés avec le jeu dans `commun/`.

Les fichiers du jeu et du HUD sont dans `docs/projet/Sas-07/`, classés dans `css/`,
`html/` et `js/`. `01-zone-accueil/` est réservé à l'accueil,
`02-zone-bunker/` contient le bunker Z-17 : le modèle du jeu dans `modeles/`, et l'archive d'origine extraite à côté. La salle publiée (lobby,
sas et bunker de `01-zone-accueil/`) est ouverte à tous depuis le dossier SAS-07 ; les zones suivantes restent indisponibles.
Dans `js/`, les scripts sont regroupés par rôle : `hud/`, `commandes/`,
`fonctionnement/` et `personnage/`. Le chargeur à la racine
de `js/` conserve leur ordre d'exécution.

La deuxième salle, Apocalyptic, est dans `docs/projet/apocalitpic/` et n'est pas encore jouable :
`02-zone-hangar/` est réservé au hangar, dont le [plan](assets/images/references/zone-02-hangar/PLAN-3D.md) se trouve avec les références,
`02b-zone-piste/` à la piste de départ, après le hangar,
`02c-zone-piste-bunker/` à la piste d'arrivée et à l'accès au bunker.

Les pages `index.html` et `404.html` restent à la racine.
