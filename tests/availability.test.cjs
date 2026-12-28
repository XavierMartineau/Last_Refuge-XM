const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const root = path.join(__dirname, '..', 'docs', 'projet');
const read = (...parts) => fs.readFileSync(path.join(root, ...parts), 'utf8');

test('le SAS-07 est ouvert à tous en version finale et mène à la zone jouable', () => {
  const context = { window: {} };
  vm.runInNewContext(read('menu-et-accueil', 'js', 'commun', 'escape-rooms.js'), context);
  const selected = context.window.LAST_REFUGE_ESCAPE_ROOMS.find((room) => room.id === 'sas-07' && room.url);
  assert.equal(selected.name, 'SAS-07');
  assert.equal(selected.libre, true);
  assert.equal(selected.version, 'VERSION FINALE 01');
  const gamePath = path.resolve(root, 'menu-et-accueil', 'html', 'info', selected.url);
  assert.ok(fs.existsSync(gamePath));
  assert.match(fs.readFileSync(gamePath, 'utf8'), /js\/index\.js/);
  assert.ok(context.window.LAST_REFUGE_ESCAPE_ROOMS.filter((room) => room.id !== 'sas-07').every((room) => !room.url));
});

test('une salle libre ne nécessite pas de fiche, contrairement aux autres salles jouables', () => {
  const elements = {};
  const element = (id) => elements[id] ||= {
    addEventListener(type, handler) { this[type] = handler; },
    querySelector() { return { focus() {} }; }
  };
  const room = { id: 'sas-07', code: 'SAS 07', name: 'SAS-07', sector: '', difficulty: 4, rooms: 3, minutes: [40, 60], url: 'game.html', libre: true, version: 'VERSION FINALE 01', description: '', narration: '', tags: [] };
  const context = {
    window: {
      matchMedia: () => ({ matches: false }),
      afterlockPreferences: { load: () => ({}) },
      lastRefugeProgress: { load: () => ({ characterDone: false }) },
      LAST_REFUGE_ESCAPE_ROOMS: [room, { ...room, id: 'other', libre: false }]
    },
    document: { documentElement: { dataset: {} }, getElementById: element, querySelectorAll: () => [] },
    CSS: { escape: (value) => value }
  };
  vm.runInNewContext(read('menu-et-accueil', 'js', 'choix-salle', 'choix-salle.js'), context);
  assert.match(element('er-detail').innerHTML, /data-choose="sas-07"/);
  assert.match(element('er-detail').innerHTML, /VERSION FINALE 01/);
  element('er-list').click({ target: { closest: () => ({ dataset: { id: 'other' } }) } });
  assert.match(element('er-detail').innerHTML, /Terminez votre fiche/);
  assert.doesNotMatch(element('er-detail').innerHTML, /data-choose=/);
});

test('l’ancienne page renvoie vers la salle publiée sans charger l’ancien moteur', () => {
  const html = read('Sas-07', 'html', 'escape-room.html').replace(/<!--[\s\S]*?-->/g, '');
  assert.match(html, /href="\.\.\/01-zone-accueil\/index\.html"/);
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
