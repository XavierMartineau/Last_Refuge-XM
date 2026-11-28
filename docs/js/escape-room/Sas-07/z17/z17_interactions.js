// =====================================================================================
//  Z-17 — Système d'interaction unifié (cadenas, portes, coffres, leviers, caméras)
//  Fonctionne avec la scène Three.js chargée depuis hall_principal.glb (échelle x2 : hall 60 x 48 x 32 m, objets x2).
//  ► Tout se règle dans INTERACTIVE_CONFIG ci-dessous : ajoute / renomme / ajuste les entrées.
// =====================================================================================
import * as THREE from 'three';
/* UTILISATION (dans ton projet) :
   import { InteractionManager } from './z17_interactions.js';
   const im = new InteractionManager({ scene, camera, renderer,
     ui: { message: (t, s) => …, askCode: label => Promise<string|null>, onInventory: items => …, flyTo: (pos, target) => … } }).init();
   // clic : im.pick(ndcVector2)  ou  im.handleObject(hit.object, hit.distance)
   // boucle : im.update(deltaSeconds)   — avant le rendu
   // API : im.activate(id) · im.unlock(id) · im.selectCamera(id) · im.viewCamera(id) · im.getState() · im.setState(s) · im.list()
   // événements : im.on('change', ({id, state}) => …) · im.on('camera', e => …)
*/

