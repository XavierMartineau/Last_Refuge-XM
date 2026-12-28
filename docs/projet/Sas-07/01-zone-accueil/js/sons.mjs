export function creerSons(lireReglages) {
  const base = new URL("../../../assets/audio/", location.href);
  const fichiers = {
    step: "sound-effects/mechanics/step.wav",
    door: "sound-effects/mechanics/door.wav",
    // Souffle de 2 s : en boucle, il s'entend comme une respiration.
    souffle: "ambient/wind.wav",
  };
  const sons = new Map();
  let enCourse = false;
  function obtenir(nom) {
    if (!sons.has(nom)) {
      const son = new Audio(new URL(fichiers[nom], base));
      son.addEventListener("error", () => console.error("Son indisponible :", fichiers[nom]));
      sons.set(nom, son);
    }
    return sons.get(nom);
  }
  function volume(son) {
    const r = lireReglages();
    son.volume = Math.max(0, Math.min(1, r.master / 100 * r.sfx / 100));
  }
  function jouer(nom) {
    const son = obtenir(nom);
    volume(son);
    son.currentTime = 0;
    son.play().catch((error) => console.warn("Lecture sonore impossible :", error));
  }
  return {
    jouer,
    // Souffle du joueur : seulement pendant la course, arrêté dès qu'elle cesse.
    courir(actif) {
      if (actif === enCourse) return;
      enCourse = actif;
      const son = obtenir("souffle");
      if (!actif) return son.pause();
      son.loop = true;
      son.currentTime = 0;
      volume(son);
      son.play().catch((error) => {
        if (error.name !== "AbortError") console.warn("Souffle impossible :", error);
      });
    },
    suspendre() { this.courir(false); },
    actualiser() { sons.forEach(volume); }
  };
}
