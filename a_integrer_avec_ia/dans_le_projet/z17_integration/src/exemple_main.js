// Exemple minimal d'intégration (à adapter : ton jeu a sûrement déjà sa scène, sa caméra et sa boucle).
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { loadZ17 } from './z17/z17_scene.js';

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5)); renderer.setSize(innerWidth, innerHeight);
renderer.toneMapping = THREE.ACESFilmicToneMapping; document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene(); scene.background = new THREE.Color(0x050505);
scene.fog = new THREE.FogExp2(0x0a0908, 0.0045);
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.18;
scene.add(new THREE.HemisphereLight(0x8899aa, 0x221a14, 0.35));

const camera = new THREE.PerspectiveCamera(70, innerWidth / innerHeight, 0.1, 600);

const z17 = await loadZ17({
  url: '/assets/hall_principal.glb', scene, camera, renderer,
  perfTextures: false,                                   // true = textures allégées (PC faibles)
  ui: { message: (titre, texte) => console.log(`[${titre}] ${texte}`) },
});

// point de départ : dans le couloir des cellules (échelle x2 : yeux à ~3.3 unités du sol)
const start = z17.spawn('Spawn_Cellules_Milieu');
camera.position.copy(start).add(new THREE.Vector3(0, 3.3, 0));

// clic au centre de l'écran (viseur FPS) — distance max ~5 m réels = 10 unités
addEventListener('mousedown', () => z17.click(new THREE.Vector2(0, 0), 10));

const clock = new THREE.Clock();
renderer.setAnimationLoop(() => { const dt = Math.min(clock.getDelta(), .05); z17.update(dt); renderer.render(scene, camera); });
addEventListener('resize', () => { camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix(); renderer.setSize(innerWidth, innerHeight); });

// ---------------------------------------------------------------------------------
// ARÈNE FINALE + PORTES DE NIVEAUX — voir CLAUDE.md sections 10 et 11.
// Dans le vrai jeu, remplacer loadZ17 ci-dessus par Z17Levels (gère complexe ⇄ arène, retour, état, optimisations) :
//
// import { Z17Levels } from './z17/z17_levels.js';
// const levels = new Z17Levels({ renderer, camera, player: {...}, weapon: {...}, ui: {...},
//   hooks: { onSceneChange: s => { activeScene = s; }, onPreviousLevel: () => {...}, onNextLevel: () => {...} } });
// await levels.start('complexe');
// boucle : levels.update(dt); renderer.render(levels.scene, camera);   action : levels.click(new THREE.Vector2(0, 0));
// ---------------------------------------------------------------------------------
