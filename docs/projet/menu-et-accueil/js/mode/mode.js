(() => {
  const motionQuery = window.matchMedia("(prefers-reduced-motion: reduce)");
  function applyPreferences() {
    const preferences = window.afterlockPreferences.load();
    document.documentElement.dataset.motion = motionQuery.matches ? "off" : preferences.motion;
    document.documentElement.dataset.contrast = preferences.contrast ? "high" : "standard";
  }
  motionQuery.addEventListener("change", applyPreferences);
  applyPreferences();

  // L'image de fond suit le plan survolé ou sélectionné (coupure brève entre deux caméras).
  const ecran = document.querySelector(".mode-screen");
  const fond = document.querySelector("[data-mode-feed]");
  const etiquette = document.querySelector("[data-mode-label]");
  const t = (texte) => (window.LastRefugeLangue ? window.LastRefugeLangue.t(texte) : texte);
  let changement = 0;
  function montrer(choix) {
    if (!fond || !choix.dataset.feed || fond.getAttribute("src") === choix.dataset.feed) return;
    clearTimeout(changement);
    const appliquer = () => {
      fond.src = choix.dataset.feed;
      if (etiquette) etiquette.textContent = t(choix.dataset.label || "");
      ecran.classList.remove("is-switching");
    };
    if (document.documentElement.dataset.motion === "full") {
      ecran.classList.add("is-switching");
      changement = setTimeout(appliquer, 180);
    } else appliquer();
  }
  document.querySelectorAll(".mode-menu__item").forEach((choix) => {
    const image = new Image();
    image.src = choix.dataset.feed;
    choix.addEventListener("mouseenter", () => montrer(choix));
    choix.addEventListener("focus", () => montrer(choix));
    // Le mode verrouillé reste visible mais ne mène nulle part.
    if (choix.classList.contains("is-locked")) choix.addEventListener("click", (e) => e.preventDefault());
  });
})();
