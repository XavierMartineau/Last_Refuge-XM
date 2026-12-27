/* Aperçu du modèle provisoire pendant la refonte du créateur. */
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { buildCharacter } from '../../../../assets/creation-personnage/personnage-base.js?v=20261204h';

const stage = document.getElementById('stage');
const loading = document.getElementById('stage-loading');
try {
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.setClearColor(0x000000, 0); // le décor vient de commun/decor.css
  stage.appendChild(renderer.domElement);
  const scene = new THREE.Scene();
  scene.add(new THREE.HemisphereLight(0xe4e9dc, 0x464039, 2));
  const light = new THREE.DirectionalLight(0xffe6c6, 2);
  light.position.set(2, 4, 3);
  scene.add(light);
  const character = buildCharacter();
  scene.add(character);
  const camera = new THREE.PerspectiveCamera(35, 1, 0.05, 30);
  camera.position.set(2, 1.65, 3.5);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.target.set(0, 0.9, 0);
  controls.enablePan = false;
  controls.minDistance = 1.4;
  controls.maxDistance = 7;
  controls.update();
  const resize = () => {
    const width = Math.max(1, stage.clientWidth), height = Math.max(1, stage.clientHeight);
    renderer.setSize(width, height, false);
    camera.aspect = width / height;
    camera.updateProjectionMatrix();
  };
  new ResizeObserver(resize).observe(stage);
  resize();
  const spin = document.getElementById('spin');
  spin.addEventListener('click', () => {
    controls.autoRotate = !controls.autoRotate;
    spin.setAttribute('aria-pressed', String(controls.autoRotate));
  });
  if (window.LastRefugeManette) {
    const spherical = new THREE.Spherical(), offset = new THREE.Vector3();
    window.LastRefugeManette.attach({
      spatial: () => true,
      onBack: () => {
        if (window.parent !== window) window.parent.postMessage({ type: 'afterlock-creator-close', done: false }, '*');
        else location.href = '../info/info.html';
      },
      onFrameAlways: (pad, { dt }) => {
        const x = pad.axes[2] || 0, y = pad.axes[3] || 0;
        if (Math.abs(x) < 0.15 && Math.abs(y) < 0.15) return;
        spherical.setFromVector3(offset.subVectors(camera.position, controls.target));
        spherical.theta -= x * dt * 2;
        spherical.phi = THREE.MathUtils.clamp(spherical.phi + y * dt * 2, 0.01, Math.PI - 0.01);
        camera.position.copy(offset.setFromSpherical(spherical).add(controls.target));
      }
    });
  }
  loading.hidden = true;
  function frame() {
    requestAnimationFrame(frame);
    controls.update();
    renderer.render(scene, camera);
  }
  frame();
} catch (error) {
  console.error('Chargement du modèle provisoire impossible :', error);
  loading.textContent = 'Chargement du modèle impossible. Vérifiez la connexion puis rechargez la page.';
}
