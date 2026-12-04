/* LAST REFUGE · XM — Escape room « Sas 07 » · Post-traitement : bloom et sortie.
   Fichier chargé dans l’ordre par escape-room.js : il partage la portée globale des autres fichiers. */
'use strict';
/* ════════════════════════════════════════════════════════════════
   11. POST-PROCESSING : rendu → bloom → sortie (tone mapping)
   ════════════════════════════════════════════════════════════════ */
const rt = new THREE.WebGLRenderTarget(innerWidth, innerHeight, {
  type: THREE.HalfFloatType,
  samples: TOUCH && !CONFIG.device.antialiasMobile ? 0 : (CONFIG.device.msaaDesktop ?? 2)
}); // MSAA dans le composer
const composer = new EffectComposer(renderer, rt);
composer.addPass(new RenderPass(scene, camera));
const firstPersonPass = new RenderPass(FP.scene, FP.camera);
firstPersonPass.clear = false;
firstPersonPass.clearDepth = true;
firstPersonPass.enabled = false;
composer.addPass(firstPersonPass);
const bloom = new UnrealBloomPass(new THREE.Vector2(innerWidth, innerHeight), 0.34, 0.4, 0.93);
composer.addPass(bloom);
bloom.enabled = !TOUCH || CONFIG.device.bloomMobile;
composer.addPass(new OutputPass());
const daltonien = new ShaderPass({
  uniforms: {
    tDiffuse: { value: null },
    row0: { value: new THREE.Vector3(1, 0, 0) },
    row1: { value: new THREE.Vector3(0, 1, 0) },
    row2: { value: new THREE.Vector3(0, 0, 1) }
  },
  vertexShader: 'varying vec2 vUv; void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
  fragmentShader: 'uniform sampler2D tDiffuse; uniform vec3 row0; uniform vec3 row1; uniform vec3 row2; varying vec2 vUv; void main() { vec4 c = texture2D(tDiffuse, vUv); gl_FragColor = vec4(clamp(vec3(dot(row0, c.rgb), dot(row1, c.rgb), dot(row2, c.rgb)), 0.0, 1.0), c.a); }'
});
daltonien.enabled = false;
composer.addPass(daltonien);
addEventListener('lastrefuge-daltonien', (event) => {
  const { active, matrix } = event.detail;
  daltonien.enabled = !!active;
  if (active) matrix.forEach((row, i) => daltonien.uniforms['row' + i].value.fromArray(row));
});
if (window.lastRefugeDaltonien) window.lastRefugeDaltonien.apply();
function resize() {
  const w = innerWidth,
    h = innerHeight;
  renderer.setSize(w, h);
  composer.setSize(w, h);
  camera.aspect = w / h;
  camera.fov = rig.fov = w / h < 1 ? CONFIG.device.fovPortrait : CONFIG.fov;
  camera.updateProjectionMatrix();
  canvasRect = null; // recalculé à la prochaine utilisation
}
// position du canvas mise en cache : la lire à chaque image forçait un recalcul de la page
let canvasRect = null;
const gameCanvasRect = () => canvasRect || (canvasRect = el.getBoundingClientRect());
addEventListener('resize', resize);
resize();
var invOpen = false,
  INV_LAST = [];
