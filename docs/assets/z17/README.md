# Complexe Z-17 — salle 7 du Sas 07

Le complexe Z-17 vient **après la salle 6** : la porte du fond du hangar sud (digicode validé) ouvre un écran de
chargement, puis le joueur arrive dans le hall du complexe, devant la porte « RETOUR » qui ramène au hangar sud.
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
- **Performance** : la carte est préchargée en fond pendant les salles 1 à 6 ; les shaders sont compilés pendant
  l’écran de chargement ; les lumières du bunker sont masquées dans le complexe ; réservoir de lumières et masquage
  des zones lointaines du module `z17_optim.js` (distances divisées par 2).
