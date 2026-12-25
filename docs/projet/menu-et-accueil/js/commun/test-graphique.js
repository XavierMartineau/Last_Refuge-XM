/* LAST REFUGE · XM — Test graphique (fenêtre ouverte depuis les réglages).
   Montre le matériel détecté, les FPS en direct, puis rend une scène de test
   (couloir du bunker en raymarching) avec vos réglages et chaque profil
   graphique, à la résolution réelle de l'écran. Le profil le plus élevé qui
   reste fluide est recommandé ; il peut être appliqué en un clic.
   Aucune dépendance : WebGL brut, chargé à la demande par reglages.js. */
(() => {
  const SELF = document.currentScript && document.currentScript.src;
  const PROFILS = ["potato", "low", "normal", "high"];
  const NOMS = { current: "Vos réglages", potato: "Potato PC", low: "Faible", normal: "Normal", high: "Haut", custom: "Personnalisé", adjusted: "Preset ajusté" };
  const MESURE_MS = 4000, CHAUFFE_MS = 700, LENTE_MS = 25;

  let ouvert = null; // état de la fenêtre ouverte

  /* ---------- styles, chargés une seule fois ---------- */
  function chargerStyles() {
    if (document.querySelector("link[data-test-graphique]")) return;
    const l = document.createElement("link");
    l.rel = "stylesheet";
    l.dataset.testGraphique = "";
    l.href = new URL("../../css/commun/test-graphique.css?v=20261222c", SELF || location.href).href;
    document.head.appendChild(l);
  }

  /* ---------- matériel ---------- */
  function lireMateriel(gl) {
    const info = {};
    const dbg = gl.getExtension("WEBGL_debug_renderer_info");
    info.gpu = (dbg && gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL)) || gl.getParameter(gl.RENDERER) || "Inconnu";
    info.vendeur = (dbg && gl.getParameter(dbg.UNMASKED_VENDOR_WEBGL)) || gl.getParameter(gl.VENDOR) || "";
    info.webgl = (typeof WebGL2RenderingContext !== "undefined" && gl instanceof WebGL2RenderingContext) ? "WebGL 2" : "WebGL 1";
    info.maxTexture = gl.getParameter(gl.MAX_TEXTURE_SIZE) || 0;
    info.maxRendu = gl.getParameter(gl.MAX_RENDERBUFFER_SIZE) || 0;
    const aniso = gl.getExtension("EXT_texture_filter_anisotropic");
    info.aniso = aniso ? gl.getParameter(aniso.MAX_TEXTURE_MAX_ANISOTROPY_EXT) : 0;
    info.coeurs = navigator.hardwareConcurrency || 0;
    info.memoire = navigator.deviceMemory || 0;
    info.dpr = window.devicePixelRatio || 1;
    info.ecran = `${screen.width} × ${screen.height}`;
    info.fenetre = [Math.round(innerWidth * info.dpr), Math.round(innerHeight * info.dpr)];
    const ua = navigator.userAgentData && navigator.userAgentData.brands;
    const marque = ua && ua.find((b) => !/Not.?A.?Brand|Chromium/i.test(b.brand));
    info.navigateur = marque ? `${marque.brand} ${marque.version}` : (navigator.userAgent.match(/(Firefox|Edg|Chrome|Safari)\/[\d.]+/) || ["Navigateur"])[0].replace("/", " ");
    info.gpu = info.gpu.replace(/^ANGLE \((.*)\)$/, "$1").replace(/\s*(Direct3D|D3D|OpenGL|Vulkan|Metal)\S*.*$/i, "").replace(/\s+\(0x[0-9a-f]+\)/i, "").replace(/^[^,]+,\s*/, "").replace(/,\s*$/, "").trim() || "Inconnu";
    return info;
  }

  // estimation avant le test, d'après le nom de la carte graphique
  function estimer(info) {
    const g = info.gpu.toLowerCase();
    if (/swiftshader|llvmpipe|software|basic render|microsoft basic/.test(g)) return "potato";
    if (/rtx|radeon rx [5-9]\d{3}|rx [67]\d{3}|apple m\d (pro|max|ultra)|arc a7/.test(g)) return "high";
    if (/gtx|radeon rx|apple m\d|iris xe|arc|radeon(\(tm\))? graphics|adreno (7|8)\d\d/.test(g)) return info.memoire && info.memoire <= 4 ? "low" : "normal";
    if (/intel.*(hd|uhd)|mali|adreno|powervr|videocore/.test(g)) return "low";
    return info.coeurs >= 8 ? "normal" : "low";
  }

  /* ---------- scène de test ---------- */
  const VS = "attribute vec2 a;varying vec2 v;void main(){v=a*.5+.5;gl_Position=vec4(a,0.,1.);}";
  const FS_SCENE = `precision highp float;
varying vec2 v;
uniform vec2 uRes;uniform float uTime;uniform int uSteps;uniform float uShadow;uniform float uFar;uniform sampler2D uTex;
float sdBox(vec3 p,vec3 b){vec3 d=abs(p)-b;return length(max(d,0.))+min(max(d.x,max(d.y,d.z)),0.);}
float map(vec3 p){
  float tun=2.4-length(p.xy*vec2(.75,1.));
  vec3 q=p;q.z=mod(q.z,5.)-2.5;q.x=abs(q.x);
  float pil=sdBox(q-vec3(1.75,0.,0.),vec3(.22,2.2,.22));
  float poutre=sdBox(q-vec3(0.,1.9,0.),vec3(2.,.12,.18));
  return min(min(tun,p.y+1.3),min(pil,poutre));
}
vec3 nrm(vec3 p){vec2 e=vec2(.002,-.002);return normalize(e.xyy*map(p+e.xyy)+e.yyx*map(p+e.yyx)+e.yxy*map(p+e.yxy)+e.xxx*map(p+e.xxx));}
float ombre(vec3 ro,vec3 rd,float tmax){float r=1.,t=.05;for(int i=0;i<40;i++){float h=map(ro+rd*t);r=min(r,10.*h/t);t+=clamp(h,.02,.3);if(r<.01||t>tmax)break;}return clamp(r,0.,1.);}
void main(){
  vec2 uv=(gl_FragCoord.xy*2.-uRes)/uRes.y;
  vec3 ro=vec3(sin(uTime*.4)*.5,.1+sin(uTime*.9)*.06,uTime*2.2);
  vec3 rd=normalize(vec3(uv.x,uv.y-.05,1.6));
  float t=0.,hit=0.;
  for(int i=0;i<200;i++){if(i>=uSteps)break;float d=map(ro+rd*t);if(d<.001*t){hit=1.;break;}t+=d;if(t>uFar)break;}
  vec3 col=vec3(.01,.012,.012);
  if(hit>.5){
    vec3 p=ro+rd*t,n=nrm(p);
    vec3 alb=mix(vec3(.11,.12,.115),texture2D(uTex,vec2(p.x+p.z,p.y+p.z*.37)*.18).rgb*.45,.5);
    float cell=floor(p.z/5.);
    vec3 lp=vec3(0.,1.7,(cell+.5)*5.),l=lp-p;float ld=length(l);l/=ld;
    float dif=max(dot(n,l),0.)/(1.+ld*ld*.15);
    float gr=.8+.2*step(.4,fract(sin(cell*12.9+floor(uTime*9.))*43758.5));
    float sh=uShadow>.5?ombre(p+n*.01,l,ld):1.;
    vec3 lc=mod(cell,3.)<.5?vec3(1.,.16,.1):vec3(.5,.9,.62);
    col=alb*(.02+dif*sh*lc*1.5*gr);
    col=mix(col,vec3(.008,.012,.011),1.-exp(-t*.09));
  }
  gl_FragColor=vec4(col,1.);
}`;
  const FS_FLOU = `precision mediump float;varying vec2 v;uniform sampler2D uSrc;uniform vec2 uDir;uniform float uSeuil;
void main(){vec3 c=vec3(0.);float w[5];w[0]=.227;w[1]=.195;w[2]=.122;w[3]=.054;w[4]=.016;
for(int i=-4;i<=4;i++){float k=w[i<0?-i:i];vec3 s=texture2D(uSrc,v+uDir*float(i)).rgb;c+=max(s-uSeuil,0.)*k;}
gl_FragColor=vec4(c*1.6,1.);}`;
  const FS_FINAL = `precision mediump float;varying vec2 v;uniform sampler2D uScene;uniform sampler2D uHalo;uniform float uHaloOn;
void main(){vec3 c=texture2D(uScene,v).rgb+uHaloOn*texture2D(uHalo,v).rgb*1.1;c=c/(1.+c)*1.35;gl_FragColor=vec4(pow(c,vec3(.4545)),1.);}`;

  function creerMoteur(canvas) {
    const attrs = { antialias: false, alpha: false, depth: false, powerPreference: "high-performance", preserveDrawingBuffer: false };
    const gl = canvas.getContext("webgl2", attrs) || canvas.getContext("webgl", attrs);
    if (!gl) return null;
    const prog = (fs) => {
      const p = gl.createProgram();
      [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, fs]].forEach(([type, src]) => {
        const s = gl.createShader(type);
        gl.shaderSource(s, src);
        gl.compileShader(s);
        if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s));
        gl.attachShader(p, s);
      });
      gl.bindAttribLocation(p, 0, "a");
      gl.linkProgram(p);
      if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
      const u = {};
      const n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS);
      for (let i = 0; i < n; i++) { const name = gl.getActiveUniform(p, i).name; u[name] = gl.getUniformLocation(p, name); }
      return { p, u };
    };
    const scene = prog(FS_SCENE), flou = prog(FS_FLOU), final = prog(FS_FINAL);
    const buf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, buf);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0);
    gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);

    const cible = (w, h) => {
      const tex = gl.createTexture();
      gl.bindTexture(gl.TEXTURE_2D, tex);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      const fb = gl.createFramebuffer();
      gl.bindFramebuffer(gl.FRAMEBUFFER, fb);
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tex, 0);
      gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      return { tex, fb, w, h };
    };
    const liberer = (c) => { if (c) { gl.deleteTexture(c.tex); gl.deleteFramebuffer(c.fb); } };

    let cibles = null, texture = null, tailleTex = 0, reglage = null;

    function texturer(taille) {
      // WebGL 1 ne répète que des textures en puissance de deux (720 → 512).
      if (!gl.texStorage2D) taille = 2 ** Math.floor(Math.log2(taille));
      if (taille === tailleTex) return;
      if (texture) gl.deleteTexture(texture);
      const n = taille * taille, data = new Uint32Array(n);
      let s = 0x9e3779b9;
      for (let i = 0; i < n; i++) {
        s ^= s << 13; s ^= s >>> 17; s ^= s << 5;
        const g = 70 + (s & 127);
        data[i] = 0xff000000 | ((g * .9) << 16) | (g << 8) | (g * .95);
      }
      texture = gl.createTexture();
      gl.bindTexture(gl.TEXTURE_2D, texture);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, taille, taille, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(data.buffer));
      gl.generateMipmap(gl.TEXTURE_2D);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.REPEAT);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.REPEAT);
      tailleTex = taille;
    }

    // r : { largeur, hauteur, texture, halo, ombres, distance }
    function configurer(r) {
      reglage = r;
      if (canvas.width !== r.largeur || canvas.height !== r.hauteur || !cibles) {
        canvas.width = r.largeur;
        canvas.height = r.hauteur;
        if (cibles) Object.values(cibles).forEach(liberer);
        const hw = Math.max(1, r.largeur >> 1), hh = Math.max(1, r.hauteur >> 1);
        cibles = { scene: cible(r.largeur, r.hauteur), a: cible(hw, hh), b: cible(hw, hh) };
      }
      texturer(r.texture);
    }

    function rendre(temps) {
      if (!reglage) return;
      const r = reglage;
      const pas = Math.max(24, Math.min(180, Math.round(r.distance / 2.6)));
      gl.bindFramebuffer(gl.FRAMEBUFFER, cibles.scene.fb);
      gl.viewport(0, 0, r.largeur, r.hauteur);
      gl.useProgram(scene.p);
      gl.uniform2f(scene.u.uRes, r.largeur, r.hauteur);
      gl.uniform1f(scene.u.uTime, temps);
      gl.uniform1i(scene.u.uSteps, pas);
      gl.uniform1f(scene.u.uShadow, r.ombres ? 1 : 0);
      gl.uniform1f(scene.u.uFar, r.distance / 5);
      gl.activeTexture(gl.TEXTURE0);
      gl.bindTexture(gl.TEXTURE_2D, texture);
      gl.uniform1i(scene.u.uTex, 0);
      gl.drawArrays(gl.TRIANGLES, 0, 3);

      if (r.halo) {
        gl.useProgram(flou.p);
        gl.uniform1i(flou.u.uSrc, 0);
        [[cibles.scene, cibles.a, [2 / r.largeur, 0], .32], [cibles.a, cibles.b, [0, 2 / r.hauteur], 0]].forEach(([src, dst, dir, seuil]) => {
          gl.bindFramebuffer(gl.FRAMEBUFFER, dst.fb);
          gl.viewport(0, 0, dst.w, dst.h);
          gl.bindTexture(gl.TEXTURE_2D, src.tex);
          gl.uniform2f(flou.u.uDir, dir[0], dir[1]);
          gl.uniform1f(flou.u.uSeuil, seuil);
          gl.drawArrays(gl.TRIANGLES, 0, 3);
        });
      }

      gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      gl.viewport(0, 0, r.largeur, r.hauteur);
      gl.useProgram(final.p);
      gl.activeTexture(gl.TEXTURE0);
      gl.bindTexture(gl.TEXTURE_2D, cibles.scene.tex);
      gl.uniform1i(final.u.uScene, 0);
      gl.activeTexture(gl.TEXTURE1);
      gl.bindTexture(gl.TEXTURE_2D, cibles.b.tex);
      gl.uniform1i(final.u.uHalo, 1);
      gl.uniform1f(final.u.uHaloOn, r.halo ? 1 : 0);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      gl.activeTexture(gl.TEXTURE0);
    }

    function detruire() {
      const lose = gl.getExtension("WEBGL_lose_context");
      if (lose) lose.loseContext();
    }

    return { gl, configurer, rendre, detruire };
  }

  /* ---------- outils ---------- */
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  const verdict = (r) => (r.fps >= 50 && r.lentes / r.images <= .05 ? "ok" : r.fps >= 30 ? "limite" : "faible");
  const VERDICTS = { ok: "Fluide", limite: "Limite", faible: "Insuffisant", ignore: "Ignoré", attente: "En attente", encours: "En cours" };

  function resolution(valeurs, info) {
    const k = Math.max(.25, (valeurs.renderScale || 100) / 100);
    const max = Math.min(info.maxRendu || 4096, 4096);
    let w = Math.round(info.fenetre[0] * k), h = Math.round(info.fenetre[1] * k);
    const trop = Math.max(w / max, h / max, 1);
    return [Math.max(2, Math.round(w / trop)), Math.max(2, Math.round(h / trop))];
  }

  function reglageRendu(valeurs, info) {
    const [largeur, hauteur] = resolution(valeurs, info);
    const voulu = valeurs.textureSize > 0 ? valeurs.textureSize : 4096;
    const texture = [4096, 2048, 1024, 720, 512].find((t) => t <= voulu && t <= (info.maxTexture || 4096)) || 512;
    return {
      largeur, hauteur, texture,
      halo: !!valeurs.bloom && !valeurs.lowEnd,
      ombres: !!valeurs.shadows && !valeurs.lowEnd,
      distance: valeurs.lowEnd ? Math.min(60, valeurs.viewDistance) : valeurs.viewDistance
    };
  }

  /* ---------- fenêtre ---------- */
  function open(opts) {
    if (ouvert) return;
    chargerStyles();
    const doc = document;
    const precedent = doc.activeElement;
    const el = doc.createElement("div");
    el.className = "tg";
    el.setAttribute("role", "dialog");
    el.setAttribute("aria-modal", "true");
    el.setAttribute("aria-labelledby", "tg-titre");
    el.innerHTML = `
      <div class="tg__panneau">
        <header class="tg__tete">
          <div>
            <h2 id="tg-titre" class="tg__titre">Test graphique</h2>
            <p class="tg__sous">Rend une scène du bunker avec vos réglages puis chaque profil, à la résolution de votre écran, pour trouver le plus élevé qui reste fluide.</p>
          </div>
          <button type="button" class="tg__fermer" data-tg="fermer" aria-label="Fermer le test graphique">✕</button>
        </header>

        <div class="tg__haut">
          <section class="tg__apercu" aria-label="Aperçu du rendu">
            <canvas class="tg__canvas"></canvas>
            <div class="tg__repos"><span>Aperçu du test</span><small>La scène s’affiche ici pendant le test.</small></div>
            <div class="tg__hud" aria-live="off">
              <p class="tg__fps"><b data-tg="fps">--</b><span>FPS</span></p>
              <p class="tg__ms"><b data-tg="ms">--</b> <span>ms par image</span></p>
              <p class="tg__etiquette" data-tg="etiquette"></p>
            </div>
            <canvas class="tg__courbe" width="600" height="90" aria-hidden="true"></canvas>
          </section>

          <section class="tg__materiel" aria-labelledby="tg-mat">
            <h3 id="tg-mat" class="tg__h3">Votre matériel</h3>
            <dl class="tg__liste" data-tg="materiel"></dl>
            <div class="tg__estimation">
              <span>Estimation avant le test</span>
              <b data-tg="estimation">—</b>
            </div>
          </section>
        </div>

        <section class="tg__tests" aria-labelledby="tg-tests">
          <h3 id="tg-tests" class="tg__h3">Tests</h3>
          <div class="tg__table" role="table" aria-label="Résultats des tests">
            <div class="tg__ligne tg__ligne--tete" role="row">
              <span role="columnheader">Profil</span><span role="columnheader">Résolution</span><span role="columnheader">Textures</span>
              <span role="columnheader">Halo · Ombres</span><span role="columnheader">FPS moyen</span><span role="columnheader">1 % bas</span>
              <span role="columnheader">Images lentes</span><span role="columnheader">Résultat</span><span role="columnheader"></span>
            </div>
            <div data-tg="lignes"></div>
          </div>
        </section>

        <footer class="tg__pied">
          <div class="tg__reco" data-tg="reco">
            <span>Profil actuel</span><b data-tg="actuel">—</b>
          </div>
          <p class="tg__message" data-tg="message" aria-live="polite"></p>
          <div class="tg__boutons">
            <button type="button" class="tg__btn tg__btn--appliquer" data-tg="appliquer" hidden>Appliquer le preset recommandé</button>
            <button type="button" class="tg__btn tg__btn--lancer" data-tg="lancer">Lancer le test · 25 s</button>
          </div>
        </footer>
      </div>`;
    doc.body.appendChild(el);
    const $ = (k) => el.querySelector(`[data-tg="${k}"]`);
    const canvas = el.querySelector(".tg__canvas");
    const courbe = el.querySelector(".tg__courbe");
    const ctx2d = courbe.getContext("2d");

    let moteur = null, info = null;
    try { moteur = creerMoteur(canvas); } catch (e) { console.error("Test graphique : shaders", e); moteur = null; }
    if (moteur) info = lireMateriel(moteur.gl);

    const etat = {
      valeurs: opts.values(),
      tests: [],
      enCours: -1,
      debut: 0,
      images: [],
      historique: [],
      rafraichissement: [],
      hz: 0,
      raf: 0,
      dernier: 0,
      resultats: null,
      recommande: null
    };
    ouvert = { el, fermer, onKey };

    /* matériel */
    function afficherMateriel() {
      if (!info) {
        $("materiel").innerHTML = `<div><dt>WebGL</dt><dd class="tg--faible">Indisponible sur ce navigateur</dd></div>`;
        $("lancer").disabled = true;
        $("message").textContent = "WebGL est indisponible : le jeu ne peut pas s’afficher sur ce navigateur.";
        return;
      }
      const lignes = [
        ["Carte graphique", info.gpu],
        ["API", `${info.webgl} · textures ${info.maxTexture} px${info.aniso ? ` · aniso ×${info.aniso}` : ""}`],
        ["Processeur", `${info.coeurs ? `${info.coeurs} cœurs` : "cœurs inconnus"} · ${info.memoire ? `${info.memoire} Go ou plus` : "mémoire inconnue"}`],
        ["Rendu du jeu", `${info.fenetre[0]} × ${info.fenetre[1]} px · écran ×${info.dpr.toFixed(2).replace(/\.?0+$/, "")}`],
        ["Rafraîchissement", `<span data-tg="hz">mesure…</span>`],
        ["Navigateur", info.navigateur]
      ];
      $("materiel").innerHTML = lignes.map(([k, v]) => `<div><dt>${k}</dt><dd>${k === "Rafraîchissement" ? v : esc(v)}</dd></div>`).join("");
      $("estimation").textContent = NOMS[estimer(info)];
    }

    /* liste des tests : vos réglages, puis chaque profil du plus léger au plus lourd */
    function preparerTests() {
      const v = opts.values();
      etat.valeurs = v;
      etat.tests = [{ id: "current", valeurs: v }].concat(PROFILS.map((p) => ({ id: p, valeurs: opts.benchmarkValues(v, p, info ? info.maxTexture : 4096) })));
      etat.tests.forEach((t) => { t.rendu = info ? reglageRendu(t.valeurs, info) : null; t.statut = "attente"; t.resultat = null; });
      const actuel = NOMS[v.graphicsPreset] || NOMS.custom;
      $("actuel").textContent = actuel;
      afficherTests();
    }

    function afficherTests() {
      $("lignes").innerHTML = etat.tests.map((t, i) => {
        const r = t.rendu, res = t.resultat;
        const statut = t.statut === "fini" ? verdict(res) : t.statut;
        const pct = t.statut === "encours" ? Math.min(100, Math.max(0, ((performance.now() - etat.debut - CHAUFFE_MS) / MESURE_MS) * 100)) : t.statut === "fini" ? 100 : 0;
        const reco = etat.recommande === t.id ? " is-reco" : "";
        const utiliser = t.statut === "fini" && t.id !== "current" ? `<button type="button" class="tg__mini" data-utiliser="${t.id}">Utiliser</button>` : "";
        return `<div class="tg__ligne tg__ligne--${statut}${reco}${t.id === "current" ? " tg__ligne--actuel" : ""}" role="row" style="--pct:${pct}%">
          <span role="cell" class="tg__profil"><b>${NOMS[t.id]}</b>${etat.recommande === t.id ? '<em>Recommandé</em>' : ""}</span>
          <span role="cell">${r ? `${r.largeur} × ${r.hauteur}` : "—"}</span>
          <span role="cell">${r ? `${r.texture} px` : "—"}</span>
          <span role="cell">${r ? `${r.halo ? "Oui" : "Non"} · ${r.ombres ? "Oui" : "Non"}` : "—"}</span>
          <span role="cell" class="tg__num">${res ? res.fps.toFixed(0) : "—"}</span>
          <span role="cell" class="tg__num">${res ? res.bas.toFixed(0) : "—"}</span>
          <span role="cell" class="tg__num">${res ? `${Math.round((res.lentes / Math.max(1, res.images)) * 100)} %` : "—"}</span>
          <span role="cell" class="tg__statut"><i></i>${VERDICTS[statut]}</span>
          <span role="cell">${utiliser}</span>
        </div>`;
      }).join("");
    }

    /* boucle : FPS en direct, courbe et rendu du test */
    function boucle(t) {
      etat.raf = requestAnimationFrame(boucle);
      const dt = etat.dernier ? t - etat.dernier : 0;
      etat.dernier = t;
      if (!dt || dt > 400) return; // onglet masqué ou reprise : image ignorée

      etat.historique.push(dt);
      if (etat.historique.length > 150) etat.historique.shift();
      if (!etat.hz && etat.enCours < 0) {
        etat.rafraichissement.push(dt);
        if (etat.rafraichissement.length >= 60) {
          const tri = etat.rafraichissement.slice().sort((a, b) => a - b);
          etat.hz = Math.round(1000 / tri[30]);
          const h = el.querySelector('[data-tg="hz"]');
          if (h) h.textContent = `≈ ${etat.hz} Hz`;
        }
      }

      if (etat.enCours >= 0) {
        const test = etat.tests[etat.enCours];
        const ecoule = t - etat.debut;
        moteur.rendre(t / 1000);
        if (ecoule > CHAUFFE_MS) etat.images.push(dt);
        // profil manifestement trop lourd : inutile d'attendre la fin
        const trop = ecoule > CHAUFFE_MS + 1500 && etat.images.length && 1000 / moyenne(etat.images) < 18;
        if (ecoule > CHAUFFE_MS + MESURE_MS || trop) terminerTest(test);
      }

      if (t - (etat.affiche || 0) > 250) {
        etat.affiche = t;
        const recent = etat.historique.slice(-30);
        const m = moyenne(recent);
        const fps = 1000 / m;
        $("fps").textContent = fps.toFixed(0);
        $("ms").textContent = m.toFixed(1);
        el.querySelector(".tg__hud").dataset.etat = fps >= 50 ? "ok" : fps >= 30 ? "limite" : "faible";
        if (etat.enCours >= 0) afficherTests();
        dessinerCourbe();
      }
    }

    const moyenne = (a) => a.reduce((s, x) => s + x, 0) / Math.max(1, a.length);

    function dessinerCourbe() {
      const W = courbe.width, H = courbe.height, h = etat.historique;
      ctx2d.clearRect(0, 0, W, H);
      const y = (ms) => H - Math.min(1, ms / 50) * (H - 6) - 3;
      ctx2d.strokeStyle = "rgba(240,236,226,.14)";
      ctx2d.lineWidth = 1;
      ctx2d.setLineDash([4, 4]);
      [16.7, 33.3].forEach((ms) => { ctx2d.beginPath(); ctx2d.moveTo(0, y(ms)); ctx2d.lineTo(W, y(ms)); ctx2d.stroke(); });
      ctx2d.setLineDash([]);
      ctx2d.fillStyle = "rgba(240,236,226,.4)";
      ctx2d.font = "600 11px 'IBM Plex Mono', monospace";
      ctx2d.fillText("60 FPS", 6, y(16.7) - 4);
      ctx2d.fillText("30 FPS", 6, y(33.3) - 4);
      const pas = W / 149;
      for (let i = 0; i < h.length; i++) {
        const ms = h[i];
        ctx2d.fillStyle = ms <= 20 ? "#a3d65e" : ms <= 33.4 ? "#e2793a" : "#e0352a";
        const x = W - (h.length - i) * pas;
        ctx2d.fillRect(x, y(ms), Math.max(1, pas - 1), H - y(ms));
      }
    }

    /* déroulement du test */
    function lancer() {
      if (!moteur || etat.enCours >= 0) return;
      preparerTests();
      etat.recommande = null;
      etat.resultats = null;
      $("appliquer").hidden = true;
      $("lancer").textContent = "Arrêter le test";
      $("message").textContent = "Test en cours : gardez cette fenêtre au premier plan.";
      el.classList.add("is-test", "a-tourne");
      demarrerTest(0);
    }

    function demarrerTest(i) {
      const test = etat.tests[i];
      if (!test) return finir();
      if (test.statut === "ignore") return demarrerTest(i + 1);
      etat.enCours = i;
      test.statut = "encours";
      etat.images = [];
      try { moteur.configurer(test.rendu); }
      catch (e) { console.error(e); test.statut = "faible"; test.resultat = { fps: 0, bas: 0, lentes: 1, images: 1, profile: test.id, frames: 1, slowFrames: 1 }; return demarrerTest(i + 1); }
      etat.debut = performance.now();
      $("etiquette").textContent = `${NOMS[test.id]} · ${test.rendu.largeur} × ${test.rendu.hauteur}`;
      afficherTests();
    }

    function terminerTest(test) {
      const imgs = etat.images.length ? etat.images : [1000];
      const tri = imgs.slice().sort((a, b) => a - b);
      const fps = 1000 / moyenne(imgs);
      const bas = 1000 / tri[Math.min(tri.length - 1, Math.floor(tri.length * .99))];
      const lentes = imgs.filter((d) => d > LENTE_MS).length;
      test.resultat = { fps, bas, lentes, images: imgs.length, profile: test.id, frames: imgs.length, slowFrames: lentes };
      test.statut = "fini";
      // profil insuffisant : les profils plus lourds le seront aussi
      if (test.id !== "current" && verdict(test.resultat) === "faible") {
        etat.tests.slice(etat.enCours + 1).forEach((t) => { t.statut = "ignore"; });
      }
      demarrerTest(etat.enCours + 1);
    }

    function finir() {
      etat.enCours = -1;
      el.classList.remove("is-test");
      $("lancer").textContent = "Relancer le test · 25 s";
      $("etiquette").textContent = "";
      const resultats = etat.tests.filter((t) => t.id !== "current" && t.statut === "fini").map((t) => t.resultat);
      etat.resultats = resultats;
      if (!resultats.length) { afficherTests(); return; }
      const choisi = opts.chooseBenchmarkResult(resultats);
      etat.recommande = choisi.profile;
      afficherTests();
      $("reco").innerHTML = `<span>Preset recommandé</span><b class="tg__reco-nom">${NOMS[choisi.profile]}</b><small>${choisi.fps.toFixed(0)} FPS en moyenne</small>`;
      $("appliquer").hidden = false;
      const bon = verdict(choisi) === "ok";
      $("message").textContent = bon
        ? "Le profil recommandé reste fluide sur votre machine."
        : "Aucun profil n’est parfaitement fluide : le plus léger est recommandé. Fermez les autres onglets et applications pour gagner des FPS.";
    }

    function arreter() {
      etat.enCours = -1;
      etat.tests.forEach((t) => { if (t.statut === "encours" || t.statut === "attente") t.statut = "attente"; });
      el.classList.remove("is-test");
      $("lancer").textContent = "Lancer le test · 25 s";
      $("etiquette").textContent = "";
      $("message").textContent = "Test arrêté.";
      afficherTests();
    }

    function appliquer() {
      if (!etat.resultats || !etat.resultats.length) return;
      opts.onApplyAdjusted(etat.resultats, info ? info.maxTexture : 4096);
      $("actuel") && ($("actuel").textContent = NOMS.adjusted);
      $("message").textContent = "Preset ajusté appliqué et enregistré.";
    }

    function utiliser(profil) {
      opts.onApplyProfile(profil);
      $("message").textContent = `Profil ${NOMS[profil]} appliqué et enregistré.`;
    }

    function fermer() {
      cancelAnimationFrame(etat.raf);
      if (moteur) moteur.detruire();
      el.remove();
      ouvert = null;
      if (precedent && precedent.focus) precedent.focus({ preventScroll: true });
      if (opts.onClose) opts.onClose();
    }

    function onKey(e) {
      if (e.code === "Escape") {
        e.preventDefault();
        e.stopImmediatePropagation();
        fermer();
        return true;
      }
      // la console de réglages derrière ne doit pas réagir
      if (/^(Arrow|Key[QER]$|Enter|NumpadEnter)/.test(e.code)) {
        if (e.code === "Enter" || e.code === "NumpadEnter") {
          const f = doc.activeElement;
          if (f && el.contains(f) && f.click) { e.preventDefault(); f.click(); }
        }
        e.stopImmediatePropagation();
        return true;
      }
      if (e.code === "Tab") {
        const focusables = [...el.querySelectorAll("button:not([hidden]):not(:disabled)")];
        const i = focusables.indexOf(doc.activeElement);
        const n = e.shiftKey ? i - 1 : i + 1;
        e.preventDefault();
        e.stopImmediatePropagation();
        (focusables[(n + focusables.length) % focusables.length] || el).focus();
        return true;
      }
    }

    el.addEventListener("click", (e) => {
      if (e.target === el) return fermer();
      const b = e.target.closest("[data-tg],[data-utiliser]");
      if (!b) return;
      if (b.dataset.utiliser) utiliser(b.dataset.utiliser);
      else if (b.dataset.tg === "fermer") fermer();
      else if (b.dataset.tg === "lancer") (etat.enCours >= 0 ? arreter() : lancer());
      else if (b.dataset.tg === "appliquer") appliquer();
    });
    canvas.addEventListener("webglcontextlost", (e) => {
      e.preventDefault();
      if (!ouvert) return;
      etat.enCours = -1;
      el.classList.remove("is-test");
      $("message").textContent = "Le pilote graphique a interrompu le test (contexte WebGL perdu). Essayez un profil plus léger.";
    });

    afficherMateriel();
    preparerTests();
    etat.raf = requestAnimationFrame(boucle);
    requestAnimationFrame(() => $("lancer").focus({ preventScroll: true }));
  }

  window.LastRefugeTestGraphique = {
    open,
    isOpen: () => !!ouvert,
    onKey: (e) => (ouvert ? ouvert.onKey(e) : undefined),
    close: () => ouvert && ouvert.fermer()
  };
})();
