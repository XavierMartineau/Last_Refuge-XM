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
