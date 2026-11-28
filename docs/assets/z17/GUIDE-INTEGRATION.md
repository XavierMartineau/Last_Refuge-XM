# CLAUDE.md — Intégration du complexe « Z-17 » (escape room / bunker zombie)

Ce fichier explique à Claude (VS Code / Claude Code) **ce qu'est le modèle 3D, comment l'intégrer dans le jeu et ce qu'il reste à coder**.
Le viewer HTML de prévisualisation n'est **pas** utilisé dans le jeu : on charge directement le `.glb` avec `src/z17/z17_scene.js`.

---

## 1. Fichiers

| Fichier | Rôle | Modifier ? |
|---|---|---|
| `assets/hall_principal.glb` | Toute la carte (≈ 351 k triangles, 33 lumières, textures embarquées) | **Non** (régénéré par le générateur Python) |
| `assets/hall_principal_meta.json` | Liste des nœuds interactifs, collisions, spawns, caméras, lumières, codes, progression | Lecture seule (généré) |
| `src/z17/z17_scene.js` | Charge le .glb dans la scène, cache les colliders, récupère spawns/caméras, anime l'ambiance, crée l'`InteractionManager` | Oui |
| `src/z17/z17_interactions.js` | **Toute la logique de jeu** : portes, cadenas, codes, boîtiers électriques, caméras, notes, tiroirs, ramassage, alarme, silo | Oui (c'est ici qu'on règle le gameplay) |
| `assets/arene_finale.glb` | **Dernière zone** : arène « Aérodrome avancé Écho-9 » (design original : piste, hélico écrasé, hangar effondré, dépôt de carburant, gabions…) — map séparée, ≈ 46 k triangles, 5,5 Mo, chargée seulement à la sortie | Non (généré) |
| `assets/arene_meta.json` | Spawn joueur, râtelier d'arme, porte, 75 spawns de zombies (type + position), 58 boîtes de collision | Lecture seule |
| `src/z17/arena/z17_zombie_sim.js` | IA des zombies (pur JS, sans Three) : détection, poursuite, attaque, PV, dégâts, mort, LOD | Oui (équilibrage dans `ZOMBIE_TYPES`) |
| `src/z17/arena/z17_zombies.js` | Rendu de la horde (InstancedMesh), animations procédurales, barres de vie + « PV/max » | Oui |
| `src/z17/arena/z17_arena.js` | Déclencheur de sortie, écran de transition, chargement de l'arène, armurerie, porte, horde | Oui |
| `src/z17/z17_levels.js` | **Gestion des niveaux** complexe ⇄ arène (+ niveau précédent/suivant du jeu), sauvegarde/restauration de l'état de chaque map | Oui |
| `src/z17/z17_optim.js` | Optimisations d'exécution pour les 2 maps : réservoir de lumières, masquage des zones lointaines et des petits détails | Oui (réglages) |
| `src/exemple_main.js` | Exemple minimal de démarrage (scène, caméra, boucle, clic) | Exemple |
| `tools/generateur/*.py` | Générateur procédural du .glb (`python3 build.py hall_principal.glb && python3 meta.py`) | Seulement pour changer la géométrie |

Dépendance : `three` (testé avec r170) + `three/addons` (GLTFLoader, RoomEnvironment).

---

## 2. Démarrage rapide

```js
import { loadZ17 } from './z17/z17_scene.js';
const z17 = await loadZ17({ url: '/assets/hall_principal.glb', scene, camera, renderer,
  perfTextures: false,                       // true = textures 512 px, sans normal maps (lumières inchangées)
  ui: { message: (titre, texte) => afficherToast(titre, texte),
        onInventory: items => majInventaire(items),
        askCode: label => monPaveNumerique(label) } });   // facultatif : sinon un pavé HTML minimal s'ouvre tout seul
// boucle :        z17.update(dt)
// interaction :   z17.click(new THREE.Vector2(0, 0), 10)   // viseur au centre, portée 10 unités
// spawn :         z17.spawn('Spawn_Cellules_Milieu')      // THREE.Vector3
// point de vue :  z17.view('Vue_21_TransCom')              // { position, quaternion }
// état :          z17.im.getState() / z17.im.setState(s)   // sauvegarde / chargement
// événements :    z17.im.on('change' | 'note' | 'alarm' | 'launch' | 'camera', fn)
```

