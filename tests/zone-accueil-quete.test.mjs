import test from 'node:test';
import assert from 'node:assert/strict';
import { creerSuiviDecontamination } from '../docs/projet/Sas-07/01-zone-accueil/js/quete.mjs';

const sortie = { x: 0, z: -48.6, floorY: 0, width: 1.86 };
const entree = { x: 0, z: -42.6, floorY: 0, width: 1.86 };
const position = (z, x = 0, y = 0) => ({ x, y, z });

test('termine uniquement après la traversée vers le bunker', () => {
  const suivi = creerSuiviDecontamination(sortie, entree);
  assert.equal(suivi.avancer(position(-43)), false);
  assert.equal(suivi.avancer(position(-46)), false);
  assert.equal(suivi.avancer(position(-49)), true);
  assert.equal(suivi.avancer(position(-49)), false);
});

test('revenir vers le lobby ou passer hors du sas ne termine pas la quête', () => {
  const suivi = creerSuiviDecontamination(sortie, entree);
  assert.equal(suivi.avancer(position(-46)), false);
  assert.equal(suivi.avancer(position(-42)), false);
  assert.equal(suivi.avancer(position(-49)), false);
  assert.equal(suivi.avancer(position(-46, 3)), false);
  assert.equal(suivi.avancer(position(-49, 3)), false);
  assert.equal(suivi.avancer(position(-46, 0, 10)), false);
  assert.equal(suivi.avancer(position(-49, 0, 10)), false);
});

test('changer de point de départ ne valide pas un passage interrompu', () => {
  const suivi = creerSuiviDecontamination(sortie, entree);
  suivi.avancer(position(-46));
  suivi.reinitialiserPassage();
  assert.equal(suivi.avancer(position(-49)), false);
  suivi.avancer(position(-46));
  assert.equal(suivi.avancer(position(-49)), true);
});
