# Complexe Z-17 — niveau du Sas 07

Le jeu démarre à la **Gate 4** (`monde/z17_monde.glb` : lobby en surface + bunker souterrain, déjà raccordés,
chargé par `07c-monde-z17.js`). Au fond du couloir principal du bunker, le déclencheur `Declencheur_Complexe`
libère la mémoire du monde et charge le complexe : le joueur arrive dans le hall, devant la porte « RETOUR »
(condamnée : on ne revient pas en arrière).

## Monde de départ (Gate 4 + bunker)

- `monde/z17_monde.glb` : compressé en Draco (12 Mo → 7 Mo, nœuds conservés) ; `monde/*_meta.json` ;
  `monde/README-generateur.md` (guide d’origine) ; générateur Python dans `generateur/monde/` ;
  portes automatiques : `docs/js/escape-room/Sas-07/z17/z17_autodoors.js` (ouverture à 2,5 m, fermeture 0,5 m après le passage).
- Interactions : volant, pavé ou mécanisme du porte-coffre, trappe de secours, portes des postes, portillons, barrière.
- Collisions : décor fixe dans un BVH ; portes coulissantes, portes-coffres, portillons et barrière testés dans leur
  propre repère (les collisions suivent leur mouvement).
Le guide d’origine du générateur est dans [GUIDE-INTEGRATION.md](GUIDE-INTEGRATION.md).

## Rangement

| Dossier | Contenu |
| --- | --- |
| `complexe/` | `hall_principal.glb` (carte du complexe) + `hall_principal_meta.json` (nœuds, codes, collisions, spawns) |
| `arene/` | `arene_finale.glb` + `arene_meta.json` — **arène zombies, pas encore branchée** (prévue pour plus tard) |
| `generateur/` | scripts Python qui régénèrent les deux `.glb` (voir le guide, § 9 et § 10.8) |
| `docs/js/escape-room/Sas-07/z17/` | modules du complexe (`z17_scene.js`, `z17_interactions.js`, `z17_optim.js`, `z17_levels.js`) et `arena/` (non branché) |
| `docs/js/escape-room/Sas-07/07-complexe-z17.js` | intégration dans le jeu (chargement, déplacement, interface, fin) |

Les fichiers d’origine (`.glb` non compressés, `exemple_main.js`) sont conservés dans l’historique git : commit `582d99a`, dossier `a_integrer_avec_ia/dans_le_projet/z17_integration/`
(`git checkout 582d99a -- a_integrer_avec_ia/dans_le_projet/z17_integration` pour les récupérer).

## Choix d’intégration

- **Compression** : les `.glb` sont compressés en **Draco** (géométrie) : complexe 30 → 14,2 Mo, arène 5,5 → 3,9 Mo.
  Meshopt n’a pas été utilisé : sa quantification déplace l’origine des nœuds (charnières des portes, axes des leviers).
  Les textures étaient déjà en JPEG ≤ 1024 px : WebP les grossissait.
  ⚠ Après une régénération, recompresser : `npx @gltf-transform/cli draco hall_principal.glb hall_principal.glb`
  (ne pas utiliser `optimize` ni `prune` : ils suppriment des nœuds vides indispensables, comme les `Spawn_*`).
- **Échelle** : la carte est à l’échelle ×2 ; elle est chargée dans un conteneur à l’échelle 0,5 (placé à z = −2000, loin
  du bunker). Les lumières sont converties pour un rendu identique (portée × 0,5, intensité × 0,25).
- **Collisions** : la géométrie fixe de la carte est fusionnée dans un BVH (`three-mesh-bvh`, construit en ~70 ms) ;
  les 117 boîtes `-colonly` du .glb y sont ajoutées. Les portes fermées bloquent le passage jusqu’à leur ouverture.
  Gravité, marches (≤ 0,32 m), escaliers et passerelles sont gérés ; une chute hors de la carte ramène au départ.
- **Interface** : les objets du complexe utilisent le survol, le cadre de sélection, la portée de 0,5 m, le pavé
  numérique, les messages, l’inventaire, les objectifs (boîtier électrique suivant) et les sons du jeu.
- **Fins** : franchir la grande porte de l’entrée une fois ouverte → « Évasion réussie ».
  Lancer l’ogive du silo (fin alternative) → compte à rebours de 60 s → « Ogive lancée ».
- **Performance** : les shaders sont compilés pendant l’écran de chargement ; réservoir de lumières et masquage
  des zones lointaines du module `z17_optim.js` (distances divisées par 2).
