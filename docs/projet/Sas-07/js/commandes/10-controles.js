/* LAST REFUGE · XM — Escape room « Sas 07 » · Contrôles : regard, marche et collisions.
   Fichier chargé dans l’ordre par escape-room.js : il partage la portée globale des autres fichiers. */
'use strict';
/* ════════════════════════════════════════════════════════════════
   7c. CONTRÔLES : regard (souris/tactile/clavier) + marche avec collisions.
   Tout se règle dans CONTROLS (haut du fichier) : touches, vitesses, sensibilité, rayon du joueur…
   ════════════════════════════════════════════════════════════════ */
let drag = null;
const el = renderer.domElement;
el.addEventListener('contextmenu', (e) => e.preventDefault());
addEventListener('pointercancel', () => { drag = null; });
el.addEventListener('pointerdown', (e) => {
  if (e.button !== 0) return;
  drag = { x: e.clientX, y: e.clientY, moved: false };
  el.setPointerCapture(e.pointerId);
});
let lastPointer = null; // dernière position de la souris sur le jeu (pour rafraîchir le survol en marchant)
el.addEventListener('pointerleave', () => (lastPointer = null));
el.addEventListener('pointermove', (e) => {
  const L = CONTROLS.look;
  if (e.pointerType === 'mouse') lastPointer = { clientX: e.clientX, clientY: e.clientY };
  if (drag) {
    const dx = e.clientX - drag.x,
      dy = e.clientY - drag.y;
    if (Math.hypot(dx, dy) > 5) drag.moved = true;
    if (drag.moved && !rig.locked && !State.focus && !modalOpen) {
      rig.vy = dx * 0.0035 * L.sensitivity * (TOUCH ? CONFIG.device.lookSpeed : 1);
      rig.vp = dy * 0.003 * L.sensitivity * (TOUCH ? CONFIG.device.lookSpeed : 1) * (L.invertY ? -1 : 1);
      rig.yaw += rig.vy;
      rig.pitch = THREE.MathUtils.clamp(rig.pitch + rig.vp, -L.pitchLimit, L.pitchLimit);
      drag.x = e.clientX;
      drag.y = e.clientY;
    }
  } else if (document.pointerLockElement !== el) hover(e);
});
el.addEventListener('pointerup', (e) => {
  if (e.button !== 0) return;
  if (drag && !drag.moved) click(e);
  drag = null;
});

const keysDown = new Set(),
  down = (n) => CONTROLS.keys[n].some((c) => keysDown.has(c)); // touches testées par « code physique » (indépendant AZERTY/QWERTY)
