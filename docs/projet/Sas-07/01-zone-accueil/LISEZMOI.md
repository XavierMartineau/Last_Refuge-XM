# Z-17 · Monde réuni : lobby Gate 4 + bunker souterrain

## Ce que contient ce dossier
- `z17_monde.glb` : le lobby et le bunker dans **un seul fichier**, déjà raccordés (12 Mo). Les textures communes ne sont stockées qu'une fois.
- `index.html` : la visionneuse du monde, avec un mode marche qui va de la surface jusqu'aux salles du bunker.
- `lobby/` et `bunker/` : chaque niveau seul, avec son `.glb`, sa visionneuse et son `_meta.json`, si tu préfères les charger séparément.
- `generateur/` : `lobby_build.py`, `bunker_build.py` et `merge_world.py`.
- `src/z17_autodoors.js` : les portes automatiques. Elles s'ouvrent à 2,5 m et se referment une fois qu'on les a passées de 0,5 m. Le module gère aussi le bunker tourné du monde réuni.

## Le raccord, par la porte
1. Le joueur ouvre le porte-coffre du lobby (volant ou pavé numérique).
2. Il traverse le tunnel du coffre.
3. Au fond du tunnel, `Porte_Auto_Bunker` (2 battants de 2,25 × 4,26 m) s'ouvre automatiquement.
4. Derrière, le tunnel continue sans coupure vers la porte ronde du coffre intérieur, le sas, la décontamination, puis l'escalier de 45 m qui descend jusqu'à la salle mère.

Dans `z17_monde.glb`, le bunker est placé sous la falaise, dans le nœud `Bunker_Z17_Raccord` :
- position (0, −45, −58,6) ;
- rotation de −90° autour de Y.

Le sol du sas est donc au niveau du sol du tunnel (y = 0) et la salle mère se trouve à y = −45.

## Repères de taille pour refaire le personnage 3D

Le jeu charge `z17_monde.glb` sans mise à l'échelle supplémentaire : dans le monde final, **1 unité correspond à 1 mètre**. Les mesures ci-dessous sont celles de la scène chargée dans le jeu, avec les portes dans leur état initial. Elles décrivent l'encombrement des modèles, pas nécessairement le passage libre.

| Modèle | Dimensions approximatives | Remarque |
|---|---|---|
| Porte-coffre Gate 4 (`Vault_Gate4_Porte`) | 6,24 m × 6,09 m × 1,38 m | Boîte englobante mondiale X × Y × Z, détails et mécanismes de la porte inclus. Le disque principal est d'environ 5,80 m de diamètre. |
| Porte automatique du tunnel (`Porte_Auto_Bunker`) | 4,50 m de large × 4,26 m de haut × 0,53 m de profondeur | Deux battants ; chacun mesure environ 2,24 m × 4,26 m. |
| Porte du couloir (`Porte_Auto_Couloir`) | 1,95 m × 3,14 m × 0,93 m | Boîte englobante mondiale ; la porte est orientée dans le monde. |
| Porte de décontamination (`Porte_Auto_Decon_Entree`) | 1,85 m × 2,44 m × 0,18 m | Dimensions mondiales dans la position initiale. |
| Porte du poste Gate 4 (`Poste_Gate4_A_Porte`) | 1,19 m × 2,16 m × 0,11 m | Vantail ; le passage peut différer. |
| Trappe de secours (`Trappe_Secours_Porte`) | 2,46 m × 2,46 m × 0,50 m | Porte ronde, boîte englobante avec ses détails. |
| Portail de clôture, un battant | 3,02 m × 3,30 m × 7,56 m | Encombrement mondial X × Y × Z du battant dans sa position initiale, pas sa largeur de passage. |

Le modèle humain actuel sans accessoires optionnels, mais avec tenue simple et chaussures par défaut, mesure environ **1,74 m** de haut. Les modèles masculin et féminin mesurés occupent respectivement environ 0,62 m et 0,51 m de large, bras compris. La caméra debout est à **1,60 m au-dessus des pieds** ; le rayon de collision indiqué dans les métadonnées du bunker est de 0,25 m. Les styles d'espèce, les cheveux et les équipements peuvent modifier l'encombrement visuel.

La méthode, les repères du squelette existant et une proposition de base sans accessoires pour les nouveaux modèles sont dans [Grandeur_personnage_3d.txt](../../../../documentation/Grandeur_personnage_3d.txt). Ces cotes ne modifient pas le personnage actuel et devront être validées en jeu.

## Si tu charges les niveaux séparément (Z17Levels)

| Depuis | Déclencheur | Niveau chargé | Point d'arrivée |
|---|---|---|---|
| Lobby, derrière `Porte_Auto_Bunker` | `Declencheur_Bunker` | bunker | `Spawn_Depuis_Lobby` |
| Bunker, derrière la porte ronde | `Declencheur_Retour_Lobby` | lobby | `Spawn_Retour_Bunker` |
| Bunker, fond du couloir principal | `Declencheur_Complexe` | complexe | `Spawn_Depuis_Niveau_Precedent` |
| Complexe, retour | — | bunker | `Spawn_Retour_Complexe` |

## Régénérer
```
python3 lobby_build.py lobby_gate4.glb
python3 bunker_build.py bunker_z17.glb                    # bunker seul (mur de fond + retour lobby)
BUNKER_LINK=1 python3 bunker_build.py bunker_lien.glb      # bunker sans mur de fond, pour le raccord
python3 merge_world.py lobby_gate4.glb bunker_lien.glb z17_monde.glb
```
