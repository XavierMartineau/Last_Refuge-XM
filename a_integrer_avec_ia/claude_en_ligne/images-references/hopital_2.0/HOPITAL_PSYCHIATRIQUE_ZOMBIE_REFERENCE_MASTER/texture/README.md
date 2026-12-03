# Textures du projet : références et cartes estimées

## Important pour Claude et l'artiste 3D

Les images `*_couleur.jpg` sont des textures générées en prenant les images du
projet pour référence ; elles ne sont pas des matériaux extraits ou mesurés
dans les scènes. Elles ne peuvent donc pas être garanties identiques aux
matériaux originaux. Les photos de référence utilisées sont conservées dans
`references_photos/` pour comparer les couleurs et les détails.

`extraits_photos/` contient des recadrages directement issus de ces images :
ils montrent les pixels d'origine, avec leur éclairage, leur perspective et
parfois des objets ou reflets. Ils servent à comparer les matériaux ; ce ne
sont pas des textures PBR sans raccord.

`planche_textures_couleur.jpg` présente les douze matériaux en une seule
image. `planche_textures_complete.jpg` montre aussi les cartes normale,
rugosité et AO de chaque matériau. Ces planches sont des **aperçus**, pas
des atlas UV à utiliser directement sur les modèles : utiliser les fichiers
individuels pour le rendu.

Les images `*_normal.png`, `*_roughness.png` et `*_ao.png` sont des
**estimations automatiques provisoires à partir de la couleur**, pas des
cartes PBR acquises ou calculées depuis une géométrie réelle. Des taches
peuvent être interprétées à tort comme du relief. Vérifier et retravailler ces
cartes dans un outil de texturage avant une production finale réaliste.
L'occlusion ne correspond pas à un bake de l'environnement.

Les fichiers font 2048 × 2048 pixels après recadrage et agrandissement :
la résolution de détail réelle reste celle des images générées initialement.
Les raccords ne sont pas garantis sans couture ; vérifier les bords, notamment
les alignements des carreaux et des briques. La couleur est un point de départ
sans éclairage intense volontaire ; de petites ombres peuvent subsister.

## Nomenclature et utilisation

Chaque matériau est identifié par le même préfixe suivi de :

- `_couleur.jpg` : couleur / base color, en sRGB.
- `_normal.png` : normale tangentielle estimée, convention OpenGL, en données
  non colorimétriques (Non-Color / linéaire). Inverser le canal vert pour une
  convention DirectX, notamment celle utilisée par défaut dans Unreal Engine.
- `_roughness.png` : rugosité estimée, en données non colorimétriques :
  noir = lisse, blanc = rugueux.
- `_ao.png` : occlusion locale estimée, en données non colorimétriques :
  blanc = ouvert, noir = occlusion. Facultative ; ne pas l'utiliser comme
  couleur ou comme ombre portée de la pièce.

Les cartes techniques sont en PNG sans perte afin d'éviter les artefacts JPEG
sur les normales et les données de surface. Elles correspondent aux mêmes
cadrages que leur image couleur.

| Préfixe | Utilisation | Image de référence |
|---|---|---|
| `sol_damier` | Carrelage damier de la salle d'attente et, selon le choix artistique, du hall | `references_photos/RDC_salle_attente.jpg` |
| `sol_hall_terrazzo` | Variante proche du sol moucheté visible dans le hall | `references_photos/RDC_hall.jpg` |
| `mur_vert` | Peinture verte de la partie basse des murs | `references_photos/RDC_salle_attente.jpg` |
| `mur_creme` | Enduit clair écaillé de la partie haute des murs | `references_photos/RDC_salle_attente.jpg` |
| `mur_beton_gris` | Murs tachés de la pharmacie, urgences et escaliers | `references_photos/RDC_pharmacie.jpg` |
| `plafond_beton` | Surfaces de plafond abîmé ; modéliser les poutres séparément | `references_photos/RDC_salle_attente.jpg` |
| `facade_brique` | Parties en brique de la façade | `references_photos/exterieur_reference.jpg` |
| `facade_beton` | Parties en béton de la façade, à combiner avec la brique | `references_photos/exterieur_reference.jpg` |
| `sol_exterieur` | Cour et aérodrome en asphalte fissuré | `references_photos/exterieur_reference.jpg` |
| `porte_metal_peint` | Surfaces peintes des portes métalliques | `references_photos/RDC_salle_attente.jpg` |
| `bois_comptoir` | Bois du comptoir et du mobilier | `references_photos/RDC_salle_attente.jpg` |
| `vinyle_banc` | Revêtement vert foncé des bancs | `references_photos/RDC_salle_attente.jpg` |

Le bas vert et le haut crème sont deux matériaux distincts à appliquer sur des
zones distinctes du mur. La façade brique et béton est également à assembler
dans la géométrie, pas à traiter comme une seule image.

## Branchement et réalisme

Dans Blender, relier la couleur à Base Color du Principled BSDF ; passer la
normale par un nœud Normal Map vers Normal ; relier la rugosité à Roughness.
Dans Unreal, importer la normale comme Normal Map avec canal vert inversé,
brancher la couleur sur Base Color, la normale sur Normal, la rugosité sur
Roughness et l'AO sur Ambient Occlusion. Dans Unity, utiliser la convention
normale du pipeline choisi et convertir la rugosité en smoothness
(`1 - roughness`) si le shader attend de la smoothness.

Le caractère mouillé des sols doit provenir du matériau et de l'éclairage,
pas de reflets de néons peints sur la couleur. Ajuster la rugosité selon les
zones sèches, mouillées et les joints ; ajouter au besoin des flaques
séparées. Ces cartes estimées donnent un point de départ, pas une mesure
réaliste garantie. Les surfaces peintes, le béton, le bois, le vinyle et la
céramique sont non métalliques ; l'acier nu requiert un masque métallique
séparé et travaillé, non fourni. Ajuster l'échelle UV sur un carreau ou une
porte modélisée, car les dimensions exactes ne sont pas fournies.
