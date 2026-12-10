// camera.js - framings, camera moves and the scene layout. Owner: render track, core.
//
// Framings follow STUDIO_SPEC.md 5.7 and vocab.json "framing": the `on` character's head is sized to the table's
// share of the frame height and its eye line placed at the table's height; the picture is composed around x = 47%
// of the width. medium/wide fit every listed character and every prop of the shot (zooming out as far as needed).
// insert: the prop fills up to 78% of the usable width (5%..88%) or 42% of the height, centred at y = 38%.
// ots: the `over` character is drawn as a dark back-of-head-and-shoulders shape in a bottom corner.
// Moves: drift (3% push + slight sway), static, push (+12%), pull (-12%), pan_left/pan_right (40 units, but never more
// than 30% of the visible width so the subject stays in frame), shake (0.5 s decaying, then drift), snap (starts 15%
// wide, lands within 5 frames, then drifts). Everything is a pure function of the frame time.
(function (S) {
  'use strict';
  var V = S.V, W = S.W, H = S.H, PI = Math.PI;
  var baseCache = {};
  S.onInit.push(function () { baseCache = {}; });

  var SLOT_Y = { floor: 0, wall: -66, sky: -175, held: 0 };

  S.layoutScene = function (sh, T, opts) {
    opts = opts || {};
    var scene = { chars: [], props: [], byId: {} };
    var ots = sh.cam && sh.cam.frame === 'ots' ? sh.cam.over : null;
    (sh.chars || []).forEach(function (ch) {
      var R = S.rig(ch, sh, T, opts);
      R.silhouette = ch.id === ots;
      scene.chars.push(R);
      var hd = S.rigHead(R);
      scene.byId[ch.id] = { id: ch.id, isChar: true, R: R, head: hd, x: R.wx };
    });
    var set = S.registry.set[sh.set && sh.set.name] || {};
    var tableY = -(set.table_y || 38);
    (sh.props || []).forEach(function (p) {
      var def = S.registry.prop[p.type];
      if (!def) { def = S.registry.prop._missing; }
      var sz = def.size || [20, 20], s = p.scale || 1, x, y, held = false, holder = null;
      if (p.held_by && scene.byId[p.held_by]) {
        holder = scene.byId[p.held_by].R; held = true;
        var hw = S.handWorld(holder, 'R'); s *= holder.sc;
        // the hand grips the lower corner nearest the body's outside, so the middle (and its text) stays visible
        var side = hw[0] >= holder.wx ? 1 : -1, pw = (def.size || [20, 20])[0] * s, ph = (def.size || [20, 20])[1] * s;
        x = hw[0] - side * pw * 0.30; y = hw[1] - ph * 0.30;
      } else {
        x = p.x === null || p.x === undefined ? 0 : p.x;
        var slot = p.slot || def.slot || 'floor';
        if (p.y !== null && p.y !== undefined) y = -p.y;
        else y = slot === 'table' ? tableY : (SLOT_Y[slot] !== undefined ? SLOT_Y[slot] : 0);
        if (slot === 'wall' && (def.anchor || 'bottom') === 'bottom') y += sz[1] / 2;
        if (slot === 'sky' && (def.anchor || 'bottom') === 'bottom') y += sz[1] / 2;
      }
      var anchor = def.anchor || 'bottom', w = sz[0] * s, h = sz[1] * s;
      var oy; // y of the prop's (0,0) in the world
      if (held) oy = anchor === 'bottom' ? y + h * 0.5 : y; else oy = y;
      var box = anchor === 'bottom' ? [x - w / 2, oy - h, w, h] : [x - w / 2, oy - h / 2, w, h];
      if (held) { // never over the holder's face: keep the top of a held prop below the chin
        var hd2 = S.rigHead(holder), chin = hd2.cy + hd2.h * 0.47;
        if (box[1] < chin) { var dy = chin - box[1]; oy += dy; box[1] += dy; }
      }
      var item = { p: p, def: def, x: x, y: oy, s: s, held: held, holder: holder, box: box, isProp: true, id: p.id };
      scene.props.push(item); scene.byId[p.id] = item;
    });
    return scene;
  };

  S.targetBox = function (scene, id, cam) {
    var it = scene.byId[id]; if (!it) return null;
    var b;
    if (it.isChar) { var hd = it.head; b = [hd.cx - hd.w / 2, hd.top, hd.w, hd.h]; }
    else b = it.box;
    if (!cam) return { x: b[0], y: b[1], w: b[2], h: b[3] };
    var p1 = S.toScreen(cam, b[0], b[1]), p2 = S.toScreen(cam, b[0] + b[2], b[1] + b[3]);
    return { x: Math.min(p1[0], p2[0]), y: Math.min(p1[1], p2[1]), w: Math.abs(p2[0] - p1[0]), h: Math.abs(p2[1] - p1[1]) };
  };

  function charBox(it) {
    var R = it.R, hd = it.head, g = R.g;
    var halfW = hd.w / 2 + 4 * R.sc;
    var feet = R.wy;
    if (R.pose === 'lie') return [R.wx - 100 * R.sc * 0.55, feet - g.BW * R.sc * 1.2, 100 * R.sc * 1.1, g.BW * R.sc * 1.4];
    return [hd.cx - halfW, hd.top - 4 * R.sc, halfW * 2, feet - hd.top + 4 * R.sc];
  }

  function computeBase(sh) {
    var F = (sh.cam && sh.cam.frame) || 'medium';
    var fv = V.framing[F] || V.framing.medium;
    var scene = S.layoutScene(sh, sh.start, { base: true });
    var chars = scene.chars.filter(function (R) { return !R.silhouette; });
    var on = sh.cam && sh.cam.on;
    var b = { frame: F, ax: 0.47 * W, ay: fv.eyes_y * H, warnings: [] };
    function focus() {
      if (on && on !== 'all' && scene.byId[on] && scene.byId[on].isChar) return scene.byId[on];
      for (var i = 0; i < chars.length; i++) if (chars[i].ch.talk) return scene.byId[chars[i].ch.id];
      return chars.length ? scene.byId[chars[0].ch.id] : null;
    }
    var propTarget = on && scene.byId[on] && scene.byId[on].isProp ? scene.byId[on] : scene.props[0];
    if (F === 'insert' || (!chars.length && propTarget && F !== 'wide')) {
      if (!propTarget) { F = 'wide'; }
      else {
        var bx = propTarget.box;
        b.ppu = Math.min(0.78 * 0.83 * W / bx[2], 0.42 * H / bx[3]);
        b.cx = bx[0] + bx[2] / 2; b.cy = bx[1] + bx[3] / 2; b.ay = 0.38 * H; b.frame = 'insert';
        return b;
      }
    }
    if (!chars.length) {
      b.ppu = V.framing.wide.head * H / 42; b.cx = 0; b.cy = -79; b.ay = V.framing.wide.eyes_y * H; b.frame = F;
      return b;
    }
    b.hasChars = true;
    var fc = focus();
    if (F === 'ecu' || F === 'cu' || F === 'ots') {
      var hd = fc.head;
      b.ppu = fv.head * H / hd.h; b.cx = hd.cx; b.cy = hd.eyeY; b.on = fc.id;
      if (F === 'ots') {
        var over = scene.chars.filter(function (R) { return R.silhouette; })[0];
        b.overSide = over ? (over.wx <= fc.R.wx ? -1 : 1) : -1;
        b.ax = b.overSide < 0 ? 0.55 * W : 0.40 * W;
      }
      return b;
    }
    // medium and wide: fit the group and every prop
    var group = (on && on !== 'all' && scene.byId[on] && scene.byId[on].isChar) ? [fc] : chars.map(function (R) { return scene.byId[R.ch.id]; });
    var big = group.reduce(function (a, it) { return it.head.h > a.head.h ? it : a; }, group[0]);
    var ppu = fv.head * H / big.head.h;
    var x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
    function add(bx) { x0 = Math.min(x0, bx[0]); x1 = Math.max(x1, bx[0] + bx[2]); y0 = Math.min(y0, bx[1]); y1 = Math.max(y1, bx[1] + bx[3]); }
    group.forEach(function (it) { add(charBox(it)); });
    scene.props.forEach(function (it) { if (!it.held || group.some(function (g2) { return g2.R === it.holder; })) add(it.box); });
    var bw = x1 - x0, bh = y1 - y0;
    ppu = Math.min(ppu, 0.83 * W / (bw + 4), 0.80 * H / (bh + 8));
    b.ppu = ppu; b.cx = (x0 + x1) / 2; b.cy = big.head.eyeY; b.on = 'all';
    // keep the top of the group under the top 10% and the props inside the frame
    var top = b.ay + (y0 - b.cy) * ppu;
    if (top < 0.11 * H) b.ay += 0.11 * H - top;
    var bottomProps = -1e9; scene.props.forEach(function (it) { bottomProps = Math.max(bottomProps, it.box[1] + it.box[3]); });
    if (bottomProps > -1e8) { var pb = b.ay + (bottomProps - b.cy) * ppu; if (pb > 0.97 * H) b.ay -= pb - 0.97 * H; }
    return b;
  }

  function moveAt(sh, b, t) {
    var d = Math.max(0.1, sh.end - sh.start), k = S.clamp(t / d, 0, 1);
    var mv = (sh.cam && sh.cam.move) || 'drift';
    var r = { z: 1, pan: 0, dx: 0, dy: 0 };
    var sway = function () { r.dx = 5 * Math.sin(t * 0.9 + sh.index * 1.7); r.dy = 2 * Math.sin(t * 0.7 + sh.index); };
    var travel = Math.min(40, 0.30 * W / b.ppu);
    var push = b.frame === 'ecu' ? 0.05 : 0.12; // an ecu face already fills the safe width
    switch (mv) {
      case 'static': if (!b.hasChars) r.z = 1 + 0.012 * k; break; // keep a prop-only shot alive (no dead frames)
      case 'push': r.z = 1 + push * S.ease(k); break;
      case 'pull': r.z = 1 + push - push * S.ease(k); break;
      case 'pan_left': r.pan = travel / 2 - travel * k; break;
      case 'pan_right': r.pan = -travel / 2 + travel * k; break;
      case 'shake':
        r.z = 1 + 0.03 * k;
        if (t < 0.5) { var a = (1 - t / 0.5); a = a * a; r.dx = 30 * a * Math.sin(t * 62); r.dy = 20 * a * Math.cos(t * 49); }
        break;
      case 'snap': {
        var fr = t * S.FPS;
        r.z = fr < 5 ? 0.85 + 0.15 * S.easeOut(fr / 5) : 1 + 0.03 * k;
        break; }
      default: r.z = 1 + 0.03 * k; sway();
    }
    return r;
  }

  S.cameraBase = function (sh) { return baseCache[sh.index] || (baseCache[sh.index] = computeBase(sh)); };
  S.camera = function (sh, T) {
    var b = S.cameraBase(sh);
    var t = T - sh.start, m = moveAt(sh, b, t), m0 = moveAt(sh, b, 0);
    var tilt = (sh.cam && sh.cam.tilt) || 0;
    return { ppu: b.ppu * m.z, ppu0: b.ppu * m0.z, cx: b.cx + m.pan, cx0: b.cx + m0.pan, cy: b.cy, ax: b.ax, ay: b.ay,
      dx: m.dx, dy: m.dy, rot: tilt * PI / 180, frame: b.frame, base: b };
  };

  // ---- drawing the things of the world in order --------------------------------------------------------------------
  var DZ = { far: 0, mid: 1, near: 2 };
  S.drawThings = function (c, cam, scene, so) {
    var items = [];
    var sitters = scene.chars.filter(function (R) { return R.legs === 'sit'; });
    scene.chars.forEach(function (R) { if (!R.silhouette && !R.hide) items.push({ z: DZ[R.ch.depth] === undefined ? 1 : DZ[R.ch.depth], x: R.wx, R: R }); });
    scene.props.forEach(function (it) {
      if (it.held) return;
      var slot = it.p.slot || it.def.slot || 'floor', z = 1;
      if (slot === 'wall' || slot === 'sky') z = -1;
      if (it.def.furniture && sitters.some(function (R) { return Math.abs(R.wx - it.x) < it.box[2] / 2 + 10; })) z = 1.5;
      if (slot === 'table') z = 1.6;
      items.push({ z: z, x: it.x, P: it });
    });
    items.sort(function (a, b) { return a.z - b.z || a.x - b.x; });
    // contact shadows first
    items.forEach(function (i) {
      if (i.R && i.R.pose !== 'lie') { c.save(); c.translate(i.R.wx, i.R.wy + 0.5); S.contact(c, i.R.g.BW * 1.7 * i.R.sc); c.restore(); }
    });
    items.forEach(function (i) {
      if (i.R) { var info = S.drawCharacter(c, i.R); if (info) { info.head_share = +(info.head[3] / H).toFixed(3); S._faces.push(info); } }
      else drawProp(c, i.P, so);
    });
    // held props, then the holding hand over them
    scene.props.forEach(function (it) { if (it.held && !it.holder.hide && !it.holder.silhouette) { drawProp(c, it, so); S.drawHandOnly(c, it.holder, 'R'); } });
    // the over-the-shoulder shape
    var sil = scene.chars.filter(function (R) { return R.silhouette; })[0];
    if (sil) drawOverShoulder(c, cam, sil);
  };

  function drawProp(c, it, so) {
    var def = it.def;
    c.save(); c.translate(it.x, it.y); c.scale(it.s, it.s);
    var states = def.states || [];
    var o = { t: so.t, T: so.T, f: so.f, time: so.time, state: it.p.state || states[0] || null, text: it.p.text || '', held: it.held,
      scale: it.s, rand: S.rand, id: it.id };
    S._what = 'prop ' + it.id;
    def.draw(c, o);
    c.restore();
  }
  S.drawPropLights = function (c, scene, so) {
    scene.props.forEach(function (it) {
      if (!it.def.lights) return;
      c.save(); c.translate(it.x, it.y); c.scale(it.s, it.s);
      it.def.lights(c, { t: so.t, T: so.T, f: so.f, time: so.time, state: it.p.state || (it.def.states || [])[0] || null, held: it.held });
      c.restore();
    });
  };

  function drawOverShoulder(c, cam, R) {
    var b = cam.base, side = b.overSide || -1;
    var X = side < 0 ? 0.12 * W : 0.83 * W, Y = 0.95 * H;
    var R2 = S.rig(R.ch, R.sh, R.T, { base: true, forceFace: 'back' });
    R2.silhouette = true; R2.wx = 0; R2.wy = 0; R2.rot = 0; R2.lean = 0;
    var hc = S.rigToWorld(R2, R2.g.hc[0], R2.g.hc[1]);
    var u = 0.30 * H / (R2.g.hh * R2.sc);
    var rs = S._rs;
    c.save(); c.setTransform(rs * u, 0, 0, rs * u, rs * X, rs * Y); c.translate(-hc[0], -hc[1]);
    S.drawCharacter(c, R2);
    c.restore();
  }
})(window.Studio);