Éclairage recommandé (celui du viewer) : `RoomEnvironment` à `environmentIntensity = 0.18`, `HemisphereLight(0x8899aa, 0x221a14, 0.35)`,
`ACESFilmicToneMapping`, `FogExp2(0x0a0908, 0.0045)`. Les 33 lumières du .glb (KHR_lights_punctual) sont chargées automatiquement ;
**ne pas changer leurs intensités** (choix du projet). Bloom optionnel (UnrealBloom 0.4 / 0.45 / 0.92).

---

## 3. Échelle et repères — IMPORTANT

- Unités = mètres, **Y vers le haut**, mais **toute la carte est à l'échelle x2** (choix du projet) : une porte fait 4,4 m de haut, une marche ~0,4 m.
  → Le joueur doit être dimensionné en conséquence : **hauteur ≈ 3,4, yeux ≈ 3,2–3,3, rayon ≈ 0,6, pas de marche ≈ 0,5, vitesse ≈ 2x la normale**.
- `WORLD_SCALE = 2` dans `z17_interactions.js` (les distances d'animation y sont déjà multipliées).
- Niveaux du hall : sol y = 0, passerelle A y = 8.4, passerelle B y = 16.8.

---

## 4. Conventions dans le .glb (userData = extras glTF)

- **Collisions** : nœuds dont le nom finit par `-colonly` et `userData.collider = true` (117 boîtes). Ils sont **cachés et mis sur le layer 1** par `loadZ17` ;
  liste dans `z17.colliders`. À utiliser pour la physique du joueur (ex. `three-mesh-bvh`, ou AABB/OBB à partir de `geometry.boundingBox` + `matrixWorld`).
  Les portes, grilles et cellules n'ont pas de collider « porte » : bloquer le passage tant que la porte est fermée (état dans `z17.im.entries`).
- **Spawns** : nœuds `Spawn_*` (`userData.spawn = true`) → `z17.spawns`. Départ conseillé : `Spawn_Cellules_Milieu` (le joueur commence côté cellules).
- **Caméras** : `Vue_1 … Vue_48` = points de vue de présentation ; `CamSurv_01 … 15` = caméras de surveillance (flux rendu sur un écran).
- **Interactifs** : `userData.interactive = '<type>'` (+ paramètres). Les nœuds interactifs ont leur **origine au pivot** (charnière, axe du levier…).
  Portes battantes : `rotation.y` jusqu'à `userData.swing` ; coulissantes : `userData.slide` (déjà en unités du .glb).
- Ne jamais renommer un nœud référencé dans `z17_interactions.js` (`meshName`, `button`, `cameraNode`, `aliases`, `panelLed`, `screen`).

---

## 5. Gameplay déjà codé dans `z17_interactions.js`

### 5.1 Progression par boîtiers électriques (`POWER_BOXES`)
Au départ seules **les cellules (C-01…C-15 + grilles du couloir)** et **le local électrique** sont ouverts. Toute autre porte a `power: '<boitier>'`
et reste **barrée tant que le levier du boîtier est bas**.

| Ordre | Boîtier (nœud) | Emplacement | Débarre |
|---|---|---|---|
| 1 | `Boitier_Tunnel_TransCom` | Local électrique, mur nord | Portes du tunnel TRANS-COM (hall → tunnel → couloir T) |
| 2 | `Boitier_Salles_TransCom` | Couloir T (zone 10) | Serveurs T-02, poste radio, atelier, dortoir, porte coffre T-03 |
| 3 | `Boitier_Sortie_SAT1` | Atelier (zone 10) | Portes vers l'extérieur SAT-1 |
| 4 | `Boitier_Infirmerie` | Pied de la tour radio (extérieur) | Toutes les portes de l'infirmerie / décontamination / quarantaine |
| 5 | `Boitier_Postes_Armurerie` | Surveillance médicale (infirmerie) | Armurerie, poste de commande 2, salle radio, poste central |
| 6 | `Boitier_Sas_Ventilation` | Armurerie | Porte blindée du sas V-09 (vers le silo) |
| 7 | `Boitier_Sortie_Principale` | Salle de contrôle du silo | Portes blindées de l'entrée (**fin du jeu**) |

### 5.2 Codes (pavé numérique)
| Code | Verrou | Indice |
|---|---|---|
| 0417 | cadenas salle serveurs (poste central) | `Note_Cellule_C05` (par terre dans C-05) |
| 8427 | cadenas coffre de commandement | `Note_Poste_Commande_2` (post-it) |
| 0905 | clavier armurerie (`code_armurerie`) | `Note_Dortoir` |
| 2741 | clavier quarantaine (`code_quarantaine`) | `Note_Protocole_Q` (tiroir surveillance médicale) |
| 1983 | panneau porte coffre T-03 (`code_coffre_t03`) | `Selecteur_Bande_Radio` sur BANDE 3 (+ `Note_TransCom`) |

Clé : `cle_archives` (dans le coffre de commandement) ouvre l'armoire des archives. Fusible `fusible_30a` (caisse de fusibles) requis pour le levier `secteur_vault`.

### 5.3 Types reconnus automatiquement (`AUTO_TYPES`)
Tout nœud dont `userData.interactive` est dans la liste est enregistré sans configuration :
`note` (affiche titre/texte, donne `item`), `drawer` (coulisse de `slide`), `pickup` / `weapon` pickable (ramassé → inventaire),
`switch` (éteint/rallume `lights` sans changer l'intensité), `alarm_button` (alarme : les lumières rouges clignotent), `rotary` (cycle de positions ;
`secret_index` / `secret_text`), `shower`, `curtain`, `holo_table`, `generator`, `dish`, `creature`, `key_switch` (exige `requires`), `cover`, `button`.

### 5.4 Caméras de surveillance
- Poste de commande : 6 caméras (boutons `Bouton_Cam_01..06`, écran `Ecran_Camera_Principal`, levier `secteur_cameras`).
- TRANS-COM : `Bouton_Cam_TC_01..05` → `Ecran_Carte_Menaces` (tunnel, couloir T, centre de contrôle, extérieur, silo).
- Surveillance médicale : `Bouton_Cam_MED_01..04` → `Ecran_Biohazard` (infirmerie, quarantaine, décontamination, vestiaire).

### 5.5 Silo (fin alternative)
`Cle_Armement_A_Objet` (bureau quarantaine) + `Cle_Armement_B_Objet` (tiroir de l'atelier) → tourner `Cle_Armement_A` et `Cle_Armement_B`,
lever `Bouton_Mise_A_Feu_Capot`, appuyer `Bouton_Mise_A_Feu` → événement **`launch`** `{ seconds: 60 }` + alarme.

---

## 6. Ce qu'il reste à coder dans le jeu (TODO pour Claude)

1. **Contrôleur joueur FPS** (PointerLock) à l'échelle x2, collisions avec `z17.colliders` (+ portes fermées), gravité, escaliers.
2. **Interaction au viseur** : raycast au centre de l'écran, portée ≈ 10 unités, surbrillance/infobulle de l'objet visé (`userData.label` / `title`).
3. **UI** : toasts (`ui.message`), inventaire (`ui.onInventory`), lecture des notes (événement `note`), pavé numérique stylé (`ui.askCode`, sinon pavé par défaut).
4. **Fin du complexe** : quand `porte_entree_g`/`porte_entree_d` est `open` ET que le joueur franchit `Declencheur_Arene` → **arène finale** (section 10) ;
   `im.on('launch')` → compte à rebours 60 s / cinématique.
5. **Sauvegarde** : `im.getState()` / `im.setState()` (états + inventaire + caméra active) dans localStorage.
6. **Sons** (portes, leviers, alarme, bips de clavier) : brancher sur `im.on('change')` et `im.on('alarm')`.
7. **Zombies / IA** (optionnel) : spawns dans les cellules et l'infirmerie ; navmesh à partir des colliders de sol (`*_Col_Sol*`).

---

## 7. Performance (PC peu puissants)

- Option `perfTextures: true` : textures 512 px et pas de normal maps. **Ne touche pas aux lumières.**
- Déjà fait dans le .glb : décor fusionné par zone, rivets/câbles/luminaires low-poly, textures ≤ 1024 px, cartes de relief 512 px, indices 16 bits.
- `loadZ17` désactive le recalcul des matrices des objets immobiles (`matrixAutoUpdate = false`) — si un nouvel objet doit bouger,
  lui mettre `userData.interactive` ou repasser `matrixAutoUpdate = true`.
- Le flux des caméras de surveillance (render target 640×360) n'est rendu que si une caméra est active, 1 image sur 2.
- Pixel ratio conseillé ≤ 1.5 ; ombres dynamiques déconseillées (33 lumières).
- **`z17_optim.js` (activé par défaut dans `loadZ17` et `loadArena`, option `optimize`)** :
  - *Réservoir de lumières* : les 33 lumières du .glb restent dans la scène (l'alarme et les boîtiers continuent de modifier
    leur intensité), mais seules les 14 ponctuelles + 8 spots **les plus proches de la caméra** sont réellement rendues,
    avec **la même couleur, la même intensité et la même portée** (fondu de 0,35 s). Le nombre de lumières ne change jamais
    → pas de recompilation de shaders. Réglage : `optimize: { lights: { point: 14, spot: 8 } }` ; `lights: false` pour couper.
  - *Masquage des zones* : chaque zone (`userData.zone` : infirmerie, Trans-Com, silo…) est cachée quand la caméra est à plus de
    150 unités de sa boîte englobante. Les petits objets de détail (< 0,45 u de rayon) sont cachés au-delà de 55 u.
    Réglage : `optimize: { culling: { zoneDistance, detailRadius, detailDistance } }` ; `culling: false` pour couper.
- **Une seule map en mémoire** à la fois (`z17_levels.js` décharge l'ancienne : géométries, matériaux, textures GPU).
- Arène : horde en ~60 appels de dessin, IA avec niveaux de détail (voir 10.7).
- Mesuré dans le .glb : complexe ≈ 352 k triangles / 2 185 primitives (le masquage en retire une partie selon l'endroit — non mesuré en navigateur),
  arène ≈ 46 k triangles / 122 primitives.

---

## 8. Carte des zones (pour s'orienter)

- **Hall principal** (60 × 48 × 32) : poste de commande central + postes d'observation (haut, mur du fond), passerelles A/B, canons, props.
- **Zones 2-3** : couloir des 15 cellules (mur du fond, rez-de-chaussée) — **départ**.
- **Zone 4** poste de commande 2 · **Zone 5** armurerie · **Zone 7** salle radio (mur droit/gauche, passerelles).
- **Zone 6** local électrique (mur gauche, passerelle A) — **ouvert au départ**.
- **Zone 8** infirmerie / décontamination D-1 / quarantaine / réserve (mur gauche, rez-de-chaussée).
- **Zone 9** sas technique / ventilation (mur droit) → **Zone 11** salle du silo (ogive visible derrière une vitre blindée).
- **Zone 10** TRANS-COM (mur gauche, passerelle A) : tunnel à câbles, couloir T, 6 salles, centre de contrôle satellite → extérieur SAT-1 (parabole, tour radio, ciel d'orage).

## 9. Régénérer le .glb

```bash
cd tools/generateur
python3 build.py hall_principal.glb && python3 meta.py     # numpy, Pillow, opencv-python
```
⚠ `textures.py` utilise des polices Linux (`ANTON`, `DJB`, `MONO` en haut du fichier) : adapter ces chemins sous Windows/macOS.
`meta.py` lit `hall_principal.glb` dans le dossier courant ; copier ensuite les deux fichiers dans `assets/`.
`build.py` (hall) exécute `comms_block.py` (zone 10), `nuke_block.py` (silo), `infirm_block.py` (infirmerie), `power_block.py` (boîtiers),
`interact_block.py` (notes, tiroirs, caméras, interrupteurs). Les noms de nœuds sont la référence du gameplay : les garder stables.

---

## 10. Arène finale (dernière zone) — À INTÉGRER SANS RIEN CASSER

### 10.1 Règle n° 1 : analyser avant de coder
Avant toute modification, **lis le projet** et repère les systèmes existants :
- gestion des zones / scènes / niveaux (comment la map actuelle est chargée et rendue) ;
- contrôleur joueur (position des pieds, téléportation, gel des contrôles, vie, mort) ;
- **inventaire et armes** : où est stockée l'arme choisie au début de la partie, comment elle est équipée, comment elle tire (raycast ? projectiles ?), où sont les munitions et les stats ;
- système de dégâts / santé du joueur, UI (toasts, HUD).

Ensuite, **branche** les modules de `src/z17/arena/` sur ces systèmes via les hooks. Interdits :
- créer un nouveau système de sélection d'arme, donner une arme aléatoire, remplacer l'arme ;
- réinitialiser munitions / stats de l'arme ; dupliquer le système de vie du joueur ;
- supprimer des zombies pour gagner des FPS (les 75 existent en même temps).

### 10.2 Déroulé
1. Dans le complexe, le joueur ouvre la grande porte (`porte_entree_g/d`, boîtier `Sortie_Principale` requis).
2. Il franchit le volume `Declencheur_Arene` (nœud vide dans `hall_principal.glb`, `userData.trigger = 'arene'`, `half_extents` en unités glb).
3. Écran noir « SORTIE DU COMPLEXE Z-17 » + barre de chargement → le complexe est **déchargé** (`disposeObject`) → `arene_finale.glb` est chargé dans une **scène neuve**.
4. Le joueur apparaît dans l'**armurerie** (`Spawn_Armurerie_Arene`, regard vers −Z).
5. Son arme actuelle est montrée sur `Ratelier_Arme_Joueur` (ancre `Point_Arme_Joueur`) ; il l'utilise (clic) → `weapon.equip()` ré-équipe **la même arme** (munitions conservées).
6. Il appuie sur `Bouton_Porte_Arene` → la porte coulisse, les zombies s'activent (`horde.activate()`).
7. `ui.onArenaCleared` quand les 75 sont morts → le **portail de sortie** (mur nord) se déverrouille (lumière verte) → `hooks.onNextLevel()`.

### 10.3 Code à brancher (adapter les noms aux vrais systèmes du projet)
Utiliser **`Z17Levels`** (`src/z17/z17_levels.js`) : il charge le complexe, gère la sortie vers l'arène, le retour, les portes
« niveau précédent / suivant » et garde l'état de chaque map. (`setupArenaTransition` dans `z17_arena.js` reste disponible mais
ne gère pas le retour : préférer `Z17Levels`.)
```js
import { Z17Levels } from './z17/z17_levels.js';

const levels = new Z17Levels({
  renderer, camera, perfTextures,
  urls: { complexe: '/assets/hall_principal.glb', arene: '/assets/arene_finale.glb' },
  player: {
    getPosition: () => playerController.feetPosition,           // THREE.Vector3 monde (PIEDS)
    teleport: (pos, yaw) => playerController.teleport(pos, yaw), // yaw = rotation.y caméra (0 = regard vers -Z)
    damage: (amount, info) => playerHealth.applyDamage(amount, info), // système de vie EXISTANT
    isAlive: () => !playerHealth.dead,
    freeze: on => playerController.setEnabled(!on),              // pendant les transitions
  },
  weapon: {
    getEquipped: () => inventory.getSelectedWeapon(),            // l'arme choisie au début de la partie
    getDamage: w => w.stats.damage,                              // dégâts d'UN tir → PV des zombies (voir 10.5)
    showOnRack: (anchor, w) => { /* option : cloner le modèle 3D de w et l'attacher à anchor */ },
    equip: w => inventory.equip(w),                              // même instance → munitions / stats conservées
  },
  ui: { message: toast, onInventory: majInventaire,
        onZombieKilled: (z, st) => hud.setKills(st.dead, st.total), onArenaCleared: st => hud.show('Zone nettoyée'), onAlert: z => sound.play('growl') },
  hooks: {
    onSceneChange: (scene, level, map) => { game.currentScene = scene; game.colliders = map.colliders; },
    onPreviousLevel: () => game.loadLevel(game.previousLevelId),  // porte « RETOUR » du complexe → niveau d'avant dans TON jeu
    onNextLevel: () => game.loadLevel(game.nextLevelId),          // portail de sortie de l'arène → niveau suivant / fin
  },
});
await levels.start('complexe');                                   // ou levels.start('complexe', 'Spawn_Depuis_Niveau_Precedent')
// boucle : levels.update(dt);  rendu : renderer.render(levels.scene, camera)
// action au centre de l'écran : levels.click(new THREE.Vector2(0, 0))
```

### 10.4 Tir → dégâts zombies (dans le système d'armes EXISTANT)
Au moment où l'arme tire (là où le projet fait déjà son raycast/projectile), ajouter :
```js
const hit = levels.raycastZombies(origin, direction, weapon.range);   // {zombie, distance, point, part:'head'|'body'|'legs'}
if (hit && (!wallHit || hit.distance < wallHit.distance)) {               // garder le mur le plus proche
  levels.damageZombie(hit.zombie, weapon.damage, { part: hit.part, dirX: direction.x, dirZ: direction.z });
  // tête = dégâts x2 (HEADSHOT_MULT). Effets d'impact / sang : hit.point
}
// explosifs : levels.explosion(point, rayon, degats)
```
Les zombies ne sont pas des Mesh individuels (InstancedMesh) : **ne pas** les chercher avec `Raycaster.intersectObjects`, utiliser `raycastZombies`.

### 10.5 Types de créatures et PV adaptés à l'arme
**Les PV dépendent de l'arme du joueur** : `PV = dégâts d'un tir × HITS_TO_KILL[type]` (`z17_zombie_sim.js`).
Les dégâts sont lus via `weapon.getDamage(arme)` (sinon `arme.damage` / `arme.stats.damage`). Sans valeur → PV fixes de `ZOMBIE_TYPES`.

| Type | Nombre | Tirs au corps pour tuer | Ex. sniper 140 dégâts | Ex. fusil 30 dégâts | Vitesse marche / course | Dégâts infligés | Taille |
|---|---|---|---|---|---|---|---|
| classique | 35 | 1 | 140 PV | 30 PV | 1,4 / 2,4 | 8 | ×1 |
| rapide | 15 | 1 | 140 PV | 30 PV | 2,2 / 7,5 | 6 | ×0,95 |
| mutant | 10 | 2,5 | 350 PV | 75 PV | 2,4 / 5,2 | 16 | ×1,15 (bras difforme, épines, yeux rouges) |
| massif | 10 | 5 | 700 PV | 150 PV | 1,1 / 1,9 | 28 | ×1,45 |
| mutant_special | 5 | 10 | 1 400 PV | 300 PV | 2,0 / 4,4 | 38 | ×1,75 (boss) |

Tir à la tête = ×2 (`HEADSHOT_MULT`). Si le joueur change d'arme pendant l'arène : `levels.map.setWeaponDamage(nouveauxDegats)`
(les PV max sont recalculés en gardant le % de vie restant, le texte « PV/max » suit).
Équilibrer **uniquement** `HITS_TO_KILL` (PV) et `ZOMBIE_TYPES` (vitesses, dégâts). Les types sont donnés par `userData.type`
des nœuds `Zombie_Spawn_01..75` (les plus forts sont les plus loin de l'armurerie).

États IA : `idle` → `wander` → (détection ou bruit/coup) `chase` → `attack` (dégâts au milieu du coup, via `player.damage`) ;
`hit` (recul + flash rouge) ; `dead` (chute, puis s'enfonce et disparaît après 40 s). Un zombie touché alerte ses voisins.

### 10.6 Barres de vie
- Au-dessus de chaque tête, suivent l'animation, toujours face caméra (billboard dans le shader).
- Affichent la barre **et** le texte `PV/max` (ex. `220/450`), couleur vert → jaune → rouge, mises à jour à chaque dégât.
- Disparaissent à la mort. **Masquées par les murs** (test de profondeur actif). Taille ajustée à la distance (`uK`, `uMin`, `uMax` dans `z17_zombies.js`) ; texte caché au-delà de ~90 unités, barre au-delà de 150.
- 2 appels de dessin pour les 75 barres.

### 10.7 Performance
- Horde : ~60 appels de dessin au total (1 InstancedMesh par type × pièce), aucun squelette/SkinnedMesh.
- IA : LOD (près < 30 u : chaque image ; < 70 u : 1 image sur 2 ; au-delà : 1 sur 4, le temps est cumulé), grille spatiale pour la séparation. Mesuré : 0,11 ms/image pour 75 zombies (Node, sans rendu).
- Les zombies ne projettent pas d'ombres. Le mode `perfTextures` réduit seulement les textures de l'arène.
- **Non testé dans un navigateur** par le générateur : vérifier au premier lancement l'orientation des zombies (ils doivent regarder le joueur), la hauteur des barres de vie, le sens de `teleport(pos, yaw)` du contrôleur, et ajuster `uK/uMin/uMax` si les barres sont trop grandes.

### 10.8 Régénérer l'arène
`cd tools/generateur && python3 arena_build.py` → `arene_finale.glb` + `arene_meta.json` (utilise `build.py`, `glb.py`, `arena_tex.py`, `arena_props.py` = décor Écho-9 + portes de niveaux).

---

## 11. Portes de niveaux (entrée / sortie dans chaque map)

| Map | Porte | Nœud (`userData.interactive = 'level_door'`) | Effet | Point d'arrivée |
|---|---|---|---|---|
| Complexe | **Entrée** (« RETOUR », panneau EXIT) — cage d'accès autonome **derrière le poste de commande central (le demi-cercle)**, porte tournée vers le dos de la console | `Porte_Niveau_Precedent` (`level: 'previous'`) | `hooks.onPreviousLevel()` (ton niveau précédent) | — |
| Complexe | **Sortie** — grande porte blindée + volume `Declencheur_Arene` | (portes `porte_entree_g/d`) | → arène | `Spawn_Armurerie_Arene` |
| Arène | **Entrée** (« RETOUR ») — mur sud de l'armurerie | `Porte_Retour_Complexe` (`level: 'previous'`) | → complexe | `Spawn_Retour_Arene` (dans le hall, dos à la grande porte) |
| Arène | **Sortie** — portail blindé du mur nord, `locked` tant qu'il reste des créatures | `Portail_Sortie_Arene` (`level: 'next'`) | `hooks.onNextLevel()` | — |

Arrivées depuis l'extérieur : `Spawn_Depuis_Niveau_Precedent` (complexe, entre la porte RETOUR et le dos de la console) et `Spawn_Retour_Niveau_Suivant`
(arène, devant le portail). Exemple : `levels.goTo('arene', 'Spawn_Retour_Niveau_Suivant')` quand le joueur revient du niveau suivant.

État conservé entre les allers-retours (en mémoire, à mettre dans la sauvegarde du jeu si besoin : `levels.saved`) :
- complexe : `im.getState()` (portes, leviers, codes, inventaire de pièces, caméra active) ;
- arène : zombies (PV, morts, positions), porte de l'armurerie ouverte, arme récupérée, portail déverrouillé.

Le déclencheur de sortie du complexe ne se réarme qu'après que le joueur en est sorti (pas d'aller-retour immédiat en revenant).
