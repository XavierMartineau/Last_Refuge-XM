# MEGA FICHIER DE RÉFÉRENCES — ROUTE POST-APOCALYPTIQUE « FIN DU MONDE » (V3.1 — THÈME GRISÂTRE & ORANGÉ APOCALYPTIQUE)

## 0. Règles non négociables (Garde-fous de conception)

- **Zéro escalade de buildings à pied** : Les immeubles éventrés, tours, pylônes et ruines urbaines sont du décor / cadrage / repère de silhouette, jamais un terrain de parkour pédestre.
- **Zéro escalade de carcasses (sauf exception quête gros véhicule)** : Les carcasses, épaves et convois calcinés ne servent pas de rampe d'escalade pour le crawler buggy ou la chenillette. L'unique exception autorisée est une quête dédiée aux gros véhicules (récupération/extraction de matériel sur/autour d'une épave ou franchissement d'une voie encombrée exigé par la mission).
- **Déploiement physique strict & séparation des porteurs** :
  - **Crawler buggy embarqué à chenillettes** : Engin unique combinant buggy embarqué et crawler d'escalade ; il est rangé/transporté dans la soute, sur le plateau flatbed ou sur le châssis du gros camion flatbed (déploiement physique sur place via rampes/treuil/berceau).
  - **Véhicule à chenillettes (non embarqué sur le gros camion)** : N'est **jamais** embarqué sur le gros camion flatbed. Il n'est transporté/chargé **que sur l'immense camion militaire à remorque (camion transporteur)** (ou déployé en autonomie sur les secteurs de lacs/bourbiers dédiés), **sans switch camion ↔ engin depuis la carte**.
- **Zéro construction de pont** : Aucun craft ni pose de pont par le joueur. Les coupures se contournent par dévers boueux, treuillage d'épaves/obstacles, déclenchements physiques (bouton / NPC / impact), passage crawler buggy ou traversée en chenillette.
- **Modes de résolution autorisés (alignés sur la flotte)** :
  - **Crawler buggy embarqué à chenillettes + bouton / NPC** : pentes interdites au camion, escalade de parois rocheuses/éboulis/marches fracturées (hors carcasses), poste d'observation à bouton physique, pont militaire incassable ouvert via le NPC en haut, accès étroits, récupération de provisions.
  - **Chenillette (amphibie / bourbier & lacs — transportée uniquement par le camion transporteur)** : traversée des lacs profonds, zones d'eau stagnante, tourbe et bourbiers étendus.
  - **Gros camion flatbed (physique type SnowRunner)** : boue profonde, **routes ultra-boueuses / fosses trop profondes pour le crawler et la chenillette** (culée/châssis haut, treuil lourd, récupération de cargaison), détour hors-pont, treuil/crochet avant, grue/conteneur par impact + bouton, écrasement d'épaves, traversée aquatique modérée, transport du crawler buggy embarqué, postes de réparation.
  - **Immense camion militaire à remorque (camion transporteur / convoi intégral)** : transport massif de tout le matériel, des caisses de ravitaillement, des pièces de rechange et **seul porteur autorisé pour charger/transporter la chenillette** sur remorque ; dételage/recul contrôlé sur les goulots, treuillage d'urgence et maintien de la ligne de convoi.