let touchSprint = false;
addEventListener('keydown', (e) => {
  keysDown.add(e.code);
  const K = CONTROLS.keys;
  if (K.exitZoom.includes(e.code)) release(true);
  if (K.mute.includes(e.code) && !e.repeat) SND.toggle();
  if (K.flashlight.includes(e.code) && !e.repeat && !modalOpen) toggleFlash();
  if (K.take.includes(e.code) && !e.repeat && !modalOpen && !rig.locked && !State.doorExit)
    takeNearest();
  if (K.jump.includes(e.code) && !e.repeat && CONTROLS.walk.enabled &&
      !modalOpen && !rig.locked && !State.focus && !State.doorExit &&
      !State.crouch && !down('crouch') && !DEV.paused() && LVL().active)
    LVL().jump();
  if (e.code.startsWith('Arrow') || e.code === 'Space') e.preventDefault();
});
addEventListener('keyup', (e) => keysDown.delete(e.code));
addEventListener('blur', () => { keysDown.clear(); touchSprint = false; });
document.getElementById('back').onclick = () => release(true);
// ── contrôles tactiles : joystick de marche + boutons (le regard se fait en glissant sur l’écran)
if (TOUCH) {
  document.body.classList.add('touch');
  const ts = document.getElementById('touchui');
  const updateTakeLabel = () => {
    const settings = window.LastRefugeReglages;
    ts.querySelector('[data-a="take"]').textContent = settings ? settings.actionKey('take') : 'E';
  };
  updateTakeLabel();
  addEventListener('lastrefuge-reglages', updateTakeLabel);
  document.addEventListener('lastrefuge-layout', updateTakeLabel);
  ts.style.setProperty('--stick', CONFIG.device.stickSize + 'px');
  ts.style.setProperty('--btn', CONFIG.device.buttonSize + 'px');
  const joy = document.getElementById('joy'),
    knob = joy.firstElementChild,
    K = CONTROLS.keys,
    vk = [K.forward[0], K.back[0], K.left[0], K.right[0]];
  let jid = null;
  const stick = (e) => {
    const r = joy.getBoundingClientRect(),
      R = r.width / 2;
    let dx = e.clientX - (r.left + R),
      dy = e.clientY - (r.top + R);
    const m = Math.hypot(dx, dy);
    if (m > R) {
      dx *= R / m;
      dy *= R / m;
    }
    knob.style.transform = 'translate(' + dx + 'px,' + dy + 'px)';
    vk.forEach((c) => keysDown.delete(c));
    const t = R * 0.28;
    if (dy < -t) keysDown.add(vk[0]);
    if (dy > t) keysDown.add(vk[1]);
    if (dx < -t) keysDown.add(vk[2]);
    if (dx > t) keysDown.add(vk[3]);
  };
  const end = () => {
    jid = null;
    knob.style.transform = '';
    vk.forEach((c) => keysDown.delete(c));
  };
  joy.addEventListener('pointerdown', (e) => {
    jid = e.pointerId;
    joy.setPointerCapture(jid);
    stick(e);
    e.preventDefault();
  });
  joy.addEventListener('pointermove', (e) => {
    if (e.pointerId === jid) stick(e);
  });
  ['pointerup', 'pointercancel'].forEach((n) => joy.addEventListener(n, end));
  document.querySelectorAll('#tbtns button').forEach((b) =>
    b.addEventListener('pointerdown', (e) => {
      e.preventDefault();
      const a = b.dataset.a;
      if (modalOpen) return;
      if (a === 'take') takeNearest();
      else if (a === 'inv') setInv(true);
      else if (a === 'sprint') {
        touchSprint = true;
        b.setPointerCapture(e.pointerId);
        b.classList.add('on');
      }
      else if (a === 'crouch') {
        touchCrouch = !touchCrouch;
        b.classList.toggle('on', touchCrouch);
      } else toggleFlash();
    })
  );
  const sprintButton = ts.querySelector('[data-a="sprint"]');
  ['pointerup', 'pointercancel', 'lostpointercapture'].forEach((event) => sprintButton.addEventListener(event, () => {
    touchSprint = false;
    sprintButton.classList.remove('on');
  }));
}

const sprintState = { remaining: CONTROLS.walk.sprintDuration, cooldown: 0, exhausted: false };
function updateSprintStamina(state, dt, running, requested) {
  const Wk = CONTROLS.walk;
  if (running) {
    const spent = Math.min(state.remaining, dt);
    state.remaining = Math.max(0, state.remaining - spent);
    state.cooldown = Wk.sprintRecoveryDelay;
    if (state.remaining < 1e-8) {
      state.remaining = 0;
      state.exhausted = true;
    }
    if (spent < dt) updateSprintStamina(state, dt - spent, false, requested);
  } else {
    if (!requested) state.exhausted = false;
    const recovery = Math.max(0, dt - state.cooldown);
    state.cooldown = Math.max(0, state.cooldown - dt);
    state.remaining = Math.min(Wk.sprintDuration, state.remaining + recovery * Wk.sprintDuration / Wk.sprintRecoveryTime);
  }
}
const staminaBar = document.getElementById('stamina-bar'),
  staminaValue = document.getElementById('stamina-value');
function renderStamina() {
  staminaBar.value = sprintState.remaining;
  staminaBar.classList.toggle('is-low', sprintState.remaining <= CONTROLS.walk.sprintDuration * 0.2);
  const text = Math.ceil(sprintState.remaining) + ' s';
  if (staminaValue.textContent !== text) staminaValue.textContent = text;
}
const objectiveNow = () => LVL().objective();
let z17Walked = false;
let walkD = 0,
  stepD = 0,
  touchCrouch = false;