// -------------------------------------------------------------------------------------
//  CONFIGURATION CENTRALE
//  Champs communs : id (unique), type, meshName (nom du nœud dans le .glb), state, label
//  lockedBy   : id d'un cadenas qui bloque l'élément tant qu'il est 'locked'
//  requires   : { lever: 'id_levier', state: 'on' }  → condition d'alimentation
//  panelButton: nom d'un bouton de panneau qui déclenche l'élément à distance
//  panelLed   : nom d'une LED de panneau synchronisée avec l'état
//  maxDistance: distance max (m) pour interagir au clic (mode proximité) — null = illimité
//  aliases    : autres nœuds cliquables qui déclenchent le même élément
// -------------------------------------------------------------------------------------
export const INTERACTIVE_CONFIG = [
  // ---------------- CADENAS (lock) : unlock.by = 'click' | 'key' | 'code' | 'action'
  { id: 'cadenas_serveurs', type: 'lock', meshName: 'Cadenas_Porte_Serveurs', state: 'locked',
    label: 'Cadenas — salle serveurs', unlock: { by: 'code', code: '0417' }, targetId: 'porte_serveurs' },
  { id: 'cadenas_archives', type: 'lock', meshName: 'Cadenas_Armoire_Archives', state: 'locked',
    label: 'Cadenas — armoire archives', unlock: { by: 'key', item: 'cle_archives' }, targetId: 'porte_archives' },
  { id: 'cadenas_coffre', type: 'lock', meshName: 'Cadenas_Coffre_Commandement', state: 'locked',
    label: 'Cadenas — coffre de commandement', unlock: { by: 'code', code: '8427' }, targetId: 'coffre_commandement' },

  // ---------------- PORTES (door) : motion.kind = 'rotate' (axis, angle rad) | 'slide' (offset [x,y,z])
  { id: 'porte_poste_central', type: 'door', meshName: 'Porte_Obs_Central', state: 'closed', label: 'Porte du poste central',
    motion: { kind: 'slide', offset: [-2.2, 0, 0] }   /* déjà à l'échelle */, panelButton: 'Bouton_Acces_01', panelLed: 'LED_Acces_01' },
  { id: 'porte_serveurs', type: 'door', meshName: 'Porte_Salle_Serveurs', state: 'closed', label: 'Porte salle serveurs',
    motion: { kind: 'rotate', axis: 'y', angle: -1.5 }, lockedBy: 'cadenas_serveurs', panelButton: 'Bouton_Acces_02', panelLed: 'LED_Acces_02' },
  { id: 'porte_archives', type: 'door', meshName: 'Porte_Armoire_Archives', state: 'closed', label: 'Armoire des archives',
    motion: { kind: 'rotate', axis: 'y', angle: -1.6 }, lockedBy: 'cadenas_archives', panelButton: 'Bouton_Acces_03', panelLed: 'LED_Acces_03' },
  { id: 'porte_couloir_g', type: 'door', meshName: 'Couloir_Porte_Entree_G', state: 'closed', label: 'Grille couloir des cellules',
    motion: { kind: 'rotate', axis: 'y', angle: 1.45 }, requires: { lever: 'secteur_cellules', state: 'on' }, panelButton: 'Bouton_Acces_04', panelLed: 'LED_Acces_04' },
  { id: 'porte_couloir_d', type: 'door', meshName: 'Couloir_Porte_Entree_D', state: 'closed', label: 'Grille couloir des cellules',
    motion: { kind: 'rotate', axis: 'y', angle: -1.45 }, requires: { lever: 'secteur_cellules', state: 'on' }, panelButton: 'Bouton_Acces_04' },
  { id: 'porte_blindee_g', type: 'door', meshName: 'HeavyBlastDoor_G', state: 'closed', label: 'Porte blindée du sas',
    motion: { kind: 'rotate', axis: 'y', angle: -1.35 }, requires: { lever: 'secteur_ventilation', state: 'on' }, panelButton: 'Bouton_Acces_05', panelLed: 'LED_Acces_05',
    aliases: ['HeavyBlastDoor_Verrou'], spin: { meshName: 'HeavyBlastDoor_Verrou', axis: 'x', angle: Math.PI * 2, duration: 1.2 } },
  { id: 'porte_blindee_d', type: 'door', meshName: 'HeavyBlastDoor_D', state: 'closed', label: 'Porte blindée du sas',
    motion: { kind: 'rotate', axis: 'y', angle: 1.35 }, requires: { lever: 'secteur_ventilation', state: 'on' }, panelButton: 'Bouton_Acces_05', aliases: ['HeavyBlastDoor_Verrou'] },
  { id: 'porte_vault', type: 'door', meshName: 'Vault_Porte', state: 'closed', label: 'Vault — sortie finale',
    motion: { kind: 'rotate', axis: 'y', angle: -1.7, duration: 2.6 }, requires: { lever: 'secteur_vault', state: 'on' }, panelButton: 'Bouton_Acces_06', panelLed: 'LED_Acces_06',
    aliases: ['Vault_Panneau_Controle'], spin: { meshName: 'Vault_Volant', axis: 'x', angle: Math.PI * 4, duration: 2.4 } },
  // portes des salles latérales + entrée principale (pivot = charnière dans le .glb, angle = extras.swing)
  { id: 'porte_radio', type: 'door', meshName: 'Zone_07_Salle_Radio_Porte', state: 'closed', label: 'Salle radio',
    motion: { kind: 'rotate', axis: 'y', angle: 'fromModel' }, aliases: ['Zone_07_Salle_Radio_Porte_Clavier'] },
  { id: 'porte_poste2', type: 'door', meshName: 'Zone_04_Poste_Commande_2_Porte', state: 'closed', label: 'Poste de commande 2',
    motion: { kind: 'rotate', axis: 'y', angle: 'fromModel' }, aliases: ['Zone_04_Poste_Commande_2_Porte_Clavier'] },
  { id: 'porte_armurerie', type: 'door', meshName: 'Zone_05_Armurerie_Porte', state: 'closed', label: 'Armurerie',
    motion: { kind: 'rotate', axis: 'y', angle: 'fromModel' }, aliases: ['Zone_05_Armurerie_Porte_Clavier'] },
  { id: 'porte_local_elec', type: 'door', meshName: 'Zone_06_Local_Electrique_Porte', state: 'closed', label: 'Local électrique',
    motion: { kind: 'rotate', axis: 'y', angle: 'fromModel' }, aliases: ['Zone_06_Local_Electrique_Porte_Clavier'] },
  { id: 'porte_entree_g', type: 'door', meshName: 'Porte_Blindee_G', state: 'closed', label: 'Entrée principale',
    motion: { kind: 'rotate', axis: 'y', angle: 'fromModel', duration: 2.2 }, aliases: ['Porte_Entree_Clavier'] },
  { id: 'porte_entree_d', type: 'door', meshName: 'Porte_Blindee_D', state: 'closed', label: 'Entrée principale',
    motion: { kind: 'rotate', axis: 'y', angle: 'fromModel', duration: 2.2 }, aliases: ['Porte_Entree_Clavier'] },
  // ---- Zone 10 : complexe TRANS-COM (1er étage, mur gauche)
  { id: 'porte_tunnel_hall_g', type: 'door', meshName: 'Porte_Tunnel_Hall_G', state: 'closed', label: 'Tunnel TRANS-COM',
    motion: { kind: 'rotate', axis: 'y', angle: 'fromModel', duration: 2.0 }, aliases: ['Porte_Tunnel_Hall_Clavier'] },
  { id: 'porte_tunnel_hall_d', type: 'door', meshName: 'Porte_Tunnel_Hall_D', state: 'closed', label: 'Tunnel TRANS-COM',
    motion: { kind: 'rotate', axis: 'y', angle: 'fromModel', duration: 2.0 } },
  { id: 'porte_tunnel_comms_g', type: 'door', meshName: 'Porte_Tunnel_Comms_G', state: 'closed', label: 'Couloir T-01',
    motion: { kind: 'rotate', axis: 'y', angle: 'fromModel', duration: 2.0 } },
  { id: 'porte_tunnel_comms_d', type: 'door', meshName: 'Porte_Tunnel_Comms_D', state: 'closed', label: 'Couloir T-01',
    motion: { kind: 'rotate', axis: 'y', angle: 'fromModel', duration: 2.0 } },
  { id: 'porte_t02_serveurs', type: 'door', meshName: 'Porte_T02_Serveurs', state: 'closed', label: 'T-02 Serveurs',
    motion: { kind: 'rotate', axis: 'y', angle: 'fromModel' }, aliases: ['Porte_T02_Serveurs_Clavier'] },
  { id: 'porte_radio_comms', type: 'door', meshName: 'Porte_Radio_Comms', state: 'closed', label: 'Poste radio',
    motion: { kind: 'rotate', axis: 'y', angle: 'fromModel' }, aliases: ['Porte_Radio_Comms_Clavier'] },
  { id: 'porte_atelier', type: 'door', meshName: 'Porte_Atelier', state: 'closed', label: 'Atelier',
    motion: { kind: 'rotate', axis: 'y', angle: 'fromModel' }, aliases: ['Porte_Atelier_Clavier'] },
  { id: 'porte_dortoir', type: 'door', meshName: 'Porte_Dortoir', state: 'closed', label: 'Dortoir',
    motion: { kind: 'rotate', axis: 'y', angle: 'fromModel' }, aliases: ['Porte_Dortoir_Clavier'] },
  { id: 'porte_coffre_t03', type: 'door', meshName: 'Porte_Coffre_T03', state: 'closed', label: 'Porte coffre T-03',
    motion: { kind: 'rotate', axis: 'y', angle: 'fromModel', duration: 2.6 }, aliases: ['Porte_Coffre_T03_Volant', 'Panneau_Porte_Coffre'] },
  { id: 'porte_exterieur_sat1_g', type: 'door', meshName: 'Porte_Exterieur_SAT1_G', state: 'closed', label: 'Sortie SAT-1',
    motion: { kind: 'rotate', axis: 'y', angle: 'fromModel', duration: 2.2 } },
  { id: 'porte_exterieur_sat1_d', type: 'door', meshName: 'Porte_Exterieur_SAT1_D', state: 'closed', label: 'Sortie SAT-1',
    motion: { kind: 'rotate', axis: 'y', angle: 'fromModel', duration: 2.2 } },
  // ---- Zone 8 : infirmerie / décontamination / quarantaine
  { id: 'porte_decon_hall_g', type: 'door', meshName: 'Porte_Decontamination_Hall_G', state: 'closed', label: 'Décontamination D-1',
    motion: { kind: 'rotate', axis: 'y', angle: 'fromModel' }, aliases: ['Porte_Decontamination_Clavier'] },
  { id: 'porte_decon_hall_d', type: 'door', meshName: 'Porte_Decontamination_Hall_D', state: 'closed', label: 'Décontamination D-1',
    motion: { kind: 'rotate', axis: 'y', angle: 'fromModel' } },
  { id: 'porte_decon_salle_g', type: 'door', meshName: 'Porte_Decontamination_Salle_G', state: 'closed', label: 'Infirmerie',
    motion: { kind: 'rotate', axis: 'y', angle: 'fromModel' } },
  { id: 'porte_decon_salle_d', type: 'door', meshName: 'Porte_Decontamination_Salle_D', state: 'closed', label: 'Infirmerie',
    motion: { kind: 'rotate', axis: 'y', angle: 'fromModel' } },
  { id: 'porte_quarantaine', type: 'door', meshName: 'Porte_Quarantaine', state: 'closed', label: 'Quarantaine',
    motion: { kind: 'rotate', axis: 'y', angle: 'fromModel', duration: 1.8 }, aliases: ['Porte_Quarantaine_Clavier'] },
  { id: 'porte_cellule_quarantaine', type: 'door', meshName: 'Porte_Cellule_Quarantaine', state: 'closed', label: 'Cellule vitrée',
    motion: { kind: 'slide', offset: [0, 0, 3.6] } },
  { id: 'porte_reserve_medicale', type: 'door', meshName: 'Porte_Reserve_Medicale', state: 'closed', label: 'Réserve médicale',
    motion: { kind: 'rotate', axis: 'y', angle: 'fromModel' }, aliases: ['Porte_Reserve_Medicale_Clavier'] },
  // cellules : génère C-01 … C-15 (ouvertes au clic, sans condition — ajoute lockedBy/requires si besoin)
  ...Array.from({ length: 15 }, (_, i) => {
    const n = String(i + 1).padStart(2, '0');
    return { id: `cellule_c${n}`, type: 'door', meshName: `Cellule_C${n}_Porte`, state: 'closed', label: `Cellule C-${n}`,
      motion: { kind: 'rotate', axis: 'y', angle: 'fromModel' } };          // 'fromModel' = extras.swing du .glb
  }),

  // ---------------- COFFRES (chest) : contents → objets donnés à l'inventaire à la 1re ouverture
  { id: 'coffre_commandement', type: 'chest', meshName: 'Coffre_Commandement', lidName: 'Coffre_Commandement_Couvercle', state: 'closed',
    label: 'Coffre de commandement', lockedBy: 'cadenas_coffre', motion: { kind: 'rotate', axis: 'x', angle: -1.9 },
    contents: [{ item: 'cle_archives', label: 'Clé des archives' }] },
  { id: 'caisse_fusibles', type: 'chest', meshName: 'Caisse_Fusibles', lidName: 'Caisse_Fusibles_Couvercle', state: 'closed',
    label: 'Caisse de fusibles', motion: { kind: 'rotate', axis: 'x', angle: -1.9 }, contents: [{ item: 'fusible_30a', label: 'Fusible 30A' }] },

  // ---------------- LEVIERS d'alimentation (lever) : conditions 'requires' des autres éléments
  ...[['secteur_poste', 'Poste commande', 'on'], ['secteur_cellules', 'Cellules', 'on'], ['secteur_cameras', 'Caméras', 'on'],
      ['secteur_ventilation', 'Ventilation', 'on'], ['secteur_infirmerie', 'Infirmerie', 'off'], ['secteur_vault', 'Vault', 'off']]
    .map(([id, label, state], i) => ({ id, type: 'lever', meshName: `Levier_Secteur_0${i + 1}`, panelLed: `LED_Secteur_0${i + 1}`, state, label: `Secteur ${label}`,
      ...(id === 'secteur_vault' ? { requiresItem: 'fusible_30a' } : {}) })),

  // ---------------- CAMÉRAS de surveillance (camera) : flux rendu en direct sur l'écran du panneau
  ...[['cam_hall_entree', 'CAM 01 · Hall — entrée', 'CamSurv_01_Hall_Entree', [-13.2, 24, -23], [0, 2, 10]],
      ['cam_hall_vault', 'CAM 02 · Hall — vault', 'CamSurv_02_Hall_Vault', [24.8, 25.8, -15.2], [24, 4, 10]],
      ['cam_cellules', 'CAM 03 · Couloir des cellules', 'CamSurv_03_Couloir_Cellules', [0, 6.4, -27.4], [0, 2, -62]],
      ['cam_sas', 'CAM 04 · Sas ventilation', 'CamSurv_04_Sas_Ventilation', [32.4, 7.2, -13.8], [64, 2, -18]],
      ['cam_infirmerie', 'CAM 05 · Infirmerie', 'CamSurv_05_Infirmerie', [-31.6, 6.6, -5.6], [-40, 1, -16]],
      ['cam_poste', 'CAM 06 · Poste de commande', 'CamSurv_06_Poste_Commande', [22.6, 26, -46.6], [-8, 16.8, -28]]]
    .map(([id, label, cameraNode, cameraPos, cameraTarget], i) => ({ id, type: 'camera', label, cameraNode, cameraPos, cameraTarget, fov: 55,
      button: `Bouton_Cam_0${i + 1}`, panelLed: `LED_Cam_0${i + 1}`, screen: 'Ecran_Camera_Principal', requires: { lever: 'secteur_cameras', state: 'on' } })),
];

