# MEGA FICHIER DE RÉFÉRENCES — ROUTE POST-APOCALYPTIQUE « FIN DU MONDE » (V7.4 — FLOTTE COMPLÈTE 8 VÉHICULES, COL GLACIAL & CAMPAGNE 60 QUÊTES)

## 0. Règles non négociables (Garde-fous de conception)

* **Zéro escalade de buildings à pied :** Les immeubles éventrés, tours de distillation, pylônes et ruines industrielles sont du décor / cadrage / repère de silhouette, jamais un terrain de parkour pédestre.

* **Tous les véhicules fournis :** L'intégralité des véhicules de la flotte lourde (les 8 engins de la flotte complète ainsi que le transporteur géant à soute extensible en fin de campagne) est entièrement fournie et intégrée de base dans le jeu (modèles 3D, physiques, intérieurs et animations inclus, sans aucun véhicule à importer séparément ni contenu manquant).

* **Indestructibilité absolue des véhicules (Zéro explosion / Zéro respawn) :** Il n'existe **aucune mécanique de destruction sur les véhicules** (pas de barre de vie fatale, pas d'explosion, pas d'incendie mortel de cabine, pas d'état « véhicule détruit », pas de bouton/waypoint de récupération ou téléportation d'urgence). Si un véhicule est enlisé jusqu'au châssis, bloqué dans une congère, à sec de carburant ou en panne mécanique (hydrolock, casse de suspension/boîte), il reste physiquement immobilisé sur place et doit être **dépanné, remorqué au treuil, poussé au bulldozer, ravitaillé ou réparé sur place** par un autre engin de la flotte.

* **Destruction physique ciblée des obstacles (Zéro explosion) :** Certains **obstacles naturels ou structurels inertes** (blocs de glace, stalactites/glaçons géants, barricades en béton fissuré, murs de neige durcie, caillebotis rouillés, poutres en bois pourri) sont **physiquement fracturables et destructibles** par impact mécanique, poussée de la lame du bulldozer, fraisage au chasse-neige rotatif, perforation au ripper arrière ou traction au treuil. Cette destruction est purement **mécanique et réaliste** (fissuration, éclatement en morceaux déplaçables, projection d'éclats de glace ou de gravats), **sans jamais aucune explosion ni effet pyrotechnique**.

* **Progression chronologique géographique stricte :**
  * **Départ (Acte I) :** Le jeu commence dans le **Hangar / Garage de départ**. On ouvre les portes, on sort sur la grande route boueuse post-apocalyptique, on passe les premiers barrages et stations-service jusqu'au **premier pipeline effondré** à dégager et réparer.
  * **Milieu de parcours (Actes II & III) :** Les grands marais de tourbe, le réseau d'oléoducs enflammés, les écluses et la **Raffinerie Géante « Horizon Noir »** pour relancer la production de carburant.
  * **Carrière Minière (Acte IV) :** La **Carrière Minière à Ciel Ouvert** (sable, vent, bassins ronds, gravier) où l'on extrait les matériaux de route et le sable de déglaçage.
  * **Col Glacial & Routes Gelées (Acte V) :** Le **Plateau Polaire & Les Gorges Glacées** (neige profonde, routes de glace vive, fracturation de blocs de glace et glaçons tombés, transport de cubes de glace cryogéniques, épandage de sable/saumure sur pentes verglacées).
  * **Fin de parcours (Acte VI) :** Le **Grand Pont Final** à reconstruire au-dessus du dernier gouffre et la **Barrière de Fin** (Poste Terminal).

* **Énoncés de quêtes vs Physique/HUD :** La boîte de vitesses complète (`L-`, `L`, `L+`, `A`, `H`, `R`, `N`) et le blocage de différentiel font pleinement partie de la simulation physique et du HUD, mais **ne doivent jamais être imposés ou dictés** dans les textes descriptifs des quêtes.

* **Continuité narrative stricte :** **60 étapes / 60 quêtes** enchaînées de façon causale (`01 → 60`).

* **Pas de mode debug** dans la spécification finale.

* **Carte & GPS :** Minimap intégrée permanente + carte tactique complète à la pression d'une touche ; aucun waypoint manuel ; aucun switch de véhicule depuis la carte.

---

## 1. Parcours Véhicules & Flotte Lourde Disponible (8 Véhicules Indestructibles + Assets Annexes)

### A. Flotte Historique de Base (4 Engins)

1. **Gros Camion Polyvalent 8x8 (Transport lourd & Dépannage — Véhicule de départ au Hangar) :**
   * **Rôle :** Premier véhicule démarré dans le hangar. Transport de fret industriel (sections de pipelines, vannes, transformateurs, cubes de glace monumentaux, poutrelles de pont).
   * **Équipements :** Plateau lourd avec grue hydraulique articulée (18 t), treuil industriel 30 t, snorkel de toit, chaînes à neige et **1 200 Points de Maintenance (PM)**.

2. **Bulldozer Lourd (Engin chenillé de génie civil & Démolition mécanique) :**
   * **Rôle :** Déblaiement des pipelines, poussée d'épaves/wagons, étouffement de feux, fracturation des blocs de glace et compactage de chaussée.
   * **Équipements :** Lame frontale universelle orientable, ripper arrière brise-glace, chenilles larges et treuil arrière 40 t.

3. **Camion-Citerne Crawler (Porteur chenillé articulé haute flottaison) :**
   * **Rôle :** Logistique carburant mobile et franchissement extrême dans la boue liquide, le sable mou et la neige profonde.
   * **Équipements :** Double châssis articulé sur 4 trains de chenilles, citerne blindée de **12 000 litres** avec pompe bidirectionnelle (600 L/min).

4. **Dumptruck Géant (Tombereau minier 6x6 / 8x8 rigide et articulé) :**
   * **Rôle :** Transporteur haute capacité de matériaux de route (60 t de sable, gravier concassé, roches, dalles) pour combler les brèches et bâtir la chaussée du Pont Final.
   * **Équipements :** Benne hydraulique de **60 tonnes** et empilement physique (stacking).

### B. Nouveaux Véhicules Spécialisés & Transport de Flotte (4 Nouveaux Engins)

5. **Chasse-Neige Rotatif Lourd (`7-chasse-neige`) :**
   * **Rôle :** Ouverture rapide des congères profondes ($2,50\text{ m}$+) et évacuation latérale des murs de neige et éclats de glace sur le Col Glacial (Acte V) sans accumulation devant le châssis.
   * **Équipements :** Châssis 8x8 haute motricité avec turbine de fraisage frontale double vis sans fin, cheminée d'éjection orientable à $270^\circ$ (projection jusqu'à 25 m), moteur auxiliaire dédié à la fraiseuse, pneus cloutés grand froid et phare de recherche haute intensité.

