export function creerSuiviDecontamination(porteVersBunker, porteVersLobby) {
  const dx = porteVersLobby.x - porteVersBunker.x;
  const dz = porteVersLobby.z - porteVersBunker.z;
  const longueur = Math.hypot(dx, dz);
  if (!longueur) throw new Error('Les portes de décontamination sont confondues.');
  const axeX = dx / longueur, axeZ = dz / longueur;
  let dansZone = false, terminee = false;

  return {
    reinitialiserPassage() { dansZone = false; },
    avancer(position) {
      if (terminee) return false;
      const x = position.x - porteVersBunker.x, z = position.z - porteVersBunker.z;
      const distance = x * axeX + z * axeZ;
      const lateral = Math.abs(x * axeZ - z * axeX);
      const dansCouloir = lateral <= Math.min(porteVersBunker.width, porteVersLobby.width) / 2 + 0.25
        && Math.abs(position.y - porteVersBunker.floorY) < 1.5;
      if (dansCouloir && distance > 0.15 && distance < longueur - 0.15) dansZone = true;
      if (dansZone && dansCouloir && distance < -0.3) {
        terminee = true;
        return true;
      }
      if (!dansCouloir || distance > longueur + 0.3) dansZone = false;
      return false;
    }
  };
}
