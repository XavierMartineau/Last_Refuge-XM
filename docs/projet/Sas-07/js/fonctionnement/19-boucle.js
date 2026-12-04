/* LAST REFUGE · XM — Escape room « Sas 07 » · Boucle d’animation et finitions de la scène.
   Fichier chargé dans l’ordre par escape-room.js : il partage la portée globale des autres fichiers. */
'use strict';
/* ════════════════════════════════════════════════════════════════
   12. BOUCLE D’ANIMATION
   ════════════════════════════════════════════════════════════════ */
const clock = new THREE.Clock();
const fpsToggle = document.getElementById('fps-toggle'),
  fpsValue = document.getElementById('fps-value');
let fpsFrames = 0, fpsElapsed = 0, fpsSkip = true, staminaSkip = true;
fpsToggle.addEventListener('click', () => {
  const enabled = fpsToggle.getAttribute('aria-pressed') !== 'true';
  fpsToggle.setAttribute('aria-pressed', String(enabled));
  fpsValue.hidden = !enabled;
  fpsValue.textContent = '-- FPS';
  fpsFrames = 0;
  fpsElapsed = 0;
  fpsSkip = true;
});
document.addEventListener('visibilitychange', () => {
  fpsFrames = 0;
  fpsElapsed = 0;
  fpsSkip = true;
  staminaSkip = true;
  performanceTestPause();
});
function updateFps(delta) {
  if (fpsValue.hidden || document.hidden) {
    fpsFrames = 0;
    fpsElapsed = 0;
    return;
  }
  if (fpsSkip) {
    fpsSkip = false;
    return;
  }
  fpsFrames++;
  fpsElapsed += delta;
  if (fpsElapsed >= 1) {
    const fps = Math.round(fpsFrames / fpsElapsed);
    const t = window.LastRefugeLangue ? window.LastRefugeLangue.t : (text) => text;
    fpsValue.textContent = fps + ' FPS · ' + t(fps < 30 ? 'FAIBLE' : fps < 50 ? 'MOYEN' : 'FLUIDE');
    fpsFrames = 0;
    fpsElapsed = 0;
  }
}
const loopMenu = document.getElementById('menu'),
  loopBack = document.getElementById('back');
function loop() {
  requestAnimationFrame(loop);
  const delta = clock.getDelta();
  // menu ouvert ou onglet caché : rien à dessiner, le temps de jeu est figé
  if (loopMenu.classList.contains('on') || document.hidden) {
    performanceTestPause();
    staminaSkip = true;
    clock.elapsedTime -= delta;
    fpsFrames = 0;
    fpsElapsed = 0;
    return;
  }
  // dev mode ouvert : partie en pause, mais la scène reste dessinée (téléportations visibles)
  if (DEV.paused()) {
    performanceTestPause();
    staminaSkip = true;
    clock.elapsedTime -= delta;
    applyRig(clock.elapsedTime);
    avatarFrame(0, clock.elapsedTime);
    renderGame();
    updateFps(delta);
    return;
  }
  const dt = Math.min(delta, 0.05),
    t = clock.elapsedTime;
  gameTimersFrame(delta);
  renderer.shadowMap.needsUpdate = (loop.f = (loop.f || 0) + 1) % 2 === 0;
  for (const w of tweens) {
    w.t += dt;
    const k = Math.min(1, w.t / w.d);
    w.fn(w.ease(k));
    if (k >= 1) {
      tweens.delete(w);
      w.res();
    }
  }
  updateControls(dt, t, staminaSkip ? 0 : delta);
  staminaSkip = !!modalOpen;
  MONDE.update(dt, t);
  applyRig(t);
  avatarFrame(dt, t);
  updateFlash(dt, t);
  SND.update(t, dt);
  perfTick();
  {
    const bk = loopBack,
      sh = State.focus && !State.releasing ? 'block' : 'none';
    if (bk && bk.style.display !== sh) bk.style.display = sh;
    // le message remonte au-dessus du bouton « Quitter le zoom » (le bouton peut aussi être affiché ailleurs)
    if (document.body.classList.contains('zoom') !== (sh === 'block')) document.body.classList.toggle('zoom', sh === 'block');
  }
  renderGame();
  // Mesurer uniquement les images de jeu actif, sans inclure les transitions de pause.
  if (modalOpen) performanceTestPause();
  else performanceTestFrame(delta);
  updateFps(delta);
}
/* ── Quitter l’escape room : confirmation puis retour à l’accueil ── */
(function () {
  const b = document.getElementById('menuquit');
  if (!b) return;
  const ov = document.createElement('div');
  ov.id = 'quitov';
  ov.style.cssText =
    'position:fixed;inset:0;z-index:80;display:none;place-items:center;background:#000d;font-family:var(--stencil);color:var(--bone);text-align:center';
  ov.innerHTML = `<div style="width:min(420px,90vw);padding:24px;border:2px solid #3a3326;background:linear-gradient(180deg,#1b1d19,#0a0b09);box-shadow:0 12px 40px #000c"><h3 id="qt" style="letter-spacing:.18em;margin:0 0 8px"></h3><p id="qp" style="font:400 15px 'Special Elite',monospace;color:#b8bba6;margin:0 0 14px"></p><div id="qb" style="display:flex;gap:8px;justify-content:center"></div></div>`;
  document.body.appendChild(ov);
  ['pointerdown', 'mousedown', 'touchstart', 'wheel', 'keydown'].forEach((ev) =>
    ov.addEventListener(ev, (x) => x.stopPropagation(), { passive: true })
  );
  document.addEventListener('keydown', (event) => {
    if (event.key !== 'Escape' || ov.style.display !== 'grid') return;
    event.preventDefault();
    event.stopPropagation();
    document.getElementById('quitcancel').click();
  }, true);
  const btn = (label, fn, main) => {
    const e = document.createElement('button');
    e.textContent = label;
    e.style.cssText =
      'padding:10px 18px;font:700 15px var(--stencil);letter-spacing:.08em;color:#fff;border:1px solid ' +
      (main ? '#e0554a' : '#4a4536') +
      ';background:' +
      (main ? 'linear-gradient(180deg,#c4281c,#8f1d14)' : 'linear-gradient(180deg,#2b2d28,#171814)');
    e.onclick = fn;
    return e;
  };
  const show = (t, p, btns) => {
    document.getElementById('qt').textContent = t;
    document.getElementById('qp').textContent = p;
    const q = document.getElementById('qb');
    q.innerHTML = '';
    btns.forEach((x) => q.appendChild(x));
    ov.style.display = 'grid';
  };
  const askQuit = () => {
    modalOpen = true;
    const cancel = btn('Annuler', () => {
      ov.style.display = 'none';
      modalOpen = document.getElementById('menu').classList.contains('on');
    });
    cancel.id = 'quitcancel';
    show('QUITTER L’ESCAPE ROOM ?', 'La partie en cours sera perdue.', [
      btn('Quitter', bye, true),
      cancel
    ]);
    if (window.LastRefugeManette && window.LastRefugeManette.active) cancel.focus();
  };
  function bye() {
    try {
      if (SND.on) SND.toggle();
    } catch (e) {}
    if (window.parent !== window) {
      window.parent.postMessage({ type: 'lastrefuge-game-quit' }, '*');
      return;
    }
    location.href = CONFIG.quitUrl;
  }
  b.addEventListener('click', askQuit);
})();
