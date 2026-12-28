import test from 'node:test';
import assert from 'node:assert/strict';
import { creerSons } from '../docs/projet/Sas-07/01-zone-accueil/js/sons.mjs';

test('les effets respectent les volumes et le souffle ne s’entend que pendant la course', () => {
  const previousAudio = globalThis.Audio;
  const previousLocation = globalThis.location;
  const instances = [];
  globalThis.location = { href: 'http://localhost/docs/projet/Sas-07/01-zone-accueil/' };
  globalThis.Audio = class {
    constructor(url) { this.url = url; this.paused = true; instances.push(this); }
    addEventListener() {}
    play() { this.paused = false; return Promise.resolve(); }
    pause() { this.paused = true; }
  };
  try {
    const reglages = { master: 50, sfx: 40 };
    const sons = creerSons(() => reglages);
    sons.courir(false);
    assert.equal(instances.length, 0);
    sons.courir(true);
    assert.equal(instances[0].paused, false);
    sons.jouer('step');
    assert.equal(instances[0].volume, 0.2);
    assert.equal(instances[1].volume, 0.2);
    assert.equal(instances[0].loop, true);
    assert.match(instances[1].url.href, /assets\/audio\/sound-effects\/mechanics\/step\.wav$/);
    reglages.sfx = 0;
    sons.actualiser();
    assert.equal(instances[0].volume, 0);
    sons.courir(false);
    assert.equal(instances[0].paused, true);
    sons.courir(true);
    assert.equal(instances[0].paused, false);
    sons.suspendre();
    assert.equal(instances[0].paused, true);
  } finally {
    globalThis.Audio = previousAudio;
    globalThis.location = previousLocation;
  }
});
