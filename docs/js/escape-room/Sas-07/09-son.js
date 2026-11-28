/* LAST REFUGE · XM — Escape room « Sas 07 » · Son : effets en fichiers WAV, ambiance et musique en Web Audio.
   Fichier chargé dans l’ordre par escape-room.js : il partage la portée globale des autres fichiers. */
'use strict';
/* ════════════════════════════════════════════════════════════════
   7b. SON — les effets sont lus depuis docs/assets/audio/ (fichiers WAV, voir SFX_FILES ci-dessous) ;
   l’ambiance continue et la musique restent générées en direct avec Web Audio.
   SND.play('nom', ...args) joue un effet ; les réglages sont dans SOUND (haut du fichier).
   Si un fichier manque ou ne se charge pas, l’effet est synthétisé en direct par « lib » (même son).
   Pour ajouter un effet : déposez le fichier dans le bon dossier et ajoutez-le à SFX_FILES.
   ════════════════════════════════════════════════════════════════ */
const SND = (() => {
  /* ── effets enregistrés : id utilisé par SND.play → fichier dans docs/assets/audio/ ── */
  const SFX_BASE = new URL('../../../assets/audio/', location.href);
  const SFX_FILES = {};
  [
    ['sound-effects/interface/', 'click tick key error success zoom flash paper'],
    [
      'sound-effects/mechanics/',
      'locked lever power unlock door locker lockerdoor latch boom neonflick neonoff neonon sparkle sputter genstart step press-green press-red press-blue'
    ],
    ['sound-effects/tools/', 'cutlock padfall drill pour'],
    ['ambient/', 'creak wind moan chain radio beepfar slamfar drip clank']
  ].forEach(([dir, ids]) => ids.split(' ').forEach((id) => (SFX_FILES[id] = dir + id + '.wav')));
  // effets naturellement variables : légère variation de hauteur à chaque lecture
  const SFX_VARY = new Set(['drip', 'chain', 'sparkle', 'neonflick', 'radio', 'step', 'creak', 'moan', 'clank', 'wind', 'slamfar']);
  const sfxData = {}, // fichiers téléchargés (ArrayBuffer), décodés à l’activation du son
    sfxBuf = {},
    sfxFailed = new Set();
  Object.entries(SFX_FILES).forEach(([id, path]) => {
    sfxData[id] = fetch(new URL(path, SFX_BASE))
      .then((r) => {
        if (!r.ok) throw new Error(r.status + ' ' + path);
        return r.arrayBuffer();
      })
      .catch((error) => {
        sfxFailed.add(id);
        console.warn('Son « ' + id + ' » indisponible, synthèse en direct :', error.message);
      });
  });
  function decodeFiles() {
    Object.entries(sfxData).forEach(([id, p]) =>
      p.then((data) => {
        if (!data || !ctx) return;
        return ctx.decodeAudioData(data.slice(0)).then(
          (b) => (sfxBuf[id] = b),
          (error) => {
            sfxFailed.add(id);
            console.warn('Son « ' + id + ' » illisible, synthèse en direct :', error);
          }
        );
      })
    );
  }
  /* ── lecture dynamique : les sons ne s’empilent pas ──
     • gap : délai minimal entre deux départs du même son (un 2e départ trop rapproché est ignoré) ;
     • max : nombre de copies du même son en même temps (au-delà, la plus ancienne s’efface en fondu) ;
     • groupe « ambient » : un seul bruit d’ambiance à la fois ;
     • 12 voix au total au maximum ; chaque lecture varie légèrement en hauteur et en volume ;
     • les sons forts (porte, générateur…) baissent un instant l’ambiance (ducking). */
  const SFX_RULES = {
    tick: { gap: 0.06, max: 1 },
    click: { gap: 0.05, max: 2 },
    key: { gap: 0.03, max: 3 },
    flash: { gap: 0.1, max: 1 },
    paper: { gap: 0.2, max: 1 },
    zoom: { gap: 0.15, max: 1 },
    error: { gap: 0.25, max: 1 },
    success: { gap: 0.2, max: 1 },
    locked: { gap: 0.3, max: 1 },
    unlock: { gap: 0.2, max: 1 },
    step: { gap: 0.15, max: 2 },
    door: { gap: 0.5, max: 1 },
    locker: { gap: 0.4, max: 1 },
    lockerdoor: { gap: 0.4, max: 1 },
    lever: { gap: 0.3, max: 1 },
    power: { gap: 1, max: 1 },
    genstart: { gap: 1, max: 1 },
    sputter: { gap: 0.3, max: 1 },
    drill: { gap: 0.5, max: 1 },
    pour: { gap: 0.5, max: 1 },
    boom: { gap: 0.3, max: 1 },
    drip: { gap: 0.4, max: 1 }
  };
  const SFX_DEFAULT = { gap: 0.06, max: 2 };
  const SFX_LOUD = new Set(['door', 'power', 'genstart', 'boom', 'drill', 'lever', 'success']);
  // bruits d’ambiance « évènements » : un seul à la fois (la goutte d’eau, discrète et fréquente, n’en fait pas partie)
  const AMBIENT = new Set(['creak', 'wind', 'moan', 'chain', 'radio', 'beepfar', 'slamfar', 'clank']);
  const MAX_VOICES = 12;
  const voices = [],
    lastStart = {};
  function stopVoice(v, fade = 0.05) {
    if (v.stopping) return;
    v.stopping = true;
    const t = now();
    v.g.gain.cancelScheduledValues(t);
    v.g.gain.setValueAtTime(v.g.gain.value, t);
    v.g.gain.linearRampToValueAtTime(0.0001, t + fade);
    try {
      v.src.stop(t + fade + 0.01);
    } catch (e) {}
  }
  function duck(depth = 0.45, hold = 0.6) {
    if (!ambBus) return;
    const t = now(),
      base = SOUND.ambience;
    ambBus.gain.cancelScheduledValues(t);
    ambBus.gain.setTargetAtTime(base * depth, t, 0.03);
    ambBus.gain.setTargetAtTime(base, t + hold, 0.4);
  }
  function playFile(id) {
    const b = sfxBuf[id];
    if (!b) return false;
    const t = now(),
      rule = SFX_RULES[id] || SFX_DEFAULT;
    if (t - (lastStart[id] ?? -1e9) < rule.gap) return true; // trop rapproché : ignoré (pas d’empilement)
    const live = voices.filter((v) => !v.stopping);
    if (AMBIENT.has(id) && live.some((v) => AMBIENT.has(v.id))) return true; // une ambiance à la fois
    const same = live.filter((v) => v.id === id);
    if (same.length >= rule.max) stopVoice(same[0]); // la plus ancienne copie s’efface
    if (live.length >= MAX_VOICES) stopVoice(live.find((v) => AMBIENT.has(v.id)) || live[0]);
    lastStart[id] = t;
    const src = ctx.createBufferSource(),
      g = ctx.createGain();
    src.buffer = b;
    src.playbackRate.value = SFX_VARY.has(id) ? 0.92 + Math.random() * 0.16 : 0.98 + Math.random() * 0.04;
    g.gain.value = 0.88 + Math.random() * 0.12;
    src.connect(g);
    g.connect(sfxBus); // l’écho est déjà dans l’enregistrement
    const v = { id, src, g, stopping: false };
    voices.push(v);
    src.onended = () => {
      const i = voices.indexOf(v);
      if (i >= 0) voices.splice(i, 1);
    };
    if (SFX_LOUD.has(id)) duck();
    src.start(t);
    return true;
  }
  let ctx = null,
    master,
    sfxBus,
    ambBus,
    wet,
    noiseBuf,
    on = SOUND.enabled,
    buzzG,
    humG,
    alarmG,
    tankG,
    tankN,
    nextDrip = 0,
    nextClank = 0,
    lastCrack = 0;
  const now = () => ctx.currentTime;
  function init() {
    if (ctx) return;
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    ctx = new AC();
    master = ctx.createGain();
    master.gain.value = on ? SOUND.master : 0;
    const comp = ctx.createDynamicsCompressor();
    master.connect(comp);
    comp.connect(ctx.destination);
    sfxBus = ctx.createGain();
    sfxBus.gain.value = SOUND.sfx;
    sfxBus.connect(master);
    // écho léger (delay + feedback filtré) : donne le côté « grande pièce métallique »
    wet = ctx.createGain();
    wet.gain.value = SOUND.reverb;
    const dl = ctx.createDelay(1),
      fb = ctx.createGain(),
      lp = ctx.createBiquadFilter();
    dl.delayTime.value = 0.19;
    fb.gain.value = 0.38;
    lp.type = 'lowpass';
    lp.frequency.value = 1800;
    wet.connect(dl);
    dl.connect(lp);
    lp.connect(fb);
    fb.connect(dl);
    lp.connect(master);
    noiseBuf = ctx.createBuffer(1, ctx.sampleRate * 2, ctx.sampleRate);
    const d = noiseBuf.getChannelData(0);
    for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    musBus = ctx.createGain();
    musBus.gain.value = SOUND.music * SOUND.musicBoost;
    musBus.connect(master);
    mNext = ctx.currentTime + 0.3;
    buildAmbience();
    decodeFiles();
    if (document.getElementById('menu').classList.contains('on')) pause();
  }
  function resume() {
    if (ctx && ctx.state !== 'closed' && !document.getElementById('menu').classList.contains('on'))
      ctx.resume().catch((error) => console.error('Reprise du son impossible :', error));
  }
  function pause() {
    if (ctx && ctx.state !== 'closed')
      ctx.suspend().catch((error) => console.error('Pause du son impossible :', error));
  }
  function loopNoise(f, type, q, vol) {
    const src = ctx.createBufferSource();
    src.buffer = noiseBuf;
    src.loop = true;
    const fl = ctx.createBiquadFilter();
    fl.type = type;
    fl.frequency.value = f;
    fl.Q.value = q;
    const g = ctx.createGain();
    g.gain.value = vol;
    src.connect(fl);
    fl.connect(g);
    g.connect(ambBus);
    src.start();
    return g;
  }
  function buildAmbience() {
    ambBus = ctx.createGain();
    ambBus.gain.value = SOUND.ambience;
    ambBus.connect(master);
    // drone grave : deux oscillateurs légèrement désaccordés (battement lent)
    [48, 50.3].forEach((f) => {
      const o = ctx.createOscillator();
      o.type = 'sawtooth';
      o.frequency.value = f;
      const l = ctx.createBiquadFilter();
      l.type = 'lowpass';
      l.frequency.value = 150;
      const g = ctx.createGain();
      g.gain.value = 0.05;
      o.connect(l);
      l.connect(g);
      g.connect(ambBus);
      o.start();
    });
    // souffle de ventilation, modulé lentement
    const air = loopNoise(380, 'lowpass', 0.7, 0.07),
      lfo = ctx.createOscillator(),
      lg = ctx.createGain();
    lfo.frequency.value = 0.11;
    lg.gain.value = 0.025;
    lfo.connect(lg);
    lg.connect(air.gain);
    lfo.start();
    // bourdonnement des néons (volume piloté dans update)
    const bz = ctx.createOscillator(),
      bz2 = ctx.createOscillator(),
      bf = ctx.createBiquadFilter();
    bz.type = 'sawtooth';
    bz.frequency.value = 100;
    bz2.type = 'square';
    bz2.frequency.value = 200.7;
    bf.type = 'bandpass';
    bf.frequency.value = 400;
    bf.Q.value = 1.2;
    buzzG = ctx.createGain();
    buzzG.gain.value = 0;
    bz.connect(bf);
    bz2.connect(bf);
    bf.connect(buzzG);
    buzzG.connect(ambBus);
    bz.start();
    bz2.start();
    const hm = ctx.createOscillator(),
      hm2 = ctx.createOscillator(),
      hf = ctx.createBiquadFilter(),
      hl = ctx.createOscillator(),
      hlg = ctx.createGain();
    hm.type = 'sawtooth';
    hm.frequency.value = 48;
    hm2.type = 'square';
    hm2.frequency.value = 96.4;
    hf.type = 'lowpass';
    hf.frequency.value = 330; // ronronnement du générateur
    humG = ctx.createGain();
    humG.gain.value = 0;
    hm.connect(hf);
    hm2.connect(hf);
    hf.connect(humG);
    humG.connect(ambBus);
    hl.frequency.value = 7.3;
    hlg.gain.value = 2.2;
    hl.connect(hlg);
    hlg.connect(hm.frequency);
    hm.start();
    hm2.start();
    hl.start();
    // alarme (bip pulsé tant que l’énigme de la pièce n’est pas résolue)
    const al = ctx.createOscillator(),
      alf = ctx.createBiquadFilter();
    al.type = 'square';
    al.frequency.value = 740;
    alf.type = 'lowpass';
    alf.frequency.value = 1200;
    alarmG = ctx.createGain();
    alarmG.gain.value = 0;
    al.connect(alf);
    alf.connect(alarmG);
    alarmG.connect(ambBus);
    al.start();
    // cuve : ronronnement + bulles, audibles seulement près d’elle
    const tn = ctx.createOscillator();
    tn.type = 'sine';
    tn.frequency.value = 62;
    tankG = ctx.createGain();
    tankG.gain.value = 0;
    tn.connect(tankG);
    tankG.connect(ambBus);
    tn.start();
    tankN = loopNoise(700, 'bandpass', 4, 0);
  }
  // ── briques de base ──
  function out(g, send) {
    g.connect(sfxBus);
    if (send) {
      const sg = ctx.createGain();
      sg.gain.value = send;
      g.connect(sg);
      sg.connect(wet);
    }
  }
  function tone(f, d, { type = 'sine', vol = 0.2, slide = null, at = 0, send = 0, lp = 0 } = {}) {
    const t = now() + at,
      o = ctx.createOscillator(),
      g = ctx.createGain();
    o.type = type;
    o.frequency.setValueAtTime(f, t);
    if (slide) o.frequency.exponentialRampToValueAtTime(slide, t + d);
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(vol, t + 0.006);
    g.gain.exponentialRampToValueAtTime(0.0001, t + d);
    let n = o;
    if (lp) {
      const l = ctx.createBiquadFilter();
      l.type = 'lowpass';
      l.frequency.value = lp;
      o.connect(l);
      n = l;
    }
    n.connect(g);
    out(g, send);
    o.start(t);
    o.stop(t + d + 0.05);
  }
  function noise(d, { type = 'lowpass', f = 800, f2 = null, q = 1, vol = 0.2, at = 0, send = 0 } = {}) {
    const t = now() + at,
      src = ctx.createBufferSource();
    src.buffer = noiseBuf;
    src.loop = true;
    const fl = ctx.createBiquadFilter();
    fl.type = type;
    fl.Q.value = q;
    fl.frequency.setValueAtTime(f, t);
    if (f2) fl.frequency.exponentialRampToValueAtTime(f2, t + d);
    const g = ctx.createGain();
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(vol, t + Math.min(0.02, d / 3));
    g.gain.exponentialRampToValueAtTime(0.0001, t + d);
    src.connect(fl);
    fl.connect(g);
    out(g, send);
    src.start(t, Math.random());
    src.stop(t + d + 0.05);
  }
  function creak(d, vol) {
    // grincement de métal : dent de scie à hauteur chaotique
    const t = now(),
      o = ctx.createOscillator(),
      g = ctx.createGain(),
      f = ctx.createBiquadFilter();
    o.type = 'sawtooth';
    o.frequency.setValueAtTime(90, t);
    for (let i = 1; i <= 8; i++)
      o.frequency.linearRampToValueAtTime(70 + Math.random() * 130, t + (d * i) / 8);
    f.type = 'bandpass';
    f.frequency.value = 480;
    f.Q.value = 5;
    g.gain.setValueAtTime(0.0001, t);
    g.gain.linearRampToValueAtTime(vol, t + d * 0.15);
    g.gain.linearRampToValueAtTime(0.0001, t + d);
    o.connect(f);
    f.connect(g);
    out(g, 0.35);
    o.start(t);
    o.stop(t + d + 0.05);
  }
  // ── MUSIQUE générative (réglages : SOUND.music = volume, SOUND.musicOn = activer) ──
  // L’ambiance change selon la situation : sas (nappe sombre) · grandes salles (pouls industriel) · sortie (accords lumineux).
  let musBus,
    mNext = 0,
    mStep = 0,
    mMood = '',
    mBar = 0,
    mAt = 0,
    mBus = null; // piste du thème en cours (fondu enchaîné entre les thèmes) ; mAt : décalage de la note en cours de programmation (calage précis sur le tempo, indépendant des FPS)
  const mf = (n) => 440 * Math.pow(2, (n - 69) / 12);
  function mtone(n, d, { type = 'sine', vol = 0.1, at = 0, lp = 0, send = 0, slide = 0, detune = 0 } = {}) {
    const t = now() + at + mAt,
      o = ctx.createOscillator(),
      g = ctx.createGain();
    o.type = type;
    o.detune.value = detune;
    o.frequency.setValueAtTime(mf(n), t);
    if (slide) o.frequency.exponentialRampToValueAtTime(Math.max(20, mf(n) * slide), t + d);
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(vol, t + Math.min(0.25, d * 0.3));
    g.gain.exponentialRampToValueAtTime(0.0001, t + d);
    let x = o;
    if (lp) {
      const l = ctx.createBiquadFilter();
      l.type = 'lowpass';
      l.frequency.value = lp;
      o.connect(l);
      x = l;
    }
    x.connect(g);
    g.connect(mBus || musBus);
    if (send) {
      const s = ctx.createGain();
      s.gain.value = send;
      g.connect(s);
      s.connect(wet);
    }
    o.start(t);
    o.stop(t + d + 0.05);
  }
  function mdrum(kind, vol = 0.2, at = 0) {
    const t = now() + at + mAt;
    if (kind === 'kick') {
      const o = ctx.createOscillator(),
        g = ctx.createGain();
      o.frequency.setValueAtTime(130, t);
      o.frequency.exponentialRampToValueAtTime(42, t + 0.14);
      g.gain.setValueAtTime(vol * 1.6, t);
      g.gain.exponentialRampToValueAtTime(0.0001, t + 0.22);
      o.connect(g);
      g.connect(mBus || musBus);
      o.start(t);
      o.stop(t + 0.25);
      return;
    }
    const src = ctx.createBufferSource();
    src.buffer = noiseBuf;
    src.loop = true;
    const f = ctx.createBiquadFilter(),
      g = ctx.createGain();
    f.type = kind === 'hat' ? 'highpass' : 'bandpass';
    f.frequency.value = kind === 'hat' ? 7000 : 1800;
    f.Q.value = kind === 'hat' ? 0.7 : 0.9;
    g.gain.setValueAtTime(vol, t);
    g.gain.exponentialRampToValueAtTime(0.0001, t + (kind === 'hat' ? 0.05 : kind === 'clang' ? 0.5 : 0.16));
    if (kind === 'clang') {
      f.frequency.value = 2600;
      f.Q.value = 8;
    }
    src.connect(f);
    f.connect(g);
    g.connect(mBus || musBus);
    src.start(t, Math.random());
    src.stop(t + 0.6);
  }
  const MOODS = {
    // [bpm, fonction(pas, mesure)] ; un pas = une croche
    ambient: {
      bpm: 56,
      f(i, bar) {
        const ch = [
          [45, 52, 57, 60],
          [41, 48, 53, 57],
          [38, 45, 50, 53],
          [40, 47, 52, 56]
        ][bar % 4];
        if (i % 16 === 0)
          ch.forEach((n, j) =>
            mtone(n, 8.5, { type: j ? 'triangle' : 'sawtooth', vol: j ? 0.05 : 0.035, lp: 520, send: 0.5 })
          );
        if (i % 4 === 2 && Math.random() < 0.45)
          mtone(ch[(Math.random() * 4) | 0] + 24 + (Math.random() < 0.3 ? 12 : 0), 3.2, {
            vol: 0.05,
            send: 0.8
          });
        if (i % 32 === 16) mdrum('clang', 0.02);
      }
    },
    industrial: {
      bpm: 96,
      f(i, bar) {
        const root = [33, 33, 36, 31][bar % 4],
          p = [0, 0, 12, 0, 0, 7, 0, 12, 0, 0, 10, 0, 0, 7, 0, 3][i % 16];
        if (i % 2 === 0)
          mtone(root + (p && i % 8 === 4 ? p : 0), 0.34, {
            type: 'sawtooth',
            vol: 0.075,
            lp: 260 + (i % 8 === 0 ? 260 : 0)
          });
        if (i % 8 === 0) mdrum('kick', 0.13);
        if (i % 8 === 4) mdrum('snare', 0.05);
        if (i % 4 === 3) mdrum('clang', 0.012);
        if (i % 16 === 0 && bar % 2 === 1) mtone(root + 36, 2.5, { type: 'triangle', vol: 0.035, send: 0.7 });
      }
    },
    victory: {
      bpm: 72,
      f(i, bar) {
        const ch = [
          [48, 55, 64],
          [43, 59, 62],
          [45, 52, 64],
          [41, 57, 60]
        ][bar % 4];
        if (i % 16 === 0) ch.forEach((n) => mtone(n, 7, { type: 'triangle', vol: 0.06, send: 0.6 }));
        if (i % 2 === 0) mtone(ch[(i / 2) % 3 | 0] + 24, 1.6, { type: 'sine', vol: 0.05, send: 0.7 });
      }
    }
  };
  /* ── Complexe Z-17 (niveau 7) : ré phrygien, lent et oppressant ──
     z17      : exploration — nappe grave, battement de cœur, accords ré m / mi♭, mélodie rare et lointaine
     z17alarm : compte à rebours du silo — tempo doublé, basse en double croches, sirène, tic-tac */
  const Z_CH = [
    [50, 53, 57],
    [51, 55, 58],
    [50, 53, 57],
    [46, 50, 53]
  ]; // ré m · mi♭ · ré m · si♭
  const Z_SC = [0, 1, 3, 5, 7, 8, 10]; // ré phrygien
  MOODS.z17 = {
    bpm: 70,
    f(i, bar) {
      const ch = Z_CH[bar % 4],
        root = ch[0] - 24;
      if (i % 16 === 0) {
        if (bar % 2 === 0) {
          mtone(26, 14, { type: 'sawtooth', vol: 0.045, lp: 180, send: 0.3 });
          mtone(26, 14, { type: 'sawtooth', vol: 0.03, lp: 180, detune: 9, send: 0.3 });
          mtone(33, 14, { type: 'triangle', vol: 0.03, lp: 300, send: 0.4 });
        }
        ch.forEach((n, j) => mtone(n, 6.4, { type: 'triangle', vol: 0.022 - j * 0.004, lp: 850, send: 0.7 }));
      }
      // battement de cœur (double coup), absent une mesure sur quatre pour laisser respirer
      if (bar % 4 !== 3) {
        if (i % 8 === 0) mdrum('kick', 0.11);
        if (i % 8 === 1) mdrum('kick', 0.06);
      }
      if (i % 4 === 2) mtone(root, 0.5, { type: 'triangle', vol: 0.045, lp: 220 });
      if (i % 4 === 2) mdrum('hat', 0.008);
      // mélodie rare : une note du mode, parfois frottée d’un demi-ton qui glisse
      if ((i % 16 === 6 || i % 16 === 11) && Math.random() < 0.5) {
        const n = 62 + Z_SC[(Math.random() * Z_SC.length) | 0] + (Math.random() < 0.25 ? 12 : 0);
        mtone(n, 3.4, { type: 'sine', vol: 0.04, send: 0.9, slide: Math.random() < 0.3 ? 0.944 : 0 });
      }
      if (i % 32 === 12) mdrum('clang', 0.018);
    }
  };
  MOODS.z17alarm = {
    bpm: 128,
    f(i, bar) {
      const ch = Z_CH[bar % 2],
        root = ch[0] - 24;
      if (i % 4 === 0) mdrum('kick', 0.12);
      if (i % 8 === 4) mdrum('snare', 0.06);
      mdrum('hat', i % 2 ? 0.006 : 0.012);
      mtone(root + [0, 0, 1, 0][i % 4], 0.2, { type: 'sawtooth', vol: 0.06, lp: 320 + (i % 4 === 0 ? 300 : 0) });
      if (i % 16 === 0) {
        // sirène : montée puis descente
        mtone(69, 1.7, { type: 'sawtooth', vol: 0.026, lp: 1600, slide: 1.335, send: 0.5 });
        mtone(74, 1.7, { type: 'sawtooth', vol: 0.026, lp: 1600, slide: 0.749, at: 1.8, send: 0.5 });
        ch.forEach((n) => mtone(n + 12, 3.6, { type: 'square', vol: 0.012, lp: 1200, send: 0.5 }));
      }
      if (i % 32 === 28) mdrum('clang', 0.03);
    }
  };
  const PENTA = [0, 3, 5, 7, 10];
  const EXTRA = {
    ambient: (i, bar) => {
      const r = [45, 41, 38, 40][bar % 4];
      if (i % 8 === 0)
        mtone(r + 12 + PENTA[(i / 8 + bar) % 5 | 0], 2.6, { type: 'triangle', vol: 0.07, send: 0.6 });
      if (i % 32 === 24)
        [0, 3, 7].forEach((d, j) =>
          mtone(r + 24 + d, 1.8, { type: 'sine', vol: 0.05, at: j * 0.45, send: 0.8 })
        );
    },
    industrial: (i, bar) => {
      const r = [33, 33, 36, 31][bar % 4];
      if (i % 2 === 0)
        mtone(r + 24 + [0, 3, 7, 10, 12, 10, 7, 3][(i / 2) % 8 | 0], 0.22, {
          type: 'square',
          vol: 0.04,
          lp: 1900,
          send: 0.25
        });
      if (i % 16 === 8 && bar % 2 === 0)
        mtone(r + 36, 1.6, { type: 'sawtooth', vol: 0.04, lp: 1400, send: 0.5 });
    },
    victory: (i, bar) => {
      const c = [48, 43, 45, 41][bar % 4];
      if (i % 4 === 0)
        mtone(c + 24 + PENTA[(i / 4 + bar) % 5 | 0], 1.2, { type: 'triangle', vol: 0.07, send: 0.7 });
      if (i % 16 === 0) mtone(c - 12, 6, { type: 'sine', vol: 0.08 });
    }
  };
  Object.keys(EXTRA).forEach((k) => {
    const f0 = MOODS[k].f,
      e = EXTRA[k];
    MOODS[k].f = (i, bar) => {
      f0(i, bar);
      e(i, bar);
    };
  });
  /* ── Un thème par salle (1 à 6). « ok » = énigme de la salle résolue : le thème s’enrichit ── */
  const ROOM_OK = [
    null,
    () => State.power,
    () => State.solved,
    () => State.vaultUnlocked,
    () => State.power4,
    () => State.power5,
    () => State.wareCode
  ];
  let mRoom = 1;
  const okNow = () => !!(ROOM_OK[mRoom] && ROOM_OK[mRoom]());
  const pick = (a) => a[(Math.random() * a.length) | 0];
  // salle 1 · sas : nappe sombre en la mineur ; le courant revenu ajoute un pouls lent et une quinte chaude
  MOODS.r1 = {
    bpm: 56,
    f(i, bar) {
      MOODS.ambient.f(i, bar);
      if (okNow()) {
        if (i % 16 === 0) mdrum('kick', 0.05);
        if (i % 32 === 0) mtone(33, 12, { type: 'sawtooth', vol: 0.025, lp: 240, send: 0.4 });
        if (i % 16 === 8) mtone(64, 5, { type: 'triangle', vol: 0.025, lp: 1200, send: 0.7 });
      }
    }
  };
  // salle 2 · contrôle : électronique froide en mi mineur, arpège d’ordinateur ; erreurs bipées tant que la console n’est pas validée
  const R2 = [
    [40, 47, 52, 55],
    [36, 43, 48, 52],
    [38, 45, 50, 54],
    [35, 42, 47, 50]
  ];
  MOODS.r2 = {
    bpm: 84,
    f(i, bar) {
      const ch = R2[bar % 4],
        ok = okNow();
      if (i % 16 === 0) ch.forEach((n, j) => mtone(n, 5.6, { type: 'triangle', vol: 0.024 - j * 0.003, lp: 700, send: 0.6 }));
      if (i % 16 === 0) mtone(ch[0] - 12, 5.4, { type: 'sine', vol: 0.06 });
      mtone(ch[[0, 1, 2, 3, 2, 1][i % 6]] + 24, 0.18, { type: 'sine', vol: 0.026, lp: 2600, send: 0.35 });
      if (i % 2 === 1) mdrum('hat', 0.005);
      if (ok) {
        if (i % 8 === 0) mdrum('kick', 0.08);
        if (i % 8 === 4) mdrum('snare', 0.025);
        if (i % 4 === 2) mtone(ch[3] + 12, 0.3, { type: 'square', vol: 0.014, lp: 1600, send: 0.3 });
      } else if (i % 32 === 28) {
        mtone(81, 0.09, { type: 'square', vol: 0.018, lp: 3000 });
        mtone(81, 0.09, { type: 'square', vol: 0.018, lp: 3000, at: 0.16 });
      }
    }
  };
  // salle 3 · dortoir : boîte à musique désaccordée en do mineur, très réverbérée, sur un bourdon grave
  const R3 = [72, 75, 79, 77, 75, 74, 72, 0, 79, 80, 79, 77, 75, 74, 75, 0, 72, 75, 79, 84, 82, 79, 77, 0, 75, 74, 72, 71, 72, 0, 0, 0];
  MOODS.r3 = {
    bpm: 62,
    f(i, bar) {
      const n = R3[(i + (bar % 2) * 16) % 32];
      if (i % 2 === 0 && n) {
        mtone(n, 2.2, { type: 'sine', vol: 0.034, send: 0.9, detune: (Math.random() - 0.5) * 30 });
        mtone(n + 12, 1.1, { type: 'triangle', vol: 0.01, send: 0.9 });
      }
      if (i % 32 === 0) {
        mtone(36, 15, { type: 'sawtooth', vol: 0.03, lp: 190, send: 0.3 });
        mtone(43, 15, { type: 'triangle', vol: 0.018, lp: 300, send: 0.5 });
      }
      if (i % 64 === 40) mdrum('clang', 0.012);
      if (okNow() && i % 16 === 0)
        [48, 51, 55].forEach((m, j) => mtone(m, 6, { type: 'triangle', vol: 0.02, lp: 900, at: j * 0.08, send: 0.7 }));
    }
  };
  // salle 4 · distribution : machinerie en ré mineur ; générateur éteint = pas de rythme, rallumé = moteur à plein régime
  MOODS.r4 = {
    bpm: 90,
    f(i, bar) {
      const ok = okNow(),
        root = [38, 38, 41, 36][bar % 4];
      const p = [0, null, 0, 12, null, 0, null, 10][i % 8];
      if (p !== null && (ok || i % 4 === 0)) mtone(root - 12 + p, 0.3, { type: 'sawtooth', vol: 0.06, lp: ok ? 420 : 260 });
      if (i % 8 === 6) mdrum('clang', ok ? 0.02 : 0.014);
      if (i % 16 === 0) mtone(root - 24, 10.5, { type: 'sine', vol: 0.05 });
      if (ok) {
        if (i % 4 === 0) mdrum('kick', 0.1);
        if (i % 8 === 4) mdrum('snare', 0.04);
        if (i % 2 === 1) mdrum('hat', 0.007);
        if (i % 2 === 0) mtone(root + 12 + [0, 3, 7, 10][(i / 2) % 4 | 0], 0.2, { type: 'square', vol: 0.016, lp: 1500, send: 0.3 });
      } else if (i % 16 === 12) mdrum('kick', 0.05);
    }
  };
  // salle 5 · hangar : pouls industriel immense ; une nappe large s’ouvre quand le courant revient
  MOODS.r5 = {
    bpm: 96,
    f(i, bar) {
      MOODS.industrial.f(i, bar);
      if (okNow() && i % 32 === 0)
        [45, 48, 52, 57].forEach((n) => mtone(n, 10, { type: 'sawtooth', vol: 0.012, lp: 1100, send: 0.8, detune: (Math.random() - 0.5) * 14 }));
    }
  };
  // salle 6 · entrepôt : ostinato tendu en fa# mineur (course vers la sortie) ; digicode validé = accords majeurs
  MOODS.r6 = {
    bpm: 108,
    f(i, bar) {
      const ok = okNow(),
        roots = ok ? [42, 38, 45, 40] : [42, 42, 38, 40],
        r = roots[bar % 4];
      mtone(r - 12 + [0, 0, 12, 0, 7, 0, 12, 3][i % 8], 0.16, { type: 'sawtooth', vol: 0.045, lp: 380 });
      if ([0, 6, 10].includes(i % 16)) mdrum('kick', 0.1);
      if (i % 8 === 4) mdrum('snare', 0.035);
      if (i % 2 === 1) mdrum('hat', 0.006);
      if (i % 16 === 0) {
        const ch = ok ? [r + 12, r + 16, r + 19] : [r + 12, r + 15, r + 19];
        ch.forEach((n) => mtone(n, 4.4, { type: 'sawtooth', vol: 0.012, lp: 1300, send: 0.6, detune: (Math.random() - 0.5) * 12 }));
      }
      if (i % 4 === 2 && Math.random() < 0.35) mtone(r + 24 + pick(ok ? [0, 4, 7, 11] : [0, 3, 7, 10]), 0.9, { type: 'triangle', vol: 0.024, send: 0.7 });
    }
  };
  function moodNow() {
    if (Z17W.active) return Z17W.musicMood();
    if (State.doorExit) return 'victory';
    mRoom = Math.min(6, Math.max(1, roomOf(rig.pos.z) || 1));
    return 'r' + mRoom;
  }
  function musicTick(t, n) {
    if (sfxBus) sfxBus.gain.setTargetAtTime(SOUND.sfx, n, 0.1);
    if (master) master.gain.setTargetAtTime(SOUND.master, n, 0.08);
    if (!SOUND.musicOn || !musBus) return;
    const m = moodNow();
    if (m !== mMood) {
      // fondu : l’ancien thème s’éteint, le nouveau démarre une fois le silence revenu
      const first = !mMood,
        old = mBus;
      mMood = m;
      mStep = 0;
      mBar = 0;
      if (old) {
        old.gain.setTargetAtTime(0, n, 0.35);
        setTimeout(() => old.disconnect(), 3000);
      }
      mBus = ctx.createGain();
      mBus.gain.setValueAtTime(first ? 1 : 0, n);
      if (!first) mBus.gain.setTargetAtTime(1, n + 0.5, 0.4);
      mBus.connect(musBus);
      mNext = Math.max(mNext, n + (first ? 0.15 : 0.5));
    }
    musBus.gain.setTargetAtTime(SOUND.music * SOUND.musicBoost, n, 0.3);
    const M = MOODS[m],
      dur = 60 / M.bpm / 2;
    if (mNext < n - 1) mNext = n + 0.1;
    while (mNext < n + 0.3) {
      const at = mNext - n;
      mAt = Math.max(0, at);
      try {
        M.f(mStep, mBar);
      } catch (e) {}
      mAt = 0;
      mStep++;
      if (mStep % 16 === 0) mBar++;
      mNext += dur;
    }
  }
  // ── bibliothèque d’effets ──
  const lib = {
    click() {
      tone(1500, 0.04, { type: 'square', vol: 0.05 });
      noise(0.03, { type: 'highpass', f: 3000, vol: 0.06 });
    },
    tick() {
      tone(2600, 0.02, { vol: 0.02 });
    }, // survol d’un objet
    key() {
      tone(880, 0.06, { type: 'square', vol: 0.06 });
      noise(0.02, { type: 'highpass', f: 4000, vol: 0.05 });
    }, // chiffre du digicode
    error() {
      tone(170, 0.4, { type: 'sawtooth', vol: 0.14, slide: 80, lp: 900 });
      tone(130, 0.4, { type: 'square', vol: 0.07, slide: 70, at: 0.05, lp: 700 });
    },
    locked() {
      tone(130, 0.16, { type: 'square', vol: 0.1, slide: 90, lp: 800 });
      noise(0.06, { f: 900, vol: 0.2 });
    },
    success() {
      [660, 880, 1320].forEach((f, i) => tone(f, 0.28, { vol: 0.1, at: i * 0.1, send: 0.3 }));
    },
    zoom() {
      noise(0.35, { type: 'bandpass', f: 400, f2: 2400, q: 1.2, vol: 0.08 });
    },
    lever() {
      noise(0.12, { f: 400, vol: 0.4 });
      tone(65, 0.35, { vol: 0.3, slide: 38 });
      tone(310, 0.18, { type: 'square', vol: 0.07, slide: 190, lp: 1500, at: 0.04, send: 0.3 });
      creak(0.5, 0.04);
    },
    power() {
      tone(38, 1.8, { type: 'sawtooth', vol: 0.18, slide: 130, lp: 300 });
      noise(1.6, { type: 'bandpass', f: 120, f2: 900, q: 1, vol: 0.12 });
      tone(1200, 0.1, { type: 'square', vol: 0.05, at: 1.2 });
      tone(1600, 0.1, { type: 'square', vol: 0.05, at: 1.35 });
    },
    unlock() {
      [0, 0.14].forEach((a) => {
        noise(0.05, { type: 'bandpass', f: 2200, q: 3, vol: 0.25, at: a });
        tone(200, 0.09, { type: 'square', vol: 0.12, slide: 110, at: a, lp: 900, send: 0.15 });
      });
    },
    door() {
      creak(1.6, 0.1);
      noise(1.7, { f: 130, vol: 0.3, send: 0.2 });
      noise(0.9, { type: 'highpass', f: 3500, vol: 0.06, at: 0.1 });
      tone(48, 0.5, { vol: 0.35, slide: 32, at: 1.5, send: 0.4 });
      noise(0.2, { f: 300, vol: 0.35, at: 1.5 });
    },
    locker() {
      creak(0.9, 0.1);
      noise(0.08, { f: 500, vol: 0.3, at: 0.85 });
    },
    boom() {
      noise(0.9, { type: 'lowpass', f: 500, vol: 0.6, send: 0.4 });
      tone(55, 0.7, { type: 'sine', vol: 0.5, slide: 25 });
    },
    neonflick() {
      for (let i = 0; i < 7; i++) {
        noise(0.05, { type: 'highpass', f: 3500, vol: 0.059, at: i * 0.11 + Math.random() * 0.05 });
        tone(100, 0.07, { type: 'sawtooth', vol: 0.023, at: i * 0.11, lp: 600 });
      }
    },
    neonoff() {
      noise(0.06, { type: 'highpass', f: 5000, vol: 0.09 });
      tone(120, 0.55, { type: 'sawtooth', vol: 0.032, slide: 45, lp: 500 });
      tone(60, 0.5, { type: 'square', vol: 0.018, slide: 30, lp: 300, at: 0.04 });
    },
    neonon() {
      noise(0.04, { type: 'highpass', f: 4500, vol: 0.081 });
      for (let i = 0; i < 4; i++) noise(0.04, { type: 'highpass', f: 3500, vol: 0.045, at: 0.08 + i * 0.1 });
      tone(80, 0.7, { type: 'sawtooth', vol: 0.023, slide: 105, lp: 500, at: 0.05 });
    },
    sparkle() {
      for (let i = 0; i < 9; i++) {
        tone(2200 + Math.random() * 3800, 0.06, {
          type: 'square',
          vol: 0.03,
          at: i * 0.045 + Math.random() * 0.03,
          lp: 7000
        });
        noise(0.03, { type: 'highpass', f: 6000, vol: 0.08, at: i * 0.05 });
      }
      tone(900, 0.25, { vol: 0.04, slide: 2400, at: 0.02 });
    },
    pour() {
      for (let i = 0; i < 9; i++) noise(0.17, { type: 'bandpass', f: 450 + i * 70, vol: 0.1, at: i * 0.14 });
    },
    sputter() {
      tone(75, 0.3, { type: 'sawtooth', vol: 0.14, slide: 28, lp: 380 });
      noise(0.25, { f: 300, vol: 0.16, at: 0.04 });
      tone(60, 0.2, { type: 'square', vol: 0.08, slide: 25, lp: 300, at: 0.3 });
    },
    genstart() {
      tone(40, 1.4, { type: 'sawtooth', vol: 0.2, slide: 70, lp: 320 });
      tone(80, 1.2, { type: 'square', vol: 0.07, slide: 60, lp: 420, at: 0.15 });
      noise(0.5, { f: 260, vol: 0.2, at: 0.05 });
    },
    paper() {
      noise(0.25, { type: 'bandpass', f: 3800, q: 0.8, vol: 0.12 });
    },
    step() {
      noise(0.09, { f: 260, vol: 0.2 });
      tone(70, 0.1, { vol: 0.12, slide: 45 });
    },
    press(c) {
      tone({ green: 523, red: 392, blue: 659 }[c] || 500, 0.2, { vol: 0.1, send: 0.25 });
      noise(0.04, { type: 'highpass', f: 2500, vol: 0.1 });
    },
    drip() {
      const f = 1500 + Math.random() * 900;
      tone(f, 0.07, { vol: 0.05, slide: f * 0.55, send: 0.9 });
      tone(f * 0.5, 0.06, { vol: 0.025, slide: f * 0.3, at: 0.04, send: 0.9 });
    },
    flash() {
      tone(1800, 0.02, { type: 'square', vol: 0.04 });
      noise(0.03, { type: 'highpass', f: 3500, vol: 0.06 });
    },
    radio() {
      noise(1.4, { type: 'bandpass', f: 1800, f2: 900, q: 2, vol: 0.12, send: 0.3 });
      [0, 0.25, 0.5, 0.9].forEach((a, i) =>
        tone(500 + i * 190, 0.12, { type: 'square', vol: 0.03, at: a, lp: 1400 })
      );
    },
    genstart() {
      tone(30, 2.6, { type: 'sawtooth', vol: 0.25, slide: 70, lp: 260 });
      noise(2.4, { type: 'bandpass', f: 100, f2: 700, q: 1, vol: 0.15 });
      [1.6, 1.9, 2.2].forEach((a) => noise(0.08, { f: 300, vol: 0.3, at: a }));
    },
    clank() {
      tone(150, 1.2, { type: 'square', vol: 0.04, slide: 130, lp: 500, send: 0.9 });
      noise(0.3, { type: 'bandpass', f: 900, q: 6, vol: 0.05, send: 0.9 });
    },
    // ── serrures / casiers réalistes ──
    cutlock() {
      noise(0.05, { type: 'highpass', f: 3200, vol: 0.4 });
      tone(1400, 0.08, { type: 'square', vol: 0.1, slide: 500, lp: 5000 });
      noise(0.03, { type: 'bandpass', f: 2400, q: 5, vol: 0.25, at: 0.07 });
      tone(300, 0.12, { type: 'square', vol: 0.08, slide: 120, lp: 900, at: 0.02 });
    }, // pince : « crac » du cadenas
    padfall() {
      [0, 0.15, 0.26, 0.34].forEach((a, i) => {
        tone(2700 - i * 320, 0.55, { vol: 0.07 / (i + 1), at: a, send: 0.5 });
        tone(4100 - i * 420, 0.3, { vol: 0.035 / (i + 1), at: a });
        noise(0.02, { type: 'highpass', f: 5200, vol: 0.12 / (i + 1), at: a });
      });
    }, // cadenas qui rebondit au sol
    latch() {
      noise(0.04, { type: 'bandpass', f: 2200, q: 3, vol: 0.32 });
      tone(190, 0.09, { type: 'square', vol: 0.1, slide: 90, lp: 600 });
      noise(0.03, { type: 'bandpass', f: 3600, q: 4, vol: 0.2, at: 0.1 });
      tone(1500, 0.2, { vol: 0.04, slide: 800, at: 0.1, send: 0.5 });
    }, // bouton / loquet métallique qui se libère
    lockerdoor() {
      tone(210, 0.75, { type: 'sawtooth', vol: 0.05, slide: 350, lp: 900, send: 0.6 });
      tone(265, 0.65, { type: 'sawtooth', vol: 0.03, slide: 430, lp: 700, at: 0.1, send: 0.6 });
      noise(0.65, { type: 'bandpass', f: 720, q: 2, vol: 0.04, at: 0.05 });
      tone(70, 0.22, { vol: 0.16, slide: 38, at: 0.75 });
      noise(0.08, { type: 'lowpass', f: 500, vol: 0.12, at: 0.75 });
    }, // porte qui grince puis bute
    drill() {
      tone(170, 1.5, { type: 'sawtooth', vol: 0.12, slide: 140, lp: 950 });
      tone(340, 1.5, { type: 'square', vol: 0.04, slide: 280, lp: 1400 });
      noise(1.5, { type: 'bandpass', f: 2600, q: 1.2, vol: 0.1 });
      noise(0.4, { type: 'highpass', f: 5000, vol: 0.08, at: 0.3 });
    }, // perceuse sans fil
    // ── ambiances de salle (événements aléatoires) ──
    creak() {
      tone(120, 1.2, { type: 'sawtooth', vol: 0.03, slide: 190, lp: 500, send: 0.9 });
      tone(130, 1.0, { type: 'sawtooth', vol: 0.02, slide: 210, lp: 420, at: 0.2, send: 0.9 });
    },
    wind() {
      noise(3.2, { type: 'bandpass', f: 420, f2: 900, q: 1.4, vol: 0.07, send: 0.8 });
    },
    moan() {
      tone(130, 1.6, { type: 'sawtooth', vol: 0.035, slide: 85, lp: 420, send: 0.9 });
      tone(190, 1.4, { type: 'triangle', vol: 0.025, slide: 120, at: 0.1, send: 0.9 });
    },
    chain() {
      [0, 0.09, 0.21, 0.3, 0.46].forEach((a) => {
        noise(0.05, { type: 'bandpass', f: 3000 + Math.random() * 1500, q: 6, vol: 0.07, at: a, send: 0.6 });
        tone(1800 + Math.random() * 900, 0.12, { vol: 0.015, at: a });
      });
    },
    radio() {
      noise(1.4, { type: 'bandpass', f: 1800, q: 0.8, vol: 0.05, send: 0.2 });
      [0.2, 0.6, 0.9].forEach((a) =>
        tone(520 + Math.random() * 500, 0.1, { type: 'square', vol: 0.012, at: a, lp: 2200 })
      );
    },
    beepfar() {
      [0, 0.25].forEach((a) => tone(1250, 0.08, { type: 'square', vol: 0.018, at: a, lp: 2500, send: 0.7 }));
    },
    slamfar() {
      noise(0.18, { type: 'lowpass', f: 380, vol: 0.2, send: 1 });
      tone(60, 0.3, { vol: 0.12, slide: 35, send: 0.8 });
      tone(2400, 0.4, { vol: 0.012, send: 1, at: 0.02 });
    }
  };
  function play(name, ...a) {
    if (name === 'locked' && actObj) rattle(actObj);
    if (!ctx || !on) return;
    const id = name === 'press' ? 'press-' + a[0] : name;
    try {
      if (!playFile(id) && lib[name]) lib[name](...a); // fichier pas encore prêt ou absent : synthèse
    } catch (e) {}
  }
  // état du chargement des fichiers (diagnostic : SND.files() dans la console)
  const files = () => ({
    voices: voices.filter((v) => !v.stopping).length,
    playing: voices.filter((v) => !v.stopping).map((v) => v.id),
    total: Object.keys(SFX_FILES).length,
    loaded: Object.keys(sfxBuf).length,
    failed: [...sfxFailed]
  });
  function update(t) {
    // appelé à chaque image : sons « vivants » liés à l’état du jeu
    if (!ctx || !on) return;
    const n = now();
    musicTick(t, n);
    buzzG.gain.setTargetAtTime((neon.k[State.room] || 0) * 0.01 + 0.002, n, 0.1);
    if (humG) {
      const dg = State.gen1 ? Math.hypot(rig.pos.x - genG.position.x, rig.pos.z - genG.position.z) : 99;
      humG.gain.setTargetAtTime(State.gen1 ? Math.pow(Math.max(0, 1 - dg / 11), 2) * 0.16 : 0, n, 0.15);
    }
    if (t < neon.spark[State.room] && t - lastCrack > 0.05) {
      lastCrack = t;
      noise(0.04, { type: 'highpass', f: 4000, vol: 0.07 });
    } // crépitements
    const alarmOn =
      SOUND.alarm &&
      [
        !State.power,
        !State.solved,
        !State.vaultUnlocked,
        !State.power4,
        !State.power5,
        !State.wareCode
      ][State.room - 1];
    alarmG.gain.setTargetAtTime(alarmOn && Math.sin(t * 4) > 0 ? 0.004 : 0, n, 0.02);
    const k = Math.max(0, 1 - Math.hypot(rig.pos.x + 2.8, rig.pos.z + 10.2) / 7);
    tankG.gain.setTargetAtTime(0.05 * k, n, 0.2);
    tankN.gain.setTargetAtTime(0.08 * k, n, 0.2);
    if (ctx && t > (SND._env || 0)) {
      // évènement d’ambiance propre à la salle courante
      const r = State.room,
        P = {
          1: ['creak', 'wind', 'beepfar', 'radio'],
          2: ['creak', 'chain', 'drip'],
          3: ['moan', 'creak'],
          4: ['chain', 'slamfar', 'drip'],
          5: ['wind', 'slamfar', 'beepfar'],
          6: ['wind', 'slamfar', 'chain']
        }[r] || ['creak'];
      SND._env = t + 8 + Math.random() * 9;
      const k = P[Math.floor(Math.random() * P.length)];
      play(k);
    }
    if (wet && ctx) {
      const rv = State.room <= 4 ? 0.22 : 0.5;
      wet.gain.setTargetAtTime(rv, ctx.currentTime, 1.2);
    }
    if (t > nextDrip) {
      nextDrip = t + 1.2 + Math.random() * 4.5;
      if (SOUND.drips) play('drip');
    }
    if (t > nextClank) {
      nextClank = t + 14 + Math.random() * 22;
      play('clank');
    }
  }
  function toggle() {
    on = !on;
    init();
    resume();
    if (ctx) master.gain.setTargetAtTime(on ? SOUND.master : 0, now(), 0.05);
    sndLabel();
  }
  return {
    init,
    resume,
    pause,
    play,
    files,
    mood: () => mMood, // thème musical en cours (tests)
    update,
    toggle,
    get on() {
      return on;
    }
  };
})();
function sndLabel() {
  document.getElementById('snd').textContent = SND.on ? TEXTS.ui.soundOn : TEXTS.ui.soundOff;
}
// Les navigateurs exigent un geste de l’utilisateur avant de lancer le son : on démarre au premier clic / touche.
// Écoute en phase de capture : le clic sur la vue 3D (capture du curseur) ne doit pas l’intercepter.
['pointerdown', 'keydown'].forEach((ev) =>
  addEventListener(
    ev,
    () => {
      SND.init();
      SND.resume();
    },
    true
  )
);
document.getElementById('snd').onclick = () => SND.toggle();
