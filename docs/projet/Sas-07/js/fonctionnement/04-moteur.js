/* LAST REFUGE · XM — Escape room « Sas 07 » · Moteur : renderer, scène et caméra.
   Fichier chargé dans l’ordre par escape-room.js : il partage la portée globale des autres fichiers. */
'use strict';
/* ════════════════════════════════════════════════════════════════
   4. MOTEUR : renderer, scène, post-processing
   ════════════════════════════════════════════════════════════════ */
const app = document.getElementById('app');
// GPU dédié demandé au navigateur ; pas de tampon stencil (inutilisé) ni de copie du tampon d’image.
const renderer = new THREE.WebGLRenderer({
  antialias: false,
  stencil: false,
  preserveDrawingBuffer: false,
  powerPreference: 'high-performance'
});
/* Carte graphique réellement utilisée : si le navigateur dessine avec le processeur (accélération
   matérielle désactivée, pilote bloqué…), le jeu passe en mode PC peu puissant et prévient le joueur. */
const GPU_INFO = (() => {
  const gl = renderer.getContext();
  let name = '';
  try {
    const ext = gl.getExtension('WEBGL_debug_renderer_info');
    name = String(ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER));
  } catch (e) {}
  const software = /swiftshader|llvmpipe|softpipe|software|basic render|microsoft basic|mesa offscreen/i.test(name);
  return { name, software, maxTexture: gl.getParameter(gl.MAX_TEXTURE_SIZE) };
})();
window.lastRefugeGpu = GPU_INFO.name;
console.info('[gpu] ' + (GPU_INFO.name || 'inconnu') + (GPU_INFO.software ? ' (rendu logiciel)' : ''));
renderer.domElement.addEventListener('webglcontextlost', (event) => {
  event.preventDefault(); // autorise le navigateur à restaurer le contexte au lieu d’abandonner
  window.reportGameCrash(new Error('Le navigateur a perdu le contexte graphique WebGL (mémoire graphique saturée ou pilote réinitialisé). GPU : ' + (GPU_INFO.name || 'inconnu')), 'Rendu graphique');
});
renderer.domElement.addEventListener('webglcontextrestored', () => {
  renderer.shadowMap.needsUpdate = true;
  console.info('[gpu] contexte WebGL restauré');
});
const TOUCH =
  CONFIG.device.touch === 'auto'
    ? (typeof matchMedia === 'function' && matchMedia('(pointer:coarse)').matches) ||
      navigator.maxTouchPoints > 0
    : !!CONFIG.device.touch;
renderer.setPixelRatio(
  Math.min(devicePixelRatio, TOUCH ? CONFIG.device.pixelRatioMobile : CONFIG.device.pixelRatioDesktop)
);
renderer.shadowMap.enabled = !TOUCH || CONFIG.device.shadowsMobile;
renderer.shadowMap.type = THREE.PCFShadowMap;
renderer.shadowMap.autoUpdate = false;
renderer.shadowMap.needsUpdate = true; // ombres rafraîchies manuellement (1 image sur 2, voir loop)
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.25;
app.appendChild(renderer.domElement);
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x030403);
scene.fog = new THREE.FogExp2(0x070a08, 0.04); // brouillard atmosphérique
const camera = new THREE.PerspectiveCamera(CONFIG.fov, 1, 0.05, 420);
camera.rotation.order = 'YXZ';
scene.add(new THREE.HemisphereLight(0x778877, 0x221a14, CONFIG.light.ambient));
