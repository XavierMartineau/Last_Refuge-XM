const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');

const root = path.join(__dirname, '..', 'docs', 'projet', 'menu-et-accueil', 'js', 'commun');
const source = (name) => fs.readFileSync(path.join(root, name), 'utf8');

test('le preset ajusté retient le meilleur profil mesuré sans saccades excessives', () => {
  const context = {
    window: {}, navigator: {}, document: { addEventListener() {} },
    addEventListener() {}, localStorage: { getItem: () => null }
  };
  vm.runInNewContext(source('reglages.js'), context);
  const api = context.window.LastRefugeReglages;
  const settings = api.defaults();
  const results = [
    { profile: 'potato', fps: 60, frames: 300, slowFrames: 0 },
    { profile: 'low', fps: 58, frames: 300, slowFrames: 5 },
    { profile: 'normal', fps: 55, frames: 300, slowFrames: 20 },
    { profile: 'high', fps: 40, frames: 300, slowFrames: 30 }
  ];
  const adjusted = api.adjustedValues(settings, results, 2048);
  assert.equal(adjusted.graphicsPreset, 'adjusted');
  assert.equal(adjusted.textureSize, 1024);
  assert.equal(adjusted.renderScale, 80);
  for (const key of api.graphicsKeys) {
    assert.equal(adjusted.adjustedGraphics[key], adjusted[key]);
  }
  assert.equal(api.adjustedValues(settings, results.slice(3), 2048).textureSize, 2048);
  assert.equal(api.adjustedValues(settings, [{ profile: 'high', fps: 60, frames: 300, slowFrames: 0 }], 2048).textureSize, 2048);
  assert.equal(api.adjustedValues(settings, [{ profile: 'potato', fps: 10, frames: 50, slowFrames: 50 }], 2048).lowEnd, true);
  assert.throws(() => api.adjustedValues(settings, [], 2048));
});

test('le test mesure quatre profils pendant 30 secondes actives et ignore les pauses', () => {
  const file = path.join(__dirname, '..', 'docs', 'projet', 'Sas-07', 'js', 'fonctionnement', '18-post-traitement.js');
  const full = fs.readFileSync(file, 'utf8');
  const code = full.slice(full.indexOf('const BENCHMARK_DURATION = 30;'), full.indexOf('const textureSources ='));
  const elements = Object.fromEntries(['perf-test', 'perf-test-status', 'perf-test-progress', 'perf-test-hardware'].map((id) => [id, {}]));
  const context = {
    document: { getElementById: (id) => elements[id] }, window: {},
    navigator: { hardwareConcurrency: 8 }, GPU_INFO: { name: '', maxTexture: 2048 }
  };
  vm.createContext(context);
  vm.runInContext(code, context);
  const profiles = ['potato', 'low', 'normal', 'high'].map((id) => ({ id, label: id }));
  const applied = [];
  let results;
  context.performanceTestStart(profiles, (profile) => applied.push(profile.id), (value) => { results = value; });
  context.performanceTestFrame(1 / 60);
  for (let i = 0; i < 449; i++) context.performanceTestFrame(1 / 60);
  context.performanceTestPause();
  context.performanceTestFrame(20);
  assert.equal(results, undefined);
  assert.deepEqual(applied, ['potato']);
  for (let i = 0; i < 2500 && !results; i++) context.performanceTestFrame(1 / 60);
  assert.deepEqual(applied, ['potato', 'low', 'normal', 'high']);
  assert.equal(results.length, 4);
  assert.ok(elements['perf-test-progress'].value >= 30);
  assert.equal(elements['perf-test'].hidden, true);
});

test('la sélection des lumières calcule chaque distance une fois et suit les déplacements', () => {
  const file = path.join(__dirname, '..', 'docs', 'projet', 'Sas-07', '01-zone-accueil', 'integration.js');
  const full = fs.readFileSync(file, 'utf8');
  const code = full.slice(full.indexOf('  api.update ='), full.indexOf('  return api;'));
  let calls = 0;
  const lights = Array.from({ length: 10 }, (_, x) => ({
    x, isPointLight: true, visible: false,
    getWorldPosition(vector) { calls++; vector.x = this.x; return vector; }
  })).concat(Array.from({ length: 8 }, (_, x) => ({
    x, isSpotLight: true, visible: false,
    getWorldPosition(vector) { calls++; vector.x = this.x; return vector; }
  })));
  const context = {
    api: { active: true }, doors: { update() {} }, feet: { x: 0, y: 0, z: 0 },
    effects: { beacons: [], spinning: [], dishes: [], animated: [], materials: {}, scanners: [], lights, sky: [], suns: [] },
    origin: { x: 0, distanceToSquared(feet) { return (this.x - feet.x) ** 2; } },
    lightTimer: 0, scene: { background: { setHex() {} }, fog: { color: { setHex() {} } } }
  };
  vm.createContext(context);
  vm.runInContext(code, context);
  context.api.update(0.25, 0);
  assert.equal(calls, lights.length);
  assert.deepEqual(lights.filter((light) => light.visible).map((light) => light.x),
    [0, 1, 2, 3, 4, 5, 6, 7, 0, 1, 2, 3, 4, 5]);
  context.feet.x = 9;
  context.api.update(0.25, 1);
  assert.equal(calls, lights.length * 2);
  assert.deepEqual(lights.filter((light) => light.visible).map((light) => light.x),
    [2, 3, 4, 5, 6, 7, 8, 9, 2, 3, 4, 5, 6, 7]);
});

test('adapter la résolution ne redimensionne chaque cible de rendu qu’une fois', () => {
  const file = path.join(__dirname, '..', 'docs', 'projet', 'Sas-07', 'js', 'fonctionnement', '18-post-traitement.js');
  const full = fs.readFileSync(file, 'utf8');
  const code = full.slice(full.indexOf('function perfApply()'), full.indexOf('function setLowEndMode'));
  const sizes = [];
  const target = (name) => ({
    setPixelRatio(value) { this.ratio = value; this.setSize(); },
    setSize() { sizes.push(name); }
  });
  const context = {
    perf: { base: 2, renderScale: 80, s: 0.6, lowEnd: false, cut: false },
    renderer: target('renderer'), composer: target('composer'), flash: { castShadow: true },
    resize() { context.renderer.setSize(); context.composer.setSize(); }
  };
  vm.createContext(context);
  vm.runInContext(code, context);
  context.perfApply();
  assert.deepEqual(sizes, ['renderer', 'composer']);
  assert.equal(context.renderer.ratio, 0.96);
  assert.equal(context.composer.ratio, 0.96);
  assert.equal(context.flash.castShadow, false);
});
