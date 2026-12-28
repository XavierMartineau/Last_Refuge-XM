import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { ZONES, PORTE_PASSAGE, zoneDeSauvegarde } from '../docs/projet/Sas-07/01-zone-accueil/js/zones.mjs';

const racine = new URL('../docs/projet/Sas-07/01-zone-accueil/', import.meta.url);
const noms = (zone) => {
  const octets = readFileSync(new URL(ZONES[zone].glb.split('?')[0], racine));
  assert.equal(octets.length, ZONES[zone].octets, `taille de ${zone} à mettre à jour dans zones.mjs`);
  return new Set(JSON.parse(octets.subarray(20, 20 + octets.readUInt32LE(12))).nodes.map((n) => n.name));
};

test('chaque zone contient la porte de passage et mène à un repère existant', () => {
  for (const [nom, zone] of Object.entries(ZONES)) {
    assert.ok(noms(nom).has(PORTE_PASSAGE));
    assert.ok(noms(nom).has(zone.depart));
    assert.ok(noms(zone.vers).has(zone.arrivee));
    assert.equal(ZONES[zone.vers].vers, nom);
  }
});

test('les anciennes sauvegardes retrouvent leur zone d’après leur position', () => {
  const porte = -27.2;
  const zone = (position, reste) => zoneDeSauvegarde({ position, ...reste }, porte);
  assert.equal(zone([0, 0, 20]), 'accueil');
  assert.equal(zone([0, 0, -80], { echelle: 3.24 }), 'accueil');
  assert.equal(zone([0, 0, -100], { echelle: 3.24 }), 'bunker');
  assert.equal(zone([-60, -146, -38], { echelle: 3.24 }), 'bunker');
  assert.equal(zone([0, 0, 20], { zone: 'bunker' }), 'bunker');
  assert.equal(zone([0, 0, 20], { zone: 'inconnue' }), 'accueil');
});
