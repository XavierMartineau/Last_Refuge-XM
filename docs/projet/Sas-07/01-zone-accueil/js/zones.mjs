// Zones de la salle Sas-07. Les modèles partagent les mêmes coordonnées et sont
// produits par outils/optimisation-glb/separer-zones.mjs.
// octets : taille du modèle, pour la barre de progression.
// depart : arrivée au début d'une partie · vers / arrivee : zone derrière la porte
// de passage, et repère où le joueur y apparaît.
export const ZONES = {
  accueil: {
    glb: "modeles/z17_accueil.glb?v=20261228c", octets: 4490932,
    depart: "Spawn_Lobby", vers: "bunker", arrivee: "Spawn_Depuis_Lobby",
  },
  bunker: {
    glb: "../02-zone-bunker/modeles/z17_bunker.glb?v=20261228c", octets: 4911884,
    depart: "Spawn_Depuis_Lobby", vers: "accueil", arrivee: "Spawn_Retour_Bunker",
  },
};
// Zone 02 : le Hall principal Z-17 (grand bunker, cellules, armurerie, infirmerie,
// TRANS-COM, silo). On y descend par l'ascenseur, derrière la porte « Niveau suivant ».
// echelle : ce modèle est déjà agrandi 2 fois par rapport aux deux autres.
export const HALL = {
  glb: "../02-zone-bunker/modeles/z17_hall.glb?v=20261231a", octets: 18138712,
  echelle: 0.5, depart: "Spawn_Depuis_Niveau_Precedent",
};
export const PORTE_PASSAGE = "Porte_Auto_Bunker";

// Les sauvegardes d'avant la séparation n'indiquent pas la zone : leur position
// suffit, le bunker étant derrière la porte (vers -Z) ou sous la surface.
export function zoneDeSauvegarde(etat, zPorte) {
  if (etat.zone === "hall") return "hall";
  if (Object.hasOwn(ZONES, etat.zone ?? "")) return etat.zone;
  const echelle = etat.echelle || 1;
  return etat.position[2] / echelle < zPorte || etat.position[1] / echelle < -1 ? "bunker" : "accueil";
}
