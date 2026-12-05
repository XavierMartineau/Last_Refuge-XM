const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const source = fs.readFileSync(path.join(__dirname, '..', 'docs', 'projet', 'Sas-07', '01-zone-accueil', 'integration.js'), 'utf8');
const code = source.slice(source.indexOf('  api.walk ='), source.indexOf('  api.feet ='));
const controls = fs.readFileSync(path.join(__dirname, '..', 'docs', 'projet', 'Sas-07', 'js', 'commandes', '10-controles.js'), 'utf8');
const configuration = fs.readFileSync(path.join(__dirname, '..', 'docs', 'projet', 'Sas-07', 'js', 'fonctionnement', '01-configuration.js'), 'utf8');
const walk = vm.runInNewContext(configuration.slice(configuration.indexOf('const CONTROLS ='), configuration.indexOf('/* ───────── SON')) + '\nCONTROLS.walk');

function world(ceiling = Infinity) {
  class Vector {
    constructor(x = 0, y = 0, z = 0) { this.set(x, y, z); }
    set(x, y, z) { this.x = x; this.y = y; this.z = z; return this; }
    lengthSq() { return this.x ** 2 + this.y ** 2 + this.z ** 2; }
    length() { return Math.sqrt(this.lengthSq()); }
    copy(v) { return this.set(v.x, v.y, v.z); }
    divideScalar(v) { return this.set(this.x / v, this.y / v, this.z / v); }
    add(v) { this.x += v.x; this.y += v.y; this.z += v.z; return this; }
  }
  const context = {
    api: {}, feet: new Vector(), movement: new Vector(), direction: new Vector(), origin: new Vector(),
    CONTROLS: { walk }, State: { crouch: false },
    nearTimer: 1, velocityY: 0, grounded: true,
    refreshNear() {}, reset() { throw new Error('unexpected reset'); },
    floorAt: (x, y, z, distance) => y >= 0 && y <= distance ? 0 : null,
    hit: (origin, direction, distance) => direction.y > 0 && ceiling >= origin.y && ceiling - origin.y <= distance
      ? { distance: ceiling - origin.y } : null
  };
  vm.createContext(context);
  vm.runInContext(code, context);
  return context;
}

test('un petit saut retombe au sol et ne permet pas de double saut', () => {
  const w = world();
  assert.equal(w.api.jump(), true);
  assert.equal(w.api.jump(), false);
  let max = 0;
  for (let i = 0; i < 120; i++) {
    w.api.walk(0, 0, 1 / 120);
    max = Math.max(max, w.feet.y);
  }
  assert.ok(max > 0.37 && max < 0.41, `hauteur : ${max}`);
  assert.equal(w.feet.y, 0);
  assert.equal(w.api.jump(), true);
});

test('un plafond bas limite le saut sans traversée', () => {
  const w = world(1.84);
  w.api.jump();
  let max = 0;
  for (let i = 0; i < 120; i++) {
    w.api.walk(0, 0, 1 / 120);
    max = Math.max(max, w.feet.y);
  }
  assert.ok(max > 0.05 && max <= 0.091, `hauteur : ${max}`);
  assert.equal(w.feet.y, 0);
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
