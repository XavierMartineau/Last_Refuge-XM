# Moteur V16 — Références et dimensions

Concept de moteur diesel industriel fictif, inspiré du MTU 16V4000, pour un
véhicule à neuf essieux et 72 roues. Le modèle comporte **un seul moteur V16**
et **12 turbos : six par côté**, répartis dans la longueur.

## Dimensions approximatives

Ces dimensions sont des propositions artistiques pour la modélisation 3D,
pas des mesures du moteur MTU réel. Le moteur imaginé est presque carré vu
de dessus : ses proportions diffèrent donc des images, plus allongées.

| Élément | X : longueur | Y : largeur | Z : hauteur |
|---|---:|---:|---:|
| Ensemble complet, tous accessoires inclus | 35,00 m | 35,00 m | 10,00 m |
| Un turbo, enveloppe indicative | 3,00 m | 3,00 m | 3,00 m |
| Baie indicative, hors accès d'entretien | 40,00 m | 40,00 m | 14,00 m |

L'origine est située à l'avant du moteur, sur son axe central et au niveau de
sa base. X va vers l'arrière, Y sur les côtés et Z vers le haut. En Three.js,
où Y est vertical, convertir ces coordonnées en `(X, Z, Y)`.

L'enveloppe totale inclut le bloc, les 12 turbos, l'intercooler, les
collecteurs, les conduites, les filtres, les supports et la génératrice
éventuelle. Aucun de ces éléments ne doit dépasser X = 0 à 35 m,
Y = -17,50 à +17,50 m ou Z = 0 à 10 m. La baie et ses dégagements sont
distincts de cette enveloppe.

Pour placer les six turbos de chaque côté, leurs centres peuvent être situés
à X = 2,50 ; 7,10 ; 11,70 ; 16,30 ; 20,90 et 25,50 m, à Y = -15,50 m ou
+15,50 m, et à Z = 5,00 m. Les orientations, supports et raccords restent à
adapter au modèle.

## Détails à modéliser

Toutes les cotes ci-dessous sont **fictives et approximatives**, en mètres.
X, Y et Z désignent les axes du moteur définis ci-dessus. Les dimensions des
pièces sont leurs enveloppes visuelles, pas des cotes de fabrication. Adapter
les raccords et ajuster localement les pièces pour éviter les intersections ;
les images ne représentent pas toutes exactement le même moteur.

### Bloc et haut du moteur

| Pièce | Nombre | X : longueur | Y : largeur | Z : hauteur |
|---|---:|---:|---:|---:|
| Bloc principal, sans accessoires | 1 | 26,00 | 26,00 | 4,50 |
| Carter d'huile inférieur | 1 | 25,00 | 24,00 | 1,40 |
| Banc de cylindres, enveloppe par côté | 2 | 25,00 | 8,00 | 2,50 |
| Cache-culbuteur individuel | 16 | 2,40 | 3,00 | 0,60 |
| Collecteur central d'admission | 1 | 22,00 | 3,00 | 1,00 |
| Échangeur d'air supérieur | 1 | 15,00 | 4,00 | 1,20 |
| Support principal du moteur | 4 | 2,00 | 2,00 | 1,00 |
| Carter circulaire avant ou arrière | 2 | 1,00 | 5,00 | 5,00 |

- Placer huit cache-culbuteurs par banc, espacés d'environ 3,20 m selon X.
  Pour commencer, utiliser X = 2,80 ; 6,00 ; 9,20 ; 12,40 ; 15,60 ;
  18,80 ; 22,00 et 25,20 m, Y = -6,00 ou +6,00 m, Z = 7,00 m pour leurs centres.
- Donner une forme en V aux deux bancs. Le bloc principal peut s'étendre de
  X = 1,00 à 27,00 m et de Z = 1,00 à 5,50 m. Garder les accessoires à
  l'intérieur de l'enveloppe générale de 35,00 × 35,00 × 10,00 m.
- Les dimensions du carter, des bancs et du bloc sont des volumes de
  construction : ils peuvent se chevaucher pour former un ensemble continu.

### Turbos et raccords

Chaque turbo est une pièce distincte, reproduite six fois par côté. Son
enveloppe de 3,00 × 3,00 × 3,00 m correspond à son volume extérieur
approximatif, sans les longues conduites ni le support.

