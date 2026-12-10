import test from 'node:test';
import assert from 'node:assert/strict';
import { creerEndurance } from '../docs/projet/Sas-07/01-zone-accueil/js/endurance.mjs';

test('la course épuise la réserve puis exige un relâchement', () => {
  const e = creerEndurance();
  e.avancer(15, true, true);
  assert.equal(e.etat.restant, 0);
  assert.equal(e.disponible(true), false);
  e.avancer(8, false, true);
  assert.equal(e.etat.restant, 15);
  assert.equal(e.disponible(true), false);
  e.avancer(0, false, false);
  assert.equal(e.disponible(true), true);
});

test('la réserve se recharge après trois secondes sans course', () => {
  const e = creerEndurance();
  e.avancer(5, true, true);
  e.avancer(2.5, false, false);
  assert.equal(e.etat.restant, 10);
  e.avancer(3, false, false);
  assert.equal(e.etat.restant, 15);
});
