/* LAST REFUGE · XM — Escape room « Sas 07 » · Raycasting : survol, infobulle et clic.
   Fichier chargé dans l’ordre par escape-room.js : il partage la portée globale des autres fichiers. */
'use strict';
/* ════════════════════════════════════════════════════════════════
   8. RAYCASTING : hover (infobulle + curseur) et clic
   ════════════════════════════════════════════════════════════════ */
const PICK_FAR = 8; // au-delà, rien n'est survolé : rayon plus court = survol moins coûteux
const ray = new THREE.Raycaster(),
  mv = new THREE.Vector2(),
  tip = document.getElementById('tip');
let hovered = null;
/* Portée : un objet n’est activable que si le corps du joueur (bord de sa silhouette, rayon
   CONTROLS.walk.radius) est à moins de CONFIG.interactReach mètres de la boîte englobante de l’objet
   (distance au sol). En vue rapprochée (zoom), la portée ne s’applique pas. */
const _reachBox = new THREE.Box3();
function reachDistance(o) {
  _reachBox.setFromObject(o);
  if (_reachBox.isEmpty()) return Infinity;
  const x = THREE.MathUtils.clamp(rig.pos.x, _reachBox.min.x, _reachBox.max.x),
    z = THREE.MathUtils.clamp(rig.pos.z, _reachBox.min.z, _reachBox.max.z);
  return Math.max(0, Math.hypot(rig.pos.x - x, rig.pos.z - z) - CONTROLS.walk.radius);
}
const inReach = (o) => !!State.focus || reachDistance(o) <= CONFIG.interactReach;
function tooFar() {
  SND.play('click');
  say(TEXTS.msg.tooFar.replace('{d}', String(CONFIG.interactReach).replace('.', ',')), 1800);
}
function interactionLabel() {
  const pad = window.LastRefugeManette, settings = window.LastRefugeReglages;
  if (pad && pad.active) {
    const binding = settings ? settings.load().pb_interact : 'A';
    return pad.label(binding || 'A');
  }
  return settings ? settings.actionKey('take') : 'E';
}
function pick(e) {
  const r = gameCanvasRect();
  mv.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
  ray.setFromCamera(mv, camera);
  ray.far = State.focus ? Infinity : PICK_FAR;
  for (const h of ray.intersectObjects(scene.children, true)) {
    let visible = true;
    for (let p = h.object; p; p = p.parent) {
      if (!p.visible) { visible = false; break; }
    }
    if (!visible) continue;
    // 1er objet touché = occultation respectée
    let o = h.object;
    while (o) {
      if (o.userData && o.userData.interactive && !o.userData.noPick) return o;
      o = o.parent;
    }
    return null;
  }
  return null;
}
function hover(e) {
  if (rig.locked || modalOpen) {
    setHover(null);
    return;
  }
  let o = pick(e);
  if (onZoomCooldown(o) || (State.focus && State.focus !== o)) o = null;
  setHover(o);
  if (o) {
    const near = inReach(o);
    tip.classList.toggle('far', !near);
    const t = window.LastRefugeLangue ? window.LastRefugeLangue.t : (text) => text;
    const prompt = near
      ? t('Appuyez sur {touche} pour interagir').replace('{touche}', interactionLabel())
      : t('Approchez-vous');
    tip.textContent = prompt + ' — ' + t(o.userData.hint || '');
    tip.style.transform = `translate3d(${e.clientX + 16}px,${e.clientY + 14}px,0)`;
  }
}
function takeNearest() {
  const r = gameCanvasRect();
  const center = document.pointerLockElement === el || (window.LastRefugeManette && window.LastRefugeManette.active);
  const o = (!center && hovered) || pick({ clientX: r.left + r.width / 2, clientY: r.top + r.height / 2 });
  interact(o, true);
}
function setHover(o) {
  if (o === hovered) return;
  hovered = o;
  if (o && SOUND.hoverTick) SND.play('tick');
  el.style.cursor = o ? 'var(--curh)' : 'var(--cur)';
  tip.classList.toggle('on', !!o);
}
function click(e) {
  interact(pick(e), false);
}
function interact(o, take) {
  if (rig.locked || modalOpen) return;
  if (onZoomCooldown(o)) return; // objet quitté il y a moins de 2 s
  if (!o) return;
  if (State.focus && State.focus !== o) {
    release();
    return;
  }
  if (!inReach(o)) return tooFar();
  if (o.userData.monde) {
    actObj = o;
    return MONDE.use(o); // objet de la Gate 4 / du bunker
  }
  if (o.userData.actionType === 'pickup' && !take) {
    SND.play('click');
    return say('Appuyez sur ' + interactionLabel() + ' pour le prendre.', 2200);
  } // les objets se prennent avec la touche E
  actObj = o;
  const fn =
    Actions.handlers[o.userData.id] ||
    (() => {
      SND.play('click');
      say(o.userData.text || TEXTS.msg.nothing);
    });
  fn(o);
}