const INVD = [
  ['Carnet de mission', '📖', 'Mission en cours. Touche O pour l’ouvrir ou le fermer.'],
  ['Carte', '🪪', 'Carte magnétique : ouvre un lecteur du complexe.'],
  ['Badge', '🪪', 'Badge d’accès : à présenter à un lecteur.'],
  ['Clé', '🗝️', 'Ouvre un cadenas ou une serrure.'],
  ['Fusible', '🔌', 'Rétablit le courant dans un coffret électrique.'],
  ['Batterie', '🔋', 'À brancher dans un boîtier électrique.'],
  ['Plaque', '🏷️', 'Un matricule à retenir.']
];
function refreshInvFull() {
  try {
    const el = document.getElementById('invfull');
    if (!el || !invOpen) return;
    const it = INV_LAST,
      g = document.getElementById('ifg');
    g.innerHTML = it.length
      ? it
          .map((n) => {
            const d = INVD.find((x) => n.startsWith(x[0])) || [
              '',
              '📦',
              'Objet trouvé dans le complexe.'
            ];
            return (
              '<div class="card"><div class="g">' +
              d[1] +
              '</div><div><div class="n">' +
              n +
              '</div><div class="d">' +
              d[2] +
              '</div></div></div>'
            );
          })
          .join('')
      : '<div class="empty">Sac vide. Fouillez les casiers, les caisses et les bureaux.</div>';
    document.getElementById('ifm').innerHTML =
      '<h5>Mission principale · Secteur ' + String(State.room).padStart(2, '0') + '</h5><p class="ob">' + objectiveNow() + '</p>';
    document.getElementById('ifc').textContent = it.length + ' objet' + (it.length > 1 ? 's' : '');
  } catch (e) {}
}
function setInv(o) {
  const el = document.getElementById('invfull');
  if (!el) return;
  if (o && (modalOpen || State.doorExit)) return;
  if (!o && !invOpen) return;
  if (o && State.focus) release(true);
  invOpen = o;
  el.classList.toggle('on', o);
  modalOpen = o;
  SND.play('click');
  if (o) refreshInvFull();
}
document.getElementById('ifx').onclick = () => setInv(false);
document.getElementById('inv').onclick = () => setInv(true);
const objEl = document.getElementById('obj');
objEl.onclick = () => objEl.classList.toggle('min');
if (innerHeight < 480) objEl.classList.add('min');
addEventListener('keydown', (e) => {
  if (e.repeat) return;
  const K = CONTROLS.keys;
  if (K.inventory.includes(e.code)) {
    if (invOpen || !modalOpen) setInv(!invOpen);
  } else if (e.code === 'Escape' && invOpen) setInv(false);
  else if (K.objectives.includes(e.code) && !modalOpen) objEl.classList.toggle('min');
});
// ── perf : la résolution s’adapte toute seule à la puissance de l’appareil (CONFIG.device.pixelRatio* = résolution maximale)
const perf = {
  base: renderer.getPixelRatio(),
  s: 1,
  acc: 0,
  n: 0,
  last: performance.now(),
  cool: 3000,
  cut: false,
  lowEnd: false,
  textureSize: 0,
  renderScale: 100,
  beforeLowEnd: null
};
const BENCHMARK_DURATION = 30;
const performanceTest = { active: false, elapsed: 0, phaseElapsed: 0, frames: 0, slowFrames: 0, skip: true, results: [] };
const performanceTestPanel = document.getElementById('perf-test');
const performanceTestStatus = document.getElementById('perf-test-status');
const performanceTestProgress = document.getElementById('perf-test-progress');
function performanceTestStart(profiles, applyProfile, done) {
  Object.assign(performanceTest, { active: true, elapsed: 0, phaseElapsed: 0, frames: 0, slowFrames: 0, skip: true, results: [], profiles, applyProfile, done });
  const hardware = document.getElementById('perf-test-hardware');
  const t = window.LastRefugeLangue ? window.LastRefugeLangue.t : (text) => text;
  const gpu = GPU_INFO.name ? t('Rendu WebGL') + ' : ' + GPU_INFO.name : t('GPU non communiqué');
  const cores = Number.isFinite(navigator.hardwareConcurrency) && navigator.hardwareConcurrency > 0
    ? ' · ' + navigator.hardwareConcurrency + ' ' + t('cœurs logiques signalés') : '';
  const memory = Number.isFinite(navigator.deviceMemory) && navigator.deviceMemory > 0
    ? ' · ' + t('RAM approximative signalée') + ' : ' + navigator.deviceMemory + ' ' + t('Go') : '';
  hardware.textContent = gpu + ' · ' + t('Texture max.') + ' ' + GPU_INFO.maxTexture + ' px' + cores + memory;
  performanceTestProgress.value = 0;
  performanceTestPanel.hidden = false;
  applyProfile(profiles[0]);
  performanceTestStatus.textContent = t('Profil testé') + ' : ' + t(profiles[0].label) + ' · 30 s';
}
function performanceTestCancel() {
  performanceTest.active = false;
  performanceTestPanel.hidden = true;
}
function performanceTestPause() {
  if (performanceTest.active) {
    const t = window.LastRefugeLangue ? window.LastRefugeLangue.t : (text) => text;
    performanceTestStatus.textContent = t('Test en pause');
  }
  performanceTest.skip = true;
}
function performanceTestFrame(delta) {
  if (!performanceTest.active) return;
  if (performanceTest.skip) {
    performanceTest.skip = false;
    return;
  }
  performanceTest.elapsed += delta;
  performanceTest.phaseElapsed += delta;
  performanceTest.frames++;
  if (delta > 0.05) performanceTest.slowFrames++;
  const remaining = Math.max(0, Math.ceil(BENCHMARK_DURATION - performanceTest.elapsed));
  const profile = performanceTest.profiles[performanceTest.results.length];
  const t = window.LastRefugeLangue ? window.LastRefugeLangue.t : (text) => text;
  const status = t('Profil testé') + ' : ' + t(profile.label) + ' · ' + remaining + ' s';
  if (performanceTestStatus.textContent !== status) {
    performanceTestStatus.textContent = status;
    performanceTestProgress.value = Math.min(BENCHMARK_DURATION, performanceTest.elapsed);
  }
  if (performanceTest.phaseElapsed >= BENCHMARK_DURATION / performanceTest.profiles.length) {
    performanceTest.results.push({
      profile: profile.id, fps: performanceTest.frames / performanceTest.phaseElapsed,
      frames: performanceTest.frames, slowFrames: performanceTest.slowFrames
    });
    if (performanceTest.results.length === performanceTest.profiles.length) {
      const results = performanceTest.results;
      performanceTestProgress.value = BENCHMARK_DURATION;
      performanceTestCancel();
      performanceTest.done(results);
    } else {
      Object.assign(performanceTest, { phaseElapsed: 0, frames: 0, slowFrames: 0, skip: true });
      performanceTest.applyProfile(performanceTest.profiles[performanceTest.results.length]);
    }
  }
}
const textureSources = new Map();
function applyTextureQuality() {
  const limit = perf.lowEnd ? Math.min(perf.textureSize || Infinity, 512) : perf.textureSize;
  const textures = new Set();
  scene.traverse((object) => {
    for (const material of [].concat(object.material || []))
      for (const value of Object.values(material)) if (value && value.isTexture) textures.add(value);
  });
  for (const texture of textures) {
    let sources = textureSources.get(texture);
    if (!sources) {
      const image = texture.image;
      const drawable = image instanceof HTMLImageElement || image instanceof HTMLCanvasElement ||
        (typeof ImageBitmap !== 'undefined' && image instanceof ImageBitmap) ||
        (typeof OffscreenCanvas !== 'undefined' && image instanceof OffscreenCanvas);
      if (!drawable || texture.isRenderTargetTexture ||
          !image.width || !image.height) continue;
      sources = { original: texture.source, reduced: null, limit: 0 };
      textureSources.set(texture, sources);
    }
    const image = sources.original.data;
    const size = Math.max(image.width, image.height);
    if (limit && size > limit && sources.limit !== limit) {
      const scale = limit / size;
      const canvas = document.createElement('canvas');
      canvas.width = Math.max(1, Math.round(image.width * scale));
      canvas.height = Math.max(1, Math.round(image.height * scale));
      const context = canvas.getContext('2d');
      if (!context) throw new Error('Impossible de réduire les textures : canevas 2D indisponible.');
      context.drawImage(image, 0, 0, canvas.width, canvas.height);
      sources.reduced = new THREE.Source(canvas);
      sources.limit = limit;
    }
    const source = limit && size > limit ? sources.reduced : sources.original;
    if (texture.source !== source) {
      texture.source = source;
      texture.dispose();
      texture.needsUpdate = true;
    }
  }
}
function setViewDistance(distance) {
  const far = Math.max(40, Math.min(420, Number(distance) || 180));
  if (perf.lowEnd) perf.beforeLowEnd.cameraFar = far;
  camera.far = perf.lowEnd ? Math.min(far, 60) : far;
  camera.updateProjectionMatrix();
}
function perfApply() {
  const pr = perf.base * (perf.renderScale / 100) * perf.s;
  renderer.setPixelRatio(pr);
  composer.setPixelRatio(pr);
  resize();
  perf.cool = perf.lowEnd ? 2000 : 3500;
  if (perf.s <= 0.6 && !perf.cut) {
    perf.cut = true;
    flash.castShadow = false;
  }
} // dernier recours : plus d’ombre pour la lampe
function setLowEndMode(enabled) {
  enabled = !!enabled;
  if (perf.lowEnd === enabled) return;
  if (enabled) {
    perf.beforeLowEnd = {
      s: perf.s, cut: perf.cut, flashShadow: flash.castShadow,
      shadows: renderer.shadowMap.enabled, bloom: bloom.enabled,
      cameraFar: camera.far,
      localLights: scene.children.filter((object) => object.isLight && object.distance > 0)
    };
    perf.lowEnd = true;
    perf.s = Math.min(perf.s, 0.4);
    perfApply();
    renderer.shadowMap.enabled = false;
    bloom.enabled = false;
    camera.far = Math.min(camera.far, 60);
  } else {
    const previous = perf.beforeLowEnd;
    perf.lowEnd = false;
    perf.s = previous.s;
    perfApply();
    perf.cut = previous.cut;
    flash.castShadow = previous.flashShadow;
    renderer.shadowMap.enabled = previous.shadows;
    bloom.enabled = previous.bloom;
    camera.far = previous.cameraFar;
    perf.beforeLowEnd = null;
  }
  applyTextureQuality();
  camera.updateProjectionMatrix();
  scene.traverse((object) => {
    if (object.material) [].concat(object.material).forEach((material) => { material.needsUpdate = true; });
  });
  perf.acc = 0;
  perf.n = 0;
  perf.last = performance.now();
}
function renderGame() {
  if (!perf.lowEnd) {
    composer.render();
    return;
  }
  const far = Math.min(perf.beforeLowEnd.cameraFar, 60);
  if (camera.far !== far) {
    camera.far = far;
    camera.updateProjectionMatrix();
  }
  const hiddenLights = [];
  for (const light of perf.beforeLowEnd.localLights) {
    const range = far + light.distance;
    if (light.visible && light.position.distanceToSquared(camera.position) > range * range) {
      light.visible = false;
      hiddenLights.push(light);
    }
  }
  const autoClear = renderer.autoClear;
  try {
    if (daltonien.enabled) {
      composer.render();
    } else {
      renderer.autoClear = true;
      renderer.render(scene, camera);
      if (firstPersonPass.enabled) {
        renderer.autoClear = false;
        renderer.clearDepth();
        renderer.render(FP.scene, FP.camera);
      }
    }
  } finally {
    hiddenLights.forEach((light) => { light.visible = true; });
    renderer.autoClear = autoClear;
  }
}
function perfTick() {
  const now = performance.now(),
    d = now - perf.last;
  perf.last = now;
  if (document.hidden || d > 400 || modalOpen || performanceTest.active) return;
  perf.acc += d;
  perf.n++;
  perf.cool -= d;
  if (perf.n >= (perf.lowEnd ? 30 : 90)) {
    const avg = perf.acc / perf.n;
    perf.acc = 0;
    perf.n = 0;
    if (perf.cool <= 0) {
      if (perf.lowEnd) {
        if (avg > 33 && perf.s > 0.25) {
          perf.s = Math.max(0.25, perf.s - 0.1);
          perfApply();
        } else if (avg < 19 && perf.s < 0.4) {
          perf.s = Math.min(0.4, perf.s + 0.05);
          perfApply();
        }
      } else if (avg > 21) {
        if (perf.s > 0.4) {
          perf.s = Math.max(0.4, perf.s - 0.2);
          perfApply();
        }
      } else if (avg < 14) {
        if (perf.s < 1) {
          perf.s = Math.min(1, perf.s + 0.1);
          perfApply();
        }
      }
    }
  }
}