6. **Épandeuse Articulée Haute Adhérence (`7-ependeuse`) :**
   * **Rôle :** Déglaçage actif et sécurisation des lacets verglacés (Acte V) avant le passage des convois lourds.
   * **Équipements :** Châssis 6x6 articulé à pneus cloutés, trémie chauffée de **25 tonnes** (mélange sable de carrière + gravillon + saumure dégivrante), disque d'épandage arrière à largeur réglable ($4\text{ m}$ à $10\text{ m}$) et lame racleuse sous-châssis pour briser la pellicule de verglas miroir.

7. **Camion Support & Dépanneur Rotator (`7-camion-support`) :**
   * **Rôle :** Unité lourde de récupération, relevage et maintenance avancée sur tout terrain.
   * **Équipements :** Châssis 8x8 renforcé avec béquilles stabilisatrices hydrauliques, **flèche grue rotative à $360^\circ$ (Rotator 45 tonnes)**, double treuil synchronisé de 40 tonnes, atelier embarqué complet (**2 500 Points de Maintenance**) et réservoir auxiliaire de 1 500 L.

8. **Porte-Engins Lourd Multi-Essieux (`7-porte-engins-lourd`) :**
   * **Rôle :** Transporteur logistique géant capable d'acheminer **n'importe lequel des véhicules de la flotte** (Bulldozer, Chasse-Neige, Épandeuse, Camion-Citerne Crawler, Dumptruck ou Camion Support) sur les longues liaisons routières entre les secteurs pour économiser du carburant et préserver les chenilles/pneus cloutés.
   * **Équipements :** Tracteur lourd 8x8 couplé à une semi-remorque surbaissée modulaire à 6 essieux directeurs (charge utile **95 tonnes**), rampes hydrauliques larges à faible angle, treuil de hissage de 50 tonnes et cales de verrouillage de châssis.

### C. Rattachement des Assets Annexes

* **Groupe Électrogène Industriel V12 Bi-Turbo sur châssis acier :** Asset central de la **Quête 59** (alimentation électrique des vérins géants de la Barrière de Fin) et décor fonctionnel de la sous-station de la Raffinerie (Quête 29).
* **Transporteur Géant à Soute Extensible (9 essieux / 28 roues, livrée blanc / bleu marine / bande orange) :** Base mobile de commandement et d'évacuation attendant derrière la **Barrière de Fin** (Post-Quête 60 / Convoi Bonus).

---

## 2. Géographie de la Carte Immense & Transitions Climatiques (Ouest → Est/Nord)

