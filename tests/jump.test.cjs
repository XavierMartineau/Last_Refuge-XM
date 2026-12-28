const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const { ECHELLE, world } = require('./outils/monde-accueil.cjs');
const controls = fs.readFileSync(path.join(__dirname, '..', 'docs', 'projet', 'Sas-07', 'js', 'commandes', '10-controles.js'), 'utf8');

function sauterEtMesurer(w) {
  w.sauter();
  let max = 0;
  for (let i = 0; i < 240; i++) {
    w.walkStep(1 / 120);
    max = Math.max(max, w.pos.y);
  }
  return max;
}

test('un saut retombe au sol, ne permet pas de double saut, puis peut être refait', () => {
  const w = world();
  w.sauter();
  w.walkStep(1 / 120);
  const vitesse = w.vy;
  w.sauter();
  assert.equal(w.vy, vitesse);
  for (let i = 0; i < 240; i++) w.walkStep(1 / 120);
  assert.equal(w.pos.y, 0);
  assert.equal(w.grounded, true);
  assert.ok(sauterEtMesurer(w) > 0.85 * ECHELLE);
});

test('un plafond bas limite le saut sans traversée', () => {
  // Les yeux sont à 1,6 m et la marge sous le plafond est de 0,05 m, à l'échelle du modèle.
  const w = world([], 1.84 * ECHELLE);
  const max = sauterEtMesurer(w);
  assert.ok(max > 0.05 * ECHELLE && max <= (1.84 - 1.6 - 0.05) * ECHELLE + 1e-6, `hauteur : ${max}`);
  assert.equal(w.pos.y, 0);
});

test('la touche réaffectée ne saute ni en pause, ni accroupi, ni en répétition', () => {
  const callbacks = {};
  let jumps = 0;
  const level = { active: true, jump: () => { jumps++; } };
  const context = {
    CONTROLS: { walk: { enabled: true }, keys: {
      jump: ['KeyJ'], crouch: ['ControlLeft'], exitZoom: [], mute: [], flashlight: [], take: []
    } },
    State: { focus: false, crouch: false, doorExit: false }, rig: { locked: false },
    modalOpen: false, DEV: { paused: () => false }, LVL: () => level,
    addEventListener: (name, callback) => { callbacks[name] = callback; }
  };
  vm.createContext(context);
  vm.runInContext(controls.slice(controls.indexOf('const keysDown ='), controls.indexOf("addEventListener('keyup'")), context);
  const key = (code, repeat = false) => callbacks.keydown({ code, repeat, preventDefault() {} });
  key('Space');
  key('KeyJ', true);
  context.modalOpen = true;
  key('KeyJ');
  context.modalOpen = false;
  context.State.crouch = true;
  key('KeyJ');
  assert.equal(jumps, 0);
  context.State.crouch = false;
  key('KeyJ');
  assert.equal(jumps, 1);
});