rig.dip = 0;
State.crouch = false;
function updateControls(dt, t, staminaDt) {
  const L = CONTROLS.look,
    Wk = CONTROLS.walk,
    sprintRequested = down('sprint') || touchSprint,
    free = !rig.locked && !State.focus && !modalOpen && !State.doorExit;
  if (!free) {
    rig.vy = rig.vp = 0;
    rig.bob = 0;
    rig.moving = false;
    rig.sprinting = false;
    if (!modalOpen) updateSprintStamina(sprintState, staminaDt, false, sprintRequested);
    renderStamina();
    return;
  }
  // regard au clavier + inertie après un glissement de souris
  rig.yaw += ((down('turnLeft') ? 1 : 0) - (down('turnRight') ? 1 : 0)) * L.keyTurnSpeed * dt;
  rig.pitch += ((down('lookUp') ? 1 : 0) - (down('lookDown') ? 1 : 0)) * L.keyPitchSpeed * dt;
  if (!drag?.moved) {
    rig.yaw += rig.vy;
    rig.pitch += rig.vp;
    rig.vy *= L.inertia;
    rig.vp *= L.inertia;
  }
  rig.pitch = THREE.MathUtils.clamp(rig.pitch, -L.pitchLimit, L.pitchLimit);
  // marche : avant/arrière + pas de côté, vitesse normalisée en diagonale, collisions axe par axe (on glisse le long des murs)
  State.crouch = down('crouch') || touchCrouch;
  let moving = false, sprinting = false;
  if (Wk.enabled) {
    const f = (down('forward') ? 1 : 0) - (down('back') ? 1 : 0),
      s = (down('right') ? 1 : 0) - (down('left') ? 1 : 0);
    if (f || s) {
      const canSprint = !State.crouch && sprintRequested && !sprintState.exhausted && sprintState.remaining > 0;
      const sprintPart = canSprint && staminaDt > 0 ? Math.min(1, sprintState.remaining / staminaDt) : (canSprint ? 1 : 0);
      const sp =
          (Wk.speed * (State.crouch ? Wk.crouchSpeed : 1 + sprintPart * (Wk.sprintMultiplier - 1)) * dt) /
          Math.hypot(f, s),
        sy = Math.sin(rig.yaw),
        cy = Math.cos(rig.yaw);
      const dx = (-sy * f + cy * s) * sp,
        dz = (-cy * f - sy * s) * sp,
        ox = rig.pos.x,
        oz = rig.pos.z;
      const W = LVL();
      if (W.active) {
        W.walk(dx, dz, dt); // collisions 3D, marches, passerelles
        z17Walked = true;
        const fp = W.feet();
        rig.pos.x = fp.x;
        rig.pos.z = fp.z;
      }
      const moved = Math.hypot(rig.pos.x - ox, rig.pos.z - oz);
      if (moved > 0) {
        moving = true;
        sprinting = canSprint;
        walkD += moved;
        stepD += moved;
        if (stepD > (sprinting ? 0.95 : 0.75)) {
          stepD = 0;
          if (SOUND.footsteps) SND.play('step');
        }
      }
    }
  }
  rig.moving = moving;
  rig.sprinting = sprinting;
  updateSprintStamina(sprintState, staminaDt, sprinting, sprintRequested);
  renderStamina();
  rig.dip += ((State.crouch ? 1.6 - Wk.crouchEye : 0) - rig.dip) * Math.min(1, dt * 10);
  const W = LVL();
  if (W.active) {
    if (!z17Walked) W.walk(0, 0, dt); // gravité même à l’arrêt
    z17Walked = false;
    rig.pos.y = W.eyeY(rig.dip, dt);
  }
  rig.bob = Wk.bob
    ? (rig.bob || 0) * 0.8 + (moving ? Math.sin(walkD * Wk.bobSpeed) * Wk.bobAmount : 0) * 0.2
    : 0; // léger balancement de la caméra
}
