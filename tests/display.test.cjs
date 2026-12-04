const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const source = fs.readFileSync(path.join(__dirname, '..', 'docs', 'projet', 'menu-et-accueil', 'js', 'commun', 'reglages.js'), 'utf8');
function settings(userAgent) {
  const context = {
    window: {}, navigator: { userAgent }, document: { addEventListener() {} },
    addEventListener() {}, localStorage: { getItem: () => null }
  };
  vm.runInNewContext(source, context);
  return context.window.LastRefugeReglages;
}

test('automatique utilise le plein écran sur Xbox sans confondre une manette Xbox avec une console', () => {
  assert.equal(settings('Mozilla/5.0 Xbox').wantsFullscreen('auto'), true);
  assert.equal(settings('Mozilla/5.0 Windows').wantsFullscreen('auto'), false);
  assert.equal(settings('Mozilla/5.0 Windows').wantsFullscreen('fullscreen'), true);
  assert.equal(settings('Mozilla/5.0 Windows').wantsFullscreen('borderless'), true);
  assert.equal(settings('Mozilla/5.0 Xbox').wantsFullscreen('windowed'), false);
});

test('le mode utilise la vraie API plein écran et signale les refus', async () => {
  const api = settings('Windows');
  const doc = { fullscreenEnabled: true, fullscreenElement: null };
  const target = { ownerDocument: doc, requestFullscreen: async () => { doc.fullscreenElement = target; } };
  doc.exitFullscreen = async () => { doc.fullscreenElement = null; };
  await api.applyDisplay('fullscreen', target);
  assert.equal(doc.fullscreenElement, target);
  await api.applyDisplay('windowed', target);
  assert.equal(doc.fullscreenElement, null);
  doc.fullscreenEnabled = false;
  await assert.rejects(api.applyDisplay('borderless', target), /Fullscreen API unavailable/);
  doc.fullscreenEnabled = true;
  target.requestFullscreen = async () => { throw new Error('denied'); };
  await assert.rejects(api.applyDisplay('fullscreen', target), /denied/);
});