// ---------------- BOÎTIERS ÉLECTRIQUES (lever) : chaque boîtier alimente des portes, barrées tant que son levier est bas.
// Au départ seules les cellules (C-01..C-15 + grilles du couloir) et le local électrique sont ouverts.
export const POWER_BOXES = [
  ['boitier_tunnel_transcom', 'Boîtier — Tunnel T-01 (local électrique)', 'Boitier_Tunnel_TransCom',
    ['porte_tunnel_hall_g', 'porte_tunnel_hall_d', 'porte_tunnel_comms_g', 'porte_tunnel_comms_d']],
  ['boitier_salles_transcom', 'Boîtier — Salles TRANS-COM (couloir T)', 'Boitier_Salles_TransCom',
    ['porte_t02_serveurs', 'porte_radio_comms', 'porte_atelier', 'porte_dortoir', 'porte_coffre_t03']],
  ['boitier_sortie_sat1', 'Boîtier — Sortie SAT-1 (atelier)', 'Boitier_Sortie_SAT1', ['porte_exterieur_sat1_g', 'porte_exterieur_sat1_d']],
  ['boitier_infirmerie', 'Boîtier — Infirmerie (tour radio, extérieur)', 'Boitier_Infirmerie',
    ['porte_decon_hall_g', 'porte_decon_hall_d', 'porte_decon_salle_g', 'porte_decon_salle_d', 'porte_reserve_medicale', 'porte_quarantaine', 'porte_cellule_quarantaine']],
  ['boitier_postes_armurerie', 'Boîtier — Postes + armurerie (surveillance médicale)', 'Boitier_Postes_Armurerie',
    ['porte_armurerie', 'porte_poste2', 'porte_radio', 'porte_poste_central']],
  ['boitier_sas_ventilation', 'Boîtier — Sas V-09 (armurerie)', 'Boitier_Sas_Ventilation', ['porte_blindee_g', 'porte_blindee_d']],
  ['boitier_sortie_principale', 'Boîtier — Sortie principale (salle du silo)', 'Boitier_Sortie_Principale', ['porte_entree_g', 'porte_entree_d']],
];
for (const [id, label, node, doors] of POWER_BOXES) {
  INTERACTIVE_CONFIG.push({ id, type: 'lever', meshName: `${node}_Levier`, panelLed: `LED_${node}`, state: 'off', label, aliases: [node] });
  doors.forEach(d => { const e = INTERACTIVE_CONFIG.find(c => c.id === d); if (e) e.power = id; });
}

