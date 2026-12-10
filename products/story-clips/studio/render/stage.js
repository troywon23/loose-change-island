// stage.js - the render core: the Studio API (STUDIO_SPEC.md section 7), the helpers, and the frame loop (6.5).
// Owner: render track, core.
//
// A FRAME IS A PURE FUNCTION OF (plan, words, frame number). Studio.draw(f) may be called for any frame in any order.
// Nothing is remembered between frames except caches of pure computations (text widths, colour mixes, grain tiles,
// blink tables) that are built from the plan alone. Math.random and Date.now throw inside the page.
//
// PLUG-IN RULES AS IMPLEMENTED HERE (for pack authors; see also STUDIO_SPEC.md 7.2 to 7.5):
//   * A pack or assets file is one `(function (S) { ... })(window.Studio);`. Register with
//       S.set(<name>, def)  S.prop(<name>, def)  S.hair(<name>, def)  S.accessory(<name>, def)
//       S.costume(<name>, def)  S.effect(<name>, def)
//     with the name as plain quoted text on the same line. Names: lower case, digits, underscores.
//     Registering a name twice throws an error naming both files.
//   * Coordinates: units (1 unit = 1/100 of an adult's height), x right, y DOWN (up is negative). The context arrives
//     already placed, scaled and (for left-facing characters) mirrored. Balance save/restore. Never call setTransform.
//   * Draw only with: S.pal, S.tone, S.mix, S.shape, S.flat, S.soft, S.line, S.shadow, S.contact, S.rr, S.blob, S.text,
//     S.light, S.sky, S.rand, S.headPath. The outline is 1.1 units wide, clamped to 3..12 px on a full-size frame,
//     and is the same width in head space, torso space and stage space (the helper reads the current transform).
//   * Sets: def = { size:[w,h], table_y, options:[...], far(c,o), mid(c,o), floor(c,o), near(c,o)?, lights(c,o)? }.
//     The wall meets the floor at y = -14. Draw `far` generously: from y = -420 down to y = +40 and x from -700 to
//     700 (the floor is drawn over its lower part), because a wide shot sees up to y = -260 and a push-in makes far
//     layers smaller than the floor. Parallax: far 0.3 (pan and zoom), mid 0.7 (pan only), floor 1.0, near 1.3.
//     The stage washes far toward cream (18% in total) and mid (10%) after you draw them.
//   * Props: def = { size:[w,h], anchor:'bottom'|'center'|'grip', slot, states:[...], text:{max:N}, draw(c,o) }.
//     o = { t, T, f, time, state, text, held, scale, rand }. A held prop is drawn at the holder's hand.
//   * Hair: { back(c,o), front(c,o), backView(c,o)? } in head space (head 100 wide, 92 high, centre 0,0). o.color.
//   * Accessory: { slot:'head'|'face'|'chin'|'neck'|'back', draw(c,o), behind(c,o)? }. o.view is 'front'|'side'|'back'.
//   * Costume: { front(c,o), back(c,o)?, sleeves:'top'|'skin', legs:'bottom'|'skin' } in torso space (neck at 0,0;
//     100 wide at the hips, 100 from neck to hip). o.colors = {top, bottom, shoes, skin}.
//   * Effect: { layer:'world'|'screen', draw(c,o) }. o = { t, T, f, k, strength, color, target:{x,y,w,h}|null }.
//     world effects get stage units; screen effects get 1080x1920 pixels.
//   * Time of day and mood tint are applied by the stage after the scene is drawn. Draw in daylight colours.
//     Things that glow go in a set's lights(c,o) or use S.light (drawn after the grade).
(function () {
  'use strict';
  var V = window.STUDIO_VOCAB;
  if (!V) throw new Error('stage.js: window.STUDIO_VOCAB is missing');
  Math.random = function () { throw new Error('Math.random is not allowed in the studio: use S.rand(seed)'); };
  Date.now = function () { throw new Error('Date.now is not allowed in the studio: use o.t / o.T / o.f'); };

  var W = 1080, H = 1920, FPS = 30;
  var S = window.Studio = {};
  S.V = V; S.W = W; S.H = H; S.FPS = FPS;
  S.pal = {};
  Object.keys(V.palette).forEach(function (k) { S.pal[k] = V.palette[k]; });
  S.INK = V.palette.ink;
  S.FONT = '"Inter Display"';

  // ---- tunable house numbers (the "one place" of spec 7.5) -------------------------------------------------
  S.TUNE = {
    outline_units: 1.1, outline_min_px: 3, outline_max_px: 12,
    far_wash: 0.18, mid_wash: 0.10, grain: 0.06,
    dusk: { color: V.grade.dusk.multiply, amount: V.grade.dusk.amount },
    night: { color: V.grade.night.multiply, amount: V.grade.night.amount }
  };

  // ---- registry -------------------------------------------------------------------------------------------
  var KINDS = ['set', 'prop', 'hair', 'accessory', 'costume', 'effect'];
  S.registry = {}; S._owner = {}; S._file = 'core';
  KINDS.forEach(function (k) {
    S.registry[k] = {}; S._owner[k] = {};
    S[k] = function (name, def) {
      if (!/^[a-z][a-z0-9_]*$/.test(name)) throw new Error(S._file + ': ' + k + ' name "' + name + '" must be lower case with underscores');
      if (S.registry[k][name]) throw new Error(k + ' "' + name + '" is registered twice: in ' + S._owner[k][name] + ' and in ' + S._file);
      S.registry[k][name] = def || {}; S._owner[k][name] = S._file;
    };
  });

  // ---- colour ----------------------------------------------------------------------------------------------
  var rgbCache = {};
  function rgb(h) {
    var r = rgbCache[h]; if (r) return r;
    var s = String(h).replace('#', '');
    if (s.length === 3) s = s[0] + s[0] + s[1] + s[1] + s[2] + s[2];
    r = [parseInt(s.slice(0, 2), 16), parseInt(s.slice(2, 4), 16), parseInt(s.slice(4, 6), 16)];
    rgbCache[h] = r; return r;
  }
  function hex(r, g, b) {
    function c(v) { v = Math.max(0, Math.min(255, Math.round(v))); return (v < 16 ? '0' : '') + v.toString(16); }
    return '#' + c(r) + c(g) + c(b);
  }
  S.rgb = rgb; S.hex = hex;
  var mixCache = {};
  S.mix = function (a, b, t) {
    if (t <= 0) return a; if (t >= 1) return b;
    var key = a + b + Math.round(t * 1000);
    var m = mixCache[key]; if (m) return m;
    var x = rgb(a), y = rgb(b);
    m = hex(x[0] + (y[0] - x[0]) * t, x[1] + (y[1] - x[1]) * t, x[2] + (y[2] - x[2]) * t);
    mixCache[key] = m; return m;
  };
  S.tone = function (col, k) { return k >= 0 ? S.mix(col, '#FFFFFF', k * 0.55) : S.mix(col, '#1A2036', -k * 0.62); };
  S.rgba = function (col, a) { var x = rgb(col); return 'rgba(' + x[0] + ',' + x[1] + ',' + x[2] + ',' + a + ')'; };
  S.grey = function (col) { var x = rgb(col); var l = 0.3 * x[0] + 0.59 * x[1] + 0.11 * x[2]; return hex(l, l, l); };
  S.lum = function (col) { var x = rgb(col); return (0.3 * x[0] + 0.59 * x[1] + 0.11 * x[2]) / 255; };

  // ---- seeded randomness -------------------------------------------------------------------------------------
  function seedOf(str) {
    var h = 1779033703 ^ str.length;
    for (var i = 0; i < str.length; i++) { h = Math.imul(h ^ str.charCodeAt(i), 3432918353); h = h << 13 | h >>> 19; }
    h = Math.imul(h ^ h >>> 16, 2246822507); h = Math.imul(h ^ h >>> 13, 3266489909);
    return (h ^ h >>> 16) >>> 0;
  }
  S.rand = function (seed) {
    var a = seedOf(String(seed));
    return function () {
      a = a + 0x6D2B79F5 | 0;
      var t = Math.imul(a ^ a >>> 15, 1 | a);
      t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
      return ((t ^ t >>> 14) >>> 0) / 4294967296;
    };
  };

  // ---- drawing helpers -----------------------------------------------------------------------------------------
  // S._olpx: the outline width in device pixels for the current frame (set by the stage from the camera).
  S._olpx = 6; S._rs = 1;
  function ctxScale(c) { var m = c.getTransform(); return Math.sqrt(Math.abs(m.a * m.d - m.b * m.c)) || 1; }
  S.ctxScale = ctxScale;
  S.outlineWidth = function (c) { return S._olpx / ctxScale(c); };
  S.shape = function (c, fill, fn) {
    c.beginPath(); fn(); c.fillStyle = S._colf ? S._colf(fill) : fill; c.fill();
    c.lineWidth = S._olpx / ctxScale(c); c.strokeStyle = S._ink || S.INK; c.lineJoin = 'round'; c.lineCap = 'round'; c.stroke();
  };
  S.flat = function (c, fill, fn) { c.beginPath(); fn(); c.fillStyle = S._colf ? S._colf(fill) : fill; c.fill(); };
  S.soft = function (c, fill, fn) {
    c.beginPath(); fn(); c.fillStyle = fill; c.fill();
    c.lineWidth = S._olpx * 0.55 / ctxScale(c); c.strokeStyle = 'rgba(22,36,63,0.30)'; c.lineJoin = 'round'; c.stroke();
  };
  S.line = function (c, fn, color) {
    c.beginPath(); fn(); c.lineWidth = S._olpx * 0.6 / ctxScale(c); c.strokeStyle = color || S._ink || S.INK;
    c.lineCap = 'round'; c.lineJoin = 'round'; c.stroke();
  };
  S.stroke = function (c, color, widthUnits, fn) { // a thick rounded stroke in local units (core use: brows, mouths)
    c.beginPath(); fn(); c.lineWidth = widthUnits; c.strokeStyle = color; c.lineCap = 'round'; c.lineJoin = 'round'; c.stroke();
  };
  S.shadow = function (c, fn) { c.beginPath(); fn(); c.fillStyle = 'rgba(22,36,63,0.14)'; c.fill(); };
  S.contact = function (c, w) {
    c.beginPath(); c.ellipse(0, 0, w / 2, Math.max(1.5, w * 0.09), 0, 0, Math.PI * 2);
    c.fillStyle = 'rgba(22,36,63,0.20)'; c.fill();
  };
  S.rr = function (c, x, y, w, h, r) {
    r = Math.max(0, Math.min(r, Math.abs(w) / 2, Math.abs(h) / 2));
    c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r);
    c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath();
  };
  S.blob = function (c, x, y, w, h) { // squircle-ish pebble
    var k = 0.70, cx = x + w / 2, cy = y + h / 2, rx = w / 2, ry = h / 2;
    c.moveTo(cx, y);
    c.bezierCurveTo(cx + rx * k, y, x + w, cy - ry * k, x + w, cy);
    c.bezierCurveTo(x + w, cy + ry * k, cx + rx * k, y + h, cx, y + h);
    c.bezierCurveTo(cx - rx * k, y + h, x, cy + ry * k, x, cy);
    c.bezierCurveTo(x, cy - ry * k, cx - rx * k, y, cx, y);
    c.closePath();
  };
  S.headPath = function (c) { // head space: 100 wide, 92 high, a little fuller at the cheeks
    c.moveTo(0, -46);
    c.bezierCurveTo(33, -46, 50, -33, 50, -4);
    c.bezierCurveTo(50, 28, 32, 46, 0, 46);
    c.bezierCurveTo(-32, 46, -50, 28, -50, -4);
    c.bezierCurveTo(-50, -33, -33, -46, 0, -46);
    c.closePath();
  };

  // text: fitted into a box, in the house lettering (Inter Display 800). Text is measured at 100 units and scaled.
  var widthCache = {};
  function tw(c, s, weight) {
    var key = weight + '|' + s; var w = widthCache[key];
    if (w === undefined) { c.save(); c.font = weight + ' 100px ' + S.FONT; w = c.measureText(s).width; c.restore(); widthCache[key] = w; }
    return w;
  }
  S.measure = function (c, s, size, weight) { return tw(c, s, weight || 800) * size / 100; };
  function wrap(c, paras, size, maxw, weight) {
    var lines = [];
    for (var p = 0; p < paras.length; p++) {
      var words = paras[p].split(/\s+/).filter(Boolean); var cur = '';
      if (!words.length) { lines.push(''); continue; }
      for (var i = 0; i < words.length; i++) {
        var test = cur ? cur + ' ' + words[i] : words[i];
        if (cur && tw(c, test, weight) * size / 100 > maxw) { lines.push(cur); cur = words[i]; } else cur = test;
      }
      lines.push(cur);
    }
    return lines;
  }
  S.fitText = function (c, str, w, h, o) {
    o = o || {}; var weight = o.weight || 800, LH = o.lh || 1.06;
    var paras = String(str).split('\n');
    var lo = 0.5, hi = Math.min(h, o.max || h), best = null;
    for (var it = 0; it < 14; it++) {
      var mid = (lo + hi) / 2; var lines = wrap(c, paras, mid, w, weight);
      var mw = 0; for (var i = 0; i < lines.length; i++) mw = Math.max(mw, tw(c, lines[i], weight) * mid / 100);
      if (lines.length * mid * LH <= h && mw <= w && (!o.lines || lines.length <= o.lines)) { best = { size: mid, lines: lines, w: mw }; lo = mid; } else hi = mid;
    }
    if (!best) { var l2 = wrap(c, paras, lo, w, weight); best = { size: lo, lines: l2, w: w }; }
    return best;
  };
  S.text = function (c, str, x, y, w, h, o) {
    o = o || {}; if (str === null || str === undefined || str === '') return;
    var weight = o.weight || 800, LH = o.lh || 1.06;
    var fit = S.fitText(c, str, w, h, o);
    var n = fit.lines.length, size = fit.size, total = n * size * LH;
    var y0 = y + (h - total) / 2 + size * LH / 2;
    c.save();
    c.fillStyle = o.color || S.INK; c.textBaseline = 'middle';
    c.font = weight + ' 100px ' + S.FONT;
    var align = o.align || 'center'; c.textAlign = align;
    var ax = align === 'center' ? x + w / 2 : align === 'right' ? x + w : x;
    for (var i = 0; i < n; i++) {
      c.save(); c.translate(ax, y0 + i * size * LH + size * 0.04); c.scale(size / 100, size / 100);
      if (o.outline) { c.lineWidth = o.outline * 100 / size; c.strokeStyle = o.outlineColor || S.INK; c.lineJoin = 'round'; c.strokeText(fit.lines[i], 0, 0); }
      c.fillText(fit.lines[i], 0, 0); c.restore();
    }
    c.restore();
    // report: where the text landed, in full-size pixels
    var m = c.getTransform(), rs = S._rs;
    var bx = x + (w - fit.w) / 2, by = y + (h - total) / 2;
    if (align === 'left') bx = x; if (align === 'right') bx = x + w - fit.w;
    var p1 = [m.a * bx + m.c * by + m.e, m.b * bx + m.d * by + m.f];
    var p2 = [m.a * (bx + fit.w) + m.c * (by + total) + m.e, m.b * (bx + fit.w) + m.d * (by + total) + m.f];
    var sc = ctxScale(c);
    if (S._texts && !o.noReport) S._texts.push({ what: S._what || 'text', text: String(str),
      box: [Math.round(Math.min(p1[0], p2[0]) / rs), Math.round(Math.min(p1[1], p2[1]) / rs), Math.round(Math.abs(p2[0] - p1[0]) / rs), Math.round(Math.abs(p2[1] - p1[1]) / rs)],
      font_px: Math.round(size * sc / rs) });
    return fit;
  };
  S.light = function (c, x, y, r, color, alpha) {
    var g = c.createRadialGradient(x, y, 0, x, y, r);
    g.addColorStop(0, S.rgba(color || S.pal.gold_light, alpha === undefined ? 0.5 : alpha)); g.addColorStop(1, S.rgba(color || S.pal.gold_light, 0));
    c.save(); c.globalCompositeOperation = 'screen'; c.fillStyle = g; c.beginPath(); c.arc(x, y, r, 0, Math.PI * 2); c.fill(); c.restore();
  };
  S.sky = function (c, o) {
    var g = c.createLinearGradient(0, -420, 0, -20);
    g.addColorStop(0, S.mix(S.pal.sky, S.pal.teal_light, 0.35)); g.addColorStop(1, S.mix(S.pal.sky, S.pal.cream, 0.55));
    c.fillStyle = g; c.fillRect(-1600, -900, 3200, 960);
    if (o && o.time === 'night') {
      var r = S.rand('stars');
      c.fillStyle = S.pal.cream;
      for (var i = 0; i < 40; i++) { c.beginPath(); c.arc(-700 + r() * 1400, -420 + r() * 280, 1 + r() * 1.2, 0, 6.3); c.fill(); }
    }
  };

  // ---- limbs (core only): an outlined rounded stroke along points ------------------------------------------------
  S.limb = function (c, pts, width, fill) {
    c.beginPath(); c.moveTo(pts[0][0], pts[0][1]);
    for (var i = 1; i < pts.length; i++) c.lineTo(pts[i][0], pts[i][1]);
    c.lineCap = 'round'; c.lineJoin = 'round';
    var ol = S._olpx / ctxScale(c);
    c.lineWidth = width + ol; c.strokeStyle = S._ink || S.INK; c.stroke();
    c.lineWidth = Math.max(width * 0.3, width - ol); c.strokeStyle = S._colf ? S._colf(fill) : fill; c.stroke();
  };

  // ---- easing ---------------------------------------------------------------------------------------------------
  S.clamp = function (v, a, b) { return v < a ? a : v > b ? b : v; };
  S.ease = function (k) { k = S.clamp(k, 0, 1); return k * k * (3 - 2 * k); };
  S.easeOut = function (k) { k = S.clamp(k, 0, 1); return 1 - (1 - k) * (1 - k) * (1 - k); };
  S.easeBack = function (k) { k = S.clamp(k, 0, 1); var s = 1.7; k = k - 1; return k * k * ((s + 1) * k + s) + 1; };

  // ---- state for one episode ------------------------------------------------------------------------------------------
  S.init = function (plan, words, opts) {
    opts = opts || {};
    S.plan = plan; S.words = (words && words.words) || [];
    S._rs = opts.scale || 1;
    S.canvas = document.getElementById('stage');
    S.canvas.width = Math.round(W * S._rs); S.canvas.height = Math.round(H * S._rs);
    S.ctx = S.canvas.getContext('2d', { alpha: false });
    S.buf = document.createElement('canvas'); S.buf.width = S.canvas.width; S.buf.height = S.canvas.height;
    S.bctx = S.buf.getContext('2d', { alpha: false });
    S.cast = plan.cast || {};
    S.shots = plan.shots || [];
    S.captions = plan.captions || [];
    S.warnings = [];
    S._grain = makeGrain();
    if (S.onInit) S.onInit.forEach(function (fn) { fn(plan); });
    return { frames: plan.frames, shots: S.shots.length };
  };
  S.onInit = [];

  function makeGrain() {
    var tiles = [];
    for (var t = 0; t < 3; t++) {
      var cv = document.createElement('canvas'); cv.width = cv.height = 256;
      var g = cv.getContext('2d'); var img = g.createImageData(256, 256); var r = S.rand('grain' + t);
      for (var i = 0; i < 256 * 256; i++) {
        var v = r(); var fib = (i % 256) % 7 === 0 ? 0.15 : 0; var l = Math.round(128 + (v - 0.5) * 220 + fib * 60);
        img.data[i * 4] = l; img.data[i * 4 + 1] = l; img.data[i * 4 + 2] = Math.round(l * 0.96); img.data[i * 4 + 3] = 255;
      }
      g.putImageData(img, 0, 0); tiles.push(cv);
    }
    return tiles;
  }

  S.shotAt = function (f) {
    var a = 0, b = S.shots.length - 1;
    if (b < 0) return null;
    while (a < b) { var m = (a + b + 1) >> 1; if (S.shots[m].f0 <= f) a = m; else b = m - 1; }
    return S.shots[a];
  };

  // world -> device transform for a layer of the camera
  S.applyLayer = function (c, cam, k) {
    var rs = S._rs; c.setTransform(rs, 0, 0, rs, 0, 0);
    c.translate(cam.ax + cam.dx, cam.ay + cam.dy);
    if (cam.rot) c.rotate(cam.rot);
    var ppu = cam.ppu, cx = cam.cx;
    if (k !== 1) { cx = cam.cx0 + (cam.cx - cam.cx0) * k; if (k < 0.5) ppu = cam.ppu0 * Math.pow(cam.ppu / cam.ppu0, k); }
    c.scale(ppu, ppu); c.translate(-cx, -cam.cy);
  };
  S.toScreen = function (cam, x, y) { // world (floor layer) -> full-size screen px
    var dx = (x - cam.cx) * cam.ppu, dy = (y - cam.cy) * cam.ppu;
    if (cam.rot) { var cs = Math.cos(cam.rot), sn = Math.sin(cam.rot); var t = dx * cs - dy * sn; dy = dx * sn + dy * cs; dx = t; }
    return [cam.ax + cam.dx + dx, cam.ay + cam.dy + dy];
  };

  function washLayer(c, amount) {
    if (amount <= 0) return;
    c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = amount; c.fillStyle = S.pal.cream;
    c.fillRect(0, 0, c.canvas.width, c.canvas.height); c.restore();
  }

  var TINTS = {
    none: null,
    warm: { multiply: '#FFE2BE', amount: 1, screen: '#FFD9A0', samount: 0.06 },
    cold: { multiply: '#C9DDF2', amount: 1, sat: 0.15 },
    sad: { multiply: '#C7D3E6', amount: 1, sat: 0.38 },
    danger: { multiply: '#F2B3A6', amount: 1, vignette: '#5A1A1A' },
    dream: { screen: '#E9C6F0', samount: 0.22, multiply: '#F4E4FF', amount: 1 },
    flashback: { sat: 0.7, multiply: '#F1DDB4', amount: 1, vignette: '#5C4325' }
  };
  S.grade = function (c, time, tint, frozenBoxes) {
    var cw = c.canvas.width, ch = c.canvas.height;
    c.save(); c.setTransform(1, 0, 0, 1, 0, 0);
    var g = time === 'dusk' ? S.TUNE.dusk : time === 'night' ? S.TUNE.night : null;
    if (g) { c.globalCompositeOperation = 'multiply'; c.fillStyle = S.mix('#FFFFFF', g.color, g.amount); c.fillRect(0, 0, cw, ch); }
    var t = TINTS[tint];
    if (t) {
      if (t.sat) { c.globalCompositeOperation = 'saturation'; c.globalAlpha = t.sat; c.fillStyle = '#808080'; c.fillRect(0, 0, cw, ch); c.globalAlpha = 1; }
      if (t.multiply) { c.globalCompositeOperation = 'multiply'; c.fillStyle = t.multiply; c.fillRect(0, 0, cw, ch); }
      if (t.screen) { c.globalCompositeOperation = 'screen'; c.globalAlpha = t.samount; c.fillStyle = t.screen; c.fillRect(0, 0, cw, ch); c.globalAlpha = 1; }
      if (t.vignette) {
        c.globalCompositeOperation = 'source-over';
        var rg = c.createRadialGradient(cw * 0.47, ch * 0.4, ch * 0.25, cw * 0.47, ch * 0.4, ch * 0.75);
        rg.addColorStop(0, S.rgba(t.vignette, 0)); rg.addColorStop(1, S.rgba(t.vignette, 0.45));
        c.fillStyle = rg; c.fillRect(0, 0, cw, ch);
      }
    }
    c.restore();
  };

  // ---- the frame -------------------------------------------------------------------------------------------------------
  // drawShot draws everything that belongs to the shot picture (scene, overlays, screen effects) into context c.
  S.drawShot = function (c, sh, f) {
    var T = f / FPS, t = T - sh.start;
    var cam = S.camera(sh, T);
    S._cam = cam; S._ppu = cam.ppu;
    S._olpx = S.clamp(S.TUNE.outline_units * cam.ppu, S.TUNE.outline_min_px, S.TUNE.outline_max_px) * S._rs;
    var setName = sh.set && sh.set.name || 'void';
    var set = S.registry.set[setName] || S.registry.set.void;
    var so = { t: t, T: T, f: f, time: sh.time, opt: sh.set || {}, rand: S.rand, shot: sh };
    c.save();
    c.setTransform(1, 0, 0, 1, 0, 0); c.fillStyle = set.base || S.pal.sand_light; c.fillRect(0, 0, c.canvas.width, c.canvas.height);
    S._what = 'set ' + setName;
    S.applyLayer(c, cam, 0.3); if (set.far) set.far(c, so);
    var farW = 1 - (1 - S.TUNE.far_wash) / (1 - S.TUNE.mid_wash);
    washLayer(c, farW);
    S.applyLayer(c, cam, 0.7); if (set.mid) set.mid(c, so);
    washLayer(c, S.TUNE.mid_wash);
    S.applyLayer(c, cam, 1); if (set.floor) set.floor(c, so);
    // things in the world
    var scene = S.layoutScene(sh, T);
    S._scene = scene;
    S.drawThings(c, cam, scene, so);
    S.applyLayer(c, cam, 1.3); if (set.near) set.near(c, so);
    // grade, lights, world effects
    S.grade(c, sh.time, sh.tint);
    S.applyLayer(c, cam, 1);
    if (set.lights) { c.save(); set.lights(c, so); c.restore(); }
    S.drawPropLights(c, scene, so);
    S.drawEffects(c, sh, T, 'world', scene, cam);
    // paper grain: one still pattern per shot
    c.save(); c.setTransform(1, 0, 0, 1, 0, 0);
    var tile = S._grain[sh.index % 3];
    c.globalAlpha = S.TUNE.grain; c.globalCompositeOperation = 'overlay';
    c.fillStyle = c.createPattern(tile, 'repeat');
    var off = (sh.index * 97) % 256; c.translate(-off, -off); c.fillRect(0, 0, c.canvas.width + 256, c.canvas.height + 256);
    c.restore();
    // overlays and screen effects
    c.save(); c.setTransform(S._rs, 0, 0, S._rs, 0, 0);
    if (S.drawOverlays) S.drawOverlays(c, sh, T, scene, cam);
    c.restore();
    S.drawEffects(c, sh, T, 'screen', scene, cam);
    // the over-the-shoulder shape sits on top of the scene, under the overlays
    c.restore();
    return { cam: cam, scene: scene };
  };

  S.drawEffects = function (c, sh, T, layer, scene, cam) {
    var list = sh.fx || [];
    for (var i = 0; i < list.length; i++) {
      var e = list[i], def = S.registry.effect[e.type];
      if (!def || (def.layer || 'screen') !== layer) continue;
      if (T < e.start || T >= e.end + 1e-6) continue;
      var target = null;
      if (e.on) target = S.targetBox(scene, e.on, layer === 'screen' ? cam : null);
      var o = { t: T - sh.start, T: T, f: Math.round(T * FPS), k: S.clamp((T - e.start) / Math.max(1e-3, e.end - e.start), 0, 1),
        strength: e.strength === undefined || e.strength === null ? 1 : e.strength, color: e.color || null, target: target, rand: S.rand,
        e: e, cam: cam };
      c.save();
      if (layer === 'world') S.applyLayer(c, cam, 1); else c.setTransform(S._rs, 0, 0, S._rs, 0, 0);
      def.draw(c, o);
      c.restore();
    }
  };

  // transitions: pure functions of the frame number
  var TR = { fade: 8, dip_black: 5, flash: 3, whip_left: 6, whip_right: 6 };
  S.draw = function (f) {
    var c = S.ctx, sh = S.shotAt(f);
    S._faces = []; S._texts = []; S._caps = [];
    if (!sh) { c.fillStyle = S.INK; c.fillRect(0, 0, S.canvas.width, S.canvas.height); return; }
    var k = f - sh.f0, tr = sh.transition || 'cut', n = TR[tr] || 0;
    var prev = S.shots[sh.index - 1], next = S.shots[sh.index + 1];
    var res;
    if (tr === 'fade' && prev && k < n) {
      S.drawShot(c, prev, sh.f0 - 1);
      S._faces = []; S._texts = [];
      res = S.drawShot(S.bctx, sh, f);
      c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = (k + 1) / (n + 1); c.drawImage(S.buf, 0, 0); c.restore();
    } else if ((tr === 'whip_left' || tr === 'whip_right') && k < n) {
      res = S.drawShot(S.bctx, sh, f);
      var dir = tr === 'whip_left' ? -1 : 1, p = 1 - S.easeOut((k + 1) / n);
      var cw = S.canvas.width;
      c.save(); c.setTransform(1, 0, 0, 1, 0, 0);
      c.fillStyle = S.INK; c.fillRect(0, 0, cw, S.canvas.height);
      for (var i = 0; i < 6; i++) { c.globalAlpha = i === 0 ? 1 : 0.28; c.drawImage(S.buf, dir * (p * cw * 0.6 + i * 40 * p * S._rs), 0); }
      c.globalAlpha = 0.35 * p; c.fillStyle = S.pal.cream;
      var r = S.rand('whip' + sh.index);
      for (var j = 0; j < 26; j++) c.fillRect(0, r() * S.canvas.height, cw, 2 + r() * 10 * S._rs);
      c.restore();
    } else {
      res = S.drawShot(c, sh, f);
    }
    // dip to black: last 5 frames of the shot before a dip, first 5 of the arriving shot
    var dip = 0;
    if (tr === 'dip_black' && k < 5) dip = 1 - (k + 1) / 6;
    if (next && next.transition === 'dip_black' && f >= next.f0 - 5) dip = Math.max(dip, (f - (next.f0 - 6)) / 6);
    if (dip > 0) { c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = S.clamp(dip, 0, 1); c.fillStyle = S.INK; c.fillRect(0, 0, S.canvas.width, S.canvas.height); c.restore(); }
    if (tr === 'flash' && k < 3) { c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1 - k / 3; c.fillStyle = '#FFFFFF'; c.fillRect(0, 0, S.canvas.width, S.canvas.height); c.restore(); }
    // captions and the AI tag are never part of a transition
    c.save(); c.setTransform(S._rs, 0, 0, S._rs, 0, 0);
    if (S.drawCaptions) S.drawCaptions(c, sh, f, res);
    S.drawAITag(c, f);
    c.restore();
    S._last = { f: f, shot: sh.n, cam: res && res.cam };
  };

  S.drawAITag = function (c, f) {
    var mode = S.plan.ai_tag || 'intro', a = 0, b = V.ai_tag_box;
    if (mode === 'always') a = 1;
    else if (mode === 'intro') a = f < b.intro_frames ? 1 : 1 - (f - b.intro_frames + 1) / b.fade_frames;
    if (a <= 0) return;
    c.save(); c.globalAlpha = a;
    c.font = '600 ' + b.font_px + 'px "Inter"';
    var w = c.measureText(b.text).width + 36;
    c.fillStyle = S.rgba(S.INK, 0.6); c.beginPath(); S.rr(c, b.x, b.y, w, b.h, b.h / 2); c.fill();
    c.fillStyle = S.pal.cream; c.textBaseline = 'middle'; c.textAlign = 'left'; c.fillText(b.text, b.x + 18, b.y + b.h / 2 + 1);
    c.restore();
  };

  S.frame = function (f, q) { S.draw(f); return S.canvas.toDataURL('image/jpeg', q || 0.92); };
  S.frames = function (list, q) { var out = []; for (var i = 0; i < list.length; i++) out.push(S.frame(list[i], q)); return out; };

  // what the render report needs for one frame
  S.reportFrame = function (f) {
    S.draw(f);
    var sh = S.shotAt(f), cam = S._last.cam;
    return { n: sh.n, frame: f, framing: sh.cam.frame, px_per_unit: cam ? +cam.ppu.toFixed(2) : null,
      faces: S._faces.slice(), texts: S._texts.slice(), captions: S._caps.slice(), warnings: (S._shotWarnings || []).slice() };
  };
})();
