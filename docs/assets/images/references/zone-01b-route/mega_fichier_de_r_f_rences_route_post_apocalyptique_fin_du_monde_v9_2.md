# MEGA FICHIER DE RÉFÉRENCES — ROUTE POST-APOCALYPTIQUE « FIN DU MONDE » (V9.2 — CAMION-MÈRE, GIGA-CARTE MULTI-VILLES & CAMPAGNE 150 QUÊTES DÉTAILLÉES)

## 0. Règles non négociables (Garde-fous de conception)

* **Zéro escalade de buildings à pied :** Les immeubles éventrés, tours de distillation, pylônes, ponts effondrés et ruines industrielles sont du décor / cadrage / repère de silhouette, jamais un terrain de parkour pédestre.

* **Zéro hangar au départ & Camion-Mère unique (`04-transporteur-3_bateaux`) :** L'aventure ne commence **pas** dans un hangar équipé. Le joueur démarre directement en pleine nature dans une **clairière forestière sauvage**, aux commandes du **`04-transporteur-3_bateaux`**, un transporteur géant qui embarque **l'intégralité des 14 dossiers de véhicules** ainsi que **3 bateaux déployables** dès le tout début de la partie.

* **Usage unique du Train (`15-train`) :** Le train n'est utilisé **qu'une seule et unique fois** dans toute la campagne, lors d'un contrat ferroviaire massif et irréversible entre `Port-Écluse` et `Brûle-Pipe` (coupure du viaduc arrière après passage).

* **Zéro mécanique de transmission ni de dégâts mécaniques :** Il n'existe **aucune boîte de vitesses manuelle complexe** (`L-`, `L`, `L+`, `H`), aucun blocage de différentiel manuel, aucun point de maintenance (PM) ni casse moteur/boîte/suspension. La simulation repose uniquement sur la physique pure des surfaces, la masse, l'inertie, l'adhérence (boue, eau, neige, glace, asphalte), les treuils, les grues et la logistique de carburant.

* **Indestructibilité absolue des véhicules (Zéro explosion / Zéro respawn) :** Il n'existe **aucune mécanique de destruction sur les véhicules ni sur les 3 bateaux** (pas de barre de vie fatale, pas d'explosion, pas d'état « véhicule détruit », pas de bouton ou waypoint de récupération/téléportation). Si un engin est enlisé jusqu'au châssis dans un bourbier, bloqué dans une congère ou échoué sur un haut-fond, il reste physiquement immobilisé sur place et doit être **extrait, remorqué au treuil, poussé ou ravitaillé sur place** par un autre engin du convoi.