| Détail d'un turbo | Nombre par turbo | Dimension proposée |
|---|---:|---|
| Carter de compresseur, extérieur | 1 | diamètre 2,60 m ; épaisseur 1,00 m |
| Entrée d'air circulaire | 1 | diamètre intérieur 1,20 m |
| Roue de compresseur visible | 1 | diamètre 1,00 m |
| Carter de turbine, côté échappement | 1 | diamètre 2,20 m ; épaisseur 1,00 m |
| Palier central entre les carters | 1 | longueur 0,60 m ; diamètre 0,75 m |
| Bride d'échappement | 1 | 1,00 × 0,90 × 0,15 m |
| Support de turbo | 1 | 1,40 × 1,20 × 1,20 m |
| Conduite principale d'air | selon le raccord | diamètre extérieur 0,70 m |
| Conduite principale d'échappement | selon le raccord | diamètre extérieur 0,90 m |
| Conduite d'huile | 2 | diamètre extérieur 0,08 m |
| Collier de grande durite | selon le raccord | largeur 0,08 m |
| Tête de boulon apparente | selon le raccord | diamètre 0,08 à 0,12 m |

Répartir les centres des turbos à 4,60 m les uns des autres selon X ; avec une
enveloppe de 3,00 m, cela laisse environ 1,60 m entre deux enveloppes voisines.
Les cotes de diamètre et d'épaisseur des carters servent à dessiner leurs
formes, pas à calculer un assemblage réel.

### Autres composants visibles

| Pièce | Nombre indicatif | X : longueur | Y : largeur | Z : hauteur |
|---|---:|---:|---:|---:|
| Collecteur d'échappement par côté | 2 | 25,00 | 1,00 | 1,00 |
| Radiateur à l'extrémité du moteur | 1 | 1,00 | 8,00 | 6,00 |
| Filtre à air cylindrique | 2 | 3,00 | 1,80 | 1,80 |
| Filtre à huile cylindrique | 4 | 0,80 | 0,80 | 1,50 |
| Poulie principale avant | 1 | 0,50 | 2,50 | 2,50 |
| Poulie auxiliaire | 4 | 0,40 | 1,00 | 1,00 |
| Réservoir ou boîtier auxiliaire | 2 | 2,00 | 1,50 | 1,50 |
| Chemin de câbles par banc | 2 | 24,00 | 0,25 | 0,25 |

Les éléments cylindriques du tableau sont indiqués dans une orientation
proposée ; les tourner selon leur emplacement. Ajouter des brides, vis,
colliers, faisceaux et petites durites autour des éléments principaux sans
masquer les douze turbos. Les quantités d'accessoires sont des repères
visuels, sauf les 16 cylindres et les 12 turbos qui sont la consigne du modèle.

### Transmission et baie

À titre visuel seulement, une génératrice indépendante pourrait mesurer
6,00 × 5,00 × 5,00 m et se fixer à l'arrière du bloc, **à l'intérieur**
des 35,00 m de longueur totale. Par exemple, réserver X = 27 à 28 m pour
le raccord, puis X = 28 à 34 m pour la génératrice. La baie indicative de
40 × 40 × 14 m est extérieure à l'ensemble ; les espaces d'accès et
d'entretien restent à vérifier lors de l'implantation.

Ces choix n'établissent ni la puissance ni la capacité à entraîner le
véhicule : ce sont uniquement des repères de formes pour le jeu.

## Images

Les 13 nouvelles vues sont dans le [dossier des 13 vues](01-vues-a-valider/) :
face, côtés, dessus, trois-quarts, arrière, dessous, détails, baie ouverte,
génératrice et ambiance. Les vues précédentes validées sont dans le
[dossier des nouvelles vues](02-nouvelles-vues-a-verifier/) ; les pièces
démontées sont dans le [dossier turbos](03-turbos/). Certaines vues de détail
montrent seulement une partie du moteur ou un turbo isolé : elles ne
représentent pas l'ensemble des douze turbos.

Ces images sont générées par IA et ne sont pas à l'échelle : les nombres de
cylindres et de turbos, les proportions et les raccordements peuvent varier.
Elles ne constituent pas des plans techniques. La puissance, la transmission
et la capacité de traction du véhicule restent à déterminer.
