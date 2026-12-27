# Références — zone 02 : hangar souterrain

Le [plan de construction 3D](PLAN-3D.md) décrit les 36 pièces, le grand hangar,
les trois salles d'aviation, la rampe et l'ascenseur. Il fait foi sur les dimensions et
les accès. Aucun modèle 3D n'a encore été construit.

Les images générées par IA sont des concepts indépendants et non des plans
cotés : les formes, angles, proportions et aménagements peuvent varier.
Les images de l'avion ne montrent pas toutes le bon nombre de moteurs ; le
modèle demandé doit en avoir **six par aile**. Le véhicule et la combinaison
doivent également être harmonisés avant leur modélisation.

| Dossier | Contenu |
|---|---|
| `01-tunnel` | Tunnel militaire blindé et câbles |
| `02-rampe-ascenseur` | Entrée depuis la rue, rampe et ascenseur à véhicules |
| `03-route-blindee` | Route à conduire, épaves et véhicule à chenilles |
| `04-hangar` | Grand hangar et véhicules |
| `05-commandement` | Commandement et surveillance |
| `06-securite` | Contrôles d'accès et portes |
| `07-armurerie` | Armurerie et équipements |
| `08-combinaisons` | Combinaison et locaux associés |
| `09-vie` | Locaux du personnel et mobilier |
| `10-technique` | Générateurs et installations techniques |
| `11-hangar-aviation` | Vues d'aviation et paires vide/occupé : 37 giga-avion seul, 38 bombardier, 39 autres avions |
| `12-giga-avion` | Avion géant : vues d'ensemble et détails, dont le train d'atterrissage |
| `13-interieur-giga-avion` | Cockpit, sièges et soute du grand transport |
| `14-interieur-bombardier` | Cockpit et intérieur du bombardier |
| `15-autres-avions` | Bombardier et autres aéronefs |
| `16-materiaux` | Références de surfaces pour les futurs matériaux |
| `17-cartes` | Cartes numérotées en couleur et vue aérienne d'ambiance des hangars |
| [`18-vehicules`](18-vehicules/) | Véhicules : cabine à soute grillagée, giga-avion (vues à valider), [moteur V16](18-vehicules/moteur-v16/README.md), hélicoptère CH-47, ambulance et voitures |

Dans `02-rampe-ascenseur`, les vues de conduite montrent l'accès à l'ascenseur
du véhicule blindé, distinct du monte-charge de l'avion. Deux planches dans
`13-interieur-giga-avion` explorent le cockpit, les couloirs, les quartiers
d'équipage et la soute du grand avion ; elles restent à harmoniser entre elles.

Les dossiers de concepts `01` à `16` contiennent au moins huit images. Voir aussi les références du
[départ du joueur](../zone-01-spawn/) et de la [piste 02-B](../zone-02b-piste/).
Les paires `salle-37`, `salle-38` et `salle-39` montrent chaque hangar
sans puis avec aéronef ; la salle 37 est réservée au giga-avion. Ces vues
sont indicatives : leurs proportions et le nombre de moteurs peuvent varier.
La vue aérienne d'ambiance ne respecte pas la disposition exacte des salles ;
pour construire, utiliser le plan et les cartes schématiques.
Les surfaces sont des points de départ,
pas des textures PBR complètes : vérifier les raccords et créer séparément les
cartes normales, rugosité et autres cartes nécessaires au rendu.
