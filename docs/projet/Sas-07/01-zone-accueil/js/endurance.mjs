export function creerEndurance() {
  const duree = 15, delai = 3, recharge = 5;
  const etat = { restant: duree, attente: 0, epuise: false };
  return {
    etat,
    disponible(demande) {
      return demande && !etat.epuise && etat.restant > 0;
    },
    avancer(dt, court, demande) {
      if (court) {
        const consomme = Math.min(etat.restant, dt);
        etat.restant -= consomme;
        etat.attente = delai;
        if (etat.restant <= 1e-8) {
          etat.restant = 0;
          etat.epuise = true;
        }
        dt -= consomme;
      }
      if (!court || dt > 0) {
        if (!demande) etat.epuise = false;
        const tempsRecharge = Math.max(0, dt - etat.attente);
        etat.attente = Math.max(0, etat.attente - dt);
        etat.restant = Math.min(duree, etat.restant + tempsRecharge * duree / recharge);
      }
    }
  };
}