1. **Secteur 1 (Acte I) — Le Hangar d'Origine & La Grande Route Effondrée :** Hangar de départ, cour boueuse, station-service périphérique et premier pipeline effondré.
2. **Secteur 2 (Acte II) — Les Marais de Tourbe & Le Réseau d'Oléoducs :** Boue noire profonde, oléoducs enflammés et écluse inondant la chaussée.
3. **Secteur 3 (Acte III) — La Raffinerie Géante « Horizon Noir » :** Colonnes de distillation de 80 m, torchères, terminal ferroviaire et quais de carburant illimité.
4. **Secteur 4 (Acte IV) — La Carrière Minière à Ciel Ouvert :** Bassins ronds de décantation, dunes de sable balayées par un vent violent (visibilité 15 m) et trémies de matériaux (sable, gravier, dalles).
5. **Secteur 5 (Acte V) — Le Col Glacial, Les Routes Verglacées & La Station Cryogénique :** Plateau d'altitude ($+750\text{ m}$), congères profondes (traitées par `7-chasse-neige`), pentes de glace vive (sablées par `7-ependeuse`), éboulements de glaçons/blocs de glace (fracturés par le bulldozer) et transport des cubes de glace cryogéniques.
6. **Secteur 6 (Acte VI) — Le Canyon du Pont Final & La Barrière de Fin :** Construction de la rampe d'accès (300 t de matériaux), franchissement du Pont Final par toute la flotte et ouverture de la Barrière de Fin.

---

## 3. Physique, Mécaniques Chiffrées & Règles d'Ingénierie

### A. Capacités & Consommations de la Flotte (8 Véhicules)

| Véhicule | Réservoir | Conso. moyenne | Capacité utile principale |
| :--- | :--- | :--- | :--- |
| **Gros Camion 8x8** | 800 L | 12–30 L/min | Plateau 25 t + Grue 18 t + 1 200 PM |
| **Bulldozer Lourd** | 950 L | 18–42 L/min | Lame pousseuse + Ripper brise-glace (poussée 55 t) |
| **Camion-Citerne Crawler** | 1 100 L | 15–35 L/min | Citerne fret : **12 000 L** (pompe 600 L/min) |
| **Dumptruck Géant** | 1 400 L | 22–50 L/min | Benne : **60 t** (vrac, sable, gravier, dalles) |
| **Chasse-Neige Rotatif (`7-chasse-neige`)** | 1 000 L | 20–45 L/min | Turbine de fraisage + éjection neige à 25 m |
| **Épandeuse Articulée (`7-ependeuse`)** | 750 L | 14–32 L/min | Trémie chauffée **25 t** (sable/saumure) + lame racloir |
| **Camion Support (`7-camion-support`)** | 900 L | 16–36 L/min | Grue Rotator **45 t** + Double treuil 40 t + **2 500 PM** |
| **Porte-Engins Lourd (`7-porte-engins-lourd`)** | 1 300 L | 24–52 L/min | Plateau surbaissé **95 t** (transport de tout véhicule) |

### B. Physique de la Destruction d'Obstacles (Sans Explosion)

* **Glaçons géants & Stalactites (8 t) :** Éclatement en blocs poussables sous la lame du Bulldozer ou la turbine du Chasse-Neige.
* **Blocs de glace monumentaux / Séracs (25 t) :** Fracturation au ripper arrière du Bulldozer en 3 fragments déplaçables.
* **Congères compactées & Murs de neige durcie (15 t) :** Fraisage et projection latérale par le **Chasse-Neige Rotatif** ou poussée à la lame.
* **Barricades de béton fissuré (20 t) & Palissades bois (4 t) :** Rupture mécanique en gravats/planches inertes sans aucune déflagration.

### C. Règles de Remorquage, Treuil, Chargement Porte-Engins & Réparation

* **Chargement sur `7-porte-engins-lourd` :** Abaissement des rampes hydrauliques sur sol plat ou pente $< 6\%$, montée du véhicule cible (ou hissage au treuil de 50 t si en panne), verrouillage automatique des cales de roues/chenilles.
* **Treuil & Récupération (`7-camion-support`) :** Longueur câble 35 m à 45 m ; déploiement des 4 béquilles stabilisatrices obligatoire avant d'utiliser le Rotator 45 t pour relever un véhicule couché dans un ravin ou une congère.
* **Réparation sur le terrain (PM) :** Moteur noyé = 250 PM ; Boîte = 200 PM ; Suspension/Chenilles = 150 PM ; Pneu = 50 PM ; Hydraulique = 120 PM.

---

## 4. Campagne Narrative Complète — 60 Quêtes Enchaînées (Actes I à VI)

### Acte I : Sortie du Hangar, La Route Boueuse & Le Premier Pipeline (Quêtes 01 à 12)
* **Quêtes 01–04 :** Démarrage du 8x8 au Hangar, ouverture des portes, inspection de la station-service et dégagement au treuil du convoi bloqué du Km 4.
* **Quêtes 05–09 :** Arrivée au Premier Pipeline effondré, réveil du Bulldozer, déblaiement des tuyaux tordus et livraison/pose du tube neuf au 8x8.
* **Quêtes 10–12 :** Déploiement du Camion-Citerne Crawler, premier plein à la station-service et ravitaillement du convoi avant les marais.

