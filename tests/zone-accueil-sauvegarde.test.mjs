import test from 'node:test';
import assert from 'node:assert/strict';
import { creerSauvegardes } from '../docs/projet/Sas-07/01-zone-accueil/js/sauvegarde.mjs';
import { creerSuiviDecontamination } from '../docs/projet/Sas-07/01-zone-accueil/js/quete.mjs';

function stockage() {
  const valeurs = new Map();
  return {
    getItem: (cle) => valeurs.get(cle) ?? null,
    setItem: (cle, valeur) => valeurs.set(cle, valeur),
    removeItem: (cle) => valeurs.delete(cle)
  };
}

const etat = { version: 1, position: [1, 0, -2], yaw: 0.3, pitch: 0, terminee: false, dansZone: true, portes: [{ nom: 'porte', ouverte: true }] };

test('les sauvegardes sont séparées par nom et la suppression ne touche pas les autres', () => {
  const saves = creerSauvegardes(stockage());
  saves.enregistrer(' Alice ', etat);
  saves.enregistrer('Bob', { ...etat, position: [4, 0, 0] });
  assert.deepEqual(saves.lire('ALICE'), etat);
  saves.supprimer('alice');
  assert.equal(saves.lire('Alice'), null);
  assert.deepEqual(saves.lire('Bob').position, [4, 0, 0]);
  assert.throws(() => saves.lire('  '));
});

test('les sauvegardes corrompues et les erreurs de stockage ne sont pas masquées', () => {
  const store = stockage();
  const saves = creerSauvegardes(store);
  store.setItem('lastrefuge.sas07.zone01.alice', '{"version":1}');
  assert.throws(() => saves.lire('Alice'), /invalide/);
  assert.throws(() => saves.enregistrer('Alice', { ...etat, position: [NaN, 0, 0] }), /invalide/);
  assert.throws(() => creerSauvegardes({ setItem() { throw new Error('stockage plein'); } }).enregistrer('Alice', etat), /stockage plein/);
});

test('la traversée en cours et la quête terminée survivent à la reprise', () => {
  const bunker = { x: 0, z: -6, floorY: 0, width: 2 };
  const lobby = { x: 0, z: 0, floorY: 0, width: 2 };
  const premier = creerSuiviDecontamination(bunker, lobby);
  premier.avancer({ x: 0, y: 0, z: -3 });
  const suivant = creerSuiviDecontamination(bunker, lobby);
  suivant.restaurer(premier.etat());
  assert.equal(suivant.avancer({ x: 0, y: 0, z: -7 }), true);
  const termine = creerSuiviDecontamination(bunker, lobby);
  termine.restaurer(suivant.etat());
  assert.equal(termine.avancer({ x: 0, y: 0, z: -7 }), false);
  assert.equal(termine.etat().terminee, true);
});