- **Continuité stricte** : 36 étapes / quêtes enchaînées de façon causale (`01 → 36`, incluant les branches d'extraction, ravitaillement, manœuvres de convoi et la séquence finale du tunnel blindé / élévateur géant).
- **Énoncés de quêtes** : Aucune consigne de boîte (`L-`) ni de diff lock dans les descriptions de quêtes.
- **Pas de mode debug** dans la spécification finale.
- **Carte & waypoints** : Affichage complet (position, toutes les routes, destination) ; aucun waypoint manuel ; waypoint d'évacuation/récupération affiché uniquement si le véhicule actif est détruit.

---

## 1. Direction artistique — Thème Grisâtre & Orangé Apocalyptique (Feu, Boue, Neige & Cendres)

- **Palette dominante** : Ciel grisâtre plombé, fumée ocre/rouille, horizons orangés (incendies lointains, lueurs de braises, soleil étouffé par la poussière), contraste avec la boue noire/brune et la neige souillée.
- **Éclairage & post-traitement** : Brouillard volumétrique gris-orange, bloom léger sur les foyers de feu et gyrophares, vignettage sombre, color grading froid dans les ombres et chaud/brûlé sur les crêtes et nuages.
- **Météo apocalyptique combinée** :
  - **Feu & braises** : Fuites de carburant enflammées, carcasses qui couvent, colonnes de fumée orange qui réduisent la visibilité et créent des courants thermiques.
  - **Boue & neige souillée** : Cendre humide + neige fondue grisâtre qui s'agglutinent sur le châssis, les vitres et les pneus.
  - **Eau stagnante** : Reflets cuivrés/orangés des incendies sur les gués inondés et les marais routiers.
- **Décors / props à créer** :
  - Guérites fissurées, blocs Jersey renversés, barbelés rouillés, rubans de quarantaine déchirés.
  - Convois calcinés, carcasses de camions/blindés à demi englouties, pneus éclatés, épaves empilées (colliders de franchissement/écrasement côté gros véhicules ; interdiction d'escalade en crawler/chenillette hors quête dédiée).
  - Éoliennes tordues, pylônes haute tension penchés, façades d'immeubles éventrées (colliders bloquants, zéro prise d'escalade).
  - Écluses en béton, vannes grippées, grues rouillées avec conteneurs suspendus et boîtiers de déclenchement.
  - Stations-relais coupées, transformateurs en court-circuit, cuves de carburant percées, rails tordus et passerelles métalliques effondrées.
  - **Complexe final souterrain** :
    - **Guérite blindée haute sécurité (avant-tunnel)** : poste de contrôle monumental à double mur pare-souffle, casemates à meurtrières/optiques blindées, herses anti-bélier rétractables, portiques de détection, projecteurs d'alerte ambre/rouge, passerelles de garde et **immense porte métallique coulissante** sur rails lourds avec coffret de commande physique.
    - **Giga route & tunnel blindé** : chaussée élargie d'accès, **long tunnel blindé en pente descendante profonde (totalement vide : aucune voiture, aucune épave, aucun obstacle)**, seconde **porte blindée massive** avec coffret à bouton physique d'activation, et **immense élévateur géant** à plateau multi-voies pour descendre toute la flotte en profondeur.
- **Design sonore (SFX & mix)** :
  - Crépitements de feu et souffle de braises mêlés au vent grisâtre, câble de treuil sous tension, chocs sourds de châssis, engorgement et gargouillis d'eau dans l'admission, vapeur sous pression, sirènes lointaines étouffées.
  - **Signatures chenillette & crawler buggy** : cliquetis métallique des maillons, patinage/succion de la tourbe, grondement sourd de couple sur roche, crissement des galets tendeurs sous charge.
  - **Signature camion transporteur militaire à remorque** : freins pneumatiques massifs, grincement de sellette/attelage sous torsion, cliquetis des chaînes d'arrimage, couple moteur très grave.
  - **Signature séquence finale (guérite, tunnel & élévateur)** : grondement de galets et raclement métallique profond de l'immense porte coulissante de la guérite, sirène basse fréquence de déverrouillage, réverbération lourde des moteurs dans le tunnel blindé vide, grondement hydraulique de la seconde porte blindée, claquement de verrouillage et vrombissement profond des câbles/vérins de l'éléévateur géant.

---

## 2. Flotte, Rôles & Spécifications Techniques

- **Immense camion militaire à remorque (Camion transporteur / Convoi intégral)** :
  - *Rôle* : Transporter l'ensemble de la charge (caisses, modules, carburants, pièces lourdes) et **assurer exclusivement le transport/chargement de la chenillette** sur remorque entre les secteurs.
  - *Architecture* : Tracteur militaire ultra-lourd multi-essieux blindé, sellette renforcée, remorque plateau/porte-engin longue à essieux directionnels ou jumelés, rampes arrière hydrauliques, treuils d'arrimage, points de sanglage multiples.
  - *Limites* : Rayon de braquage très large, vulnérable aux dévers extrêmes et aux goulots étroits ; nécessite parfois un dételage temporaire, une reconnaissance préalable en crawler buggy ou un franchissement en chenillette.
- **Gros camion flatbed blindé (Porteur principal — référence Scania gris titane satiné)** : 4 essieux arrière (8 roues arrière), suspensions pneumatiques géantes, plateau/rampe rétractable, treuil avant, transport de la soute/crawler buggy embarqué (jamais la chenillette). Garde au sol et allonge capables d'aborder des **routes ultra-boueuses trop profondes pour le crawler et la chenillette** ainsi que les quêtes d'extraction/écrasement d'épaves.
- **Crawler buggy embarqué (Buggy à chenillettes d'escalade & reconnaissance)** :
  - *Rôle* : Reconnaissance rapide, accès étroits, boutons physiques, liaisons NPC, récupération légère de provisions et escalade des parois/éboulis/marches fracturées hors de portée du camion (sans escalader les carcasses hors quête dédiée).
  - *Architecture* : Châssis buggy court et surbaissé à centre de gravité abaissé, arceau de sécurité, chenilles articulées/oscillantes (bras indépendants ou bogies à fort débattement), crampons acier mordants, treuil avant/arrière haute traction.
  - *Limites* : Autonomie réduite, inadapté aux longues traversées de lacs profonds sans flottabilité dédiée, cadence lente en escalade, s'enlise/se noie dans les bourbiers ultra-profonds réservés aux gros véhicules.
- **Chenillette (Amphibie / Bourbier & Lacs — non embarquée sur le gros camion)** :
  - *Rôle* : Traverser les lacs immenses, cuvettes inondées et zones de boue profondes (pression au sol très faible).
  - *Architecture* : Coque étanche profilée, chenilles larges à barrettes anti-bourbier, propulsion/direction différentielle par chenilles, points d'ancrage de remorquage, snorkel haut.
  - *Limites* : Vitesse modérée sur asphalte, dévers latéral prononcé sur roche lisse, risque de déchenillage si choc latéral violent, surclassée par le gros camion dans les fosses ultra-boueuses où la garde au sol/hauteur de caisse dicte le passage. **Jamais embarquée sur le gros camion flatbed** ; chargée/déchargée uniquement via le camion transporteur.

---

## 3. Parcours complet — 36 étapes / quêtes (Enchaînement continu & activités de terrain)

1. **Quête 01 — Percée de la guérite** : Franchir le poste de contrôle détruit et dégager les barricades légères au pare-buffle pour ouvrir l'accès du convoi et du camion transporteur.
2. **Quête 02 — Premier ravitaillement** : Rejoindre le poste de réparation/carburant juste après la guérite pour vérifier l'état du convoi avant la zone des ponts.
3. **Quête 03 — Brèche du viaduc** : Contourner le tablier effondré par le flanc de colline boueux (sans construire de pont) pour rejoindre la suite de l'axe.
4. **Quête 04 — Détour par le bourbier** : Traverser le lit boueux de la rivière asséchée/détrempée (avec déploiement de la chenillette depuis le camion transporteur si l'enlisement dépasse la marge du convoi) afin de rejoindre la tranchée.
5. **Quête 05 — Le fossé du convoi** : Extraire le camion-citerne coincé dans la tranchée antichar pour récupérer son carburant de réserve.
6. **Quête 06 — Déploiement du crawler buggy sur la colline** : Sortir le crawler buggy embarqué du gros camion à l'entrée de la pente boueuse (infranchissable pour le camion et la remorque) pour grimper au poste.
7. **Quête 07 — Le bouton du sommet** : Activer le boîtier physique au poste d'observation (relié par câble à la suite) pour déverrouiller le goulot.
8. **Quête 08 — Goulot des semi-remorques** : Traverser le passage étroit et le mini-parkour d'escalade en crawler buggy débloqué par le bouton du sommet.
9. **Quête 09 — L'écluse bloquée** : Rejoindre la vanne par l'accotement en crawler buggy pour faire baisser le niveau d'eau du gué suivant.
10. **Quête 10 — Traversée du lac & gué profond** : Déployer la chenillette depuis le camion transporteur pour franchir l'immense lac/zone inondée et les bancs de boue (ou passage camion/convoi strictement limité aux couloirs balisés avec snorkel, gestion du courant et prévention de l'hydrolock).
11. **Quête 11 — Purge d'urgence** : Rejoindre le poste de fortune/ravitaillement à la sortie du lac/gué pour purger l'eau du circuit, retendre les chenilles et réparer le moteur.
12. **Quête 12 — Tapis d'épaves (Quête gros véhicule)** : Rouler par-dessus ou franchir l'épave désignée par la mission pour récupérer du matériel au gros camion/convoi (exception unique à la règle anti-escalade de carcasses) sans rester high-centered ni accrocher le châssis de la remorque.
13. **Quête 13 — Pont à barrière militaire incassable** : Approcher le blocage total avec le convoi, puis déployer le crawler buggy pour grimper au poste en hauteur.
14. **Quête 14 — Ordre du NPC** : Dialoguer avec le NPC en haut pour qu'il déclenche l'ouverture de la barrière militaire et libère le pont.
15. **Quête 15 — Convoi de pièces de rechange** : Charger et livrer les essieux, maillons de chenilles et pneus renforcés sur le camion transporteur depuis l'atelier vers le poste avancé pour préparer la colline suivante.
16. **Quête 16 — Ravine sous tension** : Franchir la crevasse en chaîne (treuil + remorquage) avec le véhicule renforcé de l'étape précédente.
17. **Quête 17 — Provisions du marais routier** : Descendre en crawler buggy ou en chenillette (amenée par le camion transporteur) au fond de l'immense route inondée, boueuse et encombrée d'arbres/débris pour charger les caisses de nourriture.
18. **Quête 18 — Retour de ravitaillement** : Ramener les caisses au camp/poste (et les sécuriser sur le camion transporteur) en gérant le poids, l'inertie et le centre de gravité pour alimenter l'avant-poste.
19. **Quête 19 — Traversée du marché en ruine** : Franchir l'ancien marché effondré (étals, tentes déchirées, chicanes de débris, passages étroits en crawler buggy et percées lourdes au camion) pour atteindre la zone de brouillard.
20. **Quête 20 — Embranchement neige & boue (Gauche / Droite)** : Intersection en T / bifurcation : gauche = piège de boue ultra-épaisse et neige fondue collante (privilégiant la chenillette transportée par le camion transporteur, voire le gros camion si la profondeur dépasse la garde de la chenillette) ; droite = approche plus praticable mais risquée (dévers, verglas, risque de verser ou s'enliser avec la remorque).
21. **Quête 21 — Colline éboulée & escalade crawler buggy** : Déployer le crawler buggy embarqué pour escalader l'éboulement, les marches rocheuses et sécuriser l'ancrage/dévers boueux (sans créer de pont).
22. **Quête 22 — Grue & conteneur par impact (Bouton + Foncer)** : Foncer dans la grue rouillée pour déclencher le bouton d'urgence/déverrouillage qui fait tomber le conteneur et ouvre la voie finale.
23. **Quête 23 — Extraction au poste terminal** : Atteindre le dernier poste de réparation/sortie avec le camion transporteur, sa remorque et le convoi intact en bouclant les premières grandes étapes.
24. **Quête 24 — Sauvetage du convoi de carburant** : Rejoindre une citerne isolée dans une cuvette de cendres, l'arrimer au gros camion flatbed et la ramener au dépôt de secours.
25. **Quête 25 — Relais radio de crête** : Escalader la corniche rocheuse en crawler buggy pour réarmer le disjoncteur de liaison et rétablir l'alerte météo du secteur.
26. **Quête 26 — Déblayage du tunnel effondré** : Treuiller et dégager les blocs de béton tombés devant l'entrée du tunnel afin de libérer un passage de repli pour la remorque.
27. **Quête 27 — Balisage du lac noir** : Déployer la chenillette depuis le camion transporteur pour poser des bouées/balises lumineuses à travers la nappe stagnante avant le passage de nuit.
28. **Quête 28 — Récolte de générateurs de secours** : Récupérer deux groupes électrogènes dans la zone industrielle incendiée et les sangler sur le camion transporteur sans faire basculer la charge.
29. **Quête 29 — Dévers de la carrière verglacée** : Négocier une rampe latérale gelée avec le gros camion en ancrage-treuil pour sécuriser l'accès au dépôt supérieur.
30. **Quête 30 — Escorte du module médical** : Maintenir une vitesse régulière et amortie avec la remorque chargée d'un conteneur fragile à travers les ornières profondes.
31. **Quête 31 — Fosse ultra-boueuse des fonderies** : Traverser avec le gros camion flatbed une tranchée de scories et boue trop profonde pour le crawler buggy et la chenillette afin d'en extraire un arbre de transmission.
32. **Quête 32 — Couloir des câbles tombés** : Faufiler le crawler buggy entre des pylônes effondrés pour couper l'alimentation d'une barrière électrifiée bloquant l'axe.
33. **Quête 33 — Extraction de la chenillette en détresse** : Rejoindre la chenillette embourbée près de la berge avec le camion transporteur, la treuiller sur les rampes et vérifier l'étanchéité de la coque.
34. **Quête 34 — Ravitaillement des avant-postes brûlés** : Effectuer une boucle logistique (eau potable, filtres, plaques de blindage) entre deux refuges en gérant l'usure des freins de remorque.
35. **Quête 35 — Guérite blindée & descente du tunnel** : Arriver devant la giga route finale, franchir l'**immense guérite blindée haute sécurité** (effacement des herses et ouverture de l'**immense porte métallique coulissante** via le coffret/poste de garde), puis engager le convoi dans le long tunnel blindé qui descend profondément — **totalement vide, sans aucune voiture ni obstacle** — en maîtrisant la retenue et le freinage jusqu'au fond.
36. **Quête 36 — Porte blindée & élévateur géant final** : S'arrêter devant la seconde grosse porte blindée au bout du tunnel, **descendre du véhicule à pied pour actionner le bouton d'ouverture**, faire entrer toute la flotte sur l'**immense élévateur géant** puis verrouiller et activer la descente souterraine finale.

---

## 4. Boucles de Gameplay Annexes & Activités de Terrain

- **Récupération de caisses & sanglage** : Zones de chargement dispersées le long des routes secondaires ; l'arrimage influe sur le tangage, le roulis et la distance de freinage.
- **Points d'ancrage de treuil dynamiques** : Arbres calcinés, blocs de béton, épaves stables et treuils fixes sur les falaises ; risque de rupture/arrachement si l'ancrage est friable.
- **Gestion thermique & fumée** : Les colonnes d'incendie réduisent la visibilité, encrassent les filtres et augmentent la température moteur en montée prolongée.
- **Manœuvres de convoi** : Dételages/réattelages tactiques, marches arrière guidées par caméra/rétroviseurs et transferts de charge entre le gros camion flatbed et le camion transporteur.
- **Protocole de guérite, sas & descente finale** : Alignement du convoi dans le sas de la guérite blindée haute sécurité, ouverture de l'immense porte métallique coulissante, contrôle de retenue en longue pente blindée vide, arrêt millimétré devant la seconde porte, sortie pédestre sécurisée vers le bouton, placement de la flotte sur l'élévateur géant.

---

## 5. Surfaces, Obstacles & Physique (Style SnowRunner + Chenilles + Remorque)

- **Transmission & traction** : Boîte `L-`, `L`, `L+`, `A`, `H`, `R`, `N` ; `4x4/AWD`, `6x6/8x8` (camions lourds et tracteur militaire), **entraînement chenillé / pivot différentiel** (crawler buggy embarqué & chenillette) ; blocage de différentiel animé (HUD + ponts/moyeux + contrainte sur sol dur).
- **Déformation & accumulation** : Enfoncement progressif, ornières, traînée, accumulation de gadoue, neige souillée, cendre et verglas sur châssis, roues, remorque et maillons de chenilles, lavage partiel dans l'eau.
- **Physique camion transporteur / remorque & répartition de charge** :
  - *Articulation & porte-à-faux* : gestion du risque d'accrochage en crête/creux (angle de fuite/rampe) et du cisaillement sur verglas.
  - *Arrimage & masse dynamique* : déplacement du centre de gravité selon le chargement des caisses, pièces et de la chenillette sur la remorque.
- **Physique spécifique chenillette & crawler buggy** :
  - *Flottabilité & portance* : répartition de charge sur surface de contact élargie pour les lacs et tourbières (chenillette).
  - *Articulation d'escalade* : calcul de contact multi-points sur les barrettes/crampons pour éviter le glissement arrière sur pentes fortes (crawler buggy).
  - *Tension & déraillement* : usure des galets/tendeurs sous chocs latéraux, réparation/retension aux postes dédiés.
- **Obstacles clés & tronçon final** :
  - Fossés antichars & ravines (treuil, remorquage en chaîne, contournement crawler buggy).
  - Bourbiers à tourbe & lacs immenses (aspiration élevée, traversée en chenillette transportée par le camion transporteur, écluses cassées avec courant transversal).
  - **Fosses ultra-boueuses d'exploration/récupération** (profondeur critique dépassant la garde/flottabilité du crawler buggy et de la chenillette, réservées au gros camion/convoi).
  - Parois d'éboulis & marches fracturées (escalade crawler buggy embarqué ; carcasses exclues sauf quête dédiée gros véhicule).
  - Bifurcations neige/boue gauche/droite (enlisement vs dévers/verglas).
  - Grue à déclenchement par impact + bouton (choc frontal armant le largage physique du conteneur).
  - **Guérite blindée haute sécurité & giga route** : sas d'entrée à herses rétractables, **immense porte métallique coulissante** à course lente/verrouillage lourd, puis **tunnel blindé final** : pente continue profonde, revêtement blindé à adhérence constante, **aucun obstacle ni véhicule stationné**, freinage/retenue du convoi avec remorque, sas à bouton manuel et plate-forme d'élévateur géant à cales de sécurité.

---

## 6. Inondation Moteur & Dégâts Localisés

- **Paliers d'immersion** : Admission d'air, échappement, habitacle (protection accrue avec snorkel et coque étanche sur la chenillette).
- **États & effets** : Ratés, vapeur, calage, blocage de démarrage (hydrolock), purge/réparation aux postes dédiés.
- **Composants suivis** : Moteur, boîte, suspension, pneus, **chenilles / galets / tendeurs**, **sellette / attelage / freins remorque**, réservoir, châssis, treuil, sangles/arrimage.

---

## 7. Postes, UI, Carte & Checklist d'Intégration

- **Postes** : Militaire/convoi, fortune en bord de route, ravitaillement/purge, soute/atelier crawler buggy embarqué, aire d'attelage/chargement remorque (transporteur + chenillette), caisses embarquées, points de balisage, **guérite blindée haute sécurité (porte métallique coulissante + herses)**, **sas de porte blindée à bouton & plateforme d'élévateur géant**.
- **HUD** : Grille de vitesses, wireframe de dégâts (incluant l'état des chenilles et de la remorque), carburant/conso, voyants traction/différentiel/pivot chenillé, indicateur d'engin actif déployé, statut d'arrimage, température/encrassement, et **indicateur de sas/porte coulissante/élévateur** en fin de parcours.
- **Carte & GPS** :
  - **Minimap en bas** : Position/orientation du véhicule actif (et de la remorque si attelée), toutes les routes du secteur, flèche/ligne de destination + distance.
  - **Carte tactique plein écran** : Vue complète des routes, marqueurs « Vous êtes ici » et « Destination », sans switch camion/crawler buggy/chenillette/transporteur ni waypoint manuel ; waypoint affiché uniquement si le véhicule est détruit.
- **À fournir pour l'intégration (assets/références)** : Modèles 3D (**immense camion militaire transporteur & remorque**, gros camion flatbed, **crawler buggy embarqué**, **chenillette**, grue, écluses, épaves, balises, conteneurs, **guérite blindée haute sécurité & immense porte métallique coulissante**, **tunnel blindé long sans obstacles, seconde porte blindée à bouton, élévateur géant**), textures/shaders (boue, neige souillée, verglas, eau, braises, acier de chenilles, blindage de tunnel), icônes HUD/carte, polices, banques audio (incluant bruits de chenilles, crawler buggy, attelage militaire, porte coulissante et machinerie d'élévateur) et courbes de physique/dégâts.