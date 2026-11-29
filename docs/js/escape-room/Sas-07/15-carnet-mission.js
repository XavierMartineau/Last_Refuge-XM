/* LAST REFUGE · XM — Escape room « Sas 07 » · Carnet de mission (touche O).
   Fichier chargé dans l’ordre par escape-room.js : il partage la portée globale des autres fichiers. */
'use strict';
const BOOK = (function () {
  const S = { open: false };
  const css = document.createElement('style');
  css.textContent = `
  #book{position:fixed;inset:0;z-index:50;display:none;place-items:center;background:#000b}#book.on{display:grid}
  #book .bk{width:min(900px,96vw);max-height:92vh;display:flex;flex-direction:column;background:linear-gradient(180deg,#26241a,#14130d);border:2px solid #4a4128;box-shadow:0 20px 60px #000d,inset 0 0 80px #0008;color:var(--bone);font-family:'Special Elite','Courier New',monospace;position:relative}
  #book .bk::before{content:'';position:absolute;left:0;right:0;top:0;height:8px;background:var(--hazard)}
  #book header{display:flex;justify-content:space-between;align-items:center;padding:16px 18px 8px}#book h3{margin:0;font:700 22px var(--stencil);letter-spacing:.18em}#book small{color:var(--bloodb);letter-spacing:.2em;font-family:var(--stencil)}
  #book .list{overflow:auto;padding:6px 18px 16px;flex:1}
  #book h5{margin:8px 0 3px;font:600 12px var(--stencil);letter-spacing:.2em;color:var(--rust)}
  #book ul{list-style:none;margin:0;padding:0}#book li{padding:2px 0 2px 20px;position:relative;font-size:14px;line-height:1.3}
  #book li::before{content:'';position:absolute;left:0;top:5px;width:11px;height:11px;border:1.5px solid #8d907f}#book li.d{color:#6f7566;text-decoration:line-through}#book li.d::before{background:#3fdc72;border-color:#3fdc72}
  #book .ob{margin:2px 0 4px;color:#ffd070}#book .tag{font-size:11px;letter-spacing:.12em;color:#8d907f}
  #book footer{padding:6px 18px 12px;font-size:12px;color:#8d907f}`;
  (document.head || document.body).appendChild(css);
  const root = document.createElement('div');
  root.id = 'book';
  root.innerHTML =
    '<div class="bk"><header><div><small>CARNET DE MISSION</small><h3>Mission en cours</h3></div><button id="bkx" class="x" aria-label="Fermer" style="padding:4px 14px;font-size:20px">✕</button></header><div class="list" id="bklist"></div><footer>O ou Échap pour fermer</footer></div>';
  document.body.appendChild(root);
  ['pointerdown', 'mousedown', 'touchstart', 'wheel'].forEach((ev) =>
    root.addEventListener(ev, (x) => x.stopPropagation(), { passive: true })
  );
  function paint() {
    document.getElementById('bklist').innerHTML =
      '<h5>Secteur ' + String(State.room).padStart(2, '0') + '</h5><p class="ob">' + objectiveNow() + '</p>';
  }
  const api = {
    open() {
      if (S.open || (modalOpen && !invOpen) || State.doorExit) return;
      if (invOpen) setInv(false);
      if (State.focus) release(true);
      S.open = true;
      root.classList.add('on');
      modalOpen = true;
      SND.play('paper');
      paint();
    },
    close() {
      if (!S.open) return;
      S.open = false;
      root.classList.remove('on');
      modalOpen = false;
      SND.play('click');
    },
    toggle() {
      S.open ? api.close() : api.open();
    }
  };
  document.getElementById('bkx').onclick = () => api.close();
  addEventListener(
    'keydown',
    (e) => {
      if (e.repeat) return;
      if (CONTROLS.keys.objectives.includes(e.code) && !(e.target && e.target.tagName === 'INPUT')) {
        e.stopImmediatePropagation();
        api.toggle();
      } else if (e.code === 'Escape' && S.open) {
        e.stopImmediatePropagation();
        api.close();
      }
    },
    true
  );
  document.getElementById('ifg').addEventListener('click', (e) => {
    const c = e.target.closest('.card');
    if (c && /Carnet de mission/.test(c.textContent)) {
      setInv(false);
      api.open();
    }
  });
  return api;
})();
