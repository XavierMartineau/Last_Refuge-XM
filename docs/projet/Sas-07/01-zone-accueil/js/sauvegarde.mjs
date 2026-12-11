const PREFIXE = "lastrefuge.sas07.zone01.";

function cle(nom) {
  const normalise = nom.trim().normalize("NFKC").toLowerCase();
  if (!normalise || normalise.length > 32) throw new Error("Saisissez un nom d'utilisateur de 1 à 32 caractères.");
  return PREFIXE + encodeURIComponent(normalise);
}

function valide(etat) {
  return etat && etat.version === 1 &&
    Array.isArray(etat.position) && etat.position.length === 3 && etat.position.every(Number.isFinite) &&
    Number.isFinite(etat.yaw) && Number.isFinite(etat.pitch) &&
    typeof etat.terminee === "boolean" && typeof etat.dansZone === "boolean" &&
    Array.isArray(etat.portes) && etat.portes.every((p) =>
      p && typeof p.nom === "string" && typeof p.ouverte === "boolean");
}

export function creerSauvegardes(stockage) {
  return {
    lire(nom) {
      const texte = stockage.getItem(cle(nom));
      if (texte === null) return null;
      const etat = JSON.parse(texte);
      if (!valide(etat)) throw new Error("La sauvegarde est invalide.");
      return etat;
    },
    enregistrer(nom, etat) {
      if (!valide(etat)) throw new Error("Impossible d'enregistrer un état invalide.");
      stockage.setItem(cle(nom), JSON.stringify(etat));
    },
    supprimer(nom) {
      stockage.removeItem(cle(nom));
    }
  };
}