* **Destruction physique ciblée des obstacles (Zéro explosion) :** Certains **obstacles naturels ou structurels inertes** (blocs de glace, stalactites/glaçons géants, barricades en béton fissuré, murs de neige durcie, troncs abattus, épaves rouillées, caillebotis) sont **physiquement fracturables et déplaçables** par impact mécanique, poussée de lame, fraisage ou traction au treuil. Cette destruction est purement **mécanique et réaliste** (fissuration, éclatement en morceaux déplaçables, projection d'éclats de glace ou de gravats), **sans jamais aucune explosion ni effet pyrotechnique**.

* **Granularité des Actions & Quêtes Croisées :**
  * Chaque opération majeure est décomposée en étapes tangibles et immersives : **déployer le mode route/travail du véhicule, abaisser les rampes, sortir le camion d'intervention du Camion-Mère, poser les pierres de stabilisation, arrimer les cargaisons, poser des marquages, rembarquer les unités**.
  * Les quêtes mélangent régulièrement plusieurs terrains au sein d'un même trajet (clairière $\rightarrow$ boue profonde $\rightarrow$ neige/glace $\rightarrow$ ville submergée $\rightarrow$ eau).

* **Continuité narrative stricte :** **150 étapes / 150 quêtes** enchaînées de façon causale (`01 → 150`).

* **Pas de mode debug** dans la spécification finale.

* **Carte & GPS :** Minimap intégrée permanente + carte tactique topographique et bathymétrique complète à la pression d'une touche ; aucun waypoint manuel ; aucun switch instantané de véhicule depuis la carte.

---

## 1. Flotte Complète Embarquée dès le Départ (14 Dossiers Officiels)

L'ensemble des **14 dossiers de véhicules** est fourni, intégré de base et réuni dès le début à bord du **Camion-Mère (`04-transporteur-3_bateaux`)** :

### A. Le Camion-Mère & Sa Flotte Navale

1. **`04-transporteur-3_bateaux` (Camion-Mère Principal & Transporteur Amphibie) :**
   * **Rôle :** Quartier général mobile du convoi dès la clairière de départ. Transporte l'ensemble des engins terrestres sur les longues liaisons et déploie **3 bateaux indépendants** sur les rivières, canaux, villes submergées et estuaires.
   * **Équipements :** Plateforme modulaire ultra-lourde, mode stationnement/travail avec vérins de stabilisation, rampes de déploiement hydrauliques, bossoirs et treuils maritimes de mise à l'eau pour les 3 bateaux, citerne centrale haute capacité.

### B. Engins Terrestres Offroad, Génie Civil, Neige & Rail (13 Dossiers)

2. **`01-vehicule-chenilles` :** Porteur chenillé articulé haute flottaison pour la tourbe liquide, les marais profonds, la neige épaisse et le ravitaillement hors-piste.
3. **`02-transporteur-offroad` :** Camion tout-terrain polyvalent pour les ornières profondes, les gués à fort courant et le transport de fret/marquages.
4. **`03-transporteur-hiver` :** Transporteur spécialisé grand froid équipé pour les pistes enneigées, le déneigement et les cols d'altitude.
5. **`05-camions-transporteur-heavy-machine` :** Tracteur lourd à plateau surbaissé pour le transfert rapide d'engins lourds et de structures massives entre les villes.
6. **`06-vehicule-deplacement-hangar` :** Engin compact et maniable conçu pour les ruelles étroites des villes noyées, les quais encombrés et les cours d'usines.
7. **`07-camion-support` :** Dépanneur lourd équipé d'une grue rotative à $360^\circ$, de béquilles stabilisatrices et de doubles treuils synchronisés pour extraire les véhicules renversés ou embourbés.
8. **`08-dumptruck` :** Tombereau minier géant à benne basculante pour transporter roches concassées, pierres, gravier, sable et dalles afin de combler les bourbiers et bâtir digues et rampes.
9. **`09-bulldozer` :** Engin chenillé de génie civil avec lame frontale orientable et ripper arrière pour tracer des pistes, pousser les épaves, étouffer les feux à la terre et fracturer la glace.
10. **`10-supercar` :** Véhicule léger haute vitesse dédié aux liaisons urgentes et à la reconnaissance sur les digues stabilisées et tronçons asphaltés dégagés.
11. **`11-poseur-pont` :** Véhicule tactique déployant des tabliers de ponts mobiles au-dessus des canaux étroits, écluses cassées et brèches urbaines.
12. **`12-foreuse-geante` :** Engin d'excavation et de perforation lourde pour le dégagement des parois rocheuses et des verrous glaciaires.
13. **`13-camion-glace` :** Transporteur isotherme et cryogénique renforcé pour l'acheminement sécurisé des cuves et blocs cryogéniques en zone gelée.
14. **`15-train` (Usage Unique) :** Convoi ferroviaire lourd exploité **une seule et unique fois** dans toute la campagne pour acheminer d'un bloc les équipements géants de `Port-Écluse` jusqu'à `Brûle-Pipe`.

---

## 2. Géographie de la Giga-Carte Multi-Villes & Biomes Entremêlés (Style *SnowRunner*)

1. **Secteur 1 (Acte I) — La Clairière Sauvage, Les Pistes de Boue & La Ville de Tourbe-Ouest (`Z02_V1`) :** Départ en pleine nature dans une clairière forestière, bourbiers profonds, ancienne route nationale éventrée, pose des premiers marquages et reconquête du bourg inondé de **Tourbe-Ouest** (scierie, dépôt municipal, rues submergées).
2. **Secteur 2 (Acte II) — Les Grands Bourbiers & La Cité des Barrages : Port-Écluse (`Z02_V2`) :** Trois cuvettes de boue liquide, digues à remblayer, hub mixte terre/eau de **Port-Écluse**, déploiement fluvial, réparation des écluses et gare de triage pour l'unique trajet du `15-train`.
3. **Secteur 3 (Acte III) — La Ville Industrielle : Brûle-Pipe (`Z02_V3`) & Les Contreforts :** Route de cendres et de boue noire, réseau d'oléoducs enflammés à étouffer à la terre, fonderie submergée et longue montée boueuse vers le relais d'altitude.
4. **Secteur 4 (Acte IV) — Le Plateau Enneigé, La Ville de Val-Givre (`Z02_V4`) & Le Col Blanc :** Congères de $2,5\text{ m}$+, routes de glace vive à sabler et baliser, fracturation de blocs de glace urbains, traversée d'un lac gelé balisé, tunnel obstrué par la glace et transport cryogénique relié directement aux vallées boueuses.
5. **Secteur 5 (Acte V) — Les Marais Côtiers, L'Archipel & La Ville Submergée : Cote-Fange (`Z02_V5`) :** Littoral dévasté, navigation entre épaves de cargos, transbordements amphibies avec les 3 bateaux, construction d'une jetée inter-îles, remise en marche du pont levant et clairière de rassemblement du canyon.
6. **Secteur 6 (Acte VI) — Le Chantier du Grand Pont & La Barrière de Fin (`Z02_V6`) :** Terrassement et remblaiement massif de la rampe d'accès, assemblage des poutrelles et du tablier au-dessus du gouffre, alimentation du Groupe Électrogène V12 et ouverture de la Barrière de Fin.

---

## 3. Physique, Mécaniques & Règles d'Ingénierie

### A. Capacités & Consommations de Référence

**(SECTION A AJUSTER SELON CLAUDE)**

### B. Physique de la Boue, de la Neige, de l'Eau, des Marquages & Quêtes Croisées

* **Mélange dynamique des terrains (Quêtes Hybrides) :** Les itinéraires inter-villes combinent fréquemment plusieurs environnements au sein d'un même trajet (ex. : chargement en ville noyée $\rightarrow$ traversée d'un bourbier profond en vallée $\rightarrow$ ascension d'une piste enneigée et verglacée en altitude $\rightarrow$ déchargement en clairière isolée).
* **Ornières évolutives dans la boue & Pose de pierres :** Chaque passage creuse la piste ; au bout de 2 à 3 passages, la boue atteint le châssis. Il faut **poser des pierres de fondation** ou déverser du gravier pour stabiliser durablement le passage.
* **Système de Marquages Tactiques :** La pose de balises lumineuses, jalons d'altitude, bouées de chenal et panneaux de danger transforme réellement la lisibilité sur le terrain (blizzard, brouillard des marais, nuits, rues noyées et couloir sûr sur lac gelé).
* **Destruction mécanique d'obstacles (Sans explosion) :** Glaçons géants, séracs, congères compactées, barricades béton fissuré et troncs/palissades se brisent ou se déplacent mécaniquement sans aucune déflagration.

---

## 4. Campagne Principale Complète — 150 Quêtes Détaillées & Croisées (Actes I à VI)

### Acte I : La Clairière d'Origine, Mise en Route, Pierres & Route de Boue (Quêtes 01 à 25)

* **Quête 01 — Réveil dans la Clairière Sauvage :** Démarrer le Camion-Mère au milieu de la clairière forestière et vérifier l'alignement du convoi embarqué.
* **Quête 02 — Passage en Mode Stationnement & Déploiement des Rampes :** Immobiliser le Camion-Mère sur terrain plat et abaisser les rampes hydrauliques arrière.
* **Quête 03 — Sortie de l'Engin de Dégagement :** Faire descendre le premier engin de terrassement depuis la plateforme du Camion-Mère jusqu'au sol de la clairière.
* **Quête 04 — Déblaiement de l'Orée de la Clairière :** Pousser les troncs abattus et souches bloquant la sortie nord de la clairière.
* **Quête 05 — Sortie du Camion de Transport Tout-Terrain :** Débarquer un camion de transport depuis le Camion-Mère pour préparer la première mission logistique.
* **Quête 06 — Passage en Mode Route du Convoi :** Replier les vérins, relever les rampes et basculer le Camion-Mère en **mode route** pour quitter la clairière.
* **Quête 07 — Pose des Premiers Marquages de Repère :** Installer une ligne de balises haute visibilité tout le long du sentier reliant la clairière à la route principale.
* **Quête 08 — Collecte de Pierres de Fondation :** Charger un premier lot de grosses pierres dans un éboulis en bordure de forêt.
* **Quête 09 — Pose des Pierres dans le Bourbier de l'Orée :** Déposer et étaler les pierres au fond de la première cuvette de boue noire pour créer un radier praticable.
* **Quête 10 — Traversée du Bourbier Stabilisé :** Faire franchir le passage empierré au Camion-Mère et au reste de l'escorte.
* **Quête 11 — Reconnaissance de la Route Nationale Eventrée :** Remonter la vieille route asphaltée fissurée sur plusieurs kilomètres jusqu'au premier carrefour effondré.
* **Quête 12 — Marquage des Zones d'Enlisement :** Planter des panneaux de danger et balises clignotantes devant les poches de tourbe sans fond bordant la route.
* **Quête 13 — La Piste des Souches :** Ouvrir une déviation offroad à travers la forêt dense pour contourner un viaduc coupé en deux.
* **Quête 14 — Pose de Pierres d'Appui sur la Berge :** Déposer des blocs rocheux sur la rive glissante afin de stabiliser l'accès au gué.
* **Quête 15 — Approche de la Première Ville (Tourbe-Ouest) :** Franchir la rivière à gué à l'entrée du bourg et marquer le tracé sûr au milieu des galets immergés.
* **Quête 16 — Déploiement en Mode Travail à l'Entrée de Tourbe-Ouest :** Stationner le Camion-Mère sur l'esplanade d'entrée et basculer en mode déploiement.
* **Quête 17 — Sortie de l'Engin Urbain Compact :** Débarquer un véhicule maniable adapté aux ruelles étroites et encombrées de la ville.
* **Quête 18 — Déblaiement de l'Avenue Principale :** Dégager les carcasses de voitures, barricades et gravats bloquant l'artère centrale de Tourbe-Ouest.
* **Quête 19 — Rétablissement du Dépôt Municipal :** Sécuriser et baliser l'ancienne cour municipale de Tourbe-Ouest pour en faire le premier point logistique de terrain.
* **Quête 20 — Marquage des Rues Noyées :** Circuler dans les quartiers bas inondés de la ville afin de baliser les trottoirs praticables et les bouches d'égout ouvertes.
* **Quête 21 — Livraison de Ravitaillement à la Scierie :** Traverser le secteur de boue épaisse reliant le centre-ville à la vieille scierie pour y déposer du carburant et de l'outillage.
* **Quête 22 — Pose de Pierres dans le Bourbier des Marais Sud :** Acheminer et poser des pierres dans la cuvette collante reliant la scierie à la route côtière.
* **Quête 23 — Réparation de la Chaussée Effondrée :** Combler un cratère coupant la route vers l'est avec plusieurs chargements de roches et de gravier.
* **Quête 24 — Signalisation du Corridor Inter-Villes :** Installer une ligne complète de marquages lumineux et de panneaux kilométriques entre Tourbe-Ouest et la vallée centrale.
* **Quête 25 — Rembarquement et Convoi d'Approche :** Remonter les unités légères sur le Camion-Mère, repasser en mode route et rejoindre le poste d'observation dominant la deuxième ville.

### Acte II : Les Grands Bourbiers, L'Eau & La Cité des Écluses (Quêtes 26 à 50)

* **Quête 26 — Reconnaissance des Trois Cuvettes de Boue :** Sonder la profondeur des trois bassins successifs de boue liquide bloquant la vallée.
* **Quête 27 — Pose de Pierres dans la Première Cuvette :** Déverser et aligner des pierres de soubassement pour franchir le premier bassin sans s'enliser jusqu'au châssis.
* **Quête 28 — Création d'une Variante Balisée :** Tracer une piste parallèle sur sol plus ferme et déplacer les marquages d'itinéraire pour délester la piste saturée.
* **Quête 29 — Traversée des Cuvettes par le Convoi :** Faire passer l'ensemble du convoi à travers les bourbiers aménagés jusqu'aux faubourgs de Port-Écluse.
* **Quête 30 — Entrée dans la Ville de Port-Écluse :** Dégager le boulevard périphérique encombré de conteneurs renversés et d'épaves industrielles.
* **Quête 31 — Marquage des Quais et Bassins :** Poser des balises de bordure le long des quais submergés de Port-Écluse pour éviter toute chute dans les bassins profonds.
* **Quête 32 — Positionnement du Camion-Mère au Quai Central :** Manœuvrer le Camion-Mère jusqu'à la cale de mise à l'eau et activer les vérins de stabilisation.
* **Quête 33 — Mise à l'Eau de la Première Embarcation :** Déployer un premier bateau depuis le Camion-Mère dans le bassin principal de Port-Écluse.
* **Quête 34 — Opération Fluviale : Nettoyage du Chenal :** Dégager au treuil maritime les troncs géants et débris flottants bloquant le canal central.
* **Quête 35 — Mise à l'Eau du Second Bateau de Transport :** Déployer une seconde embarcation pour assurer la navette logistique vers les quartiers isolés.
* **Quête 36 — Ravitaillement des Quartiers Isolés par l'Eau :** Naviguer dans les avenues transformées en canaux pour livrer des caisses de matériel aux îlots urbains.
* **Quête 37 — Sortie du Tombereau Lourd :** Débarquer l'engin de terrassement haute capacité pour lancer les travaux de la digue nord.
* **Quête 38 — Pose de Pierres de Base pour la Digue Nord :** Déposer les premières rangées de grosses pierres au fond de la plaine boueuse pour ancrer la digue.
* **Quête 39 — Remblaiement de la Digue Nord :** Transporter des tonnes de gravier et de roches depuis la carrière voisine pour élever la chaussée hors de l'eau.
* **Quête 40 — Nivellement et Marquage au Sol de la Digue :** Aplanir la surface de la digue, tracer les repères de largeur et poser des balises réfléchissantes.
* **Quête 41 — L'Écluse Bloquée :** Acheminer des vérins et des pièces mécaniques à travers une zone de boue profonde pour remettre en mouvement la grande écluse de la ville.
* **Quête 42 — Drainage du Quartier Bas :** Abaisser le niveau d'eau de la zone industrielle sud et dégager la boue accumulée sur les chaussées libérées.
* **Quête 43 — Sortie du Poseur de Pont :** Débarquer l'unité de franchissement mobile depuis le Camion-Mère pour combler la coupure du canal industriel.
* **Quête 44 — Déploiement du Pont Urbain Provisoire :** Positionner et verrouiller le tablier mobile au-dessus du canal pour relier la rive ouest à la gare de triage.
* **Quête 45 — Dégagement de la Gare de Triage :** Nettoyer les voies ferrées urbaines obstruées par des éboulis et des wagons couchés.
* **Quête 46 — Marquage du Réseau Ferroviaire et Routier :** Sécuriser et baliser les passages à niveau et les zones de manœuvre autour de la gare.
* **Quête 47 — Chargement du Convoi Ferroviaire :** Transborder les équipements industriels lourds depuis les camions jusqu'aux wagons de fret.
* **Quête 48 — L'Unique Traversée Ferroviaire :** Engager le train entre Port-Écluse et le pôle industriel est pour acheminer en un seul voyage la cargaison massive (trajet unique).
* **Quête 49 — Déchargement au Terminus Est :** Décharger le fret lourd à l'arrivée et baliser la zone de stockage avant l'effondrement du viaduc arrière.
* **Quête 50 — Regroupement Routier à la Sortie de Port-Écluse :** Repasser toute la flotte terrestre en mode route et engager la liaison vers la ville industrielle.

### Acte III : La Ville Industrielle, Les Oléoducs & La Boue Noire (Quêtes 51 à 75)

* **Quête 51 — La Route de Cendres et de Boue :** Parcourir l'axe industriel détrempé mêlant boue épaisse et résidus de suie glissants jusqu'aux portes de Brûle-Pipe.
* **Quête 52 — Marquage de la Zone à Risque :** Poser un périmètre complet de balises et de panneaux d'avertissement autour des conduites endommagées à l'entrée de la ville.
* **Quête 53 — Sortie de l'Engin d'Intervention Incendie/Terre :** Débarquer l'engin chenillé à lame frontale pour ouvrir un accès sécurisé vers les oléoducs.
* **Quête 54 — Contournement par les Ruelles Usinières :** Se frayer un chemin à travers les cours d'usines abandonnées et les fossés boueux pour atteindre la vanne principale.
* **Quête 55 — Coupure et Étouffement des Foyers :** Fermer les vannes haute pression et recouvrir de terre humide les nappes enflammées bloquant l'avenue de la fonderie.
* **Quête 56 — Pose de Pierres dans le Bourbier de la Fonderie :** Stabiliser l'accès au bassin de boue noire derrière les hauts-fourneaux en y déposant des pierres de calage.
* **Quête 57 — Extraction des Équipements Enlisés :** Déployer les béquilles du dépanneur lourd et hisser au treuil les machines bloquées dans la boue noire.
* **Quête 58 — Dégagement de l'Axe Central de Brûle-Pipe :** Pousser les poutrelles effondrées et les blocs de béton fissurés pour rouvrir la traversée complète de la ville.
* **Quête 59 — Livraison des Vannes de Remplacement :** Effectuer un long trajet aller-retour sur pistes boueuses et routes défoncées pour installer trois vannes neuves sur le réseau.
* **Quête 60 — Remise en Service de la Station de Pompage :** Raccorder les générateurs et les pompes pour rétablir un point de ravitaillement en carburant au cœur de la ville.
* **Quête 61 — Marquage du Corridor vers les Hauteurs :** Baliser l'ancienne route de montagne quittant Brûle-Pipe en direction des plateaux enneigés.
* **Quête 62 — Préparation en Mode Route pour l'Ascension :** Rembarquer les unités auxiliaires sur le Camion-Mère, vérifier l'arrimage et engager la montée.
* **Quête 63 — La Montée Boueuse des Contreforts :** Gravir une longue pente de terre gorgée d'eau où l'adhérence devient critique à chaque virage.
* **Quête 64 — Pose de Pierres dans les Lacets Inférieurs :** Déposer des pierres et déverser du gravier concassé dans les virages les plus creusés de la montée.
* **Quête 65 — Le Campement de Transition :** Dégager une seconde clairière d'altitude servant de relais entre la zone de boue et les premiers secteurs enneigés.
* **Quête 66 — Marquage de la Limite Neige-Boue :** Installer des jalons hauts de trois mètres le long de la route là où la boue cède la place aux premières congères.
* **Quête 67 — Ravitaillement Avant le Froid :** Acheminer des réserves complètes de carburant et de matériel depuis la ville basse jusqu'au relais d'altitude.
* **Quête 68 — Sortie de l'Engin Grand Froid :** Stationner le Camion-Mère dans la clairière d'altitude et déployer le véhicule spécialisé pour la neige profonde.
* **Quête 69 — Ouverture de la Passe des Pins Enneigés :** Percer le premier mur de neige compactée bloquant l'entrée du secteur hivernal.
* **Quête 70 — Liaison Mixte Boue-Neige (Ravitaillement d'Appoint) :** Redescendre chercher une cargaison de sel et de sable dans le dépôt boueux de Brûle-Pipe et la remonter jusqu'à la limite des neiges.
* **Quête 71 — Pose de Pierres sur le Seuil de Dégel :** Empierrer la zone charnière où l'eau de fonte transforme la piste en bourbier glacé.
* **Quête 72 — Marquage Nocturne de la Montée :** Activer et poser des balises lumineuses autonomes tout le long de la rampe d'accès au plateau.
* **Quête 73 — Extraction d'un Transporteur Glissé en Contrebas :** Relever au treuil un camion déporté hors de la piste entre boue et neige.
* **Quête 74 — Sécurisation du Relais d'Altitude :** Stabiliser l'aire de manœuvre du campement de transition pour accueillir le Camion-Mère.
* **Quête 75 — Progression du Convoi vers le Plateau Enneigé :** Repasser en mode route et franchir la passe dégagée pour entrer sur le haut plateau blanc.

### Acte IV : Le Plateau Enneigé, La Ville Gelée & Les Liaisons Mixtes Boue-Neige (Quêtes 76 à 105)

* **Quête 76 — La Route Sous Deux Mètres de Neige :** Fraiser et dégager sur deux kilomètres une route départementale entièrement ensevelie sous la neige fraîche.
* **Quête 77 — Marquage des Bas-Côtés Enneigés :** Planter des piquets rouges et balises lumineuses tous les cinquante mètres pour distinguer la chaussée des ravins masqués par la neige.
* **Quête 78 — Le Bourbier Gelé du Vallon :** Traverser une zone hybride de neige fondue et de boue glacée extrêmement profonde au fond d'un vallon.
* **Quête 79 — Pose de Pierres dans le Vallon Gelé :** Déverser des roches concassées dans la boue glacée pour permettre le passage des essieux lourds.
* **Quête 80 — Arrivée à la Ville de Val-Givre :** Dégager l'entrée de la ville montagneuse envahie par les congères et les arbres ployant sous la glace.
* **Quête 81 — Déneigement des Artères de Val-Givre :** Ouvrir les trois rues principales de la ville afin de relier la place centrale, l'entrepôt et la station thermique.
* **Quête 82 — Fracturation des Blocs de Glace Urbains :** Briser mécaniquement les énormes blocs de glace et stalactites tombés des toits et falaises sur les carrefours.
* **Quête 83 — Déblaiement des Éclats de Glace :** Pousser les morceaux de glace fracturés hors des axes de circulation de Val-Givre.
* **Quête 84 — Sablage et Marquage des Pentes de la Ville :** Répandre du sable et du gravillon sur les rues en pente verglacées et baliser les zones encore glissantes.
* **Quête 85 — Réactivation de la Centrale Thermique :** Transporter du carburant et des pièces lourdes depuis le dépôt boueux de la vallée jusqu'à la centrale de Val-Givre pour dégeler les conduites principales.
* **Quête 86 — La Route du Col Blanc :** Gravir une route de montagne exposée au blizzard où la visibilité chute à quelques mètres entre les balises.
* **Quête 87 — Dégagement des Congères du Col :** Ouvrir un couloir à travers une succession de congères durcies obstruant le sommet du col.
* **Quête 88 — Sauvetage sur le Dévers Glacé :** Déployer les stabilisateurs du camion de dépannage et récupérer une cargaison critique glissée dans un fossé enneigé.
* **Quête 89 — La Clairière Boréale :** Atteindre et déneiger une vaste clairière entourée de sapins gelés servant de zone de manœuvre et de stockage en altitude.
* **Quête 90 — Marquage de la Piste du Lac Gelé :** Sonder l'épaisseur de la glace d'un grand lac de montagne et planter une ligne stricte de marquages indiquant le seul couloir sûr.
* **Quête 91 — Traversée Lourde sur le Lac Gelé :** Acheminer des matériaux lourds d'une rive à l'autre en respectant strictement le couloir balisé et les distances de sécurité.
* **Quête 92 — Sortie de la Foreuse Lourde devant le Tunnel :** Débarquer l'engin d'excavation devant l'entrée d'un tunnel routier condamné par un mur de glace.
* **Quête 93 — Percement du Mur de Glace du Tunnel :** Fracturer et percer l'épaisse paroi de glace obstruant la galerie.
* **Quête 94 — Déblaiement et Éclairage du Tunnel :** Dégager les blocs de glace à l'intérieur du tunnel et installer des balises lumineuses tout le long de la galerie.
* **Quête 95 — La Descente Verglacée des Lacets :** Sabler et sécuriser quatre lacets en glace vive descendant vers la vallée des marais côtiers.
* **Quête 96 — Sortie du Transporteur Cryogénique :** Préparer le véhicule isotherme en mode travail à la Station Cryogénique de Val-Givre.
* **Quête 97 — Chargement et Arrimement des Cuves Cryogéniques :** Charger à la grue deux cuves cryogéniques monumentales et verrouiller leur arrimage.
* **Quête 98 — Transport Cryogénique Croisé (Neige $\rightarrow$ Boue) :** Acheminer les deux cuves depuis le plateau enneigé jusqu'à la ville basse en traversant la vallée boueuse sans quitter les axes balisés.
* **Quête 99 — Livraison Cryogénique au Dépôt Central :** Décharger et raccorder les cuves cryogéniques à la station de refroidissement de la vallée.
* **Quête 100 — Ravitaillement Croisé des Postes Avancés :** Effectuer une tournée complète de livraison de carburant reliant les bourbiers de Brûle-Pipe aux relais enneigés de Val-Givre.
* **Quête 101 — Pose de Pierres sur la Piste de Dégel :** Stabiliser la piste de descente sud où la fonte des neiges crée des ornières de boue profonde.
* **Quête 102 — Marquage du Bas de Descente :** Installer des panneaux d'alerte virages et des balises réfléchissantes à la sortie des gorges gelées.
* **Quête 103 — Récupération d'un Engin Immobilisé en Vallée :** Remorquer un véhicule à sec de carburant jusqu'au relais le plus proche et le ravitailler.
* **Quête 104 — Rembarquement des Engins d'Altitude :** Remonter les véhicules spécialisés hiver sur le Camion-Mère et verrouiller les cales.
* **Quête 105 — Passage en Mode Route vers le Littoral :** Repasser le Camion-Mère en mode route et engager la liaison vers les marais côtiers.

### Acte V : Les Marais Côtiers, L'Archipel & La Ville Submergée (Quêtes 106 à 128)

* **Quête 106 — La Route Côtière Dévastée :** Rejoindre le littoral par une route fissurée par les marées et recouverte de bancs de boue salée.
* **Quête 107 — Pose de Pierres dans la Vasière d'Accès :** Déposer des pierres de calage pour stabiliser l'approche vers le quai côtier de Cote-Fange.
* **Quête 108 — Mise à l'Eau de la Flottille Complète :** Déployer les trois bateaux depuis le Camion-Mère dans la baie abritée de Cote-Fange.
* **Quête 109 — Marquage des Hauts-Fonds et Chenaux :** Naviguer avec les embarcations pour poser des bouées et balises de navigation à travers les rues submergées de Cote-Fange.
* **Quête 110 — Exploration de la Ville Submergée (Cote-Fange) :** Circuler sur l'eau entre les immeubles éventrés et les ponts effondrés pour cartographier les points d'accostage praticables.
* **Quête 111 — Le Grand Bourbier de l'Estuaire :** Tracer et remblayer une chaussée d'approche à travers les vasières côtières jusqu'au terminal maritime.
* **Quête 112 — Embarquement Amphibie de Véhicules :** Faire monter deux véhicules terrestres sur le pont des embarcations en abaissant les rampes avant.
* **Quête 113 — Transbordement Amphibie Multi-Charges :** Traverser la baie agitée avec les engins embarqués et débarquer sur la presqu'île est.
* **Quête 114 — Ouverture de la Clairière Côtière :** Dégager une grande clairière littorale abritée du vent pour y établir la base avancée de l'archipel.
* **Quête 115 — Marquage du Réseau de Pistes de la Presqu'Île :** Baliser les pistes sablonneuses et boueuses reliant les trois avant-postes de la presqu'île.
* **Quête 116 — Remorquage des Barges Échouées :** Dégager au treuil maritime les passes encombrées d'épaves pour ouvrir une route directe vers le complexe portuaire.
* **Quête 117 — Pose de Pierres de Fondation en Mer Peu Profonde :** Déverser les premières cargaisons de grosses roches dans le bras de mer séparant les deux îles principales.
* **Quête 118 — Construction de la Jetée Inter-Îles :** Poursuivre l'apport massif de pierres et de gravier pour élever une chaussée carrossable au-dessus des marées.
* **Quête 119 — Pose de Marquages Routiers sur la Jetée :** Sécuriser les bordures de la nouvelle jetée face aux vagues et au brouillard marin.
* **Quête 120 — Le Pont Levant du Détroit :** Acheminer des transformateurs et des câbles lourds pour remettre en marche le grand pont levant reliant l'archipel au continent.
* **Quête 121 — Traversée du Convoi sur le Pont Levant :** Faire franchir le détroit à l'ensemble des charges accumulées depuis le début de la campagne.
* **Quête 122 — La Route des Salines Boueuses :** Affronter une plaine côtière détrempée aux ornières profondes menant vers le canyon final.
* **Quête 123 — Pose de Pierres dans les Salines :** Empierrer les passages les plus mous des salines pour éviter l'enlisement du Camion-Mère.
* **Quête 124 — Marquage du Corridor de Secours :** Installer une signalisation complète tous les cent mètres sur l'axe principal reliant les villes de la région.
* **Quête 125 — Grande Tournée de Ravitaillement Inter-Villes (Neige, Boue & Eau) :** Collecter les dernières réserves de carburant, de pierres, de sable et d'équipements entre Tourbe-Ouest, Port-Écluse, Brûle-Pipe, Val-Givre et Cote-Fange.
* **Quête 126 — Dégagement de l'Éboulis du Canyon :** Détruire mécaniquement la paroi rocheuse effondrée condamnant l'accès à la dernière vallée.
* **Quête 127 — Récupération des Bateaux sur le Camion-Mère :** Haler les embarcations hors de l'eau et les verrouiller sur leurs berceaux avant l'entrée dans le canyon sec.
* **Quête 128 — Rassemblement dans la Clairière du Canyon :** Réunir tout le convoi et le matériel dans l'ultime clairière avant le chantier du Grand Pont Final.

### Acte VI : Le Chantier du Grand Pont, L'Ultime Route & La Barrière de Fin (Quêtes 129 à 150)

* **Quête 129 — Passage en Mode Chantier dans la Clairière du Canyon :** Stationner le Camion-Mère, déployer les stabilisateurs et sortir l'ensemble des engins de génie civil.
* **Quête 130 — Marquage de la Zone de Chantier :** Délimiter les zones de dépôt, les voies de circulation et les bords du gouffre avec des balises haute visibilité.
* **Quête 131 — Terrassement de la Rampe Ouest :** Niveler la piste d'approche boueuse menant à la culée ouest du Grand Pont.
* **Quête 132 — Pose des Pierres d'Ancrage de la Culée :** Disposer de gros blocs rocheux à la base de la culée ouest pour retenir le remblai.
* **Quête 133 — Remblaiement Massif (Rotation 1) :** Extraire et acheminer les premiers chargements de roches concassées depuis la carrière vers la culée ouest.
* **Quête 134 — Remblaiement Massif (Rotation 2) :** Poursuivre l'apport de gravier et de dalles pour stabiliser l'assise de la rampe sur la boue profonde.
* **Quête 135 — Compactage de la Chaussée d'Approche :** Tasser et lisser les couches de remblai afin d'obtenir une rampe capable de supporter des charges extrêmes.
* **Quête 136 — Transport des Poutrelles Maîtresses :** Acheminer depuis les entrepôts urbains les longues poutrelles d'acier nécessaires à la travée principale.
* **Quête 137 — Pose des Poutrelles et Tabliers :** Positionner avec précision les structures métalliques au-dessus du gouffre à la grue lourde.
* **Quête 138 — Livraison des Plaques de Roulement :** Transporter les dalles de chaussée lourdes sur la route inter-villes jusqu'au chantier du pont.
* **Quête 139 — Assemblage du Tablier du Grand Pont :** Installer et fixer les plaques de roulement pour rendre le pont entièrement carrossable.
* **Quête 140 — Marquage et Balisage du Grand Pont :** Poser les balises latérales et les repères d'alignement sur toute la longueur de l'ouvrage.
* **Quête 141 — Rembarquement et Mise en Mode Route du Convoi :** Replier les engins de chantier sur le Camion-Mère et basculer en mode route pour la traversée.
* **Quête 142 — Test de Charge et Franchissement :** Traverser le Grand Pont avec le convoi complet pour rejoindre la rive terminale.
* **Quête 143 — La Dernière Piste de Boue et de Neige Fondue :** Franchir un ultime secteur mixte de boue collante et de plaques de glace sur le plateau terminal.
* **Quête 144 — Pose de Pierres sur le Plateau Terminal :** Combler une dernière tranchée boueuse devant l'esplanade du Poste Terminal.
* **Quête 145 — Approche du Poste Terminal :** Dégager les dernières barricades en béton fissuré et épaves bloquant l'avenue menant à la Barrière de Fin.
* **Quête 146 — Marquage de l'Esplanade Finale :** Baliser la zone de manœuvre devant les portes monumentales du Poste Terminal.
* **Quête 147 — Acheminement du Groupe Électrogène Industriel :** Transporter le grand groupe électrogène V12 depuis la sous-station jusqu'au socle d'alimentation de la barrière.
* **Quête 148 — Ravitaillement Complet du Groupe Électrogène :** Transférer le carburant nécessaire pour lancer les vérins géants de la Barrière de Fin.
* **Quête 149 — Ouverture de la Barrière de Fin :** Alimenter le poste de commande, relever la herse monumentale et sécuriser le passage.
* **Quête 150 — Traversée Finale et Jonction :** Faire franchir la Barrière de Fin à l'ensemble du convoi à travers la dernière route balisée pour clore la campagne.