### Acte II : Les Marais de Tourbe & Le Réseau d'Oléoducs (Quêtes 13 à 24)
* **Quêtes 13–17 :** Fermeture de la vanne amont de l'oléoduc enflammé, étouffement des flammes à la terre au Bulldozer et livraison des vannes de remplacement.
* **Quêtes 18–24 :** Comblement de la chaussée engloutie avec le Dumptruck Géant (120 t), compactage au Bulldozer, réparation de l'écluse, sauvetage du Dumptruck enlisé et ouverture des grilles de la Raffinerie.

### Acte III : La Raffinerie Géante « Horizon Noir » (Quêtes 25 à 34)
* **Quêtes 25–30 :** Pénétration dans le complexe, pose des soupapes sur le craqueur, déblaiement des wagons-citernes déraillés, remise en marche de la sous-station électrique et plein complet (12 000 L) du Citerne-Crawler.
* **Quêtes 31–34 :** Collecte des caisses de ravitaillement, approvisionnement de l'avant-poste est, franchissement de l'embranchement boue/cendres et dégagement de l'éboulis d'accès à la Carrière Minière.

### Acte IV : La Carrière Minière (Sable, Vent & Bassins Ronds) (Quêtes 35 à 40)
* **Quêtes 35–37 :** Descente dans la carrière, traversée de la piste glissante des Bassins Ronds et ravitaillement dans la tempête de sable (visibilité 15 m).
* **Quêtes 38–40 :** Chargement de sable de déglaçage (60 t) dans le Dumptruck et l'**Épandeuse Articulée**, transport des engins de montagne sur le **Porte-Engins Lourd** jusqu'au pied du Col Glacial.

### Acte V : Le Col Glacial, Déneigement, Glace & Transport Cryogénique (Quêtes 41 à 50)
* **Quête 41 — Fraisage des Congères du Col :** Engager le **Chasse-Neige Rotatif (`7-chasse-neige`)** en tête du convoi pour fraiser et projeter hors de la route les congères de $2,5\text{ m}$ sur 800 mètres.
* **Quête 42 — Fracturation des Glaçons Géants :** Briser au ripper et dégager à la lame du Bulldozer les blocs de glace et stalactites tombés sur l'épingle du glacier.
* **Quête 43 — Sablage de la Première Rampe Verglacée :** Activer l'**Épandeuse Articulée (`7-ependeuse`)** pour répandre un tapis de sable et saumure sur la côte de glace vive ($\mu : 0,08 \rightarrow 0,58$).
* **Quête 44 — Relevage au Rotator dans la Congère Bleue :** Déployer les béquilles du **Camion Support (`7-camion-support`)** et utiliser sa grue rotative 45 t pour remettre sur la route le 8x8 glissé dans le fossé glacé.
* **Quête 45 — Réactivation du Relais Polaire :** Déneiger la cour du Relais Polaire et alimenter sa chaudière (500 L) pour activer l'atelier grand froid et le rechargement des trémies de sable.
* **Quête 46 — Sablage des Lacets du Glacier :** Recharger l'Épandeuse Articulée au dépôt avancé et traiter les trois lacets verglacés menant à la Station Cryogénique.
* **Quêtes 47–48 — Chargement & Transport Cryogénique :** Charger deux **cubes de glace monumentaux** ($14\text{ t}$ chacun) sur le 8x8 à la Station Cryogénique et les acheminer sans choc sur la route sablée.
* **Quêtes 49–50 — Traversée du Tunnel de Glace & Descente vers le Canyon :** Percer le mur de glace obstruant la sortie du tunnel au Bulldozer et acheminer l'ensemble de la flotte (via le Porte-Engins Lourd pour les engins chenillés) jusqu'au Canyon du Pont Final.

### Acte VI : Le Canyon du Pont Final & La Barrière de Fin (Quêtes 51 à 60)
* **Quêtes 51–55 :** Extraction et transport de 300 t de sable, gravier et dalles (5 rotations du Dumptruck Géant) et compactage en 3 passes au Bulldozer pour bâtir la rampe d'accès au Pont Final.
* **Quêtes 56–58 :** Pose des poutrelles et plaques de roulement au 8x8 et au Camion Support, ultime plein de carburant par le Citerne-Crawler et franchissement du Pont Final par toute la flotte.
* **Quêtes 59–60 :** Ravitaillement et démarrage du **Groupe Électrogène V12** au Poste Terminal pour ouvrir la **Barrière de Fin**, passage de l'ensemble du convoi et jonction avec le **Transporteur Géant à Soute Extensible**.