// ---------------- CLAVIERS À CODE (lock keep:true) : le clavier reste en place, la porte est débarrée quand le code est bon
export const CODE_LOCKS = [
  ['code_armurerie', 'Clavier — armurerie', 'Zone_05_Armurerie_Porte_Clavier', '0905', 'porte_armurerie'],
  ['code_quarantaine', 'Clavier — quarantaine', 'Porte_Quarantaine_Clavier', '2741', 'porte_quarantaine'],
  ['code_coffre_t03', 'Panneau — porte coffre T-03', 'Panneau_Porte_Coffre', '1983', 'porte_coffre_t03'],
];
for (const [id, label, mesh, code, door] of CODE_LOCKS) {
  INTERACTIVE_CONFIG.push({ id, type: 'lock', meshName: mesh, state: 'locked', label, keep: true, unlock: { by: 'code', code }, targetId: door });
  const d = INTERACTIVE_CONFIG.find(c => c.id === door); if (d) { d.lockedBy = id; d.aliases = (d.aliases || []).filter(a => a !== mesh); }
}
// ---------------- CAMÉRAS supplémentaires : pupitre TRANS-COM (écran carte) et pupitre médical (écran biohazard)
[['tc', 'Ecran_Carte_Menaces', [['CamSurv_07_Tunnel', 'Tunnel à câbles'], ['CamSurv_08_Couloir_T', 'Couloir T'], ['CamSurv_09_Centre_Controle', 'Centre de contrôle'],
                                ['CamSurv_10_Exterieur_SAT1', 'Extérieur SAT-1'], ['CamSurv_11_Silo', 'Silo W-17']]],
 ['med', 'Ecran_Biohazard', [['CamSurv_12_Infirmerie', 'Infirmerie'], ['CamSurv_13_Quarantaine', 'Quarantaine'], ['CamSurv_14_Decontamination', 'Décontamination'],
                             ['CamSurv_15_Vestiaire', 'Vestiaire hazmat']]]]
  .forEach(([k, screen, cams]) => cams.forEach(([node, label], i) => INTERACTIVE_CONFIG.push({ id: `cam_${k}_${i + 1}`, type: 'camera', label: `CAM ${node.slice(8, 10)} · ${label}`,
    cameraNode: node, fov: 60, button: `Bouton_Cam_${k.toUpperCase()}_0${i + 1}`, panelLed: `LED_Cam_${k.toUpperCase()}_0${i + 1}`, screen })));

// types reconnus automatiquement dans le .glb (extras.interactive) — pas besoin de les lister à la main
export const AUTO_TYPES = ['note', 'drawer', 'pickup', 'weapon', 'switch', 'alarm_button', 'rotary', 'shower', 'curtain', 'holo_table', 'generator',
  'dish', 'creature', 'key_switch', 'cover', 'button', 'nuke', 'container', 'gauge'];

// écrans d'état synchronisés automatiquement (CanvasTexture)
export const STATUS_SCREENS = {
  Ecran_Acces_Portes: { title: 'CONTRÔLE DES ACCÈS', ids: ['porte_poste_central', 'porte_serveurs', 'porte_archives', 'porte_couloir_g', 'porte_blindee_g', 'porte_vault'] },
  Ecran_Alimentation: { title: 'ALIMENTATION SECTEURS', ids: ['secteur_poste', 'secteur_cellules', 'secteur_cameras', 'secteur_ventilation', 'secteur_infirmerie', 'secteur_vault'] },
};

export const WORLD_SCALE = 2;          // échelle du .glb (distances d'animation x2)
const LED_COLORS = { green: 0x33ff5a, red: 0xff1a10, amber: 0xff8c0d, off: 0x000000 };
const ease = k => (k < .5 ? 2 * k * k : 1 - (-2 * k + 2) ** 2 / 2);

// =====================================================================================
export class InteractionManager {
  /**
   * @param {object} o
   * @param {THREE.Scene} o.scene  @param {THREE.Camera} o.camera  @param {THREE.WebGLRenderer} o.renderer
   * @param {object} [o.ui]  { message(title, text), askCode(label) => Promise<string|null>, onInventory(items), flyTo(pos, target) }
   */
  constructor({ scene, camera, renderer, config = INTERACTIVE_CONFIG, ui = {}, debug = true, maxDistance = null }) {
    Object.assign(this, { scene, camera, renderer, config, ui, debug, maxDistance });
    this.entries = new Map(); this.triggers = new Map(); this.tweens = []; this.listeners = {};
    this.inventory = new Set(); this.activeCamera = null; this.raycaster = new THREE.Raycaster();
  }
  log(...a) { if (this.debug) console.log('%c[Z17]', 'color:#ecbe1e;font-weight:bold', ...a); }
  warn(...a) { console.warn('[Z17]', ...a); }
  on(evt, fn) { (this.listeners[evt] ||= []).push(fn); return this; }
  emit(evt, data) { (this.listeners[evt] || []).forEach(f => f(data)); }
  msg(t, s = '') { this.ui.message ? this.ui.message(t, s) : this.log(t, s); }
  obj(name) { return name ? this.scene.getObjectByName(name) : null; }

