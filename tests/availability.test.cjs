const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const root = path.join(__dirname, '..', 'docs', 'projet');
const read = (...parts) => fs.readFileSync(path.join(root, ...parts), 'utf8');

test('le SAS-07 est sélectionnable en bêta et mène à la zone jouable', () => {
  const context = { window: {} };
  vm.runInNewContext(read('menu-et-accueil', 'js', 'commun', 'escape-rooms.js'), context);
  const selected = context.window.LAST_REFUGE_ESCAPE_ROOMS.find((room) => room.id === 'sas-07' && room.url);
  assert.equal(selected.name, 'SAS-07');
  assert.equal(selected.beta, true);
  const gamePath = path.resolve(root, 'menu-et-accueil', 'html', 'info', selected.url);
  assert.ok(fs.existsSync(gamePath));
  assert.match(fs.readFileSync(gamePath, 'utf8'), /js\/index\.js/);
  assert.ok(context.window.LAST_REFUGE_ESCAPE_ROOMS.filter((room) => room.id !== 'sas-07').every((room) => !room.url));
});

test('la page directe annonce l’indisponibilité sans charger le moteur', () => {
  const html = read('Sas-07', 'html', 'escape-room.html').replace(/<!--[\s\S]*?-->/g, '');
  assert.match(html, /Escape room temporairement indisponible/);
  assert.doesNotMatch(html, /<script[^>]+src="[^"]*escape-room\.js/);
});

test('les options ne proposent pas le test qui lance le Sas 07', () => {
  let options;
  const ui = { values: () => ({}) };
  const context = {
    window: {
      matchMedia: () => ({ matches: false, addEventListener() {} }),
      LastRefugeReglages: { mount: (_host, opts) => { options = opts; return ui; } }
    },
    document: { documentElement: { dataset: {} }, getElementById: () => ({ addEventListener() {} }) }
  };
  vm.runInNewContext(read('menu-et-accueil', 'js', 'options', 'index.js'), context);
  assert.equal(options.onBenchmark, undefined);
});
