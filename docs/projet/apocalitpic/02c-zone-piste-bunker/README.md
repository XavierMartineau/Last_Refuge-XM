# Zone 02C — piste d'atterrissage et accès au bunker Z-17

Cette zone est à construire : elle n'est pas encore jouable. Elle se situe à
destination du vol depuis la piste de départ 02B, sur un site distinct.

## Parcours prévu

1. L'avion de transport blindé atterrit sur la piste 02C, puis roule sur une
   voie dégagée jusqu'à la plateforme géante au niveau de la surface.
2. Une fois l'avion entier immobilisé et les accès sécurisés, la plateforme
   descend avec l'avion et le joueur jusqu'au hangar souterrain de destination.
3. Le joueur quitte l'avion par un accès praticable, rejoint à pied un
   ascenseur séparé pour personnes, puis l'utilise jusqu'au vestibule d'entrée
   du bunker Z-17. À son arrivée, charger la scène du bunker (`Sas-07/02-zone-bunker`) en
   conservant l'état et la progression du joueur.

Les étapes, les commandes, les sons et les transitions sont à implémenter et à
tester. Pendant chaque trajet d'ascenseur, empêcher les réactivations et
maintenir le joueur avec la cabine ou la plateforme ; ne libérer les portes
qu'une fois l'arrivée terminée. Les accès doivent rester praticables à pied.

## Déplacement automatique et rampe arrière

- Après le démarrage validé en 02B, le décollage et le vol vers 02C sont
  automatiques. À l'arrivée, l'avion atterrit, ralentit, puis roule
  automatiquement de la piste jusqu'à sa position sur la plateforme.
- La plateforme ne descend qu'après l'arrêt complet et le positionnement de
  l'avion entier. Le joueur reste à bord pendant le vol, le roulage et la
  descente ; son point de vue et ses déplacements doivent suivre l'avion sans
  traverser sa géométrie.
- Dans l'avion, prévoir un bouton « Fermer la rampe » qui ferme la rampe de
  chargement arrière et indique clairement son état. Le départ est bloqué si
  elle n'est pas entièrement fermée. Empêcher son ouverture pendant le vol, le
  roulage et la descente ; après l'arrêt de la plateforme en bas, permettre son
  ouverture pour que le joueur sorte à pied.
- Prévoir aussi un bouton à bord pour fermer la porte latérale d'embarquement,
  accessible depuis les marches. Afficher son état et bloquer le départ tant
  qu'elle n'est pas entièrement fermée. Empêcher son ouverture pendant le vol,
  le roulage et la descente ; à l'arrêt en bas, permettre son ouverture lorsque
  les marches ou une passerelle permettent de sortir sans danger.
- Montrer les étapes en cours et les conditions manquantes. Les animations et
  sons respectent les réglages du joueur ; la séquence ne doit pas nécessiter
  une commande de pilotage manuelle.

## Possibilités d'énigmes

Ces idées sont à choisir et équilibrer lors de la reconstruction ; elles ne
sont pas encore jouables.

- **Autorisation d'atterrir** : trouver la fréquence ou le code du poste de
  contrôle pour activer le balisage de la piste 02C.
- **Voie de roulage** : repérer sur un tableau les segments occupés, puis
  rétablir les signaux du trajet jusqu'à la plateforme.
- **Monte-charge** : rétablir son alimentation et confirmer que la plateforme
  est au niveau de la piste avant d'autoriser le roulage. Une fois l'avion
  immobilisé, vérifier les protections avant de lancer la descente.
- **Entrée Z-17** : après la descente, récupérer un badge ou résoudre un
  panneau d'accès pour appeler l'ascenseur piéton et ouvrir le vestibule.

Afficher les objectifs et leur progression dans le journal ; en cas d'étape
manquante, indiquer ce qui bloque et permettre de reprendre sans perdre la
progression. Garder les commandes accessibles au clavier, à la souris et à la
manette.

## Repères pour la construction

- Prévoir une piste de référence de 4 000 × 200 m et une voie de roulage
  suffisamment large pour l'envergure de l'avion et ses dégagements ; les
  épaves restent hors du parcours. Les dimensions sont à valider en jeu.
- Réserver une plateforme de 220 × 150 m au minimum pour le giga-avion
  provisoire de 120 × 120 × 25 m, avec ses douze moteurs, six par aile.
  Prévoir des raccords de plain-pied entre piste, voie et plateforme ; vérifier
  les virages, les dégagements et le placement de l'avion entier.
- Créer sous la plateforme un hangar de destination distinct de la salle 37
  du hangar de départ, avec hauteur libre, rails, portes, éclairage, protections
  et itinéraire piéton sécurisé. La profondeur et l'emplacement du site restent
  à définir ; ne pas supposer qu'il se trouve sous la piste 02B.
- Depuis l'accès de l'avion, prévoir un chemin continu jusqu'à la cabine
  piétonne et de sa sortie jusqu'à l'entrée de Z-17. La position et la course
  de cet ascenseur seront définies avec le plan du bunker : sa direction n'est
  pas encore fixée.

Ces dispositifs sont fictifs et ne constituent pas des plans d'ingénierie.
Les [références visuelles](../../../assets/images/references/zone-02c-piste-bunker/)
servent à l'ambiance ; le nombre de moteurs et les dimensions sont ceux du
[plan du hangar](../../../assets/images/references/zone-02-hangar/PLAN-3D.md).
