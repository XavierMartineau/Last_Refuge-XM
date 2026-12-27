/* LAST REFUGE · XM — Décor des écrans-titres : particules du monde affiché
   (attribut data-theme de l'écran) : cendres dehors, neige, poussière, pluie
   ou roche. Actif seulement avec les animations « Fluides » ; en pause si
   l'onglet est masqué ou si une fenêtre recouvre le menu. 30 images/s. */
(() => {
  const root = document.documentElement;
  const calque = document.querySelector(".title-screen__feed");
  if (!calque) return;
  const toile = document.createElement("canvas");
  toile.className = "title-screen__poussiere";
  calque.append(toile);
  const ctx = toile.getContext("2d");
  if (!ctx) return;

  const INTERVALLE = 1000 / 30;
  // nombre, chute et dérive en px/s, longueur de la traînée, taille, opacité
  const THEMES = {
    dehors: { nombre: 80, chute: 22, derive: -30, trait: 0, taille: 1.6, alpha: 0.55, partout: true },
    glaces: { nombre: 130, chute: 70, derive: -46, trait: 0, taille: 1.9, alpha: 0.6, partout: true },
    penitencier: { nombre: 40, chute: 7, derive: 0, trait: 0, taille: 1.3, alpha: 0.35, partout: false },
    boue: { nombre: 110, chute: 900, derive: -110, trait: 16, taille: 0.8, alpha: 0.2, partout: true },
    mines: { nombre: 70, chute: 20, derive: 8, trait: 0, taille: 1.5, alpha: 0.4, partout: false }
  };
  const ecran = calque.closest(".title-screen");
  let theme = THEMES.penitencier;
  let largeur = 0, hauteur = 0, grains = [], image = 0, dernier = 0;

  const actif = () => (root.dataset.motion || "full") === "full" && !document.hidden &&
    !document.body.classList.contains("hub-modal-open");

  function dimensionner() {
    largeur = toile.width = calque.clientWidth;
    hauteur = toile.height = calque.clientHeight;
    theme = THEMES[ecran && ecran.dataset.theme] || THEMES.penitencier;
    grains = Array.from({ length: Math.round(theme.nombre * Math.min(1, largeur / 1600)) }, () => {
      const proche = 0.35 + Math.random() * 0.65;
      return {
        x: Math.random() * largeur, y: Math.random() * hauteur, proche,
        r: Math.max(0.4, theme.taille * proche), phase: Math.random() * 6.28
      };
    });
  }

  function dessiner(temps) {
    image = requestAnimationFrame(dessiner);
    if (temps - dernier < INTERVALLE - 2) return;
    const dt = Math.min(0.1, (temps - dernier) / 1000);
    dernier = temps;
    ctx.clearRect(0, 0, largeur, hauteur);
    ctx.fillStyle = ctx.strokeStyle = "#e6e1d6";
    for (const g of grains) {
      g.y += theme.chute * g.proche * dt;
      g.x += (theme.derive * g.proche + Math.sin(temps / 2200 + g.phase) * 7) * dt;
      if (g.y > hauteur + 20) { g.y = -20; g.x = Math.random() * largeur * 1.15; }
      if (g.x < -20) g.x = largeur + 10;
      // la poussière ne se voit que dans l'axe de la lampe
      const lumiere = Math.max(0, 1 - Math.abs(g.x / largeur - 0.5) * (theme.partout ? 1.5 : 2.8));
      ctx.globalAlpha = theme.alpha * g.proche * lumiere;
      ctx.beginPath();
      if (theme.trait) {
        const k = theme.trait * g.proche;
        ctx.lineWidth = g.r;
        ctx.moveTo(g.x, g.y);
        ctx.lineTo(g.x - k * theme.derive / theme.chute, g.y - k);
        ctx.stroke();
      } else {
        ctx.arc(g.x, g.y, g.r, 0, 6.283);
        ctx.fill();
      }
    }
  }

  function actualiser() {
    cancelAnimationFrame(image);
    if (actif()) {
      dernier = performance.now();
      image = requestAnimationFrame(dessiner);
    } else ctx.clearRect(0, 0, largeur, hauteur);
  }

  window.addEventListener("resize", dimensionner);
  document.addEventListener("visibilitychange", actualiser);
  const observateur = new MutationObserver(actualiser);
  observateur.observe(root, { attributes: true, attributeFilter: ["data-motion"] });
  observateur.observe(document.body, { attributes: true, attributeFilter: ["class"] });
  if (ecran) new MutationObserver(dimensionner).observe(ecran, { attributes: true, attributeFilter: ["data-theme"] });
  dimensionner();
  actualiser();
})();
