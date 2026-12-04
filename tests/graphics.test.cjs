const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');

const root = path.join(__dirname, '..', 'docs', 'projet', 'menu-et-accueil', 'js', 'commun');
const source = (name) => fs.readFileSync(path.join(root, name), 'utf8');

test('le preset ajusté ne relève pas les réglages déjà réduits', () => {
  const context = {
    window: {}, navigator: {}, document: { addEventListener() {} },
    addEventListener() {}, localStorage: { getItem: () => null }
  };
  vm.runInNewContext(source('reglages.js'), context);
  const api = context.window.LastRefugeReglages;
  const settings = { ...api.defaults(), textureSize: 512, renderScale: 50, bloom: false, shadows: false, viewDistance: 60 };
  const adjusted = api.adjustedValues(settings, 40, false);
  assert.equal(adjusted.graphicsPreset, 'adjusted');
  for (const key of ['textureSize', 'renderScale', 'bloom', 'shadows', 'viewDistance']) {
    assert.equal(adjusted[key], settings[key]);
    assert.equal(adjusted.adjustedGraphics[key], settings[key]);
  }
  assert.equal(api.adjustedValues(api.defaults(), 25, false).lowEnd, true);
  assert.equal(api.adjustedValues(api.defaults(), 60, true).lowEnd, true);
});