  // ---------------------------------------------------------------- initialisation
  init() {
    const known = new Set(this.config.flatMap(c => [c.meshName, c.button, c.lidName, c.panelButton, ...(c.aliases || [])]).filter(Boolean));
    this.scene.traverse(o => { const t = o.userData?.interactive;
      if (!t || known.has(o.name) || !AUTO_TYPES.includes(t)) return;
      if (t === 'weapon' && !o.userData.pickable) return;
      known.add(o.name); this.config = [...this.config, { id: 'auto_' + o.name, type: t === 'weapon' ? 'pickup' : t, meshName: o.name, auto: true,
        state: o.userData.state || 'idle', label: o.userData.label || o.userData.title || o.name.replace(/_/g, ' ') }]; });
    this.lightBase = new Map(); this.scene.traverse(o => { if (o.isLight) this.lightBase.set(o, o.intensity); });
    for (const e of this.config) {
      const entry = { ...e, object: this.obj(e.meshName || e.cameraNode) };
      if (!entry.object && e.type !== 'camera') { this.warn(`mesh introuvable : "${e.meshName}" (${e.id})`); continue; }
      if (entry.object) { entry.base = { pos: entry.object.position.clone(), quat: entry.object.quaternion.clone() }; }
      if (e.lidName) { entry.lid = this.obj(e.lidName); if (entry.lid) entry.lidBase = entry.lid.quaternion.clone(); }
      this.entries.set(e.id, entry);
      const bind = (name, action) => { if (!name) return; (this.triggers.get(name) || this.triggers.set(name, []).get(name)).push({ id: e.id, action }); };
      if (e.type === 'camera') bind(e.button, 'select'); else bind(e.meshName, 'use');
      if (e.lidName) bind(e.lidName, 'use');
      (e.aliases || []).forEach(a => bind(a, 'use'));
      if (e.panelButton) bind(e.panelButton, 'remote');
    }
    this.statusScreens = {};
    for (const [name, cfg] of Object.entries(STATUS_SCREENS)) {
      const mesh = this.screenMesh(name); if (!mesh) continue;
      const cv = document.createElement('canvas'); cv.width = 512; cv.height = 256;
      const tex = new THREE.CanvasTexture(cv); tex.flipY = false; tex.colorSpace = THREE.SRGBColorSpace;
      mesh.material = mesh.material.clone(); mesh.material.emissiveMap = tex; mesh.material.needsUpdate = true;
      this.statusScreens[name] = { cfg, cv, tex };
    }
    this.entries.forEach(e => this.syncVisual(e, true));
    this.refreshScreens();
    this.log(`${this.entries.size} éléments interactifs prêts`, [...this.entries.keys()]);
    return this;
  }
  screenMesh(name) { const o = this.obj(name); let m = null; o?.traverse(c => { if (!m && c.isMesh && /^Screen_|^Screen_K_/.test(c.material.name)) m = c; }); return m; }

  // ---------------------------------------------------------------- entrée : clic / raycast / proximité
  pick(ndc) {                                   // ndc = THREE.Vector2 en coordonnées normalisées
    this.raycaster.setFromCamera(ndc, this.camera);
    const hit = this.raycaster.intersectObjects(this.scene.children, true).find(h => h.object.isMesh && h.object.visible);
    return hit ? this.handleObject(hit.object, hit.distance) : false;
  }
  handleObject(object, distance = 0) {
    for (let o = object; o; o = o.parent) {
      const list = this.triggers.get(o.name); if (!list) continue;
      const lim = this.maxDistance;
      for (const t of list) {
        const e = this.entries.get(t.id), md = e.maxDistance ?? lim;
        if (md && distance > md && t.action !== 'remote') { this.msg(e.label || e.id, 'Trop loin'); return true; }
        if (t.action === 'select') this.selectCamera(t.id);
        else if (t.action === 'remote') this.press(o), this.activate(t.id, { remote: true });
        else this.activate(t.id);
      }
      return true;
    }
    return false;
  }

