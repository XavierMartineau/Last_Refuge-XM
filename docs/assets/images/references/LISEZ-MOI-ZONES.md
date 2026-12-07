# Consignes de lecture progressive

Ne lis pas toutes les images de l'archive au départ. Travaille une zone à la
fois, dans cet ordre :

1. **`zone-01_spawn`** : lis d'abord son README, puis examine seulement les
   images de cette zone. Commence la construction de la zone 01 et vérifie ses
   accès avant de passer à la suite.
2. **`zone-02_hangar`** : au moment de construire le hangar, lis son README et
   son `PLAN-3D.md`, puis examine les images des espaces nécessaires à l'étape
   en cours. Ne charge pas toutes les images du hangar d'un seul coup.
3. **`zone-02-B-piste`** : lorsque le hangar et l'avion sont prêts pour la
   transition, lis les consignes disponibles et examine les références de la
   piste de départ.
4. **`zone-02c-piste-bunker`** : au moment de construire l'arrivée, lis son
   README, puis le `README.md` à la racine de l'archive, et examine ses images.

Pour chaque étape, utilise les images comme références d'ambiance, pas comme
plans cotés. Vérifie la cohérence avec les plans et les accès déjà construits.
Signale toute consigne manquante ou contradiction avant de faire une hypothèse
qui changerait le parcours. Les zones ne sont pas encore construites : ne
présente pas leurs mécaniques comme jouables avant de les avoir réalisées et
testées.

## Chargement des scènes

Chaque zone est une scène distincte à charger à la fin de la précédente :

- **01 → 02 hangar** : la zone 01 comprend la descente complète du monte-charge
  du véhicule. Une fois arrivé à −1 000 m, devant la porte blindée d'entrée du
  complexe, charger la scène 02 hangar ; le joueur et le véhicule reprennent
  au même endroit et poursuivent vers le tunnel et le hangar.
- **02 → 02B** : après la montée de l'avion entier jusqu'à la surface, charger
  la scène de piste de départ.
- **02B → 02C** : après le décollage, charger la scène d'arrivée avant
  l'atterrissage automatique.
- **02C → 03** : après l'arrivée de l'ascenseur piéton au vestibule d'entrée
  du bunker Z-17, charger la scène du bunker.

Préserver la position et l'orientation pertinentes, l'état du joueur et du
véhicule ou de l'avion, les portes et la progression des objectifs. Prévoir un
chargement lisible et un message explicite en cas d'échec ; ne pas perdre la
progression. Ces transitions sont à construire et à tester.

Construis de vrais environnements et objets 3D avec des matériaux réalistes ;
les images WebP sont des références, pas des textures prêtes à l'emploi. Les
textures du jeu doivent respecter son réglage de taille. Optimise dès le début
pour le profil Potato PC ; lorsque le jeu sera disponible, vise 50 FPS en
moyenne avec au plus 5 % d'images de plus de 50 ms sur une machine
représentative et consigne les résultats.
