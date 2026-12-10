export function creerSons(lireReglages) {
  const base = new URL("../../../assets/audio/", location.href);
  const fichiers = {
    step: "sound-effects/mechanics/step.wav",
    door: "sound-effects/mechanics/door.wav",
    wind: "ambient/wind.wav",
  };
  const sons = new Map();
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
    demarrer() {
      const son = obtenir("wind");
      son.loop = true;
      volume(son);
      son.play().catch((error) => {
        if (error.name !== "AbortError" || !son.paused) {
          console.warn("Ambiance sonore impossible :", error);
        }
      });
    },
    suspendre() { if (sons.has("wind")) sons.get("wind").pause(); },
    actualiser() { sons.forEach(volume); }
  };
}
