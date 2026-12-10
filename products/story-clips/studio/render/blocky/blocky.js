// blocky.js - the blocky-figure test stage. Draws one of the studio's flat sets (studio/render/sets.js through the
// Studio API), renders the figures in real 3D (three.js, transparent layer) above it, then draws text props and the
// caption on top. Cameras follow the studio's framings (vocab.json "framing"). Everything is a pure function of the
// shot spec: no clocks, no randomness.
(function () {
  'use strict';
  var T = window.THREE, S = window.Studio, V = S.V, B = window.Blocky;
  var D2R = Math.PI / 180;
  var R = null, envTex = null, scene3 = null;

  B.init = function () {
    T.ColorManagement.legacyMode = false;
    R = new T.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
    R.outputEncoding = T.sRGBEncoding;
    R.toneMapping = T.NoToneMapping;
    R.shadowMap.enabled = true; R.shadowMap.type = T.PCFSoftShadowMap;
    R.setClearColor(0x000000, 0);
    // a soft studio environment for the plastic reflections: a grey room with two big soft lights
    var es = new T.Scene();
    var room = new T.Mesh(new T.BoxGeometry(100, 100, 100), new T.MeshBasicMaterial({ color: new T.Color('#7d8796'), side: T.BackSide }));
    es.add(room);
    function panel(w, h, x, y, z, k, col) {
      var m = new T.MeshBasicMaterial({ color: new T.Color(col || '#ffffff').multiplyScalar(k), side: T.DoubleSide });
      var p = new T.Mesh(new T.PlaneGeometry(w, h), m); p.position.set(x, y, z); p.lookAt(0, 0, 0); es.add(p);
    }
    panel(50, 40, -30, 35, 40, 3.2, '#fff4e6');   // key softbox, upper left front
    panel(40, 30, 45, 5, 30, 1.4, '#dfeaff');     // fill, right
    panel(60, 20, 0, 45, -40, 2.0, '#ffffff');    // top back rim
    panel(100, 30, 0, -49, 0, 0.55, '#d8c7a8');   // warm floor bounce
    var pm = new T.PMREMGenerator(R);
    envTex = pm.fromScene(es, 0.02).texture;
    pm.dispose();
  };

  // ---- casts ----------------------------------------------------------------------------------------------------------
  var P = V.palette, SK = V.skin, HC = V.hair_color;
  B.CAST = {
    nico: { id: 'nico', age: 'teen', skin: SK.tan, hair: { style: 'spiky', color: '#24222E' }, outfit: { top: '#FF7A1A', bottom: '#2D3D66', shoes: '#F4F1EA', accent: '#FFD23F' }, costume: 'hoodie' },
    mom:  { id: 'mom', age: 'adult', skin: '#EDB98F', hair: { style: 'wavy', color: '#6A3F24' }, outfit: { top: '#2FA39A', bottom: '#3A3D5C', shoes: '#C2563F', accent: '#FFD9A0' }, costume: 'sweater' },
    walt: { id: 'walt', age: 'adult', skin: '#EBB48F', hair: { style: 'bald', color: '#C9B8A6' }, outfit: { top: '#D9C49A', bottom: '#5E5A57', shoes: '#4A3426', under: '#7E8FA8' }, costume: 'coat' },
    lulu: { id: 'lulu', age: 'child', skin: SK.brown, hair: { style: 'pigtails', color: '#1F1A22' }, outfit: { top: '#E8435A', bottom: '#2E7FD1', shoes: '#FFD23F', accent: '#FFFFFF' }, costume: 'tee', acc: 'bow' },
    gran: { id: 'gran', age: 'elder', skin: SK.olive, hair: { style: 'bun', color: '#B4B8C2' }, outfit: { top: '#8E5BB8', bottom: '#4B4560', shoes: '#6B4A35', accent: '#5B3A7A' }, costume: 'sweater', acc: 'glasses' },
    kai:  { id: 'kai', age: 'child', skin: SK.deep, hair: { style: 'afro', color: '#1E1A1C' }, outfit: { top: '#3FBF5B', bottom: '#E0B04A', shoes: '#E0533F', accent: '#3B4A6B' }, costume: 'tee', acc: 'headphones' }
  };

  // ---- 3D props ---------------------------------------------------------------------------------------------------------
  B.prop3d = function (type, o) {
    o = o || {};
    var g = new T.Group();
    var pl = B.plastic;
    function box(w, h, d, r, m, x, y, z) { var x3 = new T.Mesh(B.rbox(w, h, d, r, 3), m); x3.position.set(x || 0, y || 0, z || 0); x3.castShadow = x3.receiveShadow = true; g.add(x3); return x3; }
    function sneaker(par, col, acc, x, y, z, ry, sc) { // a chunky trainer of our own: white sole, coloured upper; origin under the sole centre
      var sg = new T.Group(); sg.position.set(x, y, z); sg.rotation.y = (ry || 0) * D2R; sg.scale.setScalar(sc || 1); par.add(sg);
      function sb(w, h, d, r, m, px, py, pz, rz) { var q = new T.Mesh(B.rbox(w, h, d, r, 3), m); q.position.set(px, py, pz); q.rotation.z = (rz || 0) * D2R; q.castShadow = q.receiveShadow = true; sg.add(q); }
      var Mu = pl(col, { rough: 0.45 }), Ms = pl('#FAF7F0', { rough: 0.5 }), Ma = pl(acc, { rough: 0.45 });
      sb(27, 3.6, 10.6, 1.5, Ms, 0, 1.8, 0);                        // sole
      sb(15, 9.5, 9.8, 3.2, Mu, -5, 7.6, 0);                         // heel and ankle
      sb(14, 6, 9.6, 2.8, Mu, 5.2, 5.6, 0, -6);                      // toe
      sb(6, 2.4, 9.2, 1.0, pl('#2A2438', { rough: 0.6 }), -7, 12.3, 0); // collar opening
      sb(11, 2.4, 10.2, 1.0, Ma, -3, 4.6, 0);                        // side stripe
      [0, 2.6, 5.2].forEach(function (lx, i) { sb(1.6, 1.0, 6.4, 0.45, Ms, 1 + lx, 10.2 - i * 1.3, 0, -10); }); // laces
      return sg;
    }
    function tagMesh(text, w, h) { // a price sticker drawn in code, put on a 3D object
      var cv = document.createElement('canvas'); cv.width = 256; cv.height = Math.round(256 * h / w); var g2 = cv.getContext('2d');
      g2.fillStyle = S.pal.gold_light || '#F8D98A'; g2.fillRect(0, 0, cv.width, cv.height);
      g2.strokeStyle = '#1E1A2B'; g2.lineWidth = 14; g2.strokeRect(7, 7, cv.width - 14, cv.height - 14);
      g2.fillStyle = '#1E1A2B'; g2.font = '900 ' + Math.round(cv.height * 0.62) + 'px ' + S.FONT; g2.textAlign = 'center'; g2.textBaseline = 'middle';
      g2.fillText(text, cv.width / 2, cv.height * 0.54);
      var t = new T.CanvasTexture(cv); t.encoding = T.sRGBEncoding; t.anisotropy = 8;
      var m = new T.Mesh(B.rbox(w, h, 0.8, 0.35, 2), new T.MeshStandardMaterial({ map: t, roughness: 0.6, metalness: 0, envMapIntensity: 0.3 }));
      m.castShadow = true; return m;
    }
    if (type === 'sneaker') { // origin at the bottom centre
      sneaker(g, o.color || '#E8435A', o.accent || '#2D3D66', 0, 0, 0, 0, o.scale || 1);
      g.userData.h = 13 * (o.scale || 1);
    } else if (type === 'shoebox_open') { // an open box with a trainer poking out and the lid leaning behind
      var bc = o.color || '#C9C2B4';
      box(30, 11, 18, 1.2, pl(bc, { rough: 0.7 }), 0, 5.5, 0);
      box(28, 0.6, 16, 0.25, pl('#F4EEE2', { rough: 0.9 }), 0, 10.9, 0);       // tissue paper
      var lid = box(31.5, 3, 19.5, 1.2, pl(o.lid || '#8C8478', { rough: 0.7 }), 0, 15, -11); lid.rotation.x = -62 * D2R;
      sneaker(g, o.shoe || '#2FA39A', o.shoeAccent || '#FFFFFF', 1, 6.5, 1, 0, 0.9).rotation.z = 10 * D2R;
      if (o.tag) { var tg = tagMesh(o.tag, 12, 7.5); tg.position.set(o.tagX || 7, 5.8, 9.3); tg.rotation.z = -6 * D2R; g.add(tg); }
      g.userData.h = 18;
    } else if (type === 'counter') { // a shop counter: wooden body, pale top slab
      var cw = o.w || 120, ch = o.h || 30, cd = o.d || 18, cb = o.base || 0; // base < 0: a foreground counter runs out of the frame
      box(cw, ch - 2.5 - cb, cd, 1.4, pl(o.color || '#B9764A', { rough: 0.55 }), 0, (ch - 2.5 + cb) / 2, 0);
      box(cw + 3, 2.6, cd + 3, 1.0, pl(o.top || '#EFE3CC', { rough: 0.4 }), 0, ch - 1.3, 0);
      [-0.3, 0.3].forEach(function (f) { box(cw * 0.36, ch * 0.5, 0.8, 0.35, pl(o.panel || '#A3653D', { rough: 0.55 }), f * cw, ch * 0.45, cd / 2 + 0.2); });
      g.userData.h = ch;
    } else if (type === 'seat') { // a block stool with a cushion
      var sh2 = o.h || 15, sw = o.w || 30, sd = o.d || 22;
      box(sw, sh2 - 3.5, sd, 1.6, pl(o.color || '#4F5B73', { rough: 0.5 }), 0, (sh2 - 3.5) / 2, 0);
      box(sw + 1, 3.8, sd + 1, 1.6, pl(o.cushion || '#E0533F', { rough: 0.7 }), 0, sh2 - 1.9, 0);
      g.userData.h = sh2;
    } else if (type === 'shoebox') { // origin at the bottom centre
      var c1 = o.color || '#F0A23A', c2 = o.lid || '#FFFFFF';
      box(30, 13, 18, 1.2, pl(c1, { rough: 0.6 }), 0, 6.5, 0);
      box(31.5, 4, 19.5, 1.2, pl(c2, { rough: 0.6 }), 0, 14, 0);
      box(31.8, 1.4, 4, 0.5, pl(o.stripe || '#E0533F', { rough: 0.6 }), 0, 14.6, 0);
      g.userData.h = 16;
    } else if (type === 'plinth') { // a dark display stand with gold edges and a velvet pad
      var h = o.h || 40, pw = o.w || 40, pd = o.d || 30;
      box(pw, h - 3, pd, 1.6, pl(o.color || '#3A3550', { rough: 0.35 }), 0, (h - 3) / 2, 0);
      box(pw + 3, 2.2, pd + 3, 0.9, pl(o.trim || '#E2B04A', { rough: 0.25 }), 0, 1.1, 0);
      box(pw + 3, 2.2, pd + 3, 0.9, pl(o.trim || '#E2B04A', { rough: 0.25 }), 0, h - 3.2, 0);
      box(pw - 2, 1.6, pd - 2, 0.7, pl(o.pad || '#B0283C', { rough: 0.85 }), 0, h - 1.3, 0);
      g.userData.h = h + 0.5;
    } else if (type === 'stool') {
      var sh = o.h || 20;
      box(26, 4, 22, 1.5, pl(o.color || '#E0533F', { rough: 0.4 }), 0, sh - 2, 0);
      [-1, 1].forEach(function (sx) { [-1, 1].forEach(function (sz) { box(3.5, sh - 4, 3.5, 1, pl('#5E6B7A', { rough: 0.4 }), sx * 10, (sh - 4) / 2, sz * 8); }); });
      g.userData.h = sh;
    }
    return g;
  };

  // ---- text props drawn on top (studio look) ---------------------------------------------------------------------------
  // a price label card: the studio's tag shape, wider, with a string loop. (0,0) = centre. Units.
  B.TEXT = {
    label: { size: [44, 28], draw: function (c, o) {
      S.line(c, function () { c.moveTo(0, -12); c.lineTo(0, -200); });
      S.shadow(c, function () { S.rr(c, -20, -12, 44, 28, 4); });
      S.shape(c, S.pal.gold_light, function () { c.moveTo(-14, -14); c.lineTo(14, -14); c.lineTo(22, -6); c.lineTo(22, 10); c.quadraticCurveTo(22, 14, 18, 14); c.lineTo(-18, 14); c.quadraticCurveTo(-22, 14, -22, 10); c.lineTo(-22, -6); c.closePath(); });
      S.flat(c, S.pal.cream, function () { c.arc(0, -9.5, 2, 0, 7); });
      S.text(c, o.text || '$5', -19, -5.5, 38, 18, { color: S.pal.ink, weight: 900 });
    } }
  };
  function textPropDef(type) { return B.TEXT[type] || S.registry.prop[type]; }

  // ---- camera ---------------------------------------------------------------------------------------------------------
  // cam: { ppu, cx, cy, ax, ay } in virtual pixels; world x right, y DOWN (studio units). The 3D camera reproduces the
  // same mapping on the plane z = 0 (the plane the figures stand on), so set and figures agree.
  function headUnits(f) { return f.d.hh * 1.12; }
  function computeCam(spec, figs, Wv, Hv, tprops, p3) {
    var F = spec.frame || 'medium', fv = V.framing[F] || V.framing.medium;
    var cam = { ax: 0.47 * Wv, ay: fv.eyes_y * Hv, frame: F };
    var on = spec.on && figs.byId[spec.on] ? figs.byId[spec.on] : figs.list.filter(function (f) { return !f.over; })[0];
    if (F === 'insert') {
      var tp = tprops[0], def = textPropDef(tp.type), sz = def.size, s = tp.scale || 1;
      cam.ppu = Math.min(0.78 * 0.83 * Wv / (sz[0] * s), 0.42 * Hv / (sz[1] * s)); cam.cx = tp.x; cam.cy = tp.y; cam.ay = 0.38 * Hv;
    } else if (F === 'ecu' || F === 'cu' || F === 'ots') {
      var hi = B.headInfo(on);
      cam.ppu = fv.head * Hv / headUnits(on); cam.cx = hi.eye.x; cam.cy = -hi.eye.y;
      if (F === 'ots') cam.ax = spec.overSide < 0 ? 0.56 * Wv : 0.40 * Wv;
    } else {
      var group = figs.list.filter(function (f) { return !f.over; });
      var big = group.reduce(function (a, f) { return f.d.hh > a.d.hh ? f : a; }, group[0]);
      var x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
      function add(a, b, c, d) { x0 = Math.min(x0, a); x1 = Math.max(x1, c); y0 = Math.min(y0, b); y1 = Math.max(y1, d); }
      group.forEach(function (f) {
        var hi = B.headInfo(f), w = Math.max(f.d.hw / 2 + 3, f.d.tw / 2 + f.d.aw + 2);
        add(f.root.position.x - w, -(hi.center.y + f.d.hh * 0.62), f.root.position.x + w, 0);
      });
      (p3 || []).forEach(function (q) { add(q.x - (q.w || 20) / 2, -(q.top || 20), q.x + (q.w || 20) / 2, 0); });
      tprops.forEach(function (tp) { if (tp.hand) return; var def = textPropDef(tp.type), s = tp.scale || 1; add(tp.x - def.size[0] * s / 2, tp.y - def.size[1] * s / 2, tp.x + def.size[0] * s / 2, tp.y + def.size[1] * s / 2); });
      var ppu = fv.head * Hv / headUnits(big);
      ppu = Math.min(ppu, 0.83 * Wv / (x1 - x0 + 4), 0.80 * Hv / (y1 - y0 + 8));
      var bh = B.headInfo(big);
      cam.ppu = ppu; cam.cx = (x0 + x1) / 2; cam.cy = -bh.eye.y;
      var topPx = cam.ay + (y0 - cam.cy) * ppu;
      if (topPx < 0.11 * Hv) cam.ay += 0.11 * Hv - topPx;
    }
    var adj = spec.camAdj || {};
    if (adj.zoom) cam.ppu *= adj.zoom;
    if (adj.dx) cam.cx += adj.dx; if (adj.dy) cam.cy += adj.dy;
    if (adj.ax !== undefined) cam.ax = adj.ax * Wv; if (adj.ay !== undefined) cam.ay = adj.ay * Hv;
    return cam;
  }

  // three.js camera with the same plane-z=0 mapping (lens shift). eyeH: camera height (units, up).
  function makeCamera(cam, Wv, Hv, camX, camY, fovDeg) {
    var f = (Hv / 2) / Math.tan((fovDeg || 30) * D2R / 2), D = f / cam.ppu;
    var c3 = new T.PerspectiveCamera(fovDeg || 30, Wv / Hv, D * 0.05, D * 6);
    c3.position.set(camX, camY, D); c3.updateMatrixWorld(true);
    var u0 = cam.ax + (camX - cam.cx) * cam.ppu, v0 = cam.ay - (cam.cy + camY) * cam.ppu;
    var n = c3.near, fa = c3.far, m = c3.projectionMatrix;
    m.set(2 * f / Wv, 0, 1 - 2 * u0 / Wv, 0,
      0, 2 * f / Hv, 2 * v0 / Hv - 1, 0,
      0, 0, -(fa + n) / (fa - n), -2 * fa * n / (fa - n),
      0, 0, -1, 0);
    c3.projectionMatrixInverse.copy(m).invert();
    c3.userData = { f: f, D: D, u0: u0, v0: v0, Wv: Wv, Hv: Hv, camX: camX, camY: camY };
    return c3;
  }
  function project(c3, p) { var v = p.clone().project(c3), u = c3.userData; return [(v.x + 1) / 2 * u.Wv, (1 - v.y) / 2 * u.Hv]; }
  B.project = project;

  // ---- the set (the studio's own drawing) -------------------------------------------------------------------------------
  function washLayer(c, amount) { c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = amount; c.fillStyle = S.pal.cream; c.fillRect(0, 0, c.canvas.width, c.canvas.height); c.restore(); }
  function drawSet(c, spec, cam, rs) {
    var name = (spec.set && spec.set.name) || 'void', set = S.registry.set[name] || S.registry.set.void;
    var so = { t: 0, T: 0, f: 0, time: spec.time || 'day', opt: spec.set || {}, rand: S.rand, shot: { index: 0 } };
    var sc = { ppu: cam.ppu, ppu0: cam.ppu, cx: cam.cx, cx0: cam.cx, cy: cam.cy, ax: cam.ax, ay: cam.ay, dx: 0, dy: 0, rot: 0 };
    S._rs = rs; S._texts = null;
    S._olpx = S.clamp(S.TUNE.outline_units * cam.ppu, S.TUNE.outline_min_px, S.TUNE.outline_max_px) * rs;
    c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.fillStyle = set.base || S.pal.sand_light; c.fillRect(0, 0, c.canvas.width, c.canvas.height);
    S.applyLayer(c, sc, 0.3); if (set.far) set.far(c, so);
    washLayer(c, 1 - (1 - S.TUNE.far_wash) / (1 - S.TUNE.mid_wash));
    S.applyLayer(c, sc, 0.7); if (set.mid) set.mid(c, so);
    washLayer(c, S.TUNE.mid_wash);
    S.applyLayer(c, sc, 1); if (set.floor) set.floor(c, so);
    c.restore();
    S.grade(c, spec.time || 'day', spec.tint || 'none');
    if (spec.setSoft === false) return;
    // the set is a background now: slightly out of focus, a little darker and cooler, so the lit figures pop
    var W = c.canvas.width, H = c.canvas.height, tmp = document.createElement('canvas'); tmp.width = W; tmp.height = H;
    tmp.getContext('2d').drawImage(c.canvas, 0, 0);
    c.save(); c.setTransform(1, 0, 0, 1, 0, 0);
    var bl = Math.max(0.6, 6 * rs);
    c.filter = 'blur(' + bl.toFixed(2) + 'px) brightness(0.9) saturate(0.88)';
    c.drawImage(tmp, -bl * 2, -bl * 2, W + bl * 4, H + bl * 4); // overscan so the blurred edges stay filled
    c.filter = 'none';
    c.globalAlpha = 0.1; c.fillStyle = '#3B5BA8'; c.fillRect(0, 0, W, H);
    c.restore();
  }
  // a soft occlusion shadow on the wall behind each standing figure (light from the upper left)
  function wallShadows(c, figs, cam, rs) {
    c.save(); c.setTransform(rs, 0, 0, rs, 0, 0);
    figs.list.forEach(function (f) {
      if (f.over) return;
      var hgt = f.height - (f.sitDrop || 0), x = f.root.position.x + 0.09 * hgt, y = -hgt * 0.56;
      var sx = cam.ax + (x - cam.cx) * cam.ppu, sy = cam.ay + (y - cam.cy) * cam.ppu;
      var rx = (f.d.tw + 2 * f.d.aw) * 0.95 * cam.ppu, ry = hgt * 0.62 * cam.ppu;
      c.save(); c.translate(sx, sy); c.scale(rx / ry, 1);
      var gr = c.createRadialGradient(0, 0, 0, 0, 0, ry);
      gr.addColorStop(0, 'rgba(30,26,60,0.26)'); gr.addColorStop(0.55, 'rgba(30,26,60,0.14)'); gr.addColorStop(1, 'rgba(30,26,60,0)');
      c.fillStyle = gr; c.beginPath(); c.arc(0, 0, ry, 0, 7); c.fill(); c.restore();
    });
    c.restore();
  }

  function captionRect(c, cap, Wv, Hv, yFrac) {
    var CV = V.caption;
    c.save(); c.font = CV.weight + ' 100px ' + S.FONT; var w100 = c.measureText(cap.text).width; c.restore();
    var size = Math.max(CV.min_size, Math.min(CV.size, CV.max_width / (w100 / 100))), k = Wv / 1080;
    var w = w100 / 100 * size * k + 2 * CV.outline_px * k, h = size * k * 1.1, y = yFrac * Hv;
    return [CV.center_x * k - w / 2, y - h / 2, w, h];
  }
  function drawCaption(c, cap, Wv, Hv, rs) {
    var CV = V.caption;
    c.save(); c.setTransform(rs, 0, 0, rs, 0, 0);
    c.font = CV.weight + ' 100px ' + S.FONT; var w100 = c.measureText(cap.text).width;
    var size = Math.max(CV.min_size, Math.min(CV.size, CV.max_width / (w100 / 100)));
    var k = Wv / 1080; size *= k;
    var y = (cap.y !== undefined ? cap.y : cap.low ? CV.low_y : CV.center_y) * Hv;
    c.translate(CV.center_x * k, y);
    c.font = CV.weight + ' ' + size + 'px ' + S.FONT; c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineJoin = 'round'; c.lineCap = 'round';
    c.shadowColor = S.rgba(P.ink, 0.45); c.shadowBlur = 16 * k * rs; c.shadowOffsetY = 9 * k * rs;
    c.lineWidth = CV.outline_px * 2 * k; c.strokeStyle = CV.outline; c.strokeText(cap.text, 0, size * 0.04);
    c.shadowColor = 'rgba(0,0,0,0)';
    c.fillStyle = cap.key ? CV.key : CV.fill; c.fillText(cap.text, 0, size * 0.04);
    c.restore();
  }

  // ---- one picture ------------------------------------------------------------------------------------------------------
  // spec: { w, h (output px), vw, vh (virtual frame, default 1080x1920), set:{name,...}, time, frame, on, over, overSide,
  //   chars:[{cast, x, z, face, expr, pose, turn, tilt, nod, look, lean, mods, hold3d}], props3d:[{type, x, z, on, ...}],
  //   tprops:[{type, text, x, y, scale} | {type, text, hand:id, scale}], caption:{text,key}, cam (explicit), camAdj,
  //   camLow (camera height below the eye, in head heights), ss (supersampling of the 3D layer) }
  B.shot = function (spec) {
    var Wv = spec.vw || 1080, Hv = spec.vh || 1920, w = spec.w || Wv, h = spec.h || Hv, rs = w / Wv;
    var out = document.createElement('canvas'); out.width = w; out.height = h;
    var c = out.getContext('2d');
    // build figures
    scene3 = new T.Scene(); scene3.environment = envTex;
    var figs = { list: [], byId: {} };
    (spec.chars || []).forEach(function (ch) {
      var cast = typeof ch.cast === 'string' ? B.CAST[ch.cast] : ch.cast;
      var f = B.makeFigure(cast, ch);
      f.root.position.x = ch.x || 0; f.root.position.z = ch.z || 0;
      f.id = ch.id || cast.id; f.spec = ch;
      if (ch.hold3d) { // held in both arms in front of the chest
        var hp = B.prop3d(ch.hold3d.type, ch.hold3d); hp.position.set(0, f.d.torso * 0.42, f.d.tw * 0.26 + 9 + (ch.hold3d.dz || 0)); hp.rotation.y = (ch.hold3d.ry || 0) * D2R; f.J.spine.add(hp); f.held = hp; }
      figs.list.push(f); figs.byId[f.id] = f; scene3.add(f.root);
      if (spec.over === f.id) f.over = true;
    });
    var p3 = [];
    figs.list.forEach(function (f) { // a figure that sits always gets something to sit on
      if (!f.seat || f.spec.noSeat) return;
      var sq = { type: 'seat', h: f.seat.top, w: f.seat.w + 18, d: f.seat.len + 6, color: '#7C6A9E', cushion: '#F2A33A' };
      var sg = B.prop3d('seat', sq); sg.position.set(f.root.position.x, 0, f.root.position.z + f.seat.len / 2 - 2);
      sg.rotation.y = f.root.rotation.y; scene3.add(sg);
      p3.push({ id: 'seat-' + f.id, x: f.root.position.x, w: sq.w, top: sq.h });
    });
    (spec.props3d || []).forEach(function (q) {
      var g = B.prop3d(q.type, q); var y = 0;
      if (q.on) { var base = p3.filter(function (b) { return b.id === q.on; })[0]; if (base) y = base.top; }
      g.position.set(q.x || 0, y, q.z || 0); g.rotation.y = (q.ry || 0) * D2R; scene3.add(g);
      p3.push({ id: q.id || q.type, x: q.x || 0, w: q.w || 32, top: y + g.userData.h });
    });
    scene3.updateMatrixWorld(true);
    var tprops = (spec.tprops || []).map(function (t) { return Object.assign({}, t); });
    var cam = spec.cam || computeCam(spec, figs, Wv, Hv, tprops, p3);
    // camera height: a little below the eye line of the subject
    var subj = spec.on && figs.byId[spec.on] ? figs.byId[spec.on] : figs.list.filter(function (f) { return !f.over; })[0];
    var camY = subj ? B.headInfo(subj).eye.y - (spec.camLow === undefined ? 0.3 : spec.camLow) * subj.d.hh : -cam.cy;
    var camX = spec.camX !== undefined ? spec.camX : cam.cx;
    var c3 = makeCamera(cam, Wv, Hv, camX, camY, spec.fov || 30);
    // over-the-shoulder figure: placed between the camera and the subject, its head in a bottom corner
    figs.list.forEach(function (f) {
      if (!f.over) return;
      var u = c3.userData, side = spec.overSide || -1;
      var Xs = side < 0 ? 0.07 * Wv : 0.93 * Wv, Ys = 0.76 * Hv, headPx = 0.25 * Hv;
      var dist = u.f * f.d.hh / headPx, z = u.D - dist;
      var hi = B.headInfo(f), hc = hi.center;
      var wx = u.camX + (Xs - u.u0) * dist / u.f, wy = u.camY - (Ys - u.v0) * dist / u.f;
      f.root.position.set(wx - (hc.x - f.root.position.x), wy - hc.y, z);
      // the back of the head points straight down the camera ray (so the face can never show), turned a touch toward the subject
      f.root.rotation.y = Math.atan2(wx - u.camX, z - u.D) + side * 0.12;
    });
    scene3.updateMatrixWorld(true);
    // background
    drawSet(c, spec, cam, rs);
    wallShadows(c, figs, cam, rs);
    // lights, sized to the figures
    var box = new T.Box3();
    figs.list.forEach(function (f) { if (!f.over) box.expandByObject(f.root); });
    scene3.children.forEach(function (o) { if (!o.isLight && figs.list.every(function (f) { return f.root !== o; })) box.expandByObject(o); });
    if (box.isEmpty()) box.set(new T.Vector3(-50, 0, -20), new T.Vector3(50, 100, 20));
    var ctr = box.getCenter(new T.Vector3()), size = box.getSize(new T.Vector3()), rad = Math.max(size.x, size.y, size.z) * 0.75 + 20;
    scene3.add(new T.HemisphereLight(new T.Color('#fff7ee'), new T.Color('#b49e86'), 0.3));
    var key = new T.DirectionalLight(new T.Color('#fff2e0'), 1.1);
    key.position.copy(ctr).add(new T.Vector3(-0.75, 1.05, 1.0).normalize().multiplyScalar(rad * 2)); key.target.position.copy(ctr);
    key.castShadow = true; key.shadow.mapSize.set(2048, 2048);
    var sc = key.shadow.camera; sc.left = -rad; sc.right = rad; sc.top = rad; sc.bottom = -rad; sc.near = rad * 0.2; sc.far = rad * 4;
    key.shadow.bias = -0.0004; key.shadow.normalBias = 0.12; key.shadow.radius = 4;
    scene3.add(key, key.target);
    var fill = new T.DirectionalLight(new T.Color('#d6e6ff'), 0.42); fill.position.copy(ctr).add(new T.Vector3(1, 0.25, 0.8).multiplyScalar(rad * 2)); fill.target.position.copy(ctr); scene3.add(fill, fill.target);
    var rim = new T.DirectionalLight(new T.Color('#ffffff'), 0.75); rim.position.copy(ctr).add(new T.Vector3(0.5, 0.9, -1).multiplyScalar(rad * 2)); rim.target.position.copy(ctr); scene3.add(rim, rim.target);
    figs.list.forEach(function (f) { // a rim light that outlines the over-the-shoulder figure against the scene
      if (!f.over) return;
      var hp = B.headInfo(f).center, side = spec.overSide || -1;
      var r2 = new T.DirectionalLight(new T.Color('#fff3e2'), 1.5);
      r2.position.copy(hp).add(new T.Vector3(-side * 60, 50, -70)); r2.target.position.copy(hp); scene3.add(r2, r2.target);
    });
    // floor: catches the key light's shadow, plus a soft contact blob under each figure
    // the floor ends where the flat set's wall meets its floor (y = -14 on the plane z = 0), so no shadow climbs the wall
    var u3 = c3.userData, wallPx = cam.ay + (-14 - cam.cy) * cam.ppu, zb = 20;
    if (camY > 1 && wallPx - u3.v0 > 1) zb = S.clamp(u3.f * camY / (wallPx - u3.v0) - u3.D, 4, 600);
    var flen = zb + u3.D * 0.9;
    var floor = new T.Mesh(new T.PlaneGeometry(4000, flen), new T.ShadowMaterial({ color: new T.Color('#2a2440'), opacity: 0.16 }));
    floor.rotation.x = -Math.PI / 2; floor.position.z = -zb + flen / 2; floor.receiveShadow = true; scene3.add(floor);
    figs.list.forEach(function (f) {
      if (f.over) return;
      var blob = new T.Mesh(new T.PlaneGeometry(1, 1), new T.MeshBasicMaterial({ map: blobTex(), transparent: true, depthWrite: false, opacity: 0.55 }));
      blob.rotation.x = -Math.PI / 2; blob.position.set(f.root.position.x, 0.05, f.root.position.z); blob.scale.set(f.d.tw * 1.9, f.d.tw * 1.1, 1);
      scene3.add(blob);
    });
    // render the 3D layer
    var ss = spec.ss || (w < 700 ? 2 : 1);
    R.setPixelRatio(1); R.setSize(Math.round(w * ss), Math.round(h * ss), false);
    R.render(scene3, c3);
    c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.imageSmoothingQuality = 'high'; c.drawImage(R.domElement, 0, 0, w, h); c.restore();
    // face boxes (virtual px): head = the whole projected head, features = eyes and mouth
    var faces = figs.list.filter(function (f) { return !f.over; }).map(function (f) {
      var hi = B.headInfo(f), pts = hi.corners.map(function (p) { return project(c3, p); }), fp = hi.features.map(function (p) { return project(c3, p); });
      function bb(a) { var xs = a.map(function (q) { return q[0]; }), ys = a.map(function (q) { return q[1]; }); return [Math.min.apply(0, xs), Math.min.apply(0, ys), Math.max.apply(0, xs), Math.max.apply(0, ys)].map(Math.round); }
      return { id: f.id, head: bb(pts), features: bb(fp), height_px: Math.round(f.height * cam.ppu * rs) };
    });
    function hit(r, b) { return r[0] < b[2] && r[0] + r[2] > b[0] && r[1] < b[3] && r[1] + r[3] > b[1]; } // r = [x,y,w,h], b = [x0,y0,x1,y1]
    function hitR(r, q) { return hit(r, [q[0], q[1], q[0] + q[2], q[1] + q[3]]); }
    // text props on top
    var tboxes = [];
    tprops.forEach(function (tp) {
      var def = textPropDef(tp.type), s = tp.scale || 1, sx, sy, k;
      if (tp.hand) {
        var f = figs.byId[tp.hand], hw = B.handWorld(f, tp.side || 'r');
        var p = project(c3, hw), dist = c3.userData.D - hw.z;
        k = c3.userData.f / dist * s; sx = p[0] + (tp.dx || 0) * k; sy = p[1] + (tp.dy || 0) * k;
      } else { k = cam.ppu * s; sx = cam.ax + (tp.x - cam.cx) * cam.ppu; sy = cam.ay + (tp.y - cam.cy) * cam.ppu; }
      var sz = def.size, an = def.anchor || (B.TEXT[tp.type] ? 'center' : 'bottom');
      function rect() { return [sx - sz[0] * k / 2, an === 'bottom' ? sy - sz[1] * k : sy - sz[1] * k / 2, sz[0] * k, sz[1] * k]; }
      if (tp.hand) { // a held note hangs from the hand: slide it down (chest height) until it clears every head
        for (var n = 0; n < 40 && faces.some(function (fc) { return hitR(rect(), [fc.head[0], fc.head[1], fc.head[2] - fc.head[0], fc.head[3] - fc.head[1]]); }); n++) sy += 0.06 * sz[1] * k;
      }
      var r0 = rect(); r0.type = tp.type; tboxes.push(r0);
      c.save(); c.setTransform(rs * k, 0, 0, rs * k, rs * sx, rs * sy);
      S._olpx = S.clamp(S.TUNE.outline_units * k, S.TUNE.outline_min_px, S.TUNE.outline_max_px) * rs;
      def.draw(c, { t: 0, T: 0, f: 0, time: 'day', state: tp.state || (def.states || [])[0] || null, text: tp.text || '', held: !!tp.hand, scale: s, rand: S.rand, id: tp.type });
      c.restore();
    });
    var problems = [], capRect = null;
    if (spec.caption) { // first caption line (given, centre, low, then others) that clears every text prop and every face
      var cap = Object.assign({}, spec.caption), CV = V.caption;
      var tries = [cap.y, CV.center_y, CV.low_y, 0.58, 0.8, 0.52, 0.86].filter(function (v) { return v !== undefined; });
      var ok = tries.filter(function (yf) { var r = captionRect(c, cap, Wv, Hv, yf);
        return !tboxes.some(function (b) { return hitR(r, b); }) && !faces.some(function (fc) { return hit(r, fc.features); }); })[0];
      cap.y = ok !== undefined ? ok : tries[0]; capRect = captionRect(c, cap, Wv, Hv, cap.y);
      drawCaption(c, cap, Wv, Hv, rs);
    }
    // the layout test: text props must not cover a face, and the caption must not cover a text prop or a face
    tboxes.forEach(function (b) {
      faces.forEach(function (fc) { if (hit(b, fc.features)) problems.push(b.type + ' covers the face of ' + fc.id); });
      if (capRect && hitR(capRect, b)) problems.push('caption covers ' + b.type);
    });
    if (capRect) faces.forEach(function (fc) { if (hit(capRect, fc.features)) problems.push('caption covers the face of ' + fc.id); });
    B.last = { cam: cam, faces: faces, Wv: Wv, Hv: Hv, problems: problems, caption: capRect, tboxes: tboxes };
    // clean up
    figs.list.forEach(function (f) { f.dispose(); });
    scene3.traverse(function (o) { if (o.isMesh && o.material && o.material.map && o.material.map._blob) return; });
    return out;
  };
  var _blob = null;
  function blobTex() {
    if (_blob) return _blob;
    var cv = document.createElement('canvas'); cv.width = cv.height = 128; var g = cv.getContext('2d');
    var gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
    gr.addColorStop(0, 'rgba(30,26,43,0.85)'); gr.addColorStop(0.45, 'rgba(30,26,43,0.45)'); gr.addColorStop(1, 'rgba(30,26,43,0)');
    g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
    _blob = new T.CanvasTexture(cv); _blob._blob = true; return _blob;
  }

  // ---- sheets (laid out like the studio's gallery sheets) ------------------------------------------------------------------
  B.sheet = function (o) {
    var pad = 8, lab = o.lab === undefined ? 24 : o.lab, head = 50, cols = o.cols, rows = Math.ceil(o.cells.length / cols);
    var sh = document.createElement('canvas'); sh.width = cols * o.cw + (cols + 1) * pad; sh.height = head + rows * (o.ch + lab + pad) + pad;
    var g = sh.getContext('2d');
    g.fillStyle = P.ink; g.fillRect(0, 0, sh.width, sh.height);
    g.fillStyle = '#FFFFFF'; g.font = '800 26px "Inter Display"'; g.textBaseline = 'middle'; g.textAlign = 'left'; g.fillText(o.title, 12, 24);
    var info = [];
    o.cells.forEach(function (cell, i) {
      var cx = pad + (i % cols) * (o.cw + pad), cy = head + Math.floor(i / cols) * (o.ch + lab + pad);
      var cv = B.shot(Object.assign({ w: o.cw, h: o.ch }, cell.spec));
      g.drawImage(cv, cx, cy);
      info.push({ label: cell.label, faces: B.last.faces, cam: B.last.cam, problems: B.last.problems });
      if (lab) { g.fillStyle = '#FFFFFF'; g.font = '700 16px "Inter Display"'; g.textAlign = 'center'; g.fillText(cell.label, cx + o.cw / 2, cy + o.ch + 13); }
    });
    B.sheetInfo = info;
    return sh.toDataURL('image/png');
  };
})();
