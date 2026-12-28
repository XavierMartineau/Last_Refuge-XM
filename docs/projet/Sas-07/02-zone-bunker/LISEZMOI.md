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
