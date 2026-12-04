const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');

test('la navigation manette reprend après déconnexion ou changement de manette', () => {
  let nextFrame;
  let pads = [];
  const keys = [];
  const body = {};
  const document = {
    body, activeElement: body,
    documentElement: { dataset: {}, classList: { toggle() {} } },
    addEventListener() {}
  };
  const context = {
    document, navigator: { getGamepads: () => pads },
    localStorage: { getItem: () => null }, addEventListener() {},
    requestAnimationFrame: (cb) => { nextFrame = cb; },
    KeyboardEvent: class { constructor(type, data) { this.type = type; this.code = data.code; } },
    CustomEvent: class { constructor(type, data) { this.type = type; this.detail = data.detail; } }
  };
  context.window = context;
  context.dispatchEvent = (event) => { if (event.type === 'keydown') keys.push(event.code); };
  const file = path.join(__dirname, '..', 'docs', 'projet', 'menu-et-accueil', 'js', 'commun', 'manette-menus.js');
  vm.runInNewContext(fs.readFileSync(file, 'utf8'), context);
  context.LastRefugeManette.attach({});
  const pad = (index) => ({
    index, id: 'Xbox', connected: true, mapping: 'standard', timestamp: index,
    axes: [0, 0], buttons: Array.from({ length: 17 }, (_, i) => ({ pressed: i === 13, value: i === 13 ? 1 : 0 }))
  });
  pads = [pad(0)]; nextFrame(100);
  pads = []; nextFrame(200);
  pads = [pad(0)]; nextFrame(300);
  pads = [pad(1)]; nextFrame(400);
  assert.deepEqual(keys, ['ArrowDown', 'ArrowDown', 'ArrowDown']);
});
