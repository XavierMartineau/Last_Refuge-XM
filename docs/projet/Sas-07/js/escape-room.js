/* LAST REFUGE · XM — Escape room « Sas 07 » : chargeur.
   1. importe three.js et ses modules complémentaires, puis la bibliothèque du personnage (assets/creation-personnage) ;
   2. attend les polices utilisées par les textures ;
   3. exécute les fichiers du jeu dans l’ordre (ils partagent la même portée globale). */
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { acceleratedRaycast, computeBoundsTree } from 'three-mesh-bvh';
import { AutoDoors } from '../01-zone-accueil/src/z17_autodoors.js';
import * as CL from '../../../assets/creation-personnage/personnage_armes.js?v=20261126l';

Object.assign(window, {
  THREE,
  EffectComposer,
  RenderPass,
  UnrealBloomPass,
  OutputPass,
  ShaderPass,
  RoomEnvironment,
  RoundedBoxGeometry,
  GLTFLoader,
  AutoDoors,
  acceleratedRaycast,
  computeBoundsTree,
  CL
});
const loading = document.getElementById('game-loading');
const loadingStatus = document.getElementById('game-load-status');
const loadingProgress = document.getElementById('game-load-progress');
function progress(label, done, total) {
  const text = window.LastRefugeLangue ? window.LastRefugeLangue.t(label) : label;
  if (Number.isFinite(done) && Number.isFinite(total) && total > 0) {
    loadingStatus.textContent = text + ' ' + Math.round(Math.min(done, total) / total * 100) + ' %';
    loadingProgress.max = total;
    loadingProgress.value = Math.min(done, total);
  } else {
    loadingStatus.textContent = text;
    loadingProgress.removeAttribute('value');
  }
}
const waitForPaint = () => new Promise((resolve) => requestAnimationFrame(() => setTimeout(resolve, 0)));
function blockGameKeys(event) {
  if (loading.contains(event.target)) return;
  event.preventDefault();
  event.stopImmediatePropagation();
}
window.addEventListener('keydown', blockGameKeys, true);
window.addEventListener('keyup', blockGameKeys, true);

export const FICHIERS = [
  'fonctionnement/01-configuration.js',
  'fonctionnement/04-moteur.js',
  'fonctionnement/05-objets-interactifs.js',
  '../01-zone-accueil/integration.js',
  'fonctionnement/08-camera.js',
  'fonctionnement/09-son.js',
  'commandes/10-controles.js',
  'fonctionnement/11-lampe-torche.js',
  'fonctionnement/12-raycasting.js',
  'hud/13-hud.js',
  'hud/15-carnet-mission.js',
  'personnage/17-personnage-joueur.js',
  'fonctionnement/18-post-traitement.js',
  'fonctionnement/19-boucle.js',
  'hud/20-visionneuse-objets.js',
  'fonctionnement/21-dev-mode.js',
  'commandes/22-reglages-manette.js'
];

try {
  progress('Chargement des polices et des éléments d’interface…');
  await waitForPaint();
  if (document.fonts) await Promise.race([
    Promise.all(
      [
        '700 30px Caveat',
        '30px "Special Elite"',
        '30px "Rock Salt"',
        '700 30px "Stardos Stencil"',
        '30px VT323'
      ].map((f) => document.fonts.load(f))
    ),
    new Promise((r) => setTimeout(r, 3500))
  ]);

// Les fichiers sont lus puis exécutés comme un seul script, dans l’ordre :
// les fonctions déclarées plus loin restent utilisables plus haut (comme dans le fichier d’origine).
const base = new URL('./', import.meta.url);
const version = new URL(import.meta.url).searchParams.get('v');
let loaded = 0;
progress('Téléchargement des fichiers du jeu…', 0, FICHIERS.length);
const sources = await Promise.all(
  FICHIERS.map(async (f) => {
    const url = new URL(f, base);
    if (version) url.searchParams.set('v', version);
    let source = null, failure = null;
    for (let attempt = 0; attempt < 3 && source === null; attempt++) {
      try {
        if (attempt) await new Promise((r) => setTimeout(r, 600 * attempt));
        const r = await fetch(url);
        if (!r.ok) throw new Error('Chargement impossible : ' + f + ' (' + r.status + ')');
        source = await r.text();
      } catch (error) {
        failure = error;
      }
    }
    if (source === null) throw failure;
    progress('Fichiers du jeu : ' + ++loaded + ' / ' + FICHIERS.length + ' · ' + f, loaded, FICHIERS.length);
    return '\n/* ===== ' + f + ' ===== */\n' + source;
  })
);
progress('Préparation du jeu…');
await waitForPaint();
const jeu = document.createElement('script');
jeu.textContent =
  "'use strict';" + sources.join('\n') + '\n//# sourceURL=' + new URL('sas-07-jeu.js', base).href;
let startupError = null;
const captureStartupError = (event) => { startupError = event.error || new Error(event.message); };
window.addEventListener('error', captureStartupError);
try {
  document.body.appendChild(jeu);
} finally {
  window.removeEventListener('error', captureStartupError);
}
if (startupError) throw startupError;
if (typeof window.prepareSas07 !== 'function' || typeof window.startSas07 !== 'function')
  throw new Error('Initialisation du jeu incomplète.');
await window.prepareSas07(progress);
const displaySettings = window.LastRefugeReglages;
if (displaySettings && displaySettings.wantsFullscreen(displaySettings.load().displayMode)) {
  const target = displaySettings.displayTarget();
  if (target.ownerDocument.fullscreenElement !== target) {
    const fullscreen = document.getElementById('game-load-fullscreen');
    const windowed = document.getElementById('game-load-windowed');
    progress('Le jeu est prêt. Choisissez son mode d’affichage.');
    fullscreen.hidden = false;
    windowed.hidden = false;
    fullscreen.focus();
    await new Promise((resolve) => {
      fullscreen.addEventListener('click', () => {
        displaySettings.applyDisplay(displaySettings.load().displayMode, target).then(resolve).catch((error) => {
          console.warn('Plein écran indisponible :', error);
          progress('Plein écran indisponible. Continuez en fenêtre ou réessayez.');
        });
      });
      windowed.addEventListener('click', resolve);
    });
  }
}
loading.hidden = true;
window.removeEventListener('keydown', blockGameKeys, true);
window.removeEventListener('keyup', blockGameKeys, true);
window.startSas07();
const currentUrl = new URL(location.href);
if (currentUrl.searchParams.get('benchmark') === '1') {
  currentUrl.searchParams.delete('benchmark');
  history.replaceState(history.state, '', currentUrl.href);
  window.startGraphicsBenchmark();
}
document.documentElement.dataset.ready = '1';
} catch (error) {
  console.error('Chargement du jeu impossible :', error);
  window.reportGameCrash(error, 'Chargement du jeu');
  progress('Chargement impossible : ' + error.message + '. Vérifiez la connexion et réessayez.');
  document.getElementById('game-load-retry').hidden = false;
}
