const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const source = fs.readFileSync(path.join(__dirname, '..', 'docs', 'projet', 'Sas-07', 'js', 'commandes', '10-controles.js'), 'utf8');
const code = source.slice(source.indexOf('function updateSprintStamina'), source.indexOf('const staminaBar'));
const configuration = fs.readFileSync(path.join(__dirname, '..', 'docs', 'projet', 'Sas-07', 'js', 'fonctionnement', '01-configuration.js'), 'utf8');
const walk = vm.runInNewContext(configuration.slice(configuration.indexOf('const CONTROLS ='), configuration.indexOf('/* ───────── SON')) + '\nCONTROLS.walk');
const context = { CONTROLS: { walk: { sprintDuration: 15, sprintRecoveryDelay: 3, sprintRecoveryTime: 5 } } };
vm.createContext(context);
vm.runInContext(code, context);

test('15 secondes de sprint, puis délai de 3 secondes et recharge en 5 secondes', () => {
  const state = { remaining: 15, cooldown: 0, exhausted: false };
  for (let i = 0; i < 900; i++) context.updateSprintStamina(state, 1 / 60, true, true);
  assert.ok(state.remaining < 1e-8);
  assert.equal(state.exhausted, true);
  context.updateSprintStamina(state, 3, false, false);
  assert.ok(state.remaining < 1e-8);
  assert.equal(state.exhausted, false);
  context.updateSprintStamina(state, 2.5, false, false);
  assert.ok(Math.abs(state.remaining - 7.5) < 1e-8);
  context.updateSprintStamina(state, 2.5, false, false);
  assert.equal(state.remaining, 15);
});

test('seul le mouvement réel debout consomme et un menu fige la barre', () => {
  const pressed = new Set(['forward', 'sprint']);
  const feet = { x: 0, z: 0 };
  let blocked = false;
  const world = {
    active: true,
    walk(dx, dz) { if (!blocked) { feet.x += dx; feet.z += dz; } },
    feet: () => feet,
    eyeY: () => 1.6
  };
  const game = {
    CONTROLS: {
      walk: { ...walk, bob: false },
      look: { keyTurnSpeed: 1, keyPitchSpeed: 1, inertia: 0.8, pitchLimit: 1 }
    },
    sprintState: { remaining: 15, cooldown: 0, exhausted: false },
    down: (key) => pressed.has(key), touchSprint: false, touchCrouch: false,
    rig: { pos: { x: 0, y: 1.6, z: 0 }, yaw: 0, pitch: 0, vy: 0, vp: 0 },
    State: { focus: false, doorExit: false }, modalOpen: false, drag: null,
    LVL: () => world, z17Walked: false, walkD: 0, stepD: 0,
    SOUND: { footsteps: false }, SND: {}, renderStamina() {},
    THREE: { MathUtils: { clamp: (v, min, max) => Math.max(min, Math.min(max, v)) } }
  };
  vm.createContext(game);
  vm.runInContext(code + source.slice(source.indexOf('function updateControls')), game);
  game.updateControls(0.05, 0, 1);
  assert.ok(Math.abs(feet.z + 4.95 * 0.05) < 1e-9);
  assert.equal(game.sprintState.remaining, 14);
  blocked = true;
  game.updateControls(0.05, 0, 1);
  assert.equal(game.sprintState.remaining, 14);
  blocked = false;
  pressed.add('crouch');
  game.updateControls(0.05, 0, 1);
  assert.equal(game.sprintState.remaining, 14);
  game.modalOpen = true;
  game.updateControls(0.05, 0, 10);
  assert.equal(game.sprintState.remaining, 14);
  pressed.delete('crouch');
  pressed.delete('sprint');
  game.modalOpen = false;
  const before = feet.z;
  game.updateControls(0.05, 0, 1);
  assert.ok(Math.abs((before - feet.z) - 3.3 * 0.05) < 1e-9);
});

test('le temps restant après épuisement et les grosses images comptent correctement', () => {
  const state = { remaining: 0.5, cooldown: 0, exhausted: false };
  context.updateSprintStamina(state, 2, true, true);
  assert.equal(state.remaining, 0);
  assert.equal(state.cooldown, 1.5);
  assert.equal(state.exhausted, true);
  context.updateSprintStamina(state, 2, false, true);
  assert.equal(state.remaining, 1.5);
  assert.equal(state.exhausted, true);
  context.updateSprintStamina(state, 0, false, false);
  assert.equal(state.exhausted, false);
});
