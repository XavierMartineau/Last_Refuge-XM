/* LAST REFUGE · XM — Décor des écrans-titres : cendres portées par le vent,
   brume et légère parallaxe à la souris. Ajouté par script dans
   .title-screen__feed, donc absent sans JavaScript.
   Actif seulement avec les animations « Fluides » ; en pause si l'onglet est
   masqué ou si une fenêtre recouvre le menu. Limité à 30 images/s. */
(() => {
  const root = document.documentElement;
  const calque = document.querySelector(".title-screen__feed");
  if (!calque) return;

  const brume = document.createElement("span");
  brume.className = "title-screen__fog";
  const toile = document.createElement("canvas");
  toile.className = "title-screen__ash";
  calque.append(brume, toile);
  const ctx = toile.getContext("2d");
  if (!ctx) return;

  const INTERVALLE = 1000 / 30;
  let largeur = 0, hauteur = 0, grains = [], image = 0, dernier = 0;
  let cibleX = 0, cibleY = 0, x = 0, y = 0;

  const actif = () => (root.dataset.motion || "full") === "full" && !document.hidden &&
    !document.body.classList.contains("hub-modal-open");

  function semer(partout) {
    const proche = Math.random();
    return {
      x: Math.random() * largeur * 1.2,
      y: partout ? Math.random() * hauteur : -10,
      r: 0.5 + proche * 1.7,
      vx: -(8 + proche * 26),
      vy: 10 + proche * 26,
      phase: Math.random() * 6.28,
      braise: Math.random() < 0.14,
      a: 0.16 + proche * 0.34
    };
  }

  function dimensionner() {
    largeur = calque.clientWidth;
    hauteur = calque.clientHeight;
    toile.width = largeur;
    toile.height = hauteur;
    const nombre = Math.min(90, Math.round(largeur * hauteur / 18000));
    grains = Array.from({ length: nombre }, () => semer(true));
  }

  function dessiner(temps) {
    image = requestAnimationFrame(dessiner);
    if (temps - dernier < INTERVALLE - 2) return;
    const dt = Math.min(0.1, (temps - dernier) / 1000);
    dernier = temps;
    ctx.clearRect(0, 0, largeur, hauteur);
    for (let i = 0; i < grains.length; i++) {
      const g = grains[i];
      g.x += (g.vx + Math.sin(temps / 1400 + g.phase) * 12) * dt;
      g.y += g.vy * dt;
      if (g.y > hauteur + 10 || g.x < -10) { grains[i] = semer(false); continue; }
      const lueur = g.braise ? 0.55 + 0.45 * Math.sin(temps / 260 + g.phase) : 1;
      ctx.globalAlpha = g.a * lueur;
      ctx.fillStyle = g.braise ? "#ff7a3c" : "#c9cbc4";
      ctx.beginPath();
      ctx.arc(g.x, g.y, g.r, 0, 6.283);
      ctx.fill();
    }
    x += (cibleX - x) * 0.06;
    y += (cibleY - y) * 0.06;
    calque.style.setProperty("--decor-x", `${x.toFixed(2)}px`);
    calque.style.setProperty("--decor-y", `${y.toFixed(2)}px`);
  }

  function actualiser() {
    cancelAnimationFrame(image);
    if (actif()) {
      dernier = performance.now();
      image = requestAnimationFrame(dessiner);
    } else ctx.clearRect(0, 0, largeur, hauteur);
  }

  window.addEventListener("pointermove", (e) => {
    if (e.pointerType !== "mouse") return;
    // 8 px au plus : le zoom de départ (2 %) garde les bords hors champ
    cibleX = (0.5 - e.clientX / innerWidth) * 16;
    cibleY = (0.5 - e.clientY / innerHeight) * 8;
  }, { passive: true });
  window.addEventListener("resize", dimensionner);
  document.addEventListener("visibilitychange", actualiser);
  const observateur = new MutationObserver(actualiser);
  observateur.observe(root, { attributes: true, attributeFilter: ["data-motion"] });
  observateur.observe(document.body, { attributes: true, attributeFilter: ["class"] });
  dimensionner();
  actualiser();
})();
