// figure.js - the blocky toy-figure rig (three.js). Our own design: generously rounded cube head a little wider than
// the body, chunky block hair, tapered torso, two-part box arms and legs with rounded edges, faces drawn in code.
// Units are the studio's: 1 unit = 1/100 of an adult's height. three.js axes: x right, y UP, z toward the camera.
// A figure stands with its feet at y = 0 and faces +z. Poses are joint rotations (degrees) in POSES.
(function () {
  'use strict';
  var T = window.THREE, B = window.Blocky = window.Blocky || {};
  var D2R = Math.PI / 180;
  var INK = '#1E1A2B';

  // body measures per age group (units). hh/hw/hd: head height/width/depth; tw: torso width; aw: arm width.
  var AGE = {
    child: { leg: 19, torso: 22, hh: 32, hw: 33, hd: 30, tw: 25, aw: 9.5, shoe: 3 },
    teen:  { leg: 27, torso: 28, hh: 32, hw: 33.5, hd: 30, tw: 28.5, aw: 10.5, shoe: 3.5 },
    adult: { leg: 32, torso: 32, hh: 35, hw: 36, hd: 32, tw: 31, aw: 11.5, shoe: 3.8 },
    elder: { leg: 30, torso: 30, hh: 33, hw: 34, hd: 31, tw: 31, aw: 11, shoe: 3.8 }
  };
  B.AGE = AGE;

  // ---- geometry ------------------------------------------------------------------------------------------------
  // A rounded box. taper < 1 narrows the bottom. UVs are a planar projection on the front half (x/w, y/h) so that a
  // canvas drawn for the front wraps onto the rounded edges; the back half reads the canvas edge (keep borders plain).
  var geoCache = {};
  function rbox(w, h, d, r, seg, taper, taperZ) {
    seg = seg || 4; taper = taper || 1; taperZ = taperZ || 1;
    var key = [w, h, d, r, seg, taper, taperZ].map(function (v) { return (+v).toFixed(2); }).join(',');
    if (geoCache[key]) return geoCache[key];
    r = Math.max(0.05, Math.min(r, w / 2 - 0.02, h / 2 - 0.02, d / 2 - 0.02));
    var n = seg * 2 + 1;
    var g = new T.BoxGeometry(1, 1, 1, n, n, n);
    var pos = g.attributes.position, nor = g.attributes.normal, uv = g.attributes.uv;
    var hs = 0.5 / n, bx = w / 2 - r, by = h / 2 - r, bz = d / 2 - r, v = new T.Vector3(), q = new T.Vector3();
    for (var i = 0; i < pos.count; i++) {
      v.fromBufferAttribute(pos, i);
      var n0x = nor.getX(i), n0z = nor.getZ(i); // which wall of the box this vertex belongs to (walls do not share vertices)
      q.set(v.x - Math.sign(v.x) * hs, v.y - Math.sign(v.y) * hs, v.z - Math.sign(v.z) * hs).normalize();
      var x = bx * Math.sign(v.x) + q.x * r, y = by * Math.sign(v.y) + q.y * r, z = bz * Math.sign(v.z) + q.z * r;
      var fu = Math.min(0.998, Math.max(0.002, x / w + 0.5)), fv = Math.min(0.998, Math.max(0.002, y / h + 0.5));
      // The flat middle of each wall is ONE quad between the two middle vertex columns, so a wall must never mix
      // u = 0.002 and u = 0.998: that quad would sweep the whole front drawing across it (the see-through bug).
      if (n0z < -0.5) uv.setXY(i, 0.002, fv);                                        // back wall: one plain edge column
      else if (Math.abs(n0x) > 0.5) uv.setXY(i, q.z > -0.15 ? fu : (n0x > 0 ? 0.998 : 0.002), fv); // sides: own edge
      else uv.setXY(i, fu, fv);                                                      // front, top, bottom: planar
      if (taper !== 1) x *= 1 + (taper - 1) * (0.5 - y / h);
      if (taperZ !== 1) z *= 1 + (taperZ - 1) * (0.5 - y / h);
      pos.setXYZ(i, x, y, z); nor.setXYZ(i, q.x, q.y, q.z);
    }
    g.computeBoundingSphere(); g.computeBoundingBox();
    geoCache[key] = g; return g;
  }
  B.rbox = rbox;

  // ---- materials: slightly glossy plastic ---------------------------------------------------------------------------
  var matCache = {};
  function plastic(color, o) {
    o = o || {};
    var env = o.env === undefined ? 0.55 : o.env;
    var key = color + '|' + (o.rough || 0.42) + '|' + (o.flat ? 1 : 0) + '|' + env;
    if (matCache[key]) return matCache[key];
    var m = new T.MeshStandardMaterial({ color: new T.Color(color), roughness: o.rough || 0.42, metalness: 0, envMapIntensity: env, flatShading: !!o.flat });
    matCache[key] = m; return m;
  }
  B.plastic = plastic;
  function canvasMat(cv, o) {
    var t = new T.CanvasTexture(cv); t.encoding = T.sRGBEncoding; t.anisotropy = 8;
    t.minFilter = T.LinearMipmapLinearFilter; t.generateMipmaps = true;
    var m = new T.MeshStandardMaterial({ map: t, roughness: (o && o.rough) || 0.42, metalness: 0, envMapIntensity: 0.5 });
    m._own = true; return m;
  }
  function mesh(geo, m) { var x = new T.Mesh(geo, m); x.castShadow = true; x.receiveShadow = true; return x; }
  function part(parent, geo, m, x, y, z, rx, ry, rz) {
    var o = mesh(geo, m); o.position.set(x || 0, y || 0, z || 0);
    o.rotation.set((rx || 0) * D2R, (ry || 0) * D2R, (rz || 0) * D2R); parent.add(o); return o;
  }
  function pivot(parent, x, y, z) { var g = new T.Group(); g.position.set(x, y, z); parent.add(g); return g; }

  // ---- colour helpers ------------------------------------------------------------------------------------------------
  function mix(a, b, t) { var A = new T.Color(a), C = new T.Color(b); A.lerp(C, t); return '#' + A.getHexString(); }
  function lum(a) { var c = new T.Color(a); return 0.3 * c.r + 0.59 * c.g + 0.11 * c.b; }
  B.mix = mix;

  // ---- faces ---------------------------------------------------------------------------------------------------------
  // Expressions: eyes (open|wide|closed|squeeze|lid), lid amount and slant, pupil size, look, brows [slant deg, dy] for
  // screen-left and screen-right, mouth, blush, tears, sweat. Brow slant > 0 means the inner end is lower (cross).
  var EXPR = {
    neutral:     { eyes: 'lid', lid: 0.16, brows: [[0, 0.01], [0, 0.01]], mouth: 'line' },
    happy:       { eyes: 'open', brows: [[-10, -0.025], [-10, -0.025]], mouth: 'smile', blush: 0.55 },
    laugh:       { eyes: 'closed', brows: [[-12, -0.05], [-12, -0.05]], mouth: 'laugh', blush: 0.8, nod: -9 },
    sad:         { eyes: 'open', look: [0, 0.55], brows: [[-24, -0.01], [-24, -0.01]], mouth: 'frown', nod: 7 },
    cry:         { eyes: 'squeeze', brows: [[-26, -0.02], [-26, -0.02]], mouth: 'wail', tears: 1, nod: -4 },
    shock:       { eyes: 'wide', pupil: 0.32, eyeDy: -0.06, brows: [[-4, 0], [-4, 0]], arch: 1, mouth: 'shout', nod: -4 },
    scared:      { eyes: 'wide', small: 1, pupil: 0.3, look: [0.35, -0.1], eyeDy: -0.02, brows: [[-24, -0.045], [-24, -0.045]], mouth: 'wobble', sweat: 1, blue: 1 },
    angry:       { eyes: 'lid', lid: 0.34, slant: 0.22, brows: [[30, 0.03], [30, 0.03]], mouth: 'frown_small', nod: 4, flush: 0.25 },
    smug:        { eyes: 'lid', lid: 0.48, look: [0.55, 0], brows: [[2, 0.015], [-16, -0.05]], mouth: 'smirk', tilt: -6 },
    thinking:    { eyes: 'open', look: [0.6, -0.65], brows: [[2, 0.01], [-14, -0.06]], mouth: 'hmm', tilt: 8 },
    embarrassed: { eyes: 'open', look: [-0.6, 0.45], pupil: 0.9, brows: [[-20, -0.02], [-20, -0.02]], mouth: 'wavy', blush: 1.25, hatch: 1, sweat: 1, nod: 5 },
    determined:  { eyes: 'lid', lid: 0.2, slant: 0.12, brows: [[20, 0.02], [20, 0.02]], mouth: 'grin_teeth', glint: 1 },
    bored:       { eyes: 'lid', lid: 0.56, look: [0.3, 0.1], brows: [[0, 0.035], [0, 0.035]], mouth: 'flat_side', tilt: 5 }
  };
  var ALIAS = { laughing: 'laugh', crying: 'cry', shocked: 'shock', surprised: 'shock', smile: 'happy' };
  B.EXPR = EXPR;
  B.exprName = function (e) { return EXPR[e] ? e : (ALIAS[e] || 'neutral'); };

  var MOUTH = '#4E1424', TONGUE = '#F0707E', TEETH = '#FFFFFF', TEAR = '#69CFFA', TEAR_EDGE = '#2B86C9', BLUSH = '#FF6F86';

  function drawFace(cv, d, F) {
    var c = cv.getContext('2d'), W = cv.width, H = cv.height;
    var E = EXPR[B.exprName(F.expr)];
    var skin = F.skin;
    c.fillStyle = skin; c.fillRect(0, 0, W, H);
    c.fillStyle = mix(skin, INK, 0.2); c.fillRect(0, H * 0.992, W, H * 0.008); // the underside of the head (bottom face) a touch darker
    if (E.blue) { // cartoon fear: a blue-violet wash and three lines across the forehead only
      var bg = c.createLinearGradient(0, H * 0.08, 0, H * 0.42);
      bg.addColorStop(0, 'rgba(96,92,210,0.55)'); bg.addColorStop(1, 'rgba(96,92,210,0)');
      c.fillStyle = bg; c.fillRect(W * 0.18, 0, W * 0.64, H * 0.42);
      c.strokeStyle = 'rgba(70,64,180,0.75)'; c.lineCap = 'round'; c.lineWidth = W * 0.018;
      [0.4, 0.5, 0.6].forEach(function (u) { c.beginPath(); c.moveTo(W * u, H * 0.13); c.lineTo(W * u, H * 0.23); c.stroke(); });
    }
    if (E.flush) { // a warm flush across the upper face
      var gr = c.createLinearGradient(0, H * 0.15, 0, H * 0.55);
      gr.addColorStop(0, 'rgba(230,60,60,' + E.flush + ')'); gr.addColorStop(1, 'rgba(230,60,60,0)');
      c.fillStyle = gr; c.fillRect(W * 0.1, H * 0.1, W * 0.8, H * 0.5);
    }
    // all sizes in canvas widths (u) and placed by (u, v) where v is a fraction of the height
    function X(u) { return u * W; } function Y(v) { return v * H; } function L(u) { return u * W; }
    var lw = L(0.024);
    var ex = 0.2, ey = 0.52 + (F.eyeDy || 0) + (E.eyeDy || 0), my = 0.775 + (F.mouthDy || 0);
    var browCol = F.brow || INK;
    c.lineCap = 'round'; c.lineJoin = 'round';

    // blush first (under everything)
    var blush = E.blush || 0;
    if (F.mods && F.mods.indexOf('blush') >= 0) blush = Math.max(blush, 0.8);
    if (blush) {
      c.save(); c.globalAlpha = Math.min(1, 0.55 * blush); c.fillStyle = BLUSH;
      [-1, 1].forEach(function (s) { c.beginPath(); c.ellipse(X(0.5 + s * 0.29), Y(my - 0.115), L(0.08 + 0.01 * blush), L(0.048), 0, 0, 7); c.fill(); });
      c.restore();
      if (E.hatch) {
        c.strokeStyle = mix(BLUSH, INK, 0.35); c.lineWidth = L(0.011);
        [-1, 1].forEach(function (s) { for (var i = 0; i < 3; i++) { var x0 = X(0.5 + s * 0.29) + L(-0.04 + i * 0.035); c.beginPath(); c.moveTo(x0 + L(0.012), Y(my - 0.145)); c.lineTo(x0 - L(0.012), Y(my - 0.085)); c.stroke(); } });
      }
    }
    // eyes
    var look = E.look || [0, 0]; if (F.look) look = F.look;
    var pupil = E.pupil || 1;
    [-1, 1].forEach(function (s) {
      var cx = X(0.5 + s * ex), cy = Y(ey);
      var wide = E.eyes === 'wide';
      var rx = L(wide ? (E.small ? 0.125 : 0.145) : 0.1), ry = L(wide ? (E.small ? 0.145 : 0.14) : 0.128);
      if (E.eyes === 'closed') {
        c.strokeStyle = INK; c.lineWidth = L(0.045);
        c.beginPath(); c.arc(cx, cy + L(0.04), L(0.09), Math.PI * 1.08, Math.PI * 1.92); c.stroke();
        return;
      }
      if (E.eyes === 'squeeze') {
        c.strokeStyle = INK; c.lineWidth = L(0.045);
        c.beginPath(); c.moveTo(cx - s * L(0.07), cy - L(0.065)); c.lineTo(cx + s * L(0.065), cy); c.lineTo(cx - s * L(0.07), cy + L(0.065)); c.stroke();
        return;
      }
      // white, pupil, glints
      c.fillStyle = '#FFFFFF'; c.beginPath(); c.ellipse(cx, cy, rx, ry, 0, 0, 7); c.fill();
      c.save(); c.beginPath(); c.ellipse(cx, cy, rx, ry, 0, 0, 7); c.clip();
      var px = cx + look[0] * rx * 0.42, py = cy + look[1] * ry * 0.42;
      var prx = L(wide ? 0.11 : 0.068) * pupil, pry = L(wide ? 0.13 : 0.09) * pupil;
      if (wide) { px = cx + look[0] * rx * 0.5; py = cy + look[1] * ry * 0.5; }
      c.fillStyle = INK; c.beginPath(); c.ellipse(px, py, prx, pry, 0, 0, 7); c.fill();
      c.fillStyle = '#FFFFFF';
      var gs = pupil < 0.6 ? 0.45 : 1;
      c.beginPath(); c.arc(px - prx * 0.32, py - pry * 0.38, L(0.024) * gs * (E.glint ? 1.2 : 1), 0, 7); c.fill();
      c.beginPath(); c.arc(px + prx * 0.35, py + pry * 0.35, L(0.011) * gs, 0, 7); c.fill();
      c.restore();
      c.strokeStyle = INK; c.lineWidth = lw; c.beginPath(); c.ellipse(cx, cy, rx, ry, 0, 0, 7); c.stroke();
      if (E.eyes === 'lid') { // upper lid comes down; slant lowers the inner end (cross) for angry / determined
        var lid = E.lid || 0.4, sl = (E.slant || 0) * ry * 2;
        var yIn = cy - ry + lid * ry * 2 + sl * 0.5, yOut = cy - ry + lid * ry * 2 - sl * 0.5;
        var xin = cx - s * rx * 1.3, xout = cx + s * rx * 1.3; // inner side faces the nose (x toward 0.5)
        c.save(); c.beginPath(); c.ellipse(cx, cy, rx + lw, ry + lw, 0, 0, 7); c.clip();
        c.fillStyle = skin; c.beginPath(); c.moveTo(xin, cy - ry * 2); c.lineTo(xout, cy - ry * 2); c.lineTo(xout, yOut); c.lineTo(xin, yIn); c.closePath(); c.fill();
        c.restore();
        c.strokeStyle = INK; c.lineWidth = L(0.026);
        var t0 = 0.98;
        c.beginPath(); c.moveTo(xin + (xout - xin) * 0.13, yIn + (yOut - yIn) * 0.13); c.lineTo(xin + (xout - xin) * 0.87 * t0, yIn + (yOut - yIn) * 0.87 * t0); c.stroke();
      }
    });
    // brows: thick dark rounded bars (kept below the fringe line of every hair style, v > 0.19)
    c.strokeStyle = browCol; c.lineWidth = L(0.068);
    [-1, 1].forEach(function (s, i) {
      var b = E.brows[i], bx = X(0.5 + s * ex), by = Y(ey - 0.205 + b[1]);
      var half = L(0.085), dy = Math.tan(b[0] * D2R) * half;
      // inner end is at the side toward the nose: for s=-1 that is +x
      c.beginPath(); c.moveTo(bx + s * half, by - dy);
      if (E.arch) c.quadraticCurveTo(bx, by - L(0.06), bx - s * half, by + dy); else c.lineTo(bx - s * half, by + dy);
      c.stroke();
    });
    // mustache (accessory drawn on the face)
    if (F.mustache) {
      c.fillStyle = F.hairColor || INK;
      c.beginPath(); roundRect(c, X(0.36), Y(my - 0.085), L(0.28), L(0.07), L(0.03)); c.fill();
      my += 0.03;
    }
    // mouths
    function outlineFill(fill, path, tongue, teeth) {
      c.save(); c.beginPath(); path(); c.fillStyle = fill; c.fill(); c.clip();
      if (tongue) { c.fillStyle = TONGUE; c.beginPath(); c.ellipse(tongue[0], tongue[1], tongue[2], tongue[3], 0, 0, 7); c.fill(); }
      if (teeth) { c.fillStyle = TEETH; c.fillRect(teeth[0], teeth[1], teeth[2], teeth[3]); }
      c.restore();
      c.strokeStyle = INK; c.lineWidth = lw; c.beginPath(); path(); c.stroke();
    }
    var m = E.mouth, mx = X(0.5);
    c.strokeStyle = INK; c.lineWidth = L(0.042);
    if (m === 'line') { c.beginPath(); c.moveTo(X(0.44), Y(my)); c.lineTo(X(0.56), Y(my)); c.stroke(); }
    else if (m === 'flat_side') { c.beginPath(); c.moveTo(X(0.46), Y(my + 0.005)); c.lineTo(X(0.58), Y(my - 0.005)); c.stroke(); }
    else if (m === 'frown') { c.beginPath(); c.moveTo(X(0.42), Y(my + 0.035)); c.quadraticCurveTo(mx, Y(my - 0.06), X(0.58), Y(my + 0.035)); c.stroke(); }
    else if (m === 'frown_small') { c.lineWidth = L(0.036); c.beginPath(); c.moveTo(X(0.445), Y(my + 0.03)); c.quadraticCurveTo(mx, Y(my - 0.035), X(0.555), Y(my + 0.03)); c.stroke(); }
    else if (m === 'smirk') { c.beginPath(); c.moveTo(X(0.42), Y(my + 0.01)); c.quadraticCurveTo(X(0.53), Y(my + 0.04), X(0.6), Y(my - 0.045)); c.stroke(); c.lineWidth = L(0.02); c.beginPath(); c.moveTo(X(0.595), Y(my - 0.07)); c.lineTo(X(0.615), Y(my - 0.025)); c.stroke(); }
    else if (m === 'hmm') { c.beginPath(); c.moveTo(X(0.47), Y(my + 0.015)); c.lineTo(X(0.575), Y(my - 0.01)); c.stroke(); }
    else if (m === 'wavy') {
      c.lineWidth = L(0.03); c.beginPath();
      for (var i = 0; i <= 24; i++) { var u = 0.4 + 0.2 * i / 24; var yy = Y(my) + L(0.016) * Math.sin(i / 24 * Math.PI * 4); if (i) c.lineTo(X(u), yy); else c.moveTo(X(u), yy); }
      c.stroke();
    }
    else if (m === 'smile' || m === 'laugh') {
      var big = m === 'laugh', w2 = big ? 0.2 : 0.155, top = Y(my - (big ? 0.07 : 0.045)), bot = Y(my + (big ? 0.17 : 0.1));
      outlineFill(MOUTH, function () { c.moveTo(X(0.5 - w2), top); c.lineTo(X(0.5 + w2), top); c.bezierCurveTo(X(0.5 + w2), bot, X(0.5 - w2), bot, X(0.5 - w2), top); c.closePath(); },
        [mx, bot - L(0.005), L(w2 * 0.62), L(big ? 0.07 : 0.045)], [0, top, W, L(big ? 0.035 : 0.025)]);
    }
    else if (m === 'grin_teeth') {
      var t1 = Y(my - 0.04), b1 = Y(my + 0.075);
      outlineFill(TEETH, function () { c.moveTo(X(0.36), t1); c.lineTo(X(0.64), t1); c.bezierCurveTo(X(0.63), b1, X(0.37), b1, X(0.36), t1); c.closePath(); });
      c.lineWidth = L(0.014); c.beginPath(); c.moveTo(X(0.375), Y(my + 0.004)); c.lineTo(X(0.625), Y(my + 0.004)); c.stroke();
    }
    else if (m === 'shout') { // the loud one: a tall rounded D, about half the face wide and 30% of it tall
      var st = Y(0.615), sl = X(0.255), sr2 = X(0.745), rc = L(0.06), sb = st + rc + (Y(0.955) - st - rc) / 0.75;
      var shoutPath = function () { c.moveTo(sl + rc, st); c.lineTo(sr2 - rc, st); c.quadraticCurveTo(sr2, st, sr2, st + rc);
        c.bezierCurveTo(sr2, sb, sl, sb, sl, st + rc); c.quadraticCurveTo(sl, st, sl + rc, st); c.closePath(); };
      c.save(); c.beginPath(); shoutPath(); c.fillStyle = '#C8102E'; c.fill(); c.clip();
      c.fillStyle = '#7A0A1E'; c.fillRect(sl, st, sr2 - sl, (sb - st) * 0.22);
      c.restore();
      c.strokeStyle = INK; c.lineWidth = L(0.03); c.beginPath(); shoutPath(); c.stroke();
    }
    else if (m === 'wobble') { // small open scared mouth with a wobbly top edge
      var wt0 = Y(my - 0.02), wb0 = Y(my + 0.06), wl = X(0.41), wr = X(0.59);
      var wobPath = function () { c.moveTo(wl, wt0 + L(0.01));
        for (var q = 1; q <= 16; q++) { var uu = wl + (wr - wl) * q / 16; c.lineTo(uu, wt0 + L(0.012) * Math.sin(q / 16 * Math.PI * 4)); }
        c.quadraticCurveTo(wr, wb0, X(0.5), wb0); c.quadraticCurveTo(wl, wb0, wl, wt0 + L(0.01)); c.closePath(); };
      c.save(); c.beginPath(); wobPath(); c.fillStyle = MOUTH; c.fill(); c.restore();
      c.strokeStyle = INK; c.lineWidth = L(0.026); c.beginPath(); wobPath(); c.stroke();
    }
    else if (m === 'O') {
      var oy = Y(my + 0.03), orx = L(0.1), ory = L(0.135);
      outlineFill(MOUTH, function () { c.ellipse(mx, oy, orx, ory, 0, 0, 7); }, [mx, oy + ory * 0.85, orx * 0.75, ory * 0.45]);
    }
    else if (m === 'wail') {
      var wt = Y(my - 0.06), wb = Y(my + 0.13);
      outlineFill(MOUTH, function () { c.moveTo(X(0.33), wb); c.bezierCurveTo(X(0.35), wt - L(0.035), X(0.65), wt - L(0.035), X(0.67), wb); c.closePath(); },
        [mx, wb, L(0.1), L(0.05)]);
    }
    else if (m === 'grit') {
      var gx = X(0.33), gy = Y(my - 0.045), gw = L(0.34), gh = L(0.11);
      c.fillStyle = TEETH; c.beginPath(); roundRect(c, gx, gy, gw, gh, L(0.03)); c.fill();
      c.strokeStyle = INK; c.lineWidth = L(0.012); c.beginPath();
      for (var j = 0; j <= 8; j++) { var xx = gx + gw * j / 8, yy2 = gy + gh / 2 + (j % 2 ? -1 : 1) * gh * 0.16; if (j) c.lineTo(xx, yy2); else c.moveTo(xx, yy2); }
      for (var k = 1; k < 5; k++) { c.moveTo(gx + gw * k / 5, gy); c.lineTo(gx + gw * k / 5, gy + gh); }
      c.stroke();
      c.lineWidth = lw; c.beginPath(); roundRect(c, gx, gy, gw, gh, L(0.03)); c.stroke();
    }
    // tears and sweat
    var tears = E.tears || (F.mods && F.mods.indexOf('tears') >= 0 ? 1 : 0);
    if (tears) {
      [-1, 1].forEach(function (s) {
        var tx = X(0.5 + s * (ex + 0.01)), t0 = Y(ey + 0.04), t1 = Y(0.96);
        c.fillStyle = TEAR; c.strokeStyle = TEAR_EDGE; c.lineWidth = L(0.01);
        c.beginPath(); roundRect(c, tx - L(0.035), t0, L(0.07), t1 - t0, L(0.035)); c.fill(); c.stroke();
        c.fillStyle = 'rgba(255,255,255,0.8)'; c.beginPath(); roundRect(c, tx - L(0.018), t0 + L(0.03), L(0.016), (t1 - t0) * 0.6, L(0.008)); c.fill();
      });
    }
    var sweat = E.sweat || (F.mods && F.mods.indexOf('sweat') >= 0 ? 1 : 0);
    if (sweat) {
      var sx = X(0.8), sy = Y(0.3), sr = L(0.045);
      c.fillStyle = TEAR; c.strokeStyle = TEAR_EDGE; c.lineWidth = L(0.012);
      c.beginPath(); c.moveTo(sx, sy - sr * 2.2); c.quadraticCurveTo(sx + sr * 1.05, sy - sr * 0.5, sx + sr, sy); c.arc(sx, sy, sr, 0, Math.PI); c.quadraticCurveTo(sx - sr * 1.05, sy - sr * 0.5, sx, sy - sr * 2.2); c.fill(); c.stroke();
      c.fillStyle = 'rgba(255,255,255,0.85)'; c.beginPath(); c.ellipse(sx - sr * 0.35, sy - sr * 0.2, sr * 0.2, sr * 0.35, 0, 0, 7); c.fill();
    }
  }
  function roundRect(c, x, y, w, h, r) {
    r = Math.min(r, w / 2, h / 2);
    c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath();
  }
  B.drawFace = drawFace;

  // ---- torso front: the costume details -----------------------------------------------------------------------------
  function drawTorso(cv, o) {
    var c = cv.getContext('2d'), W = cv.width, H = cv.height, top = o.top, dk = mix(top, INK, 0.28), lt = mix(top, '#FFFFFF', 0.35);
    c.fillStyle = top; c.fillRect(0, 0, W, H);
    c.lineCap = 'round'; c.lineJoin = 'round';
    var k = o.costume;
    if (k === 'hoodie') {
      c.strokeStyle = lt; c.lineWidth = W * 0.03;
      [-1, 1].forEach(function (s) { c.beginPath(); c.moveTo(W / 2 + s * W * 0.08, H * 0.06); c.lineTo(W / 2 + s * W * 0.1, H * 0.36); c.stroke(); });
      c.fillStyle = mix(top, INK, 0.12); c.beginPath(); c.moveTo(W * 0.24, H * 0.92); c.lineTo(W * 0.3, H * 0.6); c.lineTo(W * 0.7, H * 0.6); c.lineTo(W * 0.76, H * 0.92); c.closePath(); c.fill();
      c.strokeStyle = dk; c.lineWidth = W * 0.015; c.stroke();
      c.fillStyle = dk; c.fillRect(0, H * 0.93, W, H * 0.07);
    } else if (k === 'coat') {
      c.fillStyle = dk; c.fillRect(W * 0.495, H * 0.2, W * 0.012, H * 0.8);
      c.fillStyle = mix(top, INK, 0.15);
      c.beginPath(); c.moveTo(W * 0.3, 0); c.lineTo(W * 0.5, H * 0.45); c.lineTo(W * 0.7, 0); c.closePath(); c.fill();
      c.fillStyle = o.under || '#F4EEDF'; c.beginPath(); c.moveTo(W * 0.38, 0); c.lineTo(W * 0.5, H * 0.3); c.lineTo(W * 0.62, 0); c.closePath(); c.fill();
      c.fillStyle = mix(top, INK, 0.45); [0.55, 0.78].forEach(function (y) { c.beginPath(); c.arc(W * 0.43, H * y, W * 0.028, 0, 7); c.fill(); c.beginPath(); c.arc(W * 0.57, H * y, W * 0.028, 0, 7); c.fill(); });
      c.fillStyle = dk; c.fillRect(W * 0.1, H * 0.68, W * 0.22, H * 0.025); c.fillRect(W * 0.68, H * 0.68, W * 0.22, H * 0.025);
    } else if (k === 'suit' || k === 'shirt') {
      c.fillStyle = '#F7F3EA'; c.beginPath(); c.moveTo(W * 0.34, 0); c.lineTo(W * 0.5, H * (k === 'suit' ? 0.5 : 0.18)); c.lineTo(W * 0.66, 0); c.closePath(); c.fill();
      if (k === 'suit') {
        c.fillStyle = o.accent || '#E05B4B'; c.beginPath(); c.moveTo(W * 0.46, H * 0.05); c.lineTo(W * 0.54, H * 0.05); c.lineTo(W * 0.56, H * 0.36); c.lineTo(W * 0.5, H * 0.46); c.lineTo(W * 0.44, H * 0.36); c.closePath(); c.fill();
        c.strokeStyle = dk; c.lineWidth = W * 0.02; c.beginPath(); c.moveTo(W * 0.3, 0); c.lineTo(W * 0.5, H * 0.56); c.lineTo(W * 0.7, 0); c.stroke();
      } else {
        c.fillStyle = lt; [[0.34, 0.66], [0.66, 0.34]].forEach(function (p) { c.beginPath(); c.moveTo(W * p[0], 0); c.lineTo(W * 0.5, H * 0.14); c.lineTo(W * (p[0] + (p[1] - p[0]) * 0.1), H * 0.2); c.closePath(); c.fill(); });
        c.fillStyle = dk; for (var i = 0; i < 4; i++) { c.beginPath(); c.arc(W * 0.5, H * (0.3 + i * 0.18), W * 0.022, 0, 7); c.fill(); }
      }
    } else if (k === 'sweater') {
      c.fillStyle = dk; c.fillRect(0, H * 0.9, W, H * 0.1);
      c.fillStyle = o.accent || lt; c.fillRect(0, H * 0.42, W, H * 0.09);
    } else { // tee
      c.fillStyle = o.accent || lt; c.beginPath(); c.arc(W / 2, H * 0.5, W * 0.13, 0, 7); c.fill();
      c.fillStyle = top; c.beginPath(); c.arc(W / 2, H * 0.5, W * 0.06, 0, 7); c.fill();
    }
    c.fillStyle = top; c.fillRect(0, 0, W, Math.max(2, H * 0.015)); // the top face samples this row: keep it plain
  }

  // ---- hair: chunky blocks --------------------------------------------------------------------------------------------
  // Built in head space: origin at the head centre, head hw x hh x hd.
  B.HAIR = ['short', 'spiky', 'side_part', 'long', 'wavy', 'bob', 'bun', 'ponytail', 'pigtails', 'afro', 'curly', 'bald', 'bald_ring'];
  // Every fringe stays at or above y = 0.64 b (head-space) across the brow zone, so the brows are never hidden.
  function buildHair(g, style, color, d) {
    var M = plastic(color, { rough: 0.78, env: 0.18 });
    var a = d.hw / 2, b = d.hh / 2, c = d.hd / 2, o = 1.7, rr = d.hw * 0.2, k = d.hw / 33, FR = b * 0.66;
    function box(w, h, dd, x, y, z, rx, ry, rz, r) { return part(g, rbox(w, h, dd, r === undefined ? Math.min(rr, 4) : r, 3), M, x, y, z, rx, ry, rz); }
    function wedge(w, h, dd, x, y, z, rx, ry, rz, r, taper, tz) { return part(g, rbox(w, h, dd, r === undefined ? 1.6 : r, 3, taper || 1.9, tz || 1), M, x, y, z, rx, ry, rz); }
    function lump(s, x, y, z, sy) { return box(s, s * (sy || 1), s, x, y, z, 0, 0, 0, s * 0.44); }
    function cap(y0, extra) { // a rounded cap hugging the top of the head; its front edge is the fringe line at y0
      var top = b + o + (extra || 0), h = top - y0;
      box(d.hw + 2 * o, h, d.hd + 2 * o, 0, y0 + h / 2, 0, 0, 0, 0, Math.min(rr + o, h / 2 - 0.1));
    }
    function backSides(bottom, frontZ, extraW) { // a shell over the back half and the sides, down to `bottom`
      var top = b * 0.86, dep = frontZ + c + o;
      box(d.hw + 2 * o + (extraW || 0), top - bottom, Math.max(4, dep * 0.98), 0, (top + bottom) / 2, (frontZ - c - o) / 2 + 0.01, 0, 0, 0, Math.min(rr + o, 5));
    }
    switch (style) {
      case 'bald': return;
      case 'bald_ring': // grey tufts above the ears and round the back
        [-1, 1].forEach(function (s) { [[0.15, 0.22], [-0.35, 0.16], [-0.85, 0.1]].forEach(function (p) { lump(8 * k, s * (a + 1.3), b * p[1], c * p[0], 1.1); }); });
        [-0.5, 0, 0.5].forEach(function (x) { lump(8.5 * k, x * a, b * 0.1, -c - 1.2, 1.05); });
        return;
      case 'short':
        cap(FR, 0.6); backSides(-b * 0.15, c * 0.15);
        wedge(d.hw * 0.42, 4.2, 5, -a * 0.3, FR - 0.4, c + o - 1.4, 0, 0, 8, 1.6, 1.3);
        return;
      case 'spiky': {
        cap(FR + 0.4, -0.6); backSides(-b * 0.3, c * 0.1);
        // jagged fringe: five thin rounded wedges pointing down, tucked against the forehead, tips above the brows
        [-0.72, -0.36, 0, 0.36, 0.72].forEach(function (x, i) {
          wedge(7.6 * k, (i % 2 ? 7 : 8.6) * k, 3.6, x * a, FR + 3.4, c + o - 1.6, 10, 0, 180 + x * 16, 1.2, 2.8, 1.6);
        });
        // sideburn wedges, outside the brow zone
        [-1, 1].forEach(function (s) { wedge(5.5 * k, 10 * k, d.hd * 0.5, s * (a + 0.9), b * 0.18, -c * 0.05, 0, 0, 180 - s * 10, 1.4, 1.8); });
        // eight chunky rounded pyramids standing up from the cap, fanned outwards: a clear jagged silhouette
        [[-0.78, 0.35, 42, 15], [-0.36, 0.5, 18, 19], [0.06, 0.42, -2, 20], [0.46, 0.38, -22, 18], [0.84, 0.2, -44, 14],
         [-0.5, -0.45, 26, 16], [0.0, -0.55, 0, 16], [0.5, -0.5, -26, 15]].forEach(function (p) {
          var h = p[3] * k;
          wedge(9.5 * k, h, 9.5 * k, p[0] * a * 0.92, b + o + h * 0.2 - 1, p[1] * c, p[1] * -34, 0, p[2], 1.6, 3.4, 3.4);
        });
        return; }
      case 'side_part':
        cap(FR, 1.2); backSides(-b * 0.12, c * 0.2);
        box(d.hw * 0.72, b * 0.3, 6.5, -a * 0.28, FR + b * 0.1, c + o - 1.6, 0, 0, -9, 2.4);
        box(d.hw * 0.6, 5.5, d.hd * 0.7, a * 0.18, b + o + 2.2, c * 0.18, -6, 0, 5, 2.6);
        return;
      case 'long':
      case 'wavy': {
        var wavy = style === 'wavy';
        cap(FR + 0.6, 1.2);
        // fringe: three chunky locks
        [[-0.6, -12, 1.0], [0.02, 4, 0.8], [0.6, 14, 1.0]].forEach(function (p) { box(d.hw * 0.4, b * 0.34, 6, p[0] * a, FR + b * 0.17 + (1 - p[2]) * 2, c + o - 2.4, 0, 0, p[1], 2.8); });
        var bot = -b - (wavy ? 13 : 11);
        if (!wavy) box(d.hw + 2 * o + 1, b + o - bot, d.hd * 0.5, 0, (b + o + bot) / 2, -c * 0.55, 0, 0, 0, 3);
        [-1, 1].forEach(function (s) {
          if (!wavy) { box(5, b * 0.6 - bot, d.hd * 0.82, s * (a + 1.3), (b * 0.6 + bot) / 2, -c * 0.1, 0, 0, 0, 2.2); return; }
          var segs = 4, top = b * 0.62, step = (top - bot) / segs;
          for (var i = 0; i < segs; i++) {
            var y = top - step * (i + 0.5), off = (i % 2 ? 1.6 : 0) + i * 0.9;
            box(6 + i * 0.8, step + 1.6, d.hd * (0.84 - i * 0.04), s * (a + 1.4 + off), y, -c * 0.12 - i * 0.6, 0, 0, s * (i % 2 ? -7 : 7), 2.6);
          }
        });
        if (wavy) {
          var segs2 = 4, top2 = b + o, step2 = (top2 - bot) / segs2;
          for (var j = 0; j < segs2; j++) box(d.hw + 2 * o + 2 + j * 2 + (j % 2 ? 2 : 0), step2 + 1.6, d.hd * 0.5, 0, top2 - step2 * (j + 0.5), -c * 0.55 - j * 0.6, 0, 0, 0, 3);
        }
        return; }
      case 'bob':
        cap(FR, 1.4);
        [-1, 1].forEach(function (s) { box(5.2, b * 1.25, d.hd * 0.86, s * (a + 1.5), b * 0.5 - b * 0.62, -c * 0.06, 0, 0, 0, 2.2); });
        box(d.hw + 2 * o + 2, b * 1.4, d.hd * 0.55, 0, b * 0.2, -c * 0.55, 0, 0, 0, 3);
        return;
      case 'bun': { // grey curls round the hairline and a small round bun on top
        cap(FR + 1.2, -0.4);
        var cs = 7.2 * k;
        [-0.7, -0.24, 0.24, 0.7].forEach(function (x, i) { lump(cs, x * a, FR + cs * 0.42 + (i % 2) * 0.7, c + o - 2.2); });
        [-1, 1].forEach(function (s) { [0.2, -0.35, -0.85].forEach(function (z, i) { lump(cs, s * (a + 0.8), b * (0.42 - i * 0.12), z * c); }); });
        [-0.6, 0, 0.6].forEach(function (x) { lump(cs * 1.05, x * a, b * 0.3, -c - 0.6); });
        lump(10 * k, 0, b + o + 3.6, -c * 0.15);
        return; }
      case 'ponytail':
        cap(FR, 0.8); backSides(-b * 0.05, c * 0.2);
        box(7, 4, 6, 0, b * 0.55, -c - o - 1, 0, 0, 0, 1.6);
        box(9, 22, 7.5, 0, b * 0.55 - 11, -c - o - 4, 14, 0, 0, 3);
        return;
      case 'pigtails':
        cap(FR, 0.6); backSides(-b * 0.05, c * 0.25);
        [-1, 1].forEach(function (s) { // bunches hanging down and outwards
          var t = new T.Group(); t.position.set(s * (a + 1.2), b * 0.55, -c * 0.25); t.rotation.z = -s * 142 * D2R; g.add(t);
          part(t, rbox(7.5, 4, 7.5, 1.7, 2), plastic('#FF5C8A'), 0, 1.2, 0);
          part(t, rbox(11.5, 15, 10.5, 4.6, 3), M, 0, 9.5, 0);
          part(t, rbox(9.5, 8, 9, 3.8, 3), M, -s * 1.2, 17.5, 0, 0, 0, -s * 18);
        });
        return;
      case 'afro': { // a rounded cloud of lumps
        var ls = 13 * k, cx0 = 0, cy0 = b * 0.5, cz0 = -2, Rx = a + 2.5, Ry = b * 0.72, Rz = c + 1.5;
        [[0, 90], [45, 0], [45, 60], [45, 120], [45, 180], [45, 240], [45, 300], [80, 30], [80, 90], [80, 150], [80, 210], [80, 270], [80, 330], [105, 120], [105, 180], [105, 240], [105, 300], [105, 60]].forEach(function (p) {
          var th = p[0] * D2R, ph = p[1] * D2R;
          var x = cx0 + Rx * Math.sin(th) * Math.cos(ph), y = cy0 + Ry * Math.cos(th), z = cz0 - Rz * Math.sin(th) * Math.sin(ph);
          if (z > c * 0.2 && y < FR + 2) return; // keep the forehead clear
          lump(ls, x, y, z);
        });
        [-0.55, 0, 0.55].forEach(function (x) { lump(ls * 0.82, x * a, FR + ls * 0.36, c - 1); });
        box(d.hw + 6, b * 1.2, d.hd + 2, 0, b * 0.45, -3, 0, 0, 0, 6);
        return; }
      case 'curly': {
        cap(FR, 0);
        var s2 = 8.5 * k, rr2 = 3.4;
        for (var ix = -1; ix <= 1; ix++) for (var iz = -1; iz <= 1; iz++) box(s2, s2, s2, ix * a * 0.66, b + o + 1.5 + ((ix + iz + 2) % 2) * 1.2, iz * c * 0.62, 0, 0, 0, rr2);
        [-0.72, -0.25, 0.25, 0.72].forEach(function (x, i) { box(s2 * 0.9, s2 * 0.9, s2 * 0.9, x * a, FR + s2 * 0.4 + (i % 2) * 1.2, c + 0.8, 0, 0, 0, rr2); });
        [-1, 1].forEach(function (s) { box(s2 * 0.85, s2 * 1.6, s2 * 1.6, s * (a + 1.6), b * 0.2, -c * 0.3, 0, 0, 0, rr2); });
        box(d.hw, s2 * 1.4, s2, 0, b * 0.15, -c - 1.6, 0, 0, 0, rr2);
        return; }
      default:
        cap(FR, 0.6); backSides(-b * 0.15, c * 0.15);
    }
  }

  // ---- accessories (3D) --------------------------------------------------------------------------------------------------
  function buildHeadAcc(g, acc, d, color) {
    var a = d.hw / 2, b = d.hh / 2, c = d.hd / 2;
    if (acc === 'glasses') {
      var Mg = plastic(color || '#2A2438', { rough: 0.3 });
      var fz = c + 0.9, ey = 0.0, fw = d.hw * 0.33, fh = d.hw * 0.3, t = 1.5;
      [-1, 1].forEach(function (s) {
        var ex = s * d.hw * 0.2;
        part(g, rbox(fw, t, t, 0.5, 2), Mg, ex, ey + fh / 2, fz); part(g, rbox(fw, t, t, 0.5, 2), Mg, ex, ey - fh / 2, fz);
        part(g, rbox(t, fh + t, t, 0.5, 2), Mg, ex - fw / 2, ey, fz); part(g, rbox(t, fh + t, t, 0.5, 2), Mg, ex + fw / 2, ey, fz);
        part(g, rbox(t, t, d.hd * 0.7, 0.5, 2), Mg, s * (a + 0.4), ey + fh / 2, c * 0.35);
      });
      part(g, rbox(d.hw * 0.08, t, t, 0.5, 2), Mg, 0, ey + fh * 0.2, fz);
    } else if (acc === 'cap') {
      var Mc = plastic(color || '#E0533F');
      part(g, rbox(d.hw + 4.6, 9, d.hd + 4.6, 4.5, 3), Mc, 0, b + 1.4, 0);
      part(g, rbox(d.hw * 0.8, 1.6, 13, 0.7, 2), Mc, 0, b * 0.74, c + 6.5, -8, 0, 0);
    } else if (acc === 'headphones') {
      var Mh = plastic(color || '#3B4A6B', { rough: 0.3 });
      [-1, 1].forEach(function (s) { part(g, rbox(5.5, 12, 11, 2.4, 3), Mh, s * (a + 2.6), 0, -c * 0.1); part(g, rbox(2.5, b + 6, 3, 1, 2), Mh, s * (a + 2.6), b * 0.55 + 3, -c * 0.1); });
      part(g, rbox(d.hw + 7.5, 3, 3.2, 1.3, 2), Mh, 0, b + 5.6, -c * 0.1);
    } else if (acc === 'bow') {
      var Mb = plastic(color || '#F06C9B');
      var bg = new T.Group(); bg.position.set(a * 0.55, b + 2.2, c * 0.2); bg.rotation.z = -15 * D2R; g.add(bg);
      part(bg, rbox(8, 7, 3.5, 1.8, 2), Mb, -4.5, 0, 0, 0, 0, 14); part(bg, rbox(8, 7, 3.5, 1.8, 2), Mb, 4.5, 0, 0, 0, 0, -14); part(bg, rbox(3.6, 4.5, 4.2, 1.2, 2), Mb, 0, 0, 0);
    } else if (acc === 'beanie') {
      var Mn = plastic(color || '#3D7DD8', { rough: 0.8 });
      part(g, rbox(d.hw + 4, b * 0.95, d.hd + 4, 6, 3), Mn, 0, b * 0.72, 0);
      part(g, rbox(d.hw + 5, 4.4, d.hd + 5, 2, 2), plastic(mix(color || '#3D7DD8', '#000000', 0.2), { rough: 0.8 }), 0, b * 0.3, 0);
    }
  }

  // ---- poses: joint rotations in degrees [x, y, z]. L = the figure's left (+x when facing the camera). -----------------
  // Shoulder x < 0 swings an arm forward; z > 0 raises the left arm sideways (z < 0 for the right). Elbow x < 0 bends
  // the forearm forward and up. Hip x < 0 swings a leg forward; knee x > 0 bends it back.
  var POSES = {
    stand:      { lSh: [2, 0, 7], rSh: [2, 0, -7], lEl: [-10, 0, 0], rEl: [-10, 0, 0] },
    walk:       { lHip: [-26, 0, 0], rHip: [22, 0, 0], lKn: [8, 0, 0], rKn: [32, 0, 0], lSh: [24, 0, 6], rSh: [-30, 0, -6], lEl: [-12, 0, 0], rEl: [-34, 0, 0], spine: [5, 0, 0], drop: 0.8 },
    sit:        { lHip: [-88, 0, 3], rHip: [-88, 0, -3], lKn: [88, 0, 0], rKn: [88, 0, 0], lSh: [-30, 0, 6], rSh: [-30, 0, -6], lEl: [-32, 0, 0], rEl: [-32, 0, 0], sit: 1 },
    arms_up:    { lSh: [-8, 0, 150], rSh: [-8, 0, -150], lEl: [0, 0, 14], rEl: [0, 0, -14], spine: [-4, 0, 0] },
    point:      { rSh: [-84, 0, -22], rEl: [-4, 0, 0], lSh: [0, 0, 30], lEl: [0, 0, -95], spine: [3, 0, 0], point: 'r' },
    hold:       { rSh: [-28, 0, -6], rEl: [-62, 0, 0], lSh: [2, 0, 7], lEl: [-10, 0, 0] },
    hold2:      { rSh: [-34, 0, 4], rEl: [-58, 0, 14], lSh: [-34, 0, -4], lEl: [-58, 0, -14] },
    hands_face: { lSh: [-82, 0, -6], rSh: [-82, 0, 6], lEl: [-98, 0, -30], rEl: [-98, 0, 30], spine: [-4, 0, 0] },
    think:      { rSh: [-62, 0, 8], rEl: [-100, 0, 30], lSh: [-36, 0, -12], lEl: [-80, 0, -42] },
    hands_hips: { lSh: [4, 0, 38], rSh: [4, 0, -38], lEl: [0, 0, -100], rEl: [0, 0, 100] },
    wave:       { lSh: [-6, 0, 140], lEl: [0, 0, 32], rSh: [2, 0, -7], rEl: [-10, 0, 0] },
    shrug:      { lSh: [0, 0, 26], rSh: [0, 0, -26], lEl: [-82, 0, 18], rEl: [-82, 0, -18] }
  };
  B.POSES = POSES;

  // ---- the figure ----------------------------------------------------------------------------------------------------------
  // cast: { id, age, skin, hair:{style,color}, outfit:{top,bottom,shoes,accent}, costume, acc }
  // o: { expr, pose, turn, tilt, nod, look, lean, mods, face (body yaw, deg) }
  B.makeFigure = function (cast, o) {
    o = o || {};
    var d = Object.assign({}, AGE[cast.age] || AGE.adult);
    var root = new T.Group(); root.name = cast.id;
    var J = {};
    var skin = cast.skin, top = cast.outfit.top, bottom = cast.outfit.bottom, shoes = cast.outfit.shoes;
    var Mskin = plastic(skin, { rough: 0.48 }), Mtop = plastic(top, { rough: 0.6 }), Mbot = plastic(bottom, { rough: 0.6 }), Mshoe = plastic(shoes, { rough: 0.38 });
    var td = d.tw * 0.52, hipW = d.tw * 0.86, lw = hipW / 2 - 0.35;
    var legLen = d.leg - d.shoe, th = legLen * 0.52, sh = legLen - th;
    var P = POSES[o.pose] || POSES.stand;
    var E = EXPR[B.exprName(o.expr)];
    function rot(obj, r) { if (r) obj.rotation.set(r[0] * D2R, r[1] * D2R, r[2] * D2R); }

    // legs
    [['l', 1], ['r', -1]].forEach(function (L) {
      var hp = pivot(root, L[1] * (hipW / 4 + 0.05), d.leg, 0); J[L[0] + 'Hip'] = hp;
      part(hp, rbox(lw, th + 1, lw * 1.04, Math.min(2.4, lw * 0.22), 3), Mbot, 0, -th / 2 + 0.5, 0);
      var kn = pivot(hp, 0, -th, 0); J[L[0] + 'Kn'] = kn;
      part(kn, rbox(lw * 0.98, sh + 0.6, lw, Math.min(2.2, lw * 0.2), 3), Mbot, 0, -sh / 2, 0);
      part(kn, rbox(lw + 0.8, d.shoe + 0.6, lw * 1.04 + 3.2, 1.5, 3), Mshoe, 0, -sh - d.shoe / 2 + 0.2, 1.6);
      rot(hp, P[L[0] + 'Hip']); rot(kn, P[L[0] + 'Kn']);
    });
    // body (leans at the hips)
    var body = pivot(root, 0, d.leg, 0); J.spine = body;
    var sp = P.spine ? P.spine.slice() : [0, 0, 0];
    if (o.lean) { sp[0] += o.lean[0] || 0; sp[2] += o.lean[1] || 0; }
    if (cast.age === 'elder') sp[0] += 4;
    rot(body, sp);
    part(body, rbox(hipW + 0.3, 5.5, td * 0.96, 2.2, 3), Mbot, 0, 2.6, 0);
    var chestH = d.torso - 5;
    var tcv = document.createElement('canvas'); tcv.width = 256; tcv.height = Math.round(256 * chestH / d.tw);
    drawTorso(tcv, { top: top, costume: cast.costume, accent: cast.outfit.accent, under: cast.outfit.under });
    var Mtorso = canvasMat(tcv, { rough: 0.6 });
    part(body, rbox(d.tw, chestH, td, 2.6, 3, 0.88), Mtorso, 0, 5 + chestH / 2, 0);
    if (cast.costume === 'coat') part(body, rbox(hipW + 1.6, 12, td + 1.4, 2.2, 3, 1.08), Mtop, 0, -2.5, 0);
    if (cast.costume === 'hoodie') part(body, rbox(d.tw * 0.62, 6, 6, 2.4, 3), plastic(mix(top, INK, 0.18), { rough: 0.6 }), 0, d.torso - 1.5, -td / 2 - 1.5, -18, 0, 0);
    if (cast.acc === 'scarf') {
      var Ms = plastic(cast.outfit.accent || '#E0533F', { rough: 0.8 });
      part(body, rbox(d.tw * 0.72, 5, td + 3, 2.2, 3), Ms, 0, d.torso - 0.6, 0);
      part(body, rbox(5, 13, 2.6, 1.2, 2), Ms, d.tw * 0.16, d.torso - 8, td / 2 + 1, 0, 0, 6);
    }
    if (cast.acc === 'tie') part(body, rbox(4.2, chestH * 0.62, 1.6, 0.8, 2, 1.25), plastic(cast.outfit.accent || '#D8443A', { rough: 0.4 }), 0, d.torso - chestH * 0.38, td / 2 + 0.6);
    if (cast.acc === 'backpack') {
      var Mp = plastic(cast.outfit.accent || '#E0533F', { rough: 0.5 });
      part(body, rbox(d.tw * 0.8, chestH * 0.9, 8, 3, 3), Mp, 0, 5 + chestH * 0.5, -td / 2 - 4);
      [-1, 1].forEach(function (s) { part(body, rbox(3, chestH * 0.9, 1.4, 0.6, 2), Mp, s * d.tw * 0.26, 5 + chestH * 0.5, td / 2 + 0.3); });
    }
    // arms
    var up = d.torso * 0.5, lo = d.torso * 0.36, hand = d.aw * 0.88;
    var shortSleeve = cast.costume === 'tee';
    [['l', 1], ['r', -1]].forEach(function (L) {
      var s = L[1];
      var shp = pivot(body, s * (d.tw / 2 + d.aw / 2 + 0.25), d.torso - d.aw * 0.5, 0); J[L[0] + 'Sh'] = shp;
      part(shp, rbox(d.aw, up, d.aw * 0.96, 2.4, 3), Mtop, 0, -up / 2 + d.aw * 0.5, 0);
      var el = pivot(shp, 0, -up + d.aw * 0.5, 0); J[L[0] + 'El'] = el;
      part(el, rbox(d.aw * 0.94, lo + 1, d.aw * 0.92, 2.2, 3), shortSleeve ? Mskin : Mtop, 0, -lo / 2 + 0.3, 0);
      if (!shortSleeve && cast.costume !== 'tee') part(el, rbox(d.aw * 1.02, 2.2, d.aw * 1.0, 0.9, 2), plastic(mix(top, INK, 0.18), { rough: 0.6 }), 0, -lo + 0.6, 0);
      var wr = pivot(el, 0, -lo, 0); J[L[0] + 'Wr'] = wr;
      part(wr, rbox(d.aw * 0.84, hand, d.aw * 0.84, 2.3, 3), Mskin, 0, -hand / 2 + 0.2, 0);
      if (P.point === L[0]) part(wr, rbox(2.6, 6.5, 2.6, 1.1, 2), Mskin, 0, -hand - 2.4, d.aw * 0.18);
      J[L[0] + 'Hand'] = pivot(wr, 0, -hand * 0.55, 0);
      rot(shp, P[L[0] + 'Sh']); rot(el, P[L[0] + 'El']); rot(wr, P[L[0] + 'Wr']);
    });
    // head
    var neck = pivot(body, 0, d.torso + 0.4, 0); J.neck = neck;
    // an opaque neck, sunk into the torso so nothing can show through, darker (it is in the head's shadow)
    part(neck, rbox(d.tw * 0.3, 6, td * 0.42, 1.2, 2), plastic(mix(skin, INK, 0.22), { rough: 0.6 }), 0, -1.2, -0.6);
    var collarCol = cast.costume === 'coat' ? (cast.outfit.under || '#F4EEDF') : cast.costume === 'suit' || cast.costume === 'shirt' ? '#F7F3EA' : mix(top, INK, 0.25);
    part(body, rbox(d.tw * 0.46, 2.2, td * 0.66, 1.0, 2), plastic(collarCol, { rough: 0.6 }), 0, d.torso + 0.3, -0.4);
    var hg = pivot(neck, 0, d.hh / 2 + 1, 0); J.head = hg;
    var fcv = document.createElement('canvas'); fcv.width = 512; fcv.height = Math.round(512 * d.hh / d.hw);
    var hairCol = cast.hair.color;
    var brow = cast.hair.style === 'bald' ? mix(skin, INK, 0.7) : mix(hairCol, INK, 0.72);
    drawFace(fcv, d, { skin: skin, expr: o.expr, look: o.look, mods: o.mods || [], brow: brow, mustache: cast.acc === 'mustache', hairColor: hairCol });
    var Mhead = canvasMat(fcv, { rough: 0.58 });
    var headMesh = part(hg, rbox(d.hw, d.hh, d.hd, d.hw * 0.21, 5), Mhead, 0, 0, 0);
    buildHair(hg, cast.hair.style, hairCol, d);
    buildHeadAcc(hg, cast.acc, d, cast.outfit.accent);
    var nod = (E.nod || 0) + (o.nod || 0), tilt = (E.tilt || 0) + (o.tilt || 0), turn = o.turn || 0;
    hg.rotation.set(nod * D2R, turn * D2R, -tilt * D2R, 'YXZ');
    if (P.sit) root.position.y = -th;
    if (P.drop) root.position.y = -P.drop;
    root.rotation.y = (o.face || 0) * D2R;
    var fig = { root: root, J: J, d: d, cast: cast, sitDrop: P.sit ? th : 0, headMesh: headMesh, seat: P.sit ? { top: d.leg - th - lw * 0.52, len: th, w: hipW } : null,
      height: d.leg + d.torso + 1 + d.hh, mats: [Mtorso, Mhead] };
    fig.dispose = function () { fig.mats.forEach(function (m) { m.map && m.map.dispose(); m.dispose(); }); };
    return fig;
  };

  // world positions of useful points (call after root is placed and matrices updated)
  B.headInfo = function (fig) {
    fig.root.updateMatrixWorld(true);
    var d = fig.d, hg = fig.J.head;
    var c = new T.Vector3(0, 0, 0).applyMatrix4(hg.matrixWorld);
    var eye = new T.Vector3(0, 0, d.hd / 2).applyMatrix4(hg.matrixWorld);
    var corners = [];
    [-1, 1].forEach(function (sx) { [-1, 1].forEach(function (sy) { [-1, 1].forEach(function (sz) {
      corners.push(new T.Vector3(sx * d.hw / 2, sy * d.hh / 2, sz * d.hd / 2).applyMatrix4(hg.matrixWorld)); }); }); });
    var feats = [];
    [[-0.3, 0.12], [0.3, 0.12], [-0.3, -0.36], [0.3, -0.36]].forEach(function (p) { feats.push(new T.Vector3(p[0] * d.hw, p[1] * d.hh, d.hd / 2).applyMatrix4(hg.matrixWorld)); });
    return { center: c, eye: eye, corners: corners, features: feats };
  };
  B.handWorld = function (fig, side) { fig.root.updateMatrixWorld(true); return new T.Vector3().setFromMatrixPosition(fig.J[(side || 'r') + 'Hand'].matrixWorld); };
})();
