// echelle : facteur appliqué au monde (1 = modèle d’origine, personnage de 1,75 m).
export function creerSuiviDecontamination(porteVersBunker, porteVersLobby, echelle = 1) {
  // L'axe est orienté de la porte côté bunker vers celle côté lobby.
  const dx = porteVersLobby.x - porteVersBunker.x;
  const dz = porteVersLobby.z - porteVersBunker.z;
  const longueur = Math.hypot(dx, dz);
  if (!longueur) throw new Error('Les portes de décontamination sont confondues.');
  const axeX = dx / longueur, axeZ = dz / longueur;
  let dansZone = false, terminee = false;

  return {
    reinitialiserPassage() { dansZone = false; },
    etat() { return { dansZone, terminee }; },
    restaurer(etat) {
      dansZone = etat.dansZone;
      terminee = etat.terminee;
    },
    avancer(position) {
      if (terminee) return false;
      // Projeter la position sur cet axe permet de fonctionner même si le bunker tourne.
      const x = position.x - porteVersBunker.x, z = position.z - porteVersBunker.z;
      const distance = x * axeX + z * axeZ;
      const lateral = Math.abs(x * axeZ - z * axeX);
      const dansCouloir = lateral <= Math.min(porteVersBunker.width, porteVersLobby.width) / 2 + 0.25 * echelle
        && Math.abs(position.y - porteVersBunker.floorY) < 1.5 * echelle;
      // Il faut d'abord entrer dans le sas, puis dépasser la porte côté bunker.
      if (dansCouloir && distance > 0.15 * echelle && distance < longueur - 0.15 * echelle) dansZone = true;
      if (dansZone && dansCouloir && distance < -0.3 * echelle) {
        terminee = true;
        return true;
      }
      // Une sortie vers le lobby ou hors du couloir annule le passage en cours.
      if (!dansCouloir || distance > longueur + 0.3 * echelle) dansZone = false;
      return false;
    }
  };
}
