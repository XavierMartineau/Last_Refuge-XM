/* LAST REFUGE · XM — Mur de vidéosurveillance du poste de garde.
   Pilote les blocs [data-cctv] : horodatage en direct, rotation des caméras,
   sélection manuelle (souris, clavier, manette via les boutons) et coupure
   d'image entre deux flux. Les caméras sont décrites dans le HTML par les
   boutons [data-cctv-cam] (data-src, data-label, data-alt), ce qui permet de
   les modifier sans toucher à ce script.
   Mouvement réduit ou désactivé : pas de rotation automatique ni de parasites.
   Onglet masqué : l'horloge et la rotation s'arrêtent. */
(() => {
  const ROTATION_MS = 8000;
  const COUPURE_MS = 220;
  const t = (texte) => (window.LastRefugeLangue ? window.LastRefugeLangue.t(texte) : texte);
  const deux = (n) => String(n).padStart(2, "0");
  const horodatage = (d) =>
    `${deux(d.getDate())}-${deux(d.getMonth() + 1)}-${d.getFullYear()} ${deux(d.getHours())}:${deux(d.getMinutes())}:${deux(d.getSeconds())}`;
  const mouvementActif = () => (document.documentElement.dataset.motion || "full") === "full";

  function monter(mur) {
    const flux = mur.querySelector("[data-cctv-feed]");
    const etiquette = mur.querySelector("[data-cctv-label]");
    const horloges = mur.querySelectorAll("[data-cctv-clock]");
    const cameras = Array.from(mur.querySelectorAll("[data-cctv-cam]"));
    const rotation = Number(mur.dataset.cctvRotation) || ROTATION_MS;
    let courante = Math.max(0, cameras.findIndex((b) => b.getAttribute("aria-pressed") === "true"));
    let minuterie = 0;
    let horloge = 0;
    let changement = 0;
    const prechargees = new Set();

    const precharger = (i) => {
      const src = cameras[i] && cameras[i].dataset.src;
      if (!src || prechargees.has(src)) return;
      prechargees.add(src);
      const image = new Image();
      image.decoding = "async";
      image.src = src;
    };

    function afficher(i, manuel) {
      if (!cameras.length || !flux) return;
      i = (i + cameras.length) % cameras.length;
      const camera = cameras[i];
      courante = i;
      cameras.forEach((b, k) => b.setAttribute("aria-pressed", k === i ? "true" : "false"));
      const appliquer = async () => {
        const suivante = new Image();
        suivante.src = camera.dataset.src;
        try { await suivante.decode(); } catch (erreur) {
          console.warn("Image de caméra indisponible :", camera.dataset.src);
          if (courante === i) mur.classList.remove("is-switching");
          return;
        }
        if (courante !== i) return; // une autre caméra a été demandée entre-temps
        flux.src = camera.dataset.src;
        if (camera.dataset.theme) mur.dataset.theme = camera.dataset.theme;
        flux.alt = t(camera.dataset.alt || "");
        if (etiquette) etiquette.textContent = t(camera.dataset.label || "");
        mur.classList.remove("is-switching");
      };
      clearTimeout(changement);
      if (mouvementActif()) {
        mur.classList.add("is-switching");
        changement = setTimeout(appliquer, COUPURE_MS);
      } else appliquer();
      precharger(i + 1 < cameras.length ? i + 1 : 0);
      if (manuel) planifier();
    }

    function planifier() {
      clearTimeout(minuterie);
      if (document.hidden || !mouvementActif() || cameras.length < 2) return;
      minuterie = setTimeout(() => {
        afficher(courante + 1, false);
        planifier();
      }, rotation);
    }

    function tic() {
      const texte = horodatage(new Date());
      horloges.forEach((h) => { h.textContent = texte; });
    }

    function demarrer() {
      tic();
      clearInterval(horloge);
      horloge = setInterval(tic, 1000);
      planifier();
    }

    function arreter() {
      clearInterval(horloge);
      clearTimeout(minuterie);
    }

    cameras.forEach((bouton, i) => bouton.addEventListener("click", () => afficher(i, true)));
    mur.addEventListener("keydown", (e) => {
      if (!e.target.matches("[data-cctv-cam]")) return;
      const pas = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key];
      if (!pas) return;
      e.preventDefault();
      const suivant = (cameras.indexOf(e.target) + pas + cameras.length) % cameras.length;
      cameras[suivant].focus();
    });
    document.addEventListener("visibilitychange", () => (document.hidden ? arreter() : demarrer()));
    // Les préférences de mouvement peuvent changer depuis les options sans recharger.
    new MutationObserver(planifier).observe(document.documentElement, { attributes: true, attributeFilter: ["data-motion"] });

    precharger(courante + 1);
    demarrer();
  }

  // Les horloges isolées (bandeaux des autres pages) suivent la même heure.
  function horlogesSeules() {
    const liste = Array.from(document.querySelectorAll("[data-cctv-clock]")).filter((h) => !h.closest("[data-cctv]"));
    if (!liste.length) return;
    const tic = () => { const texte = horodatage(new Date()); liste.forEach((h) => { h.textContent = texte; }); };
    tic();
    setInterval(() => { if (!document.hidden) tic(); }, 1000);
  }

  const lancer = () => {
    document.querySelectorAll("[data-cctv]").forEach(monter);
    horlogesSeules();
  };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", lancer);
  else lancer();
})();
