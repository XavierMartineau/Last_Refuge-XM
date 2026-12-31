// Écran de chargement, avec une présentation par zone (voir css/chargement.css).
const PRESENTATIONS = {
  accueil: {
    repere: "Zone 01 · Surface",
    titre: "Gate 4",
    texte: "Dehors, c’est la fin du monde. Derrière ce porte-coffre, il reste un refuge.",
    conseils: [
      "Visez le volant du porte-coffre et cliquez pour l’ouvrir.",
      "La barrière de la Gate 4 se lève d’un clic.",
      "Votre progression est sauvegardée automatiquement.",
    ],
  },
  bunker: {
    repere: "Zone 02 · Sous-sol",
    titre: "Bunker Z-17",
    texte: "La porte se referme derrière vous. L’escalier s’enfonce sous la roche.",
    conseils: [
      "Traversez la décontamination pour déverrouiller la sortie.",
      "Les portes automatiques s’ouvrent à votre approche.",
      "La sortie est au bout du grand couloir, près du portique scanner.",
    ],
  },
  hall: {
    repere: "Zone 02 · Complexe Z-17",
    titre: "Hall principal",
    texte: "Quatre-vingt-dix mètres sous la roche. Les cellules sont vides, et le courant est coupé presque partout.",
    conseils: [
      "Au départ, seuls les cellules et le local électrique sont ouverts.",
      "Chaque boîtier électrique débarre une nouvelle partie du complexe.",
      "Les codes sont écrits quelque part : lisez les notes.",
    ],
  },
};
// Profondeur de la salle mère sous la surface, dans le modèle.
const PROFONDEUR = 45;

export function creerEcranChargement(racine = document.getElementById("load")) {
  const $ = (nom) => racine.querySelector(`[data-load="${nom}"]`);
  const barre = $("barre"), reessayer = $("reessayer");
  let passages = 0, relance = null;
  reessayer.addEventListener("click", () => relance?.());

  function etape(message, pourcent) {
    const valeur = Math.round(pourcent);
    if ($("etape").textContent !== message) $("etape").textContent = message;
    $("pourcent").textContent = `${valeur} %`;
    barre.value = valeur;
    racine.style.setProperty("--avance", valeur / 100);
    const depart = racine.dataset.zone === "hall" ? PROFONDEUR : 0;
    $("profondeur").textContent = `−${Math.round(depart + (valeur / 100) * PROFONDEUR)} m`;
  }
  return {
    etape,
    ouvrir(zone) {
      const p = PRESENTATIONS[zone];
      racine.dataset.zone = zone;
      racine.classList.remove("is-erreur");
      reessayer.hidden = true;
      for (const nom of ["repere", "titre", "texte"]) $(nom).textContent = p[nom];
      $("conseil").textContent = p.conseils[passages++ % p.conseils.length];
      etape("Chargement du monde…", 0);
      racine.hidden = false;
    },
    fermer() {
      racine.hidden = true;
    },
    echec(action) {
      relance = action;
      racine.classList.add("is-erreur");
      $("etape").textContent = "Chargement impossible. Vérifiez votre connexion.";
      reessayer.hidden = false;
      if (document.pointerLockElement) document.exitPointerLock();
      reessayer.focus();
    },
  };
}