  // ---------------------------------------------------------------- logique
  blockedBy(e) {
    if (e.lockedBy && this.entries.get(e.lockedBy)?.state === 'locked') return `Verrouillé — ${this.entries.get(e.lockedBy).label || e.lockedBy}`;
    if (e.power) { const p = this.entries.get(e.power); if (p && p.state !== 'on') return `Porte barrée — alimentation coupée (${p.label})`; }
    if (e.requires?.lever) { const l = this.entries.get(e.requires.lever); if (l && l.state !== e.requires.state) return `Pas d'alimentation — ${l.label}`; }
    return null;
  }
  async activate(id, opts = {}) {
    const e = this.entries.get(id); if (!e) return this.warn('id inconnu', id);
    if (e.type === 'lock') return this.tryUnlock(e);
    if (e.type === 'lever') return this.toggleLever(e);
    if (e.type === 'camera') return this.selectCamera(id);
    const why = this.blockedBy(e);
    if (why) { this.msg(e.label, why); this.shake(e.lid || e.object); this.log(`${id} bloqué :`, why); return false; }
    if (e.type === 'door') return this.setOpen(e, e.state !== 'open');
    if (e.type === 'chest') return this.setOpen(e, e.state !== 'open');
    return this.useGeneric(e);
  }
  // ---------------------------------------------------------------- objets génériques (extras du .glb)
  useGeneric(e) {
    const o = e.object, u = o?.userData || {}; if (!o) return;
    const lightsByName = names => { const out = []; this.scene.traverse(c => { if (c.isLight && names.includes(c.name)) out.push(c); }); return out; };
    switch (e.type) {
      case 'note': this.msg(u.title || e.label, u.text || ''); if (u.item) this.give(u.item, u.title); this.emit('note', { id: e.id, title: u.title, text: u.text }); break;
      case 'pickup': if (e.state === 'taken') return; e.state = 'taken'; this.give(u.item || u.kind || o.name, e.label);
        this.tween(o.position, 'y', o.position.y + .15 * WORLD_SCALE, .25, () => { o.visible = false; }); break;
      case 'drawer': { const open = e.state !== 'open'; e.state = open ? 'open' : 'closed'; e.base ||= { pos: o.position.clone() };
        const v = new THREE.Vector3(...(u.slide || [0, 0, .5])); this.tween(o, 'position', open ? e.base.pos.clone().add(v) : e.base.pos.clone(), .45); break; }
      case 'switch': case 'generator': { const on = e.state !== 'on' ? true : false; e.state = on ? 'on' : 'off';
        lightsByName(u.lights || []).forEach(l => { l.intensity = on ? (this.lightBase.get(l) ?? l.intensity) : 0; });
        this.press(o); this.msg(e.label, on ? 'Allumé' : 'Éteint'); break; }
      case 'alarm_button': this.press(o); this.setAlarm(!this.alarm); break;
      case 'rotary': { const n = (u.positions || [-1, 0, 1]).length; e.idx = ((e.idx ?? 1) + 1) % n; const ang = (u.positions || [-1, 0, 1])[e.idx] * .8;
        const ax = new THREE.Vector3(...(u.axis_vec || [0, 0, 1])); e.base ||= { quat: o.quaternion.clone() };
        this.tween(o, 'quaternion', e.base.quat.clone().premultiply(new THREE.Quaternion().setFromAxisAngle(ax, ang)), .2);
        const lab = u.labels ? u.labels[e.idx] : `Position ${e.idx + 1}`;
        this.msg(e.label, u.secret_index === e.idx ? `${lab} — ${u.secret_text}` : lab); break; }
      case 'shower': case 'holo_table': { const on = e.state !== 'off'; e.state = on ? 'off' : 'on';
        o.traverse(c => { if (c.isMesh && (/Vapeur|^Screen_/.test(c.material.name))) c.visible = !on; }); this.msg(e.label, on ? 'Coupé' : 'En marche'); break; }
      case 'curtain': { const open = e.state !== 'open'; e.state = open ? 'open' : 'closed'; this.tween(o.scale, 'z', open ? .18 : 1, .5); break; }
      case 'dish': this.tween(o.rotation, 'y', o.rotation.y + (u.step || .5), 1.6); this.msg(e.label, 'Rotation…'); break;
      case 'creature': this.shake(o); this.msg(e.label, u.text || '…'); break;
      case 'cover': { const open = e.state !== 'open'; e.state = open ? 'open' : 'closed'; const ax = new THREE.Vector3(...(u.hinge_axis || [1, 0, 0]));
        e.base ||= { quat: o.quaternion.clone() }; this.tween(o, 'quaternion', open ? e.base.quat.clone().premultiply(new THREE.Quaternion().setFromAxisAngle(ax, -1.6)) : e.base.quat.clone(), .35); break; }
      case 'key_switch': { if (!this.inventory.has(u.requires)) { this.msg(e.label, `Il faut : ${u.requires}`); this.shake(o); return; }
        const on = e.state !== 'on'; e.state = on ? 'on' : 'out'; e.base ||= { quat: o.quaternion.clone() };
        this.tween(o, 'quaternion', on ? e.base.quat.clone().premultiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(...(u.axis_vec || [0, 1, 0])), Math.PI / 2)) : e.base.quat.clone(), .3);
        this.led('LED_' + o.name, on ? 'green' : 'red'); this.msg(e.label, on ? 'Clé tournée' : 'Clé retirée'); break; }
      case 'button': this.press(o);
        if (o.name === 'Bouton_Mise_A_Feu') return this.fire(); this.msg(e.label, 'Clic'); break;
      default: this.press(o); this.msg(e.label, '');
    }
    this.emit('change', { id: e.id, type: e.type, state: e.state });
  }
  // pavé numérique minimal (créé seulement quand on clique un clavier, détruit à la fermeture)
  codePad(label) {
    return new Promise(res => {
      const d = document.createElement('div'); let code = '';
      d.style.cssText = 'position:fixed;inset:0;display:flex;align-items:center;justify-content:center;background:rgba(0,0,0,.45);z-index:9999;font-family:monospace';
      d.innerHTML = `<div style="background:#14181a;border:2px solid #3a4245;padding:14px;border-radius:6px;color:#dfe;min-width:220px;text-align:center">
        <div style="font-size:13px;margin-bottom:6px;color:#ecbe1e">${label}</div><div id="z17d" style="font-size:26px;letter-spacing:8px;background:#061006;color:#5f8;padding:6px;margin-bottom:8px">____</div>
        <div style="display:grid;grid-template-columns:repeat(3,56px);gap:6px;justify-content:center">${[1,2,3,4,5,6,7,8,9,'C',0,'OK'].map(k => `<button data-k="${k}" style="height:44px;font-size:18px;background:#2a3033;color:#eee;border:1px solid #555;border-radius:4px;cursor:pointer">${k}</button>`).join('')}</div>
        <button data-k="X" style="margin-top:8px;background:none;color:#999;border:none;cursor:pointer">annuler</button></div>`;
      const disp = () => d.querySelector('#z17d').textContent = (code + '____').slice(0, 4);
      const end = v => { d.remove(); removeEventListener('keydown', kb); res(v); };
      const key = k => { if (k === 'X') end(null); else if (k === 'C') { code = ''; disp(); } else if (k === 'OK') end(code); else if (code.length < 4) { code += k; disp(); if (code.length === 4) setTimeout(() => end(code), 150); } };
      const kb = ev => { if (/^[0-9]$/.test(ev.key)) key(ev.key); else if (ev.key === 'Escape') key('X'); else if (ev.key === 'Enter') key('OK'); else if (ev.key === 'Backspace') key('C'); };
      d.addEventListener('click', ev => { const k = ev.target.dataset?.k; if (k !== undefined) key(k); }); addEventListener('keydown', kb);
      document.body.appendChild(d);
    });
  }
  give(item, label) { if (!item) return; this.inventory.add(item); this.ui.onInventory?.([...this.inventory]); this.msg('Inventaire', `+ ${label || item}`); }
  setAlarm(on) {
    this.alarm = on; this.msg('Alarme générale', on ? 'DÉCLENCHÉE' : 'Arrêtée'); this.emit('alarm', on);
    if (!on) this.lightBase.forEach((v, l) => { if (l.intensity !== 0) l.intensity = v; });
  }
  fire() {
    const st = n => [...this.entries.values()].find(e => e.meshName === n)?.state;
    if (st('Cle_Armement_A') !== 'on' || st('Cle_Armement_B') !== 'on') return this.msg('Mise à feu', 'Les deux clés d\'armement doivent être tournées');
    if (st('Bouton_Mise_A_Feu_Capot') !== 'open') return this.msg('Mise à feu', 'Le capot de sécurité est fermé');
    this.setAlarm(true); this.msg('OGIVE W-17', 'SÉQUENCE DE LANCEMENT ENGAGÉE — 60 s'); this.emit('launch', { seconds: 60 });
  }
  async tryUnlock(e) {
    if (e.state === 'unlocked') return this.msg(e.label, 'Déjà ouvert');
    const u = e.unlock || { by: 'click' };
    let ok = false;
    if (u.by === 'click') ok = true;
    else if (u.by === 'key') { ok = this.inventory.has(u.item); if (!ok) this.msg(e.label, `Il faut : ${u.item}`); }
    else if (u.by === 'code') { const c = await (this.ui.askCode ? this.ui.askCode(e.label) : this.codePad(e.label)); ok = c === u.code; if (c !== null && !ok) { this.msg(e.label, 'Code incorrect'); this.shake(e.object); } }
    else if (u.by === 'action') this.msg(e.label, 'Se déverrouille par une autre action');
    if (ok) this.unlock(e.id);
    return ok;
  }
  unlock(id) {
    const e = this.entries.get(id); if (!e || e.state === 'unlocked') return;
    e.state = 'unlocked'; this.log(`🔓 ${id} déverrouillé`); this.msg(e.label, 'Déverrouillé');
    const shackle = this.obj(e.meshName + '_Anse');
    if (shackle) this.tween(shackle.position, 'y', shackle.position.y + (shackle.userData.lift || .05) * WORLD_SCALE, .35);
    if (e.keep) { this.led('LED_' + e.meshName.replace(/_Clavier$/, ''), 'green'); this.press(e.object); }
    else this.tween(e.object.position, 'y', e.object.position.y - .25 * WORLD_SCALE, .8, () => { e.object.visible = false; }, .5);
    this.changed(e);
  }
  setOpen(e, open) {
    const o = e.type === 'chest' ? e.lid : e.object; if (!o) return;
    const m = e.motion || {}; const dur = m.duration || (e.type === 'chest' ? 1.0 : 1.3);
    const go = () => {
      if (m.kind === 'slide') { const v = new THREE.Vector3(...m.offset); this.tween(o, 'position', open ? e.base.pos.clone().add(v) : e.base.pos.clone(), dur); }
      else {
        const ang = m.angle === 'fromModel' ? (o.userData.swing ?? 1.4) : (m.angle ?? 1.4);
        const ax = new THREE.Vector3(m.axis === 'x' ? 1 : 0, m.axis === 'y' || !m.axis ? 1 : 0, m.axis === 'z' ? 1 : 0);
        const base = e.type === 'chest' ? e.lidBase : e.base.quat;
        this.tween(o, 'quaternion', open ? base.clone().multiply(new THREE.Quaternion().setFromAxisAngle(ax, ang)) : base.clone(), dur);
      }
    };
    if (open && e.spin) { const s = this.obj(e.spin.meshName); if (s) { const k = e.spin.axis || 'x'; this.tween(s.rotation, k, s.rotation[k] + e.spin.angle, e.spin.duration || 1.5, go); } else go(); }
    else go();
    e.state = open ? 'open' : 'closed'; this.log(`${e.id} → ${e.state}`);
    this.msg(e.label, open ? 'Ouvert' : 'Fermé');
    if (open && e.type === 'chest' && e.contents && !e.looted) {
      e.looted = true;
      e.contents.forEach(c => { this.inventory.add(c.item); this.msg(e.label, `Trouvé : ${c.label || c.item}`); });
      this.ui.onInventory?.([...this.inventory]);
    }
    this.changed(e);
  }
  toggleLever(e) {
    if (e.state === 'off' && e.requiresItem && !this.inventory.has(e.requiresItem)) { this.msg(e.label, `Il manque : ${e.requiresItem}`); this.shake(e.object); return; }
    e.state = e.state === 'on' ? 'off' : 'on'; this.syncVisual(e); this.log(`${e.id} → ${e.state}`);
    const n = [...this.entries.values()].filter(t => t.power === e.id).length;
    this.msg(e.label, n ? (e.state === 'on' ? `Alimenté — ${n} porte(s) débarrée(s)` : `Coupé — ${n} porte(s) barrée(s)`) : (e.state === 'on' ? 'Alimenté' : 'Coupé'));
    if (e.id === this.config.find(c => c.type === 'camera')?.requires?.lever && e.state === 'off') this.selectCamera(null);
    this.changed(e);
  }
  // ---------------------------------------------------------------- caméras de surveillance
  selectCamera(id) {
    const prev = this.activeCamera; this.activeCamera = null;
    this.entries.forEach(e => { if (e.type === 'camera') this.led(e.panelLed, 'off'); });
    if (!id) { this.restoreScreen(prev); return; }
    const e = this.entries.get(id); const why = this.blockedBy(e);
    if (why) { this.msg(e.label, why); return; }
    if (!e.cam) {
      e.cam = new THREE.PerspectiveCamera(e.fov || 55, 16 / 9, .05, 200);
      if (e.object) { e.object.updateWorldMatrix(true, false); e.cam.position.setFromMatrixPosition(e.object.matrixWorld); e.cam.quaternion.copy(e.object.getWorldQuaternion(new THREE.Quaternion())); }
      else { e.cam.position.set(...e.cameraPos); e.cam.lookAt(...e.cameraTarget); }
    }
    const scr = this.screenMesh(e.screen);
    if (scr) {
      this.rt ||= new THREE.WebGLRenderTarget(640, 360, { colorSpace: THREE.SRGBColorSpace });
      if (!scr.userData.origMat) scr.userData.origMat = scr.material;
      if (!scr.userData.feedMat) { scr.userData.feedMat = scr.material.clone(); const t = this.rt.texture; t.repeat.set(1, -1); t.offset.set(0, 1); scr.userData.feedMat.emissiveMap = t; }
      scr.material = scr.userData.feedMat; this.feedScreen = scr;
    }
    this.activeCamera = e; this.led(e.panelLed, 'green'); this.log('caméra active :', id); this.msg('Surveillance', e.label); this.emit('camera', e);
  }
  restoreScreen() { if (this.feedScreen?.userData.origMat) this.feedScreen.material = this.feedScreen.userData.origMat; }
  viewCamera(id) { const e = this.entries.get(id); if (e && this.ui.flyTo) this.ui.flyTo(new THREE.Vector3(...e.cameraPos), new THREE.Vector3(...e.cameraTarget)); }

  // ---------------------------------------------------------------- visuels / synchronisation
  changed(e) { this.syncVisual(e); this.refreshScreens(); this.emit('change', { id: e.id, type: e.type, state: e.state }); }
  syncVisual(e, initial = false) {
    if (e.type === 'lever' && e.object) {
      const ax = new THREE.Vector3(...(e.object.userData.axis_vec || [1, 0, 0]));
      const ang = e.state === 'on' ? (e.object.userData.angle_on ?? -.9) : (e.object.userData.angle_off ?? 0);
      const q = e.base.quat.clone().premultiply(new THREE.Quaternion().setFromAxisAngle(ax, ang));
      this.tween(e.object, 'quaternion', q, initial ? .01 : .4);
      this.led(e.panelLed, e.state === 'on' ? 'green' : 'red');
    } else if (e.panelLed && e.type !== 'camera') {
      const st = e.type === 'door' ? (e.state === 'open' ? 'green' : (this.blockedBy(e) ? 'red' : 'amber')) : (e.state === 'locked' ? 'red' : 'green');
      this.led(e.panelLed, st);
    }
    if (e.type === 'lock') { this.entries.forEach(t => { if (t.lockedBy === e.id && t.panelLed) this.syncVisual(t); }); }
    if (e.type === 'lever') { this.entries.forEach(t => { if ((t.requires?.lever === e.id || t.power === e.id) && t.panelLed) this.syncVisual(t); }); }
  }
  led(name, state) {
    const o = this.obj(name); if (!o) return; let m = null; o.traverse(c => { if (!m && c.isMesh) m = c; }); if (!m) return;
    if (!m.userData.own) { m.material = m.material.clone(); m.userData.own = true; }
    m.material.emissive.setHex(LED_COLORS[state] ?? 0); m.material.emissiveIntensity = state === 'off' ? 0 : 2.5; o.userData.state = state;
  }
  refreshScreens() {
    for (const { cfg, cv, tex } of Object.values(this.statusScreens || {})) {
      const g = cv.getContext('2d'); g.fillStyle = '#04101a'; g.fillRect(0, 0, cv.width, cv.height);
      g.fillStyle = '#ebebe4'; g.font = 'bold 30px Impact, sans-serif'; g.fillText(cfg.title, 14, 38);
      cfg.ids.forEach((id, i) => {
        const e = this.entries.get(id); if (!e) return; const y = 74 + i * 30;
        const blocked = this.blockedBy(e); const st = e.type === 'lever' ? (e.state === 'on' ? 'ON' : 'OFF') : (e.state === 'open' ? 'OUVERT' : blocked ? 'VERROUILLÉ' : 'FERMÉ');
        g.fillStyle = st === 'ON' || st === 'OUVERT' ? '#50ff78' : st === 'FERMÉ' ? '#ffaa28' : '#ff4637';
        g.font = '20px monospace'; g.fillText(`${String(i + 1).padStart(2, '0')} ${(e.label || id).slice(0, 26).padEnd(26)} ${st}`, 14, y);
      });
      tex.needsUpdate = true;
    }
  }
  press(o) { const ax = new THREE.Vector3(...(o.userData.press_axis || [0, 1, 0])).multiplyScalar(-(o.userData.press_depth || .012) * WORLD_SCALE); const p = o.position.clone(); this.tween(o, 'position', p.clone().add(ax), .1, () => this.tween(o, 'position', p, .15)); }
  shake(o) { if (!o) return; const p = o.position.clone(); let n = 0; const step = () => { if (n++ > 5) return o.position.copy(p); this.tween(o, 'position', p.clone().add(new THREE.Vector3((n % 2 ? .015 : -.015) * WORLD_SCALE, 0, 0)), .04, step); }; step(); }

  // ---------------------------------------------------------------- animation (à appeler chaque frame)
  tween(obj, key, to, dur, done, delay = 0) {
    this.tweens = this.tweens.filter(t => !(t.obj === obj && t.key === key));
    const v = obj[key]; this.tweens.push({ obj, key, from: v.clone ? v.clone() : v, to, dur: Math.max(dur, .001), t: -delay, done });
  }
  update(dt) {
    if (this.alarm) { this._at = (this._at || 0) + dt; const k = .35 + .65 * (Math.sin(this._at * 7) * .5 + .5);
      this.lightBase.forEach((v, l) => { if (l.intensity !== 0 && l.color.r > .8 && l.color.g < .4) l.intensity = v * k; }); }
    for (let i = this.tweens.length - 1; i >= 0; i--) {
      const a = this.tweens[i]; a.t += dt; if (a.t < 0) continue; const k = ease(Math.min(a.t / a.dur, 1));
      if (a.from.isQuaternion) a.obj.quaternion.slerpQuaternions(a.from, a.to, k);
      else if (a.from.isVector3) a.obj[a.key].lerpVectors(a.from, a.to, k);
      else a.obj[a.key] = a.from + (a.to - a.from) * k;
      if (k >= 1) { this.tweens.splice(i, 1); a.done?.(); }
    }
    if (this.activeCamera && this.rt && (this._f = (this._f || 0) + 1) % 2 === 0) {       // flux caméra ≈ 30 i/s
      const r = this.renderer, scr = this.feedScreen; if (scr) scr.visible = false;
      r.setRenderTarget(this.rt); r.render(this.scene, this.activeCamera.cam); r.setRenderTarget(null);
      if (scr) scr.visible = true;
    }
  }
  // ---------------------------------------------------------------- sauvegarde / debug
  getState() { const s = {}; this.entries.forEach((e, id) => s[id] = e.state); return { states: s, inventory: [...this.inventory], camera: this.activeCamera?.id || null }; }
  setState(data) {
    data.inventory?.forEach(i => this.inventory.add(i));
    Object.entries(data.states || {}).forEach(([id, st]) => { const e = this.entries.get(id); if (!e || e.state === st) return;
      if (e.type === 'lock' && st === 'unlocked') this.unlock(id); else if (e.type === 'lever') this.toggleLever(e); else if (e.type === 'door' || e.type === 'chest') this.setOpen(e, st === 'open'); });
    if (data.camera) this.selectCamera(data.camera);
  }
  list() { console.table([...this.entries.values()].map(e => ({ id: e.id, type: e.type, mesh: e.meshName || e.cameraNode, state: e.state, lockedBy: e.lockedBy || '', requires: e.requires?.lever || '', power: e.power || '' }))); }
}
