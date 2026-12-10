/* Loose Change Island: the scene. Terrain, buildings, residents, couriers. Exposes window.World. */
(function () {
  'use strict';

  var TW = 64, TH = 32, N = 20, CEN = 9.5;
  var LVL = [6, 14, 30, 46];
  var PIER = { x: 14.6, y: 16.3, w: 1, d: 3.5, z: 7 };
  var PLAZA = { x: 9.5, y: 9.5 };
  var CAPE = { x: 18.4, y: 7.6, r: 1.5 };

  var STAFF = {
    /* since/before: the seat changed hands at that radio stamp; older messages keep the earlier name. movedTo: the seat where that earlier holder sits now. */
    ceo:   { name: 'Tully', role: 'CEO', place: 'Lighthouse', color: '#A8466B', x: 4.5, y: 4.5, home: [6.5, 6.3], top: 160, sign: [4.5, 4.5, 204], skin: '#C98F62', hair: '#D9A441', hat: 'captain', since: 1796936340000, before: 'Odessa', movedTo: 'advisor' },
    rec:   { name: 'Paige', role: 'Record keeper', place: 'Archive', color: '#5D7285', x: 7.2, y: 3.4, home: [7.7, 5.3], top: 62, sign: [7.2, 3.4, 76], skin: '#E0AC7E', hair: '#C2552D', hat: 'beret' },
    scout: { name: 'Fen', role: 'Research', place: 'Observatory', color: '#1F9E8F', x: 4, y: 10, home: [5.9, 10.5], top: 78, sign: [4, 10, 86], skin: '#C98F62', hair: '#1F1A17', hat: 'explorer' },
    news:  { name: 'Wren', role: 'Reporter', place: 'Gazette office', color: '#8A5BD6', x: 10, y: 4, home: [10.5, 5.9], top: 66, sign: [10, 4, 78], skin: '#F6D7B8', hair: '#7A3E1D', hat: 'fedora' },
    eng:   { name: 'Rivet', role: 'Engineer', place: 'Workshop', color: '#E08A1E', x: 5, y: 15, home: [7.0, 13.8], top: 70, sign: [5, 15, 76], skin: '#8D5B3A', hair: '#15110F', hat: 'hardhat' },
    mkt:   { name: 'Piper', role: 'Marketer', place: 'Radio studio', color: '#D9468A', x: 15, y: 5, home: [13.8, 7.0], top: 96, sign: [15, 5, 112], skin: '#F2C9A0', hair: '#F0C24B', hat: 'headset' },
    qa:    { name: 'Juno', role: 'Inspector', place: 'Test lab', color: '#4C63D9', x: 10, y: 15.5, home: [11.0, 13.7], top: 64, sign: [11.15, 16.65, 14, 1], skin: '#E0AC7E', hair: '#5A3A28', hat: 'glasses' },
    bank:  { name: 'Penny', role: 'Banker', place: 'Bank', color: '#2E9A5E', x: 15.5, y: 10, home: [13.3, 11.35], top: 74, sign: [16.95, 11.25, 14, 1], skin: '#F6D7B8', hair: '#B9B4AE', hat: 'visor' },
    shop:  { name: 'Moss', role: 'Shopkeeper', place: 'Market', color: '#9C6B3F', x: 14.6, y: 13.6, home: [13.2, 14.0], top: 58, sign: [15.65, 14.8, 14, 1], skin: '#C98F62', hair: '#2B1D14', hat: 'bandana' },
    idea:  { name: 'Clover', role: 'Ideator', place: 'Greenhouse', color: '#7BA714', x: 18.4, y: 7.6, home: [17.0, 8.6], top: 62, sign: [19.0, 8.2, 14, 1], skin: '#F2C9A0', hair: '#6B3F22', hat: 'sprout' },
    owner: { name: 'You', role: 'Shareholder', place: 'Dock', color: '#1D3F63', x: 15.1, y: 17.6, home: [15.1, 16.75], top: 40, sign: [14.5, 17.15, 30, 2], skin: '#EBC09A', hair: '#4A3426', hat: 'crown' },
    writer: { name: 'Marlow', role: 'Writer', place: 'Writer\u2019s cottage', color: '#2F7FA8', x: 2.2, y: 11.8, home: [3.35, 11.95], top: 44, sign: [1.75, 11.55, 44, 2], skin: '#F6D7B8', hair: '#2B1D14', hat: 'quill' },
    aud:   { name: 'Open seat', role: 'Audience editor', place: 'Reading cottage', color: '#8E97A3', x: 7.9, y: 16.6, home: [8.55, 15.45], top: 50, sign: [7.9, 16.6, 60], skin: '#C98F62', hair: '#D9A441', hat: 'beanie', since: 1796936340000, before: 'Tully', movedTo: 'ceo', vacant: true },
    teach: { name: 'Sage', role: 'Teacher', place: 'Schoolhouse', home_place: 'Sage\u2019s cottage', color: '#5E8C6A', x: 13.55, y: 6.1, home: [13.05, 7.3], work: [12.35, 7.75], top: 46, sign: [14.0, 6.55, 14, 1], skin: '#E0AC7E', hair: '#9A9590', hat: 'bun' },
    contractor: { name: 'Reel', role: 'Camera crew', place: 'Jetty', color: '#46505C', x: 17.7, y: 14.6, home: [16.45, 14.35], work: [18.55, 14.6], top: 30, sign: [20.3, 15.15, 6, 3], skin: '#8D5B3A', hair: '#15110F', hat: 'cap', offIsland: true },
    /* The former CEO, kept on as a second opinion. No powers: the CEO decides. */
    advisor: { name: 'Odessa', role: 'Advisor', place: 'Keeper\u2019s cottage', color: '#E2533A', x: 3.0, y: 5.52, home: [3.85, 6.05], top: 40, sign: [2.55, 5.1, 78, 2], skin: '#F2C9A0', hair: '#3B2A20', hat: 'none' }
  };
  /* Buildings that belong to the town rather than to one resident. Clicking one opens its panel. */
  var PLACES = {
    hall:   { name: 'Town hall', color: '#A0522D', x: 6.2, y: 8.4, top: 66, sign: [6.2, 8.4, 74], tab: 'hall' },
    school: { name: 'Schoolhouse', color: '#C0392B', x: 12.3, y: 6.5, top: 64, sign: [12.3, 6.5, 70], tab: 'town', part: 'school' },
    store:  { name: 'Town shop', color: '#C98A10', x: 6.9, y: 12.0, top: 44, sign: [6.9, 12.0, 52], tab: 'town', part: 'shop' }
  };
  var PIDS = Object.keys(PLACES);
  var JETTY = { x: 16.6, y: 14.3, w: 2.3, d: 0.6, z: 7 };
  /* Idle residents sometimes stroll to the front of the town shop or the schoolhouse, then go home. */
  var STROLL = [[[7.75, 12.95], [8.15, 12.55], [7.35, 13.15]], [[11.55, 7.85], [11.25, 7.3], [12.7, 8.1]]];
  var IDS = Object.keys(STAFF);
  var NEWCOMER = { writer: 1, aud: 1, teach: 1, contractor: 1, advisor: 1 };

  var canvas, g, overlay, mapEl, W = 0, H = 0, dpr = 1;
  var cam = { s: 1, ox: 0, oy: 0 }, zoom = 1, focus = [0, 243], fitS = 1;
  var night = false, themeDark = false, dark = 0, darkAt = -1e9, reduce = false, tAmb = 0, tNow = 0, lastTs = 0, lastDraw = 0;
  var terrain = null, terrainDirty = true;
  var selected = null, onSelect = null, onPlace = null, showRoutes = true, chatter = {};
  var grid = [], pathTiles = {}, deco = [];
  var chars = {}, signs = {}, bubbles = {};
  var couriers = [], bursts = [], rings = [], floaters = [], links = {}, routeCounts = {};
  var bankProgress = 0, mailCount = 0, productCount = 0, partyUntil = 0;
  var litPolys = [], lights = [];

  function rng(seed) { var a = seed | 0; return function () { a = a + 0x6D2B79F5 | 0; var t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  function lerp(a, b, k) { return a + (b - a) * k; }
  function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }
  function shade(hex, f) {
    var n = parseInt(hex.slice(1), 16), r = n >> 16, gg = (n >> 8) & 255, b = n & 255;
    if (f < 0) { r *= 1 + f; gg *= 1 + f; b *= 1 + f; } else { r += (255 - r) * f; gg += (255 - gg) * f; b += (255 - b) * f; }
    return 'rgb(' + (r | 0) + ',' + (gg | 0) + ',' + (b | 0) + ')';
  }

  /* ---------- terrain model ---------- */
  function coastR(a) { return 9.0 + 0.5 * Math.sin(a * 3 + 0.6) + 0.3 * Math.sin(a * 5 + 2.1) + 0.2 * Math.sin(a * 7 + 4.0); }
  function levelAt(x, y) {
    var dx = x - CEN, dy = y - CEN, d = Math.hypot(dx, dy), a = Math.atan2(dy, dx);
    var r = coastR(a), dc = Math.hypot(x - CAPE.x, y - CAPE.y);
    if (dc < 1.12) return 1;
    if (d > r) return dc < CAPE.r ? 0 : -1;
    var dh = Math.hypot(x - 4.5, y - 4.5);
    if (dh < 1.35) return 3;
    if (dh < 2.5) return 2;
    if (d > r - 1.3) return 0;
    return 1;
  }
  function tileLevel(i, j) { return (i < 0 || j < 0 || i >= N || j >= N) ? -1 : grid[i][j]; }
  function inPier(x, y) { return x >= PIER.x && x <= PIER.x + PIER.w && y >= PIER.y - 0.2 && y <= PIER.y + PIER.d; }
  function inJetty(x, y) { return x >= JETTY.x && x <= JETTY.x + JETTY.w + 0.1 && y >= JETTY.y - 0.05 && y <= JETTY.y + JETTY.d + 0.05; }
  function groundZ(x, y) {
    if (inPier(x, y)) return PIER.z;
    if (inJetty(x, y)) return JETTY.z;
    var L = tileLevel(Math.floor(x), Math.floor(y));
    return L < 0 ? 0 : LVL[L];
  }
  function markLine(x0, y0, x1, y1) {
    var n = Math.ceil(Math.hypot(x1 - x0, y1 - y0) * 4);
    for (var k = 0; k <= n; k++) {
      var x = lerp(x0, x1, k / n), y = lerp(y0, y1, k / n), i = Math.floor(x), j = Math.floor(y);
      if (tileLevel(i, j) >= 0) pathTiles[i + ',' + j] = 1;
    }
  }
  function buildModel() {
    var i, j;
    for (i = 0; i < N; i++) { grid[i] = []; for (j = 0; j < N; j++) grid[i][j] = levelAt(i + 0.5, j + 0.5); }
    IDS.forEach(function (id) {
      var s = STAFF[id];
      if (NEWCOMER[id]) return;
      if (id !== 'owner') markLine(s.x, s.y, s.home[0], s.home[1]);
      markLine(s.home[0], s.home[1], PLAZA.x, PLAZA.y);
    });
    // Newer homes get a short garden path only, so the older paths and trees stay where they were.
    markLine(STAFF.writer.x + 0.6, STAFF.writer.y, STAFF.writer.home[0], STAFF.writer.home[1]);
    markLine(STAFF.aud.x + 0.3, STAFF.aud.y - 0.5, STAFF.aud.home[0], STAFF.aud.home[1]);
    markLine(STAFF.teach.x - 0.3, STAFF.teach.y + 0.6, STAFF.teach.home[0], STAFF.teach.home[1]);
    markLine(PLACES.hall.x + 0.8, PLACES.hall.y + 0.2, PLAZA.x, PLAZA.y);
    markLine(PLACES.school.x - 0.2, PLACES.school.y + 0.8, PLAZA.x, PLAZA.y);
    markLine(PLACES.store.x + 0.6, PLACES.store.y + 0.2, PLAZA.x, PLAZA.y);
    markLine(15.1, 16.4, 13.0, 13.6);
    for (i = 0; i < N; i++) for (j = 0; j < N; j++) if (Math.hypot(i + 0.5 - PLAZA.x, j + 0.5 - PLAZA.y) < 1.75) pathTiles[i + ',' + j] = 1;

    var r = rng(20261210);
    for (i = 0; i < N; i++) for (j = 0; j < N; j++) {
      var L = grid[i][j]; if (L < 0 || pathTiles[i + ',' + j]) continue;
      var x = i + 0.25 + r() * 0.5, y = j + 0.25 + r() * 0.5, ok = true;
      IDS.forEach(function (id) { var s = STAFF[id]; if (NEWCOMER[id]) return; if (Math.hypot(x - s.x, y - s.y) < 1.9 || Math.hypot(x - s.home[0], y - s.home[1]) < 1.0) ok = false; });
      if (Math.hypot(x - PLAZA.x, y - PLAZA.y) < 2.4 || inPier(x, y)) ok = false;
      var roll = r();
      if (!ok) continue;
      if (L === 0) { if (roll < 0.16) deco.push({ t: 'palm', x: x, y: y, s: 0.8 + r() * 0.35, ph: r() * 6 }); else if (roll < 0.22) deco.push({ t: 'rock', x: x, y: y, s: 0.7 + r() * 0.5 }); }
      else if (L === 1) { if (roll < 0.2) deco.push({ t: 'tree', x: x, y: y, s: 0.8 + r() * 0.45, ph: r() * 6 }); else if (roll < 0.3) deco.push({ t: 'bush', x: x, y: y, s: 0.7 + r() * 0.5 }); }
      else if (roll < 0.12) deco.push({ t: 'rock', x: x, y: y, s: 0.8 + r() * 0.5 });
    }
    // Clear trees and rocks from the newer buildings and their front steps (filtered afterwards, so the rest of the island is unchanged).
    deco = deco.filter(function (d) {
      var near = false;
      Object.keys(NEWCOMER).forEach(function (id) { var s = STAFF[id], w = s.work || s.home; if (Math.hypot(d.x - s.x, d.y - s.y) < 1.25 || Math.hypot(d.x - s.home[0], d.y - s.home[1]) < 0.8 || Math.hypot(d.x - w[0], d.y - w[1]) < 0.7) near = true; });
      PIDS.forEach(function (id) { var q = PLACES[id]; if (Math.hypot(d.x - q.x, d.y - q.y) < 1.45) near = true; });
      STROLL.forEach(function (set) { set.forEach(function (q) { if (Math.hypot(d.x - q[0], d.y - q[1]) < 0.6) near = true; }); });
      return !near && !inJetty(d.x, d.y);
    });
    // Marked after the trees are placed, so that the rest of the island keeps every tree where it was.
    markLine(3.4, 5.9, STAFF.advisor.home[0], STAFF.advisor.home[1]);
  }

  /* ---------- projection ---------- */
  function P(x, y, z) { return [cam.ox + (x - y) * TW / 2 * cam.s, cam.oy + ((x + y) * TH / 2 - (z || 0)) * cam.s]; }
  function layout() {
    var r = mapEl.getBoundingClientRect();
    W = Math.max(200, r.width); H = Math.max(200, r.height); dpr = Math.min(2, window.devicePixelRatio || 1);
    canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr);
    fitS = clamp(Math.min(W / 1040, (H - 150) / 700), 0.28, 1.5);
    applyCam();
  }
  function applyCam() {
    cam.s = fitS * zoom;
    cam.ox = W / 2 - focus[0] * cam.s;
    cam.oy = 78 + (H - 150) / 2 - focus[1] * cam.s;
    terrainDirty = true;
    mapEl.dataset.tiny = cam.s < 0.62 ? 'true' : 'false';
    mapEl.dataset.zoomed = zoom > 1.01 ? 'true' : 'false';
    layoutSigns();
  }

  /* ---------- drawing primitives ---------- */
  function poly(c, pts, fill, stroke, lw) {
    c.beginPath(); c.moveTo(pts[0][0], pts[0][1]);
    for (var i = 1; i < pts.length; i++) c.lineTo(pts[i][0], pts[i][1]);
    c.closePath();
    if (fill) { c.fillStyle = fill; c.fill(); }
    if (stroke) { c.strokeStyle = stroke; c.lineWidth = lw || 1; c.stroke(); }
  }
  function box(c, x, y, w, d, z0, h, col) {
    var top = col.top || shade(col.c, 0.14), left = col.left || shade(col.c, -0.2), right = col.right || col.c;
    var A = P(x, y, z0 + h), B = P(x + w, y, z0 + h), C = P(x + w, y + d, z0 + h), D = P(x, y + d, z0 + h);
    var B0 = P(x + w, y, z0), C0 = P(x + w, y + d, z0), D0 = P(x, y + d, z0);
    poly(c, [D, C, C0, D0], left);
    poly(c, [C, B, B0, C0], right);
    poly(c, [A, B, C, D], top);
  }
  function faceL(x, y, w, d, z0, u0, u1, v0, v1) { return [P(x + u0, y + d, z0 + v1), P(x + u1, y + d, z0 + v1), P(x + u1, y + d, z0 + v0), P(x + u0, y + d, z0 + v0)]; }
  function faceR(x, y, w, d, z0, u0, u1, v0, v1) { return [P(x + w, y + d - u0, z0 + v1), P(x + w, y + d - u1, z0 + v1), P(x + w, y + d - u1, z0 + v0), P(x + w, y + d - u0, z0 + v0)]; }
  function win(c, pts, glass) { poly(c, pts, glass || '#9AD8EA'); if (night) litPolys.push(pts); }
  function gableX(c, x, y, w, d, z, rh, col, wall, over) {
    over = over == null ? 0.14 : over;
    var x0 = x - over, x1 = x + w + over, y0 = y - over, y1 = y + d + over, ym = y + d / 2;
    var R1 = P(x0, ym, z + rh), R2 = P(x1, ym, z + rh);
    poly(c, [P(x0, y0, z), P(x1, y0, z), R2, R1], shade(col, -0.3));
    poly(c, [P(x + w, y, z), P(x + w, y + d, z), P(x + w, ym, z + rh * 0.92)], wall);
    poly(c, [P(x0, y1, z), P(x1, y1, z), R2, R1], col);
    poly(c, [P(x1, y0, z), R2, P(x1, y1, z)], null, shade(col, -0.35), 2 * cam.s);
  }
  function gableY(c, x, y, w, d, z, rh, col, wall, over) {
    over = over == null ? 0.14 : over;
    var x0 = x - over, x1 = x + w + over, y0 = y - over, y1 = y + d + over, xm = x + w / 2;
    var R1 = P(xm, y0, z + rh), R2 = P(xm, y1, z + rh);
    poly(c, [P(x0, y0, z), P(x0, y1, z), R2, R1], shade(col, -0.3));
    poly(c, [P(x, y + d, z), P(x + w, y + d, z), P(xm, y + d, z + rh * 0.92)], wall);
    poly(c, [P(x1, y0, z), P(x1, y1, z), R2, R1], shade(col, -0.12));
    poly(c, [P(x0, y1, z), R2, P(x1, y1, z)], null, col, 2.5 * cam.s);
  }
  function pyramid(c, x, y, w, d, z, rh, col, over) {
    over = over == null ? 0.16 : over;
    var x0 = x - over, x1 = x + w + over, y0 = y - over, y1 = y + d + over, T = P(x + w / 2, y + d / 2, z + rh);
    poly(c, [P(x0, y1, z), P(x1, y1, z), T], col);
    poly(c, [P(x1, y1, z), P(x1, y0, z), T], shade(col, -0.18));
  }
  function frustum(c, cx, cy, z0, h, r0, r1, col, topCol) {
    var b = P(cx, cy, z0), t = P(cx, cy, z0 + h), k = Math.SQRT1_2 * cam.s;
    var rx0 = r0 * TW * k, ry0 = r0 * TH * k, rx1 = Math.max(0.1, r1 * TW * k), ry1 = Math.max(0.05, r1 * TH * k);
    var gr = c.createLinearGradient(b[0] - rx0, 0, b[0] + rx0, 0);
    gr.addColorStop(0, shade(col, -0.22)); gr.addColorStop(0.55, col); gr.addColorStop(1, shade(col, 0.12));
    c.beginPath();
    c.moveTo(b[0] - rx0, b[1]);
    c.ellipse(b[0], b[1], rx0, ry0, 0, Math.PI, 0, true);
    c.lineTo(t[0] + rx1, t[1]);
    c.ellipse(t[0], t[1], rx1, ry1, 0, 0, Math.PI, false);
    c.closePath(); c.fillStyle = gr; c.fill();
    if (topCol) { c.beginPath(); c.ellipse(t[0], t[1], rx1, ry1, 0, 0, Math.PI * 2); c.fillStyle = topCol; c.fill(); }
    return { top: t, rx: rx1, ry: ry1, base: b, rx0: rx0, ry0: ry0 };
  }
  function disc(c, x, y, r, fill) { c.beginPath(); c.arc(x, y, r, 0, Math.PI * 2); c.fillStyle = fill; c.fill(); }
  function line(c, a, b, col, lw) { c.beginPath(); c.moveTo(a[0], a[1]); c.lineTo(b[0], b[1]); c.strokeStyle = col; c.lineWidth = lw; c.lineCap = 'round'; c.stroke(); }

  /* ---------- terrain bitmap ---------- */
  function drawTerrain() {
    if (!terrain) terrain = document.createElement('canvas');
    terrain.width = canvas.width; terrain.height = canvas.height;
    var c = terrain.getContext('2d'); c.setTransform(dpr, 0, 0, dpr, 0, 0);
    var i, j, sum, r = rng(77);
    function shallows(pad, fill) { c.beginPath(); for (var a = 0; a < Math.PI * 2; a += 0.06) { var rr = coastR(a) + pad, q = P(CEN + rr * Math.cos(a), CEN + rr * Math.sin(a), 0); if (a === 0) c.moveTo(q[0], q[1]); else c.lineTo(q[0], q[1]); } c.closePath(); c.fillStyle = fill; c.fill(); }
    shallows(1.9, 'rgba(140,226,238,0.2)'); shallows(1.15, 'rgba(165,234,242,0.3)'); shallows(0.5, 'rgba(210,246,248,0.42)');
    [[1.9, 'rgba(140,226,238,0.2)'], [1.15, 'rgba(165,234,242,0.3)'], [0.5, 'rgba(210,246,248,0.42)']].forEach(function (sh) { c.beginPath(); for (var a = 0; a < Math.PI * 2; a += 0.12) { var q = P(CAPE.x + (CAPE.r + sh[0] * 0.8) * Math.cos(a), CAPE.y + (CAPE.r + sh[0] * 0.8) * Math.sin(a), 0); if (a === 0) c.moveTo(q[0], q[1]); else c.lineTo(q[0], q[1]); } c.closePath(); c.fillStyle = sh[1]; c.fill(); });
    for (sum = 0; sum < 2 * N - 1; sum++) for (i = Math.max(0, sum - N + 1); i <= Math.min(N - 1, sum); i++) {
      j = sum - i; var L = grid[i][j]; if (L < 0) { r(); r(); continue; }
      var z = LVL[L], alt = (i + j) & 1, isPath = pathTiles[i + ',' + j];
      var zl = Math.max(0, tileLevel(i, j + 1) < 0 ? 0 : LVL[tileLevel(i, j + 1)]);
      var zr = Math.max(0, tileLevel(i + 1, j) < 0 ? 0 : LVL[tileLevel(i + 1, j)]);
      var sideL = L === 0 ? '#D6B77C' : L === 1 ? '#A87B4F' : '#8C847D', sideR = L === 0 ? '#E4C890' : L === 1 ? '#BE8F60' : '#A69E97';
      if (zl < z) {
        poly(c, [P(i, j + 1, z), P(i + 1, j + 1, z), P(i + 1, j + 1, zl), P(i, j + 1, zl)], sideL);
        if (L > 0) poly(c, [P(i, j + 1, z), P(i + 1, j + 1, z), P(i + 1, j + 1, z - 4), P(i, j + 1, z - 4)], '#5FA550');
      }
      if (zr < z) {
        poly(c, [P(i + 1, j + 1, z), P(i + 1, j, z), P(i + 1, j, zr), P(i + 1, j + 1, zr)], sideR);
        if (L > 0) poly(c, [P(i + 1, j + 1, z), P(i + 1, j, z), P(i + 1, j, z - 4), P(i + 1, j + 1, z - 4)], '#6DB25C');
      }
      var top = L === 0 ? (alt ? '#F6E4B5' : '#F1DCA8') : L === 1 ? (alt ? '#8AD172' : '#81CA6A') : L === 2 ? (alt ? '#7BC567' : '#73BE60') : (alt ? '#6FBA5D' : '#68B357');
      if (isPath && L > 0) top = L === 1 ? (alt ? '#EBD7A6' : '#E5CE9A') : (alt ? '#D9CCB1' : '#D0C2A5');
      poly(c, [P(i, j, z), P(i + 1, j, z), P(i + 1, j + 1, z), P(i, j + 1, z)], top);
      var a = r(), b = r();
      if (!isPath && L >= 1 && a < 0.5) {
        var q = P(i + 0.25 + b * 0.5, j + 0.25 + a, z);
        if (a < 0.1) { disc(c, q[0], q[1], 1.8 * cam.s, a < 0.05 ? '#FFF4C2' : '#FFC1D6'); }
        else { c.strokeStyle = 'rgba(60,130,60,0.45)'; c.lineWidth = 1.3 * cam.s; c.beginPath(); c.moveTo(q[0] - 2 * cam.s, q[1]); c.lineTo(q[0] - 1 * cam.s, q[1] - 4 * cam.s); c.moveTo(q[0] + 1 * cam.s, q[1]); c.lineTo(q[0] + 2 * cam.s, q[1] - 3.5 * cam.s); c.stroke(); }
      } else if (L === 0 && a < 0.3) { var q2 = P(i + 0.2 + b * 0.6, j + 0.2 + a * 2, z); disc(c, q2[0], q2[1], 1.1 * cam.s, 'rgba(180,150,95,0.55)'); }
    }
    var pc = P(PLAZA.x, PLAZA.y, LVL[1]);
    c.beginPath(); c.ellipse(pc[0], pc[1], 1.55 * TW * Math.SQRT1_2 * cam.s, 1.55 * TH * Math.SQRT1_2 * cam.s, 0, 0, Math.PI * 2); c.strokeStyle = 'rgba(160,130,80,0.5)'; c.lineWidth = 2 * cam.s; c.setLineDash([5 * cam.s, 5 * cam.s]); c.stroke(); c.setLineDash([]);
    terrainDirty = false;
  }

  /* ---------- decorations ---------- */
  function drawDeco(c, d) {
    var z = groundZ(d.x, d.y), p = P(d.x, d.y, z), s = cam.s * d.s, sway = reduce ? 0 : Math.sin(tAmb * 1.3 + (d.ph || 0)) * 1.5 * s;
    c.fillStyle = 'rgba(20,50,40,0.16)'; c.beginPath(); c.ellipse(p[0], p[1], 11 * s, 4.5 * s, 0, 0, Math.PI * 2); c.fill();
    if (d.t === 'tree') {
      c.fillStyle = '#8A5A34'; c.fillRect(p[0] - 2.5 * s, p[1] - 14 * s, 5 * s, 14 * s);
      disc(c, p[0] - 7 * s + sway * 0.4, p[1] - 19 * s, 10 * s, '#3F9B4F');
      disc(c, p[0] + 7 * s + sway * 0.4, p[1] - 20 * s, 10 * s, '#4AA657');
      disc(c, p[0] + sway, p[1] - 29 * s, 12 * s, '#5BB862');
      disc(c, p[0] - 3 * s + sway, p[1] - 33 * s, 4 * s, 'rgba(255,255,255,0.18)');
    } else if (d.t === 'palm') {
      var tx = p[0] + 6 * s + sway, ty = p[1] - 36 * s;
      c.strokeStyle = '#9A6B3F'; c.lineWidth = 4.5 * s; c.lineCap = 'round'; c.beginPath(); c.moveTo(p[0], p[1]); c.quadraticCurveTo(p[0] - 5 * s, p[1] - 20 * s, tx, ty); c.stroke();
      c.strokeStyle = '#3F9B4F'; c.lineWidth = 5 * s;
      for (var k = 0; k < 6; k++) { var a = -Math.PI / 2 + (k - 2.5) * 0.62, ex = tx + Math.cos(a) * 20 * s, ey = ty + Math.sin(a) * 9 * s + 9 * s; c.strokeStyle = k % 2 ? '#3F9B4F' : '#56B45E'; c.beginPath(); c.moveTo(tx, ty); c.quadraticCurveTo(tx + Math.cos(a) * 14 * s, ty - 9 * s, ex, ey); c.stroke(); }
      disc(c, tx - 2 * s, ty + 3 * s, 2.6 * s, '#6B4526');
    } else if (d.t === 'bush') {
      disc(c, p[0] - 5 * s, p[1] - 5 * s, 6.5 * s, '#4AA657'); disc(c, p[0] + 4 * s, p[1] - 6 * s, 7.5 * s, '#58B560'); disc(c, p[0] + 1 * s, p[1] - 9 * s, 2 * s, '#FF9EBB');
    } else {
      c.fillStyle = '#A9A29A'; c.beginPath(); c.ellipse(p[0], p[1] - 4 * s, 8 * s, 6 * s, 0, 0, Math.PI * 2); c.fill();
      c.fillStyle = '#C4BDB5'; c.beginPath(); c.ellipse(p[0] - 2 * s, p[1] - 6 * s, 4.5 * s, 3 * s, 0, 0, Math.PI * 2); c.fill();
    }
  }

  /* ---------- buildings ---------- */
  function isWorking(id) { var c = chars[id]; return c && c.status === 'working'; }
  function smoke(c, x, y, z, active) {
    if (reduce) return;
    var n = active ? 5 : 2;
    for (var k = 0; k < n; k++) { var ph = (tAmb * (active ? 0.55 : 0.3) + k / n) % 1, p = P(x, y, z + ph * 46); disc(c, p[0] + Math.sin(ph * 6 + k) * 6 * cam.s, p[1], (3 + ph * 7) * cam.s, 'rgba(255,255,255,' + (0.6 * (1 - ph)).toFixed(3) + ')'); }
  }
  function cottage(c, x, y, w, d, z0, h, wall, roof, id) {
    box(c, x, y, w, d, z0, h, { c: wall });
    poly(c, faceL(x, y, w, d, z0, 0.12, 0.42, 0, 15), '#5B4630');
    var lit = isWorking(id) ? '#FFE7A0' : null;
    win(c, faceL(x, y, w, d, z0, 0.58, 0.92, 8, 17), lit); win(c, faceR(x, y, w, d, z0, 0.28, 0.68, 8, 17), lit);
    gableX(c, x, y, w, d, z0 + h, 14, roof, shade(wall, -0.06));
    box(c, x + w * 0.7, y + 0.15, 0.2, 0.2, z0 + h + 4, 12, { c: '#8C5A44' });
  }
  var BUILD = {
    ceo: function (c) {
      var z0 = LVL[3], k;
      box(c, 3.7, 3.7, 1.6, 1.6, z0, 9, { c: '#B9B2AA' });
      for (k = 0; k < 5; k++) frustum(c, 4.5, 4.5, z0 + 9 + k * 21, 21.5, lerp(0.52, 0.34, k / 5), lerp(0.52, 0.34, (k + 1) / 5), k % 2 ? '#FBF6EC' : '#E2533A');
      var d0 = P(4.5 + 0.36, 4.5 + 0.36, z0 + 9); c.fillStyle = '#4A3526'; c.beginPath(); c.ellipse(d0[0], d0[1] - 7 * cam.s, 5 * cam.s, 8 * cam.s, 0, 0, Math.PI * 2); c.fill();
      var w1 = P(4.5 + 0.2, 4.5 + 0.3, z0 + 62), w2 = P(4.5 + 0.3, 4.5 + 0.1, z0 + 92);
      win(c, [[w1[0] - 3 * cam.s, w1[1] - 6 * cam.s], [w1[0] + 3 * cam.s, w1[1] - 6 * cam.s], [w1[0] + 3 * cam.s, w1[1]], [w1[0] - 3 * cam.s, w1[1]]], '#35485A');
      win(c, [[w2[0] - 3 * cam.s, w2[1] - 6 * cam.s], [w2[0] + 3 * cam.s, w2[1] - 6 * cam.s], [w2[0] + 3 * cam.s, w2[1]], [w2[0] - 3 * cam.s, w2[1]]], '#35485A');
      frustum(c, 4.5, 4.5, z0 + 114, 4, 0.5, 0.5, '#3A4656', '#56657A');
      var lan = frustum(c, 4.5, 4.5, z0 + 118, 15, 0.27, 0.27, night ? '#FFE28A' : '#BFE9F5', night ? '#FFE9A8' : '#D7F3FA');
      if (night) lights.push([lan.top[0], lan.top[1] + 7 * cam.s, 46 * cam.s, 'rgba(255,226,138,0.9)']);
      frustum(c, 4.5, 4.5, z0 + 133, 13, 0.34, 0.02, '#C2412B');
      var tp = P(4.5, 4.5, z0 + 146), fl = reduce ? 0 : Math.sin(tAmb * 3) * 2 * cam.s;
      line(c, tp, [tp[0], tp[1] - 15 * cam.s], '#3A4656', 1.6 * cam.s);
      poly(c, [[tp[0], tp[1] - 15 * cam.s], [tp[0] + 13 * cam.s, tp[1] - 11 * cam.s + fl], [tp[0], tp[1] - 7 * cam.s]], '#F3B92B');
    },
    rec: function (c) {
      var x = 6.45, y = 2.65, w = 1.5, d = 1.5, z0 = LVL[1], h = 30, wall = '#EFE6D2', k, cols = ['#E2533A', '#F3B92B', '#1F9E8F', '#8A5BD6', '#D9468A', '#2E9A5E'];
      box(c, x, y, w, d, z0, h, { c: wall });
      poly(c, faceL(x, y, w, d, z0, 0.2, 0.6, 0, 19), '#5B4630');
      win(c, faceL(x, y, w, d, z0, 0.85, 1.3, 11, 23));
      poly(c, faceR(x, y, w, d, z0, 0.18, 1.32, 8, 25), '#4A3526');
      for (k = 0; k < 6; k++) poly(c, faceR(x, y, w, d, z0, 0.25 + k * 0.175, 0.39 + k * 0.175, 9.5, 23.5 - (k % 3) * 2.2), cols[k]);
      gableX(c, x, y, w, d, z0 + h, 17, '#5D7285', shade(wall, -0.06));
    },
    scout: function (c) {
      var z0 = LVL[1], f = frustum(c, 4, 10, z0, 30, 0.95, 0.95, '#F3EEE3', '#DDD6C8');
      var dr = P(4 + 0.95, 10, z0); c.fillStyle = '#5B4630'; c.beginPath(); c.ellipse(dr[0] - 3 * cam.s, dr[1] - 11 * cam.s, 6 * cam.s, 10 * cam.s, 0, 0, Math.PI * 2); c.fill();
      var wp = P(4, 10 + 0.95, z0 + 18); win(c, [[wp[0] - 5 * cam.s, wp[1] - 5 * cam.s], [wp[0] + 5 * cam.s, wp[1] - 5 * cam.s], [wp[0] + 5 * cam.s, wp[1] + 4 * cam.s], [wp[0] - 5 * cam.s, wp[1] + 4 * cam.s]]);
      var t = f.top, rx = f.rx, gr = c.createLinearGradient(t[0] - rx, 0, t[0] + rx, 0);
      gr.addColorStop(0, '#15776C'); gr.addColorStop(0.6, '#1F9E8F'); gr.addColorStop(1, '#46BBAC');
      c.beginPath(); c.ellipse(t[0], t[1], rx, rx * 0.86, 0, Math.PI, 0, false); c.ellipse(t[0], t[1], rx, f.ry, 0, 0, Math.PI, false); c.closePath(); c.fillStyle = gr; c.fill();
      c.beginPath(); c.moveTo(t[0] + 2 * cam.s, t[1] - rx * 0.86); c.quadraticCurveTo(t[0] + rx * 0.62, t[1] - rx * 0.7, t[0] + rx * 0.8, t[1] + f.ry * 0.5); c.lineTo(t[0] + rx * 0.52, t[1] + f.ry * 0.8); c.quadraticCurveTo(t[0] + rx * 0.36, t[1] - rx * 0.55, t[0] - 6 * cam.s, t[1] - rx * 0.85); c.closePath(); c.fillStyle = isWorking('scout') || night ? '#FFE28A' : '#0E4F48'; c.fill();
      if (night || isWorking('scout')) lights.push([t[0] + rx * 0.45, t[1] - rx * 0.4, 26 * cam.s, 'rgba(255,226,138,0.55)']);
      line(c, [t[0] + rx * 0.3, t[1] - rx * 0.45], [t[0] + rx * 0.95, t[1] - rx * 1.05], '#D7DDE3', 5 * cam.s);
      line(c, [t[0] + rx * 0.82, t[1] - rx * 0.93], [t[0] + rx * 0.98, t[1] - rx * 1.08], '#8E99A5', 7 * cam.s);
    },
    news: function (c) {
      var x = 9, y = 3.1, w = 2, d = 1.8, z0 = LVL[1], h = 32, wall = '#F4EFE6';
      box(c, x, y, w, d, z0, h, { c: wall });
      poly(c, faceL(x, y, w, d, z0, 0.82, 1.2, 0, 19), '#5B4630');
      win(c, faceL(x, y, w, d, z0, 0.18, 0.6, 11, 24)); win(c, faceL(x, y, w, d, z0, 1.4, 1.82, 11, 24));
      win(c, faceR(x, y, w, d, z0, 0.35, 0.8, 11, 24)); win(c, faceR(x, y, w, d, z0, 1.05, 1.5, 11, 24));
      gableX(c, x, y, w, d, z0 + h, 19, '#8A5BD6', shade(wall, -0.06));
      var sp = P(x + 1, y + d + 0.02, z0 + h + 4), s = cam.s;
      poly(c, [[sp[0] - 15 * s, sp[1] - 13 * s], [sp[0] + 15 * s, sp[1] + 2 * s], [sp[0] + 15 * s, sp[1] + 14 * s], [sp[0] - 15 * s, sp[1] - 1 * s]], '#FFFFFF', '#3A2F55', 1.5 * s);
      for (var k = 0; k < 3; k++) line(c, [sp[0] - 11 * s, sp[1] - 8 * s + k * 3.6 * s], [sp[0] + 11 * s, sp[1] + 3 * s + k * 3.6 * s], '#3A2F55', 1.3 * s);
      for (k = 0; k < 3; k++) box(c, 10.55, 5.05, 0.4, 0.3, z0 + k * 3, 3, { c: k === 2 ? '#FFFFFF' : '#E9E4DA' });
    },
    eng: function (c) {
      var x = 3.9, y = 14.1, w = 2.2, d = 1.8, z0 = LVL[1], h = 30, wall = '#E9B25A', k;
      box(c, x, y, w, d, z0, h, { c: wall });
      c.strokeStyle = 'rgba(120,80,20,0.22)'; c.lineWidth = 1 * cam.s;
      for (k = 1; k < 9; k++) { var a = P(x + k * w / 9, y + d, z0 + h), b = P(x + k * w / 9, y + d, z0); c.beginPath(); c.moveTo(a[0], a[1]); c.lineTo(b[0], b[1]); c.stroke(); }
      poly(c, faceR(x, y, w, d, z0, 0.3, 1.35, 0, 23), '#5B4630');
      for (k = 1; k < 5; k++) { var pa = P(x + w, y + d - 0.3, z0 + k * 4.6), pb = P(x + w, y + d - 1.35, z0 + k * 4.6); line(c, pa, pb, 'rgba(255,255,255,0.16)', 1 * cam.s); }
      win(c, faceL(x, y, w, d, z0, 1.35, 1.95, 12, 23));
      var ge = P(x + 0.62, y + d, z0 + 17), s = cam.s, rot = reduce ? 0 : tAmb * (isWorking('eng') ? 2.2 : 0.25);
      c.save(); c.translate(ge[0], ge[1]); c.rotate(rot); c.fillStyle = '#6B5A45';
      for (k = 0; k < 8; k++) { c.rotate(Math.PI / 4); c.fillRect(-2 * s, -10.5 * s, 4 * s, 5 * s); }
      c.beginPath(); c.arc(0, 0, 7.5 * s, 0, Math.PI * 2); c.fill(); c.beginPath(); c.arc(0, 0, 3 * s, 0, Math.PI * 2); c.fillStyle = wall; c.fill(); c.restore();
      gableX(c, x, y, w, d, z0 + h, 17, '#7A5230', shade(wall, -0.06));
      box(c, 4.25, 14.75, 0.36, 0.36, z0 + h + 8, 22, { c: '#8C5A44' });
      smoke(c, 4.43, 14.93, z0 + h + 32, isWorking('eng'));
    },
    mkt: function (c) {
      var x = 14.1, y = 4, w = 1.8, d = 2, z0 = LVL[1], h = 34, wall = '#F7DCE8', s = cam.s, k;
      box(c, x, y, w, d, z0, h, { c: wall });
      poly(c, faceL(x, y, w, d, z0, 0.2, 0.62, 0, 19), '#5B4630');
      win(c, faceL(x, y, w, d, z0, 0.85, 1.62, 10, 25));
      win(c, faceR(x, y, w, d, z0, 0.4, 1.6, 12, 25));
      var on = faceL(x, y, w, d, z0, 0.2, 0.62, 22, 27); poly(c, on, isWorking('mkt') ? '#FF4D3D' : '#B58A98');
      if (isWorking('mkt')) lights.push([(on[0][0] + on[2][0]) / 2, (on[0][1] + on[2][1]) / 2, 14 * s, 'rgba(255,90,70,0.7)']);
      box(c, x - 0.08, y - 0.08, w + 0.16, d + 0.16, z0 + h, 4, { c: '#D9468A' });
      var b = P(15, 5, z0 + h + 4), tp = [b[0], b[1] - 52 * s];
      line(c, [b[0] - 7 * s, b[1]], tp, '#5A6878', 2 * s); line(c, [b[0] + 7 * s, b[1]], tp, '#5A6878', 2 * s);
      for (k = 1; k < 4; k++) line(c, [b[0] - 7 * s * (1 - k / 4), b[1] - 13 * k * s], [b[0] + 7 * s * (1 - k / 4), b[1] - 13 * k * s], '#5A6878', 1.4 * s);
      disc(c, tp[0], tp[1], 3 * s, '#FF4D3D');
      if (!reduce) for (k = 0; k < 3; k++) {
        var ph = (tAmb * (isWorking('mkt') ? 0.9 : 0.35) + k / 3) % 1;
        c.strokeStyle = 'rgba(217,70,138,' + ((isWorking('mkt') ? 0.75 : 0.3) * (1 - ph)).toFixed(3) + ')'; c.lineWidth = 2 * s;
        c.beginPath(); c.arc(tp[0], tp[1], (6 + ph * 24) * s, -Math.PI * 0.42, Math.PI * 0.08); c.stroke();
        c.beginPath(); c.arc(tp[0], tp[1], (6 + ph * 24) * s, Math.PI * 0.92, Math.PI * 1.42); c.stroke();
      }
    },
    qa: function (c) {
      var x = 9.1, y = 14.6, w = 1.8, d = 1.8, z0 = LVL[1], h = 28, s = cam.s;
      box(c, x, y, w, d, z0, h, { c: '#EEF1FB' });
      poly(c, faceR(x, y, w, d, z0, 0.7, 1.12, 0, 18), '#3F4A77');
      win(c, faceR(x, y, w, d, z0, 0.15, 0.5, 10, 21)); win(c, faceR(x, y, w, d, z0, 1.3, 1.65, 10, 21));
      var q = P(x + 0.9, y + d, z0 + 15);
      c.beginPath(); c.ellipse(q[0], q[1], 9.5 * s, 9.5 * s, 0, 0, Math.PI * 2); c.fillStyle = '#FFFFFF'; c.fill(); c.strokeStyle = '#4C63D9'; c.lineWidth = 2.2 * s; c.stroke();
      c.beginPath(); c.moveTo(q[0] - 4.5 * s, q[1] - 0.5 * s); c.lineTo(q[0] - 1.2 * s, q[1] + 3 * s); c.lineTo(q[0] + 5 * s, q[1] - 2 * s); c.strokeStyle = '#1F8A50'; c.lineWidth = 2.6 * s; c.lineCap = 'round'; c.stroke();
      pyramid(c, x, y, w, d, z0 + h, 22, '#4C63D9');
    },
    bank: function (c) {
      var x = 14.3, y = 9, w = 2.4, d = 2, z0 = LVL[1], h = 34, wall = '#F2EEE2', s = cam.s, k;
      box(c, x - 0.15, y - 0.15, w + 0.3, d + 0.3, z0, 4, { c: '#D9D4C7' });
      box(c, x, y, w, d, z0 + 4, h, { c: wall, left: '#CFC8B6' });
      for (k = 0; k < 5; k++) poly(c, faceL(x, y, w, d, z0 + 4, 0.14 + k * 0.5, 0.36 + k * 0.5, 0, h - 2), '#FFFFFF');
      poly(c, faceL(x, y, w, d, z0 + 4, 1.02, 1.42, 0, 20), '#5B4630');
      var v = P(x + w, y + d / 2, z0 + 4 + 15);
      c.beginPath(); c.ellipse(v[0], v[1], 9 * s, 11 * s, 0, 0, Math.PI * 2); c.fillStyle = '#6F7B88'; c.fill(); c.strokeStyle = '#48525D'; c.lineWidth = 2 * s; c.stroke();
      line(c, [v[0] - 5 * s, v[1]], [v[0] + 5 * s, v[1]], '#D7DDE3', 1.6 * s); line(c, [v[0], v[1] - 6 * s], [v[0], v[1] + 6 * s], '#D7DDE3', 1.6 * s);
      gableY(c, x, y, w, d, z0 + 4 + h, 18, '#2E9A5E', '#FBF8F0');
      var e = P(x + w / 2, y + d, z0 + 4 + h + 6.5); disc(c, e[0], e[1], 6 * s, '#F3B92B'); disc(c, e[0], e[1], 3.6 * s, '#FFDD73');
      var n = Math.round(clamp(bankProgress, 0, 1) * 12), cx = 14.75, cy = 11.6;
      frustum(c, cx, cy, z0, 2, 0.34, 0.34, '#8C8478', '#A59D91');
      for (k = 0; k < n; k++) frustum(c, cx, cy, z0 + 2 + k * 3.2, 3, 0.25, 0.25, '#D99A12', '#FFD45C');
      if (n > 0 && night) lights.push([P(cx, cy, z0 + n * 3)[0], P(cx, cy, z0 + n * 3)[1], 16 * s, 'rgba(255,212,92,0.5)']);
    },
    idea: function (c) {
      var x = 17.8, y = 7.0, w = 1.2, d = 1.2, z0 = LVL[1], h = 24, s = cam.s, k, on = isWorking('idea'), q;
      box(c, x - 0.05, y - 0.05, w + 0.1, d + 0.1, z0, 6, { c: '#D9D2C2' });
      box(c, x, y, w, d, z0 + 6, h - 6, { c: '#BFE9E4', top: '#D8F4EF', left: '#9FD6D1', right: '#B6E3DE' });
      win(c, faceL(x, y, w, d, z0, 0.06, w - 0.06, 7, h - 1), '#A9DDD8');
      win(c, faceR(x, y, w, d, z0, 0.06, d - 0.06, 7, h - 1), '#BFE9E4');
      var pots = [[0.25, '#E2533A'], [0.6, '#F3B92B'], [0.95, '#8A5BD6']];
      for (k = 0; k < 3; k++) {
        q = P(x + w, y + d - pots[k][0], z0 + 9); disc(c, q[0], q[1] - 3 * s, 4.2 * s, '#5FAE4A'); disc(c, q[0] + 1.5 * s, q[1] - 6 * s, 1.8 * s, pots[k][1]);
        q = P(x + 0.82 + (k - 1) * 0.26, y + d, z0 + 9); if (k !== 0) { disc(c, q[0], q[1] - 3 * s, 3.8 * s, '#4E9A3E'); disc(c, q[0] - 1.2 * s, q[1] - 5.6 * s, 1.6 * s, pots[2 - k][1]); }
      }
      poly(c, faceL(x, y, w, d, z0, 0.12, 0.46, 0, 18), '#5E7F3A');
      for (k = 0; k <= 3; k++) {
        line(c, P(x + k * w / 3, y + d, z0 + 6), P(x + k * w / 3, y + d, z0 + h), '#FFFFFF', 1.5 * s);
        line(c, P(x + w, y + d - k * d / 3, z0 + 6), P(x + w, y + d - k * d / 3, z0 + h), '#FFFFFF', 1.5 * s);
      }
      line(c, P(x, y + d, z0 + h), P(x + w, y + d, z0 + h), '#FFFFFF', 1.8 * s); line(c, P(x + w, y + d, z0 + h), P(x + w, y, z0 + h), '#FFFFFF', 1.8 * s);
      gableX(c, x, y, w, d, z0 + h, 13, '#A6DCD6', '#CDEFEA', 0.06);
      for (k = 1; k < 3; k++) line(c, P(x + k * w / 3, y + d + 0.06, z0 + h), P(x + k * w / 3, y + d / 2, z0 + h + 13), '#FFFFFF', 1.3 * s);
      var b = P(x + w / 2, y + d / 2, z0 + h + 13), tp = [b[0], b[1] - 15 * s], by = tp[1] - 8 * s;
      line(c, b, tp, '#6B5A45', 2.2 * s);
      if ((on || night) && !reduce) { var pr = 1 + Math.sin(tAmb * 3.2) * 0.12; disc(c, tp[0], by, 15 * s * pr, 'rgba(255,221,110,' + (on ? 0.38 : 0.2) + ')'); }
      else if (on || night) disc(c, tp[0], by, 15 * s, 'rgba(255,221,110,0.3)');
      c.fillStyle = '#8C7A5A'; c.fillRect(tp[0] - 3.4 * s, tp[1] - 2.5 * s, 6.8 * s, 4.5 * s);
      disc(c, tp[0], by, 8.5 * s, on || night ? '#FFE27A' : '#F3EBCB');
      c.strokeStyle = on || night ? '#C98A10' : '#B9AD84'; c.lineWidth = 1.3 * s; c.lineCap = 'round'; c.beginPath(); c.moveTo(tp[0] - 3 * s, by + 3 * s); c.lineTo(tp[0] - 1.5 * s, by - 2 * s); c.lineTo(tp[0], by + 1.5 * s); c.lineTo(tp[0] + 1.5 * s, by - 2 * s); c.lineTo(tp[0] + 3 * s, by + 3 * s); c.stroke();
      if (on || night) lights.push([tp[0], by, 30 * s, 'rgba(255,221,110,0.8)']);
    },
    shop: function (c) {
      var x = 13.8, y = 13.1, w = 1.6, d = 1.0, z0 = LVL[1], s = cam.s, k;
      line(c, P(x, y, z0), P(x, y, z0 + 42), '#8A5A34', 3 * s); line(c, P(x + w, y, z0), P(x + w, y, z0 + 42), '#8A5A34', 3 * s);
      box(c, x, y + 0.45, w, 0.55, z0, 13, { c: '#C58B4E' });
      var cols = ['#E2533A', '#1F9E8F', '#F3B92B', '#8A5BD6'];
      for (k = 0; k < Math.min(4, productCount); k++) box(c, x + 0.15 + k * 0.36, y + 0.58, 0.26, 0.26, z0 + 13, 8, { c: cols[k] });
      line(c, P(x, y + d + 0.35, z0), P(x, y + d + 0.35, z0 + 30), '#8A5A34', 3 * s); line(c, P(x + w, y + d + 0.35, z0), P(x + w, y + d + 0.35, z0 + 30), '#8A5A34', 3 * s);
      for (k = 0; k < 6; k++) {
        var u0 = x - 0.1 + k * (w + 0.2) / 6, u1 = x - 0.1 + (k + 1) * (w + 0.2) / 6;
        poly(c, [P(u0, y - 0.1, z0 + 43), P(u1, y - 0.1, z0 + 43), P(u1, y + d + 0.45, z0 + 31), P(u0, y + d + 0.45, z0 + 31)], k % 2 ? '#FFF7EA' : '#E2533A');
        poly(c, [P(u0, y + d + 0.45, z0 + 31), P(u1, y + d + 0.45, z0 + 31), P(u1, y + d + 0.45, z0 + 25), P(u0, y + d + 0.45, z0 + 25)], k % 2 ? '#EFE3CF' : '#C2412B');
      }
    },
    owner: function (c) {
      var s = cam.s, k, wood = '#B98A56';
      for (k = 0; k < 3; k++) { box(c, PIER.x - 0.08, PIER.y + 0.6 + k * 1.3, 0.14, 0.14, 0, 12, { c: '#7A5230' }); }
      box(c, PIER.x, PIER.y - 0.2, PIER.w, PIER.d + 0.2, 3, 4, { c: wood });
      c.strokeStyle = 'rgba(90,60,30,0.35)'; c.lineWidth = 1 * s;
      for (k = 1; k < 9; k++) { var a = P(PIER.x, PIER.y + k * 0.4, 7), b = P(PIER.x + PIER.w, PIER.y + k * 0.4, 7); c.beginPath(); c.moveTo(a[0], a[1]); c.lineTo(b[0], b[1]); c.stroke(); }
      for (k = 0; k < 3; k++) { box(c, PIER.x + PIER.w - 0.06, PIER.y + 0.6 + k * 1.3, 0.14, 0.14, 0, 12, { c: '#7A5230' }); }
      var bob = reduce ? 0 : Math.sin(tAmb * 1.4) * 1.6 * s, bp = P(16.75, 18.9, 2), bx = bp[0], by = bp[1] + bob;
      c.save(); c.translate(bx, by); c.rotate(reduce ? 0 : Math.sin(tAmb * 1.1) * 0.04);
      poly(c, [[-26 * s, -4 * s], [26 * s, -4 * s], [18 * s, 8 * s], [-18 * s, 8 * s]], '#FFFDF7'); poly(c, [[-25 * s, -1 * s], [25 * s, -1 * s], [23 * s, 2 * s], [-23 * s, 2 * s]], '#1D3F63');
      line(c, [0, -4 * s], [0, -44 * s], '#7A5230', 2.2 * s);
      poly(c, [[2 * s, -42 * s], [22 * s, -10 * s], [2 * s, -10 * s]], '#FCE9C8'); poly(c, [[-2 * s, -36 * s], [-16 * s, -10 * s], [-2 * s, -10 * s]], '#F3B92B');
      c.restore();
      var m = P(PIER.x - 0.05, PIER.y + 0.05, 7); line(c, m, [m[0], m[1] - 20 * s], '#7A5230', 2.6 * s);
      c.fillStyle = '#1D3F63'; c.beginPath(); c.roundRect(m[0] - 9 * s, m[1] - 30 * s, 18 * s, 11 * s, 4 * s); c.fill();
      if (mailCount > 0) { line(c, [m[0] + 9 * s, m[1] - 22 * s], [m[0] + 9 * s, m[1] - 38 * s], '#C9382A', 2 * s); poly(c, [[m[0] + 9 * s, m[1] - 38 * s], [m[0] + 18 * s, m[1] - 35 * s], [m[0] + 9 * s, m[1] - 32 * s]], '#F0563B'); }
      else line(c, [m[0] + 9 * s, m[1] - 22 * s], [m[0] + 18 * s, m[1] - 22 * s], '#C9382A', 2 * s);
    },
    writer: function (c) {
      var x = 1.7, y = 11.35, w = 1.0, d = 0.9, z0 = groundZ(2.2, 11.8), k;
      cottage(c, x, y, w, d, z0, 22, '#F4EAD8', STAFF.writer.color, 'writer');
      var cols = ['#E2533A', '#F3B92B', '#2F7FA8'];
      for (k = 0; k < 3; k++) box(c, x + w + 0.12, y + d - 0.42, 0.26, 0.2, z0 + k * 2.2, 2.2, { c: cols[k] });
    },
    aud: function (c) {
      var x = 7.4, y = 16.15, w = 1.05, d = 0.95, z0 = LVL[1];
      cottage(c, x, y, w, d, z0, 21, '#F7E1E8', STAFF.aud.color, 'aud');
      var q = P(x + w + 0.28, y + 0.35, z0), s = cam.s;
      c.fillStyle = '#7A5230'; c.fillRect(q[0] - 1 * s, q[1] - 14 * s, 2 * s, 14 * s);
      disc(c, q[0], q[1] - 15 * s, 4.5 * s, isWorking('aud') || night ? '#FFE27A' : '#F3EBCB');
      if (isWorking('aud') || night) lights.push([q[0], q[1] - 15 * s, 18 * s, 'rgba(255,221,110,0.6)']);
    },
    teach: function (c) {
      var x = 13.12, y = 5.72, w = 0.88, d = 0.78, z0 = LVL[1], k, s = cam.s;
      cottage(c, x, y, w, d, z0, 20, '#EEF3E6', STAFF.teach.color, 'teach');
      for (k = 0; k < 2; k++) { var q = P(x + 0.25 + k * 0.4, y + d + 0.12, z0); c.fillStyle = '#B5652F'; c.fillRect(q[0] - 3 * s, q[1] - 5 * s, 6 * s, 5 * s); disc(c, q[0], q[1] - 7 * s, 4 * s, k === 1 ? '#7BA714' : '#5FAE4A'); }
    },
    advisor: function (c) {
      /* On the shoulder of the lighthouse hill, a step below the light. */
      var x = 2.55, y = 5.1, w = 0.9, d = 0.85, z0 = LVL[2];
      cottage(c, x, y, w, d, z0, 20, '#F1E7D6', STAFF.advisor.color, 'advisor');
      box(c, x + w + 0.1, y + 0.25, 0.16, 0.5, z0, 4, { c: '#9C6B3F' });
    },
    contractor: function (c) {
      var J = JETTY, s = cam.s, k, wood = '#B98A56';
      for (k = 0; k < 3; k++) { box(c, J.x + 0.5 + k * 0.8, J.y - 0.06, 0.12, 0.12, 0, 11, { c: '#7A5230' }); box(c, J.x + 0.5 + k * 0.8, J.y + J.d - 0.06, 0.12, 0.12, 0, 11, { c: '#7A5230' }); }
      box(c, J.x, J.y, J.w, J.d, 3, 4, { c: wood });
      c.strokeStyle = 'rgba(90,60,30,0.35)'; c.lineWidth = 1 * s;
      for (k = 1; k < 6; k++) { var a = P(J.x + k * J.w / 6, J.y, 7), b = P(J.x + k * J.w / 6, J.y + J.d, 7); c.beginPath(); c.moveTo(a[0], a[1]); c.lineTo(b[0], b[1]); c.stroke(); }
      // the camera boat, moored at the end of the jetty
      var bob = reduce ? 0 : Math.sin(tAmb * 1.25 + 1.3) * 1.4 * s, bp = P(J.x + J.w + 0.75, J.y + 0.95, 2);
      c.save(); c.translate(bp[0], bp[1] + bob); c.rotate(reduce ? 0 : Math.sin(tAmb * 1.05 + 0.4) * 0.035);
      poly(c, [[-22 * s, -5 * s], [22 * s, -5 * s], [15 * s, 7 * s], [-16 * s, 7 * s]], '#F4F1EA'); poly(c, [[-21 * s, -2 * s], [21 * s, -2 * s], [19 * s, 1.5 * s], [-20 * s, 1.5 * s]], STAFF.contractor.color);
      c.fillStyle = '#E9E4DA'; c.beginPath(); c.roundRect(-14 * s, -15 * s, 13 * s, 10 * s, 2 * s); c.fill(); c.fillStyle = '#9AD8EA'; c.fillRect(-12 * s, -13 * s, 9 * s, 4 * s);
      line(c, [8 * s, -5 * s], [5 * s, -17 * s], '#2B3442', 1.4 * s); line(c, [8 * s, -5 * s], [11 * s, -17 * s], '#2B3442', 1.4 * s);
      c.fillStyle = '#2B3442'; c.beginPath(); c.roundRect(3 * s, -23 * s, 10 * s, 7 * s, 1.5 * s); c.fill(); disc(c, 14 * s, -19.5 * s, 2.4 * s, '#56657A');
      if (isWorking('contractor')) disc(c, 5.5 * s, -21.5 * s, 1.3 * s, '#FF4D3D');
      c.restore();
    },
    hall: function (c) {
      var q = PLACES.hall, x = 5.5, y = 7.75, w = 1.45, d = 1.35, z0 = LVL[1], h = 28, s = cam.s, wall = '#F3EBDD', k;
      box(c, x - 0.12, y - 0.12, w + 0.24, d + 0.24, z0, 3, { c: '#D9D2C2' });
      box(c, x, y, w, d, z0 + 3, h, { c: wall, left: '#DDD3C0' });
      for (k = 0; k < 4; k++) poly(c, faceL(x, y, w, d, z0 + 3, 0.1 + k * 0.38, 0.26 + k * 0.38, 0, h - 2), '#FFFFFF');
      poly(c, faceL(x, y, w, d, z0 + 3, 0.6, 0.86, 0, 17), '#5B4630');
      win(c, faceR(x, y, w, d, z0 + 3, 0.25, 0.6, 10, 21)); win(c, faceR(x, y, w, d, z0 + 3, 0.78, 1.12, 10, 21));
      gableY(c, x, y, w, d, z0 + 3 + h, 16, q.color, '#FBF8F0');
      var cx = x + w / 2 - 0.2, cy = y + d / 2 - 0.2;
      box(c, cx, cy, 0.42, 0.42, z0 + 3 + h + 6, 16, { c: '#F3EBDD' });
      var cf = P(cx + 0.21, cy + 0.42, z0 + 3 + h + 15); disc(c, cf[0], cf[1], 4.6 * s, '#FFFFFF'); c.strokeStyle = '#3A2F2A'; c.lineWidth = 1 * s; c.beginPath(); c.arc(cf[0], cf[1], 4.6 * s, 0, Math.PI * 2); c.stroke();
      line(c, cf, [cf[0], cf[1] - 3 * s], '#3A2F2A', 1 * s); line(c, cf, [cf[0] + 2.4 * s, cf[1]], '#3A2F2A', 1 * s);
      pyramid(c, cx, cy, 0.42, 0.42, z0 + 3 + h + 22, 12, q.color, 0.06);
      var tp = P(cx + 0.21, cy + 0.21, z0 + 3 + h + 34), fl = reduce ? 0 : Math.sin(tAmb * 3 + 1) * 1.6 * s;
      line(c, tp, [tp[0], tp[1] - 13 * s], '#3A4656', 1.4 * s);
      poly(c, [[tp[0], tp[1] - 13 * s], [tp[0] + 11 * s, tp[1] - 10 * s + fl], [tp[0], tp[1] - 7 * s]], '#1F8A50');
    },
    school: function (c) {
      var q = PLACES.school, x = 11.7, y = 5.95, w = 1.3, d = 1.1, z0 = LVL[1], h = 26, s = cam.s, wall = '#C0392B', k;
      box(c, x, y, w, d, z0, h, { c: wall, left: '#A93226', right: '#C0392B', top: '#D35445' });
      poly(c, faceL(x, y, w, d, z0, 0.5, 0.8, 0, 17), '#FFFFFF'); poly(c, faceL(x, y, w, d, z0, 0.54, 0.76, 0, 15.5), '#5B4630');
      for (k = 0; k < 3; k++) { poly(c, faceR(x, y, w, d, z0, 0.12 + k * 0.34, 0.36 + k * 0.34, 9, 21), '#FFFFFF'); win(c, faceR(x, y, w, d, z0, 0.15 + k * 0.34, 0.33 + k * 0.34, 10, 20)); }
      win(c, faceL(x, y, w, d, z0, 0.12, 0.36, 10, 20)); win(c, faceL(x, y, w, d, z0, 0.96, 1.2, 10, 20));
      gableX(c, x, y, w, d, z0 + h, 15, '#4A4F57', '#F4EFE6');
      var bx = x + w / 2 - 0.17, by = y + d / 2 - 0.17;
      box(c, bx, by, 0.34, 0.34, z0 + h + 8, 13, { c: '#FFFFFF' });
      var bell = P(bx + 0.17, by + 0.34, z0 + h + 14), sw = reduce ? 0 : Math.sin(tAmb * 2) * 0.25;
      c.save(); c.translate(bell[0], bell[1] - 3 * s); c.rotate(sw); c.fillStyle = '#C98A10'; c.beginPath(); c.moveTo(-3.4 * s, 4 * s); c.quadraticCurveTo(-3 * s, -3 * s, 0, -3.4 * s); c.quadraticCurveTo(3 * s, -3 * s, 3.4 * s, 4 * s); c.closePath(); c.fill(); c.restore();
      pyramid(c, bx, by, 0.34, 0.34, z0 + h + 21, 11, '#4A4F57', 0.06);
      // a bench by the door (bought by the teacher)
      box(c, x - 0.05, y + d + 0.3, 0.6, 0.18, z0 + 4, 2, { c: '#9A6B3F' });
      box(c, x + 0.02, y + d + 0.33, 0.06, 0.1, z0, 4, { c: '#6B4526' }); box(c, x + 0.47, y + d + 0.33, 0.06, 0.1, z0, 4, { c: '#6B4526' });
    },
    store: function (c) {
      var q = PLACES.store, x = 6.45, y = 11.6, w = 1.0, d = 0.85, z0 = LVL[1], h = 22, s = cam.s, k;
      box(c, x, y, w, d, z0, h, { c: '#FFF4DC', left: '#F2E3C2' });
      win(c, faceL(x, y, w, d, z0, 0.1, 0.52, 7, 17)); poly(c, faceL(x, y, w, d, z0, 0.64, 0.9, 0, 15), '#5B4630');
      win(c, faceR(x, y, w, d, z0, 0.15, 0.7, 8, 17));
      for (k = 0; k < 5; k++) {
        var u0 = x - 0.06 + k * (w + 0.12) / 5, u1 = x - 0.06 + (k + 1) * (w + 0.12) / 5;
        poly(c, [P(u0, y + d, z0 + 20), P(u1, y + d, z0 + 20), P(u1, y + d + 0.32, z0 + 14), P(u0, y + d + 0.32, z0 + 14)], k % 2 ? '#FFFFFF' : '#1F9E8F');
      }
      box(c, x - 0.05, y - 0.05, w + 0.1, d + 0.1, z0 + h, 3, { c: q.color });
      var sp = P(x + w / 2, y + d / 2, z0 + h + 3); c.fillStyle = '#7A5230'; c.fillRect(sp[0] - 1 * s, sp[1] - 9 * s, 2 * s, 9 * s);
      c.save(); c.translate(sp[0], sp[1] - 16 * s); c.beginPath(); c.moveTo(0, 7 * s); c.lineTo(-8 * s, -2 * s); c.quadraticCurveTo(0, -11 * s, 8 * s, -2 * s); c.closePath(); c.fillStyle = '#FBD3C1'; c.fill(); c.strokeStyle = '#C2694B'; c.lineWidth = 1.2 * s; c.stroke();
      for (k = -2; k <= 2; k++) { c.beginPath(); c.moveTo(0, 7 * s); c.lineTo(k * 3.2 * s, -5 * s + Math.abs(k) * 1.2 * s); c.stroke(); }
      c.restore();
    },
    plaza: function (c) {
      var z0 = LVL[1], s = cam.s;
      frustum(c, PLAZA.x, PLAZA.y, z0, 7, 0.62, 0.62, '#D8D2C4', '#7FD6EA');
      frustum(c, PLAZA.x, PLAZA.y, z0 + 7, 13, 0.13, 0.1, '#C2BBAC', '#D8D2C4');
      if (!reduce) for (var k = 0; k < 6; k++) { var ph = (tAmb * 0.9 + k / 6) % 1, a = k * 1.05, r = ph * 0.42, zz = z0 + 20 + Math.sin(ph * Math.PI) * 13 - ph * 12, q = P(PLAZA.x + Math.cos(a) * r, PLAZA.y + Math.sin(a) * r, zz); disc(c, q[0], q[1], 1.8 * s, 'rgba(235,250,255,0.9)'); }
    }
  };

  /* ---------- residents ---------- */
  function drawChar(c, sx, sy, k, cfg, a) {
    a = a || {};
    var walk = a.walk ? Math.sin((a.t || 0) * 11) : 0, bob = a.walk ? Math.abs(walk) * 1.6 * k : Math.sin((a.t || 0) * 2 + (a.ph || 0)) * 0.6 * k;
    var dir = a.dir || 1, hy = sy - 31 * k - bob, by = sy - 22 * k - bob * 0.6;
    if (!a.noShadow) { c.fillStyle = 'rgba(15,35,45,0.2)'; c.beginPath(); c.ellipse(sx, sy + 1 * k, 9.5 * k, 3.6 * k, 0, 0, Math.PI * 2); c.fill(); }
    c.fillStyle = shade(cfg.color, -0.45);
    c.beginPath(); c.roundRect(sx - 6 * k, sy - 9 * k - Math.max(0, walk) * 2.5 * k, 4.6 * k, 9 * k, 2 * k); c.fill();
    c.beginPath(); c.roundRect(sx + 1.4 * k, sy - 9 * k - Math.max(0, -walk) * 2.5 * k, 4.6 * k, 9 * k, 2 * k); c.fill();
    c.fillStyle = cfg.color; c.beginPath(); c.roundRect(sx - 8 * k, by, 16 * k, 16 * k, 6.5 * k); c.fill();
    if (cfg.hat === 'bandana') { c.fillStyle = '#F4EFE6'; c.beginPath(); c.roundRect(sx - 5.5 * k, by + 4 * k, 11 * k, 11 * k, 3 * k); c.fill(); }
    if (cfg.hat === 'captain' || cfg.hat === 'crown') { c.fillStyle = '#F3B92B'; disc(c, sx, by + 6 * k, 1.6 * k, '#F3B92B'); disc(c, sx, by + 10.5 * k, 1.6 * k, '#F3B92B'); }
    var arm = a.talk ? Math.sin((a.t || 0) * 9) * 3 * k : 0;
    disc(c, sx - 9 * k, by + 7 * k + walk * 2 * k, 3.1 * k, cfg.skin); disc(c, sx + 9 * k, by + 7 * k - walk * 2 * k - (a.talk ? 5 * k + arm : 0), 3.1 * k, cfg.skin);
    if (cfg.hat === 'beret') { c.fillStyle = '#C2552D'; c.fillRect(sx + 6.5 * k, by + 2 * k, 7 * k, 8.5 * k); c.fillStyle = '#FFF7EA'; c.fillRect(sx + 7.5 * k, by + 3 * k, 5.2 * k, 6.5 * k); c.fillStyle = '#C2552D'; c.fillRect(sx + 9.8 * k, by + 2 * k, 0.8 * k, 8.5 * k); }
    if (cfg.hat === 'glasses') { c.fillStyle = '#FFFFFF'; c.fillRect(sx + 7 * k, by + 1 * k, 6 * k, 8 * k); c.fillStyle = '#4C63D9'; c.fillRect(sx + 8 * k, by + 3 * k, 4 * k, 1.2 * k); c.fillRect(sx + 8 * k, by + 5.4 * k, 4 * k, 1.2 * k); }
    disc(c, sx, hy, 10.5 * k, cfg.skin);
    c.fillStyle = cfg.hair; c.beginPath(); c.arc(sx, hy - 1 * k, 10.8 * k, Math.PI * 1.02, Math.PI * 1.98); c.quadraticCurveTo(sx + 4 * k * dir, hy - 5 * k, sx - 10.6 * k, hy - 1.6 * k); c.fill();
    var ex = dir * 1.4 * k, blink = ((a.t || 0) + (a.ph || 0)) % 4.2 < 0.12;
    c.fillStyle = '#1B2530';
    if (blink) { c.fillRect(sx - 5 * k + ex, hy + 0.6 * k, 3 * k, 1 * k); c.fillRect(sx + 2 * k + ex, hy + 0.6 * k, 3 * k, 1 * k); }
    else { disc(c, sx - 3.6 * k + ex, hy + 1 * k, 1.45 * k, '#1B2530'); disc(c, sx + 3.6 * k + ex, hy + 1 * k, 1.45 * k, '#1B2530'); }
    disc(c, sx - 6.4 * k + ex, hy + 4.2 * k, 1.9 * k, 'rgba(240,110,110,0.33)'); disc(c, sx + 6.4 * k + ex, hy + 4.2 * k, 1.9 * k, 'rgba(240,110,110,0.33)');
    if (a.talk && Math.sin((a.t || 0) * 14) > 0) { c.fillStyle = '#7A2E2A'; c.beginPath(); c.ellipse(sx + ex, hy + 5.4 * k, 2.2 * k, 1.9 * k, 0, 0, Math.PI * 2); c.fill(); }
    else { c.strokeStyle = '#7A2E2A'; c.lineWidth = 1.2 * k; c.lineCap = 'round'; c.beginPath(); c.arc(sx + ex, hy + 3.6 * k, 2.6 * k, Math.PI * 0.2, Math.PI * 0.8); c.stroke(); }
    var h = cfg.hat;
    if (h === 'captain') { c.fillStyle = '#FFFFFF'; c.beginPath(); c.ellipse(sx, hy - 9.5 * k, 10 * k, 4.6 * k, 0, 0, Math.PI * 2); c.fill(); c.fillStyle = '#1D3F63'; c.beginPath(); c.roundRect(sx - 8.5 * k, hy - 8.5 * k, 17 * k, 3.6 * k, 1.5 * k); c.fill(); disc(c, sx + ex, hy - 7 * k, 1.7 * k, '#F3B92B'); }
    else if (h === 'explorer') { c.fillStyle = '#C9A45C'; c.beginPath(); c.ellipse(sx, hy - 7 * k, 13.5 * k, 3.6 * k, 0, 0, Math.PI * 2); c.fill(); c.beginPath(); c.arc(sx, hy - 8 * k, 7.6 * k, Math.PI, 0); c.fill(); c.fillStyle = '#7A5230'; c.fillRect(sx - 7.6 * k, hy - 9.6 * k, 15.2 * k, 2 * k); }
    else if (h === 'hardhat') { c.fillStyle = '#FFD23F'; c.beginPath(); c.arc(sx, hy - 5.5 * k, 10.4 * k, Math.PI, 0); c.fill(); c.beginPath(); c.roundRect(sx - 12 * k + ex, hy - 6.6 * k, 24 * k, 3 * k, 1.5 * k); c.fill(); c.fillStyle = '#E0A800'; c.fillRect(sx - 1.4 * k, hy - 15.6 * k, 2.8 * k, 9 * k); }
    else if (h === 'headset') { c.strokeStyle = '#2B3442'; c.lineWidth = 2.2 * k; c.beginPath(); c.arc(sx, hy - 1 * k, 11.6 * k, Math.PI * 1.08, Math.PI * 1.92); c.stroke(); c.fillStyle = '#2B3442'; c.beginPath(); c.roundRect(sx - 13.5 * k, hy - 3 * k, 4.4 * k, 7.5 * k, 2 * k); c.fill(); c.beginPath(); c.roundRect(sx + 9.1 * k, hy - 3 * k, 4.4 * k, 7.5 * k, 2 * k); c.fill(); line(c, [sx + 11 * k * dir, hy + 4 * k], [sx + 6 * k * dir, hy + 7 * k], '#2B3442', 1.5 * k); }
    else if (h === 'glasses') { c.strokeStyle = '#2B3442'; c.lineWidth = 1.3 * k; c.beginPath(); c.arc(sx - 3.6 * k + ex, hy + 1 * k, 3.1 * k, 0, Math.PI * 2); c.stroke(); c.beginPath(); c.arc(sx + 3.6 * k + ex, hy + 1 * k, 3.1 * k, 0, Math.PI * 2); c.stroke(); disc(c, sx, hy - 11.5 * k, 4 * k, cfg.hair); }
    else if (h === 'visor') { c.fillStyle = 'rgba(46,154,94,0.92)'; c.beginPath(); c.ellipse(sx + ex * 2, hy - 3.6 * k, 12.4 * k, 3.4 * k, 0, 0, Math.PI); c.fill(); c.fillStyle = '#1F6E42'; c.fillRect(sx - 10.4 * k, hy - 5.6 * k, 20.8 * k, 2.2 * k); }
    else if (h === 'fedora') { c.fillStyle = '#4B3B6B'; c.beginPath(); c.ellipse(sx, hy - 7 * k, 13 * k, 3.4 * k, 0, 0, Math.PI * 2); c.fill(); c.beginPath(); c.roundRect(sx - 7.6 * k, hy - 15 * k, 15.2 * k, 8.6 * k, 3 * k); c.fill(); c.fillStyle = '#FFFFFF'; c.fillRect(sx + 2 * k, hy - 12.4 * k, 4.6 * k, 4.4 * k); }
    else if (h === 'bandana') { c.fillStyle = '#E2533A'; c.beginPath(); c.arc(sx, hy - 1.5 * k, 10.9 * k, Math.PI * 1.06, Math.PI * 1.94); c.closePath(); c.fill(); disc(c, sx - 10.5 * k, hy - 3 * k, 2.4 * k, '#E2533A'); }
    else if (h === 'beret') { c.fillStyle = '#5D7285'; c.beginPath(); c.ellipse(sx - 1.5 * k, hy - 8.4 * k, 11.6 * k, 5 * k, -0.18, 0, Math.PI * 2); c.fill(); c.fillRect(sx - 0.8 * k, hy - 15.2 * k, 1.7 * k, 3 * k); c.strokeStyle = '#2B3442'; c.lineWidth = 1.2 * k; c.beginPath(); c.arc(sx - 3.6 * k + ex, hy + 1 * k, 3 * k, 0, Math.PI * 2); c.stroke(); c.beginPath(); c.arc(sx + 3.6 * k + ex, hy + 1 * k, 3 * k, 0, Math.PI * 2); c.stroke(); }
    else if (h === 'sprout') { line(c, [sx, hy - 9.5 * k], [sx, hy - 15 * k], '#4E8A1E', 1.7 * k); c.fillStyle = '#8CCB3F'; c.beginPath(); c.ellipse(sx - 3.8 * k, hy - 16.4 * k, 4.4 * k, 2.3 * k, -0.5, 0, Math.PI * 2); c.fill(); c.fillStyle = '#6FB52C'; c.beginPath(); c.ellipse(sx + 3.8 * k, hy - 16.4 * k, 4.4 * k, 2.3 * k, 0.5, 0, Math.PI * 2); c.fill(); }
    else if (h === 'quill') { c.fillStyle = '#FFFFFF'; c.beginPath(); c.ellipse(sx + 10 * k, hy - 8 * k, 2.6 * k, 8 * k, 0.5, 0, Math.PI * 2); c.fill(); line(c, [sx + 6.5 * k, hy - 1 * k], [sx + 13.5 * k, hy - 15 * k], '#2F7FA8', 1.2 * k); }
    else if (h === 'beanie') { c.fillStyle = '#A8466B'; c.beginPath(); c.arc(sx, hy - 4 * k, 10.6 * k, Math.PI, 0); c.fill(); c.fillStyle = '#7E2F4E'; c.beginPath(); c.roundRect(sx - 11 * k, hy - 6 * k, 22 * k, 4 * k, 2 * k); c.fill(); disc(c, sx, hy - 15.5 * k, 3 * k, '#F7E1E8'); }
    else if (h === 'bun') { disc(c, sx, hy - 12 * k, 5 * k, cfg.hair); c.strokeStyle = '#2B3442'; c.lineWidth = 1.2 * k; c.beginPath(); c.arc(sx - 3.6 * k + ex, hy + 1 * k, 2.9 * k, 0, Math.PI * 2); c.stroke(); c.beginPath(); c.arc(sx + 3.6 * k + ex, hy + 1 * k, 2.9 * k, 0, Math.PI * 2); c.stroke(); }
    else if (h === 'cap') { c.fillStyle = '#46505C'; c.beginPath(); c.arc(sx, hy - 4 * k, 10.5 * k, Math.PI, 0); c.fill(); c.beginPath(); c.ellipse(sx - 9 * k * dir, hy - 4.5 * k, 6 * k, 2 * k, 0, 0, Math.PI * 2); c.fill(); disc(c, sx + 3 * k, hy - 10 * k, 1.8 * k, '#FF4D3D'); }
    else if (h === 'crown') { c.fillStyle = '#F3B92B'; c.beginPath(); c.moveTo(sx - 8 * k, hy - 8 * k); c.lineTo(sx - 8 * k, hy - 16 * k); c.lineTo(sx - 4 * k, hy - 12 * k); c.lineTo(sx, hy - 17.5 * k); c.lineTo(sx + 4 * k, hy - 12 * k); c.lineTo(sx + 8 * k, hy - 16 * k); c.lineTo(sx + 8 * k, hy - 8 * k); c.closePath(); c.fill(); disc(c, sx, hy - 10.4 * k, 1.5 * k, '#E2533A'); }
    return hy;
  }
  function charK() { return Math.max(0.74, cam.s) * 1.02; }
  function makeChars() {
    IDS.forEach(function (id, n) {
      var s = STAFF[id];
      chars[id] = { id: id, x: s.home[0], y: s.home[1], z: groundZ(s.home[0], s.home[1]), path: [], walked: 0, total: 0, done: null, dir: 1, ph: n * 1.7, hop: 0, hopV: 0, talkUntil: 0, react: null, idleAt: 3 + n * 1.3, status: 'idle', known: false, out: false, busy: 0 };
    });
  }
  function free(x, y) {
    if (tileLevel(Math.floor(x), Math.floor(y)) < 1) return false;
    for (var k = 0; k < IDS.length; k++) { var s = STAFF[IDS[k]]; if (Math.abs(x - s.x) < 1.35 && Math.abs(y - s.y) < 1.35) return false; }
    for (k = 0; k < PIDS.length; k++) { var q = PLACES[PIDS[k]]; if (Math.abs(x - q.x) < 1.0 && Math.abs(y - q.y) < 1.0) return false; }
    return Math.hypot(x - PLAZA.x, y - PLAZA.y) > 1.0;
  }
  function ring(p) { var dx = p[0] - PLAZA.x, dy = p[1] - PLAZA.y, d = Math.hypot(dx, dy) || 1; return [PLAZA.x + dx / d * 1.5, PLAZA.y + dy / d * 1.5]; }
  function route(a, b) {
    if (Math.hypot(a[0] - b[0], a[1] - b[1]) < 5.4) return [b];
    var r1 = ring(a), r2 = ring(b), out = [r1], mx = (r1[0] + r2[0]) / 2 - PLAZA.x, my = (r1[1] + r2[1]) / 2 - PLAZA.y, md = Math.hypot(mx, my);
    if (md < 0.95) { var nx = -(r2[1] - r1[1]), ny = r2[0] - r1[0], nd = Math.hypot(nx, ny) || 1; out.push([PLAZA.x + nx / nd * 1.5, PLAZA.y + ny / nd * 1.5]); }
    out.push(r2); out.push(b); return out;
  }
  /* Where a resident belongs right now: at work when the records say "working", otherwise at home. */
  function spotFor(id) { var s = STAFF[id], ch = chars[id]; return ch && ch.status === 'working' && s.work ? s.work : s.home; }
  function setPath(ch, pts) {
    var t = 0, x = ch.x, y = ch.y;
    pts.forEach(function (q) { t += Math.hypot(q[0] - x, q[1] - y); x = q[0]; y = q[1]; });
    ch.path = pts; ch.walked = 0; ch.total = t;
  }
  function rnd(ch) { var rr = Math.sin(tNow * 12.9898 + ch.ph * 78.233) * 43758.5453; return rr - Math.floor(rr); }
  function visitSpot(toId) {
    if (toId === 'owner') return [15.1, 15.9];
    if (toId === 'contractor') return [JETTY.x + 0.7, JETTY.y + 0.3];
    var h = chars[toId] && chars[toId].out ? [chars[toId].x, chars[toId].y] : spotFor(toId), dx = PLAZA.x - h[0], dy = PLAZA.y - h[1], d = Math.hypot(dx, dy) || 1;
    return [h[0] + dx / d * 0.85 + 0.25, h[1] + dy / d * 0.85 - 0.25];
  }
  function walkTo(id, toId) {
    var ch = chars[id]; if (!ch || !chars[toId] || id === 'owner') return Promise.resolve();
    var dest = visitSpot(toId); ch.out = false;
    if (reduce) { ch.x = dest[0]; ch.y = dest[1]; return Promise.resolve(); }
    return new Promise(function (res) { ch.busy++; setPath(ch, route([ch.x, ch.y], dest)); ch.done = function () { ch.busy--; res(); }; });
  }
  function goHome(id) {
    var ch = chars[id]; if (!ch) return;
    var h = spotFor(id); ch.out = false;
    if (reduce) { ch.x = h[0]; ch.y = h[1]; ch.path = []; return; }
    setPath(ch, route([ch.x, ch.y], h)); ch.done = null;
  }
  function setStatus(id, st) {
    var ch = chars[id]; if (!ch) return;
    st = st || 'idle';
    var changed = ch.status !== st || !ch.known;
    ch.status = st; ch.known = true;
    if (signs[id]) signs[id].dataset.status = st;
    if (!changed || id === 'owner' || ch.busy || tNow < partyUntil) return;
    // A change of status (or the first real status after loading) sends the resident to where they now belong.
    var h = spotFor(id);
    if (Math.hypot(ch.x - h[0], ch.y - h[1]) > 0.5) goHome(id);
    ch.idleAt = tNow + 4 + rnd(ch) * 5;
  }
  function updateChars(dt) {
    IDS.forEach(function (id) {
      var ch = chars[id];
      if (ch.path.length) {
        // Eased walk: slow at the start and the end of a trip, steady in between.
        var tgt = ch.path[0], dx = tgt[0] - ch.x, dy = tgt[1] - ch.y, d = Math.hypot(dx, dy), left = Math.max(0, ch.total - ch.walked);
        var step = 2.7 * dt * clamp(Math.min(ch.walked + 0.15, left + 0.05) / 0.75, 0.3, 1);
        if (d <= step) { ch.x = tgt[0]; ch.y = tgt[1]; ch.walked += d; ch.path.shift(); if (!ch.path.length && ch.done) { var f = ch.done; ch.done = null; f(); } }
        else { ch.x += dx / d * step; ch.y += dy / d * step; ch.walked += step; var sdx = dx - dy; if (Math.abs(sdx) > 0.05) ch.dir = sdx > 0 ? 1 : -1; }
      } else if (!reduce && !ch.busy && id !== 'owner' && tNow > ch.idleAt && tNow > ch.talkUntil && tNow > partyUntil) {
        var h = spotFor(id), far = Math.hypot(ch.x - h[0], ch.y - h[1]) > 1.6, rr = rnd(ch), nx, ny;
        if (ch.out) { goHome(id); ch.idleAt = tNow + 12 + rr * 10; return; }
        if (far) { goHome(id); }
        else if (ch.known && ch.status !== 'working' && rr < 0.4) {
          // Idle: a stroll to the front of the town shop or the schoolhouse, a pause there, then home again.
          var set = STROLL[(rr * 10 | 0) % 2], q = set[(ch.ph * 3 | 0) % set.length];
          setPath(ch, route([ch.x, ch.y], [q[0] + (rr - 0.2) * 0.5, q[1] + (0.2 - rr) * 0.4])); ch.done = null; ch.out = true;
        } else {
          var ang = rr * Math.PI * 2, rad = ch.status === 'working' ? 0.25 : 0.6;
          nx = h[0] + Math.cos(ang) * rad; ny = h[1] + Math.sin(ang) * rad;
          if (free(nx, ny)) setPath(ch, [[nx, ny]]);
        }
        ch.idleAt = tNow + (ch.out ? 9 : 4) + ((ch.ph * 3.3 + tNow) % 7);
      }
      var gz = groundZ(ch.x, ch.y); ch.z += (gz - ch.z) * Math.min(1, dt * 12);
      if (tNow < partyUntil && !reduce && ch.hop === 0 && !ch.path.length && Math.sin(tNow * 5 + ch.ph * 2.3) > 0.93) ch.hopV = 58;
      if (ch.hop > 0 || ch.hopV > 0) { ch.hop += ch.hopV * dt; ch.hopV -= 190 * dt; if (ch.hop <= 0) { ch.hop = 0; ch.hopV = 0; } }
    });
  }
  function headPos(id) { var ch = chars[id], k = charK(), p = P(ch.x, ch.y, ch.z + ch.hop); return [p[0], p[1] - 31 * k]; }
  function drawResident(c, ch) {
    if (STAFF[ch.id].vacant) return; /* an open seat: the building stays, nobody walks */
    var cfg = STAFF[ch.id], k = charK(), p = P(ch.x, ch.y, ch.z + ch.hop), talking = tNow < ch.talkUntil;
    if (selected === ch.id) { c.strokeStyle = cfg.color; c.lineWidth = 2.5 * cam.s; c.beginPath(); var pr = reduce ? 1 : 1 + Math.sin(tAmb * 4) * 0.12; c.ellipse(p[0], p[1] + ch.hop * cam.s, 15 * k * pr, 6.5 * k * pr, 0, 0, Math.PI * 2); c.stroke(); }
    var hy = drawChar(c, p[0], p[1], k, cfg, { t: tAmb, walk: ch.path.length > 0, talk: talking, dir: ch.dir, ph: ch.ph });
    if (ch.react && tNow < ch.react.until) {
      var up = Math.min(1, (tNow - ch.react.t0) * 5), yy = hy - (20 + up * 6) * k;
      disc(c, p[0], yy, 8.5 * k, '#FFFFFF'); c.strokeStyle = cfg.color; c.lineWidth = 2 * k; c.beginPath(); c.arc(p[0], yy, 8.5 * k, 0, Math.PI * 2); c.stroke();
      c.fillStyle = cfg.color; c.font = '700 ' + Math.round(12 * k) + 'px Figtree, system-ui, sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(ch.react.icon, p[0], yy + 0.5 * k);
    } else if (!talking && ch.status === 'working' && !reduce) {
      for (var d = 0; d < 3; d++) { var on = ((tAmb * 2.4) | 0) % 3 === d; disc(c, p[0] - 6 * k + d * 6 * k, hy - 17 * k - (on ? 2 * k : 0), 2.1 * k, on ? cfg.color : 'rgba(255,255,255,0.85)'); }
    } else if (!talking && ch.status === 'blocked') {
      disc(c, p[0] + 9 * k, hy - 14 * k, 6 * k, '#C9382A'); c.fillStyle = '#fff'; c.font = '700 ' + Math.round(10 * k) + 'px Figtree, system-ui, sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('!', p[0] + 9 * k, hy - 13.6 * k);
    }
  }

  /* ---------- couriers, rings, floaters, routes ---------- */
  function bez(a, b, k) { var mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2 - (40 * cam.s + Math.hypot(b[0] - a[0], b[1] - a[1]) * 0.28), u = 1 - k; return [u * u * a[0] + 2 * u * k * mx + k * k * b[0], u * u * a[1] + 2 * u * k * my + k * k * b[1]]; }
  function send(from, to, kind) {
    if (!chars[from] || !chars[to] || from === to) return Promise.resolve();
    pulseLink(from, to);
    if (reduce) { react(to, kind === 'question' ? '?' : '!'); return new Promise(function (r) { setTimeout(r, 500); }); }
    return new Promise(function (res) {
      couriers.push({ type: kind === 'money' ? 'coin' : 'plane', from: from, to: to, t0: tNow, dur: 1.25 + Math.hypot(chars[from].x - chars[to].x, chars[from].y - chars[to].y) * 0.07, color: STAFF[from].color, a0: headPos(from), done: function () { react(to, kind === 'question' ? '?' : kind === 'money' ? '$' : '!'); bursts.push({ id: to, t0: tNow, color: STAFF[from].color }); res(); } });
    });
  }
  function coins(from, n, label) {
    if (!chars[from]) from = 'shop';
    pulseLink(from, 'bank');
    if (reduce) { floaters.push({ text: label, id: 'bank', t0: tNow }); return Promise.resolve(); }
    return new Promise(function (res) {
      n = clamp(n || 5, 1, 9);
      for (var k = 0; k < n; k++) (function (k) {
        couriers.push({ type: 'coin', from: from, to: 'bank', t0: tNow + k * 0.14, dur: 1.2, color: '#F3B92B', a0: headPos(from), done: function () { if (k === n - 1) { react('bank', '$'); floaters.push({ text: label, id: 'bank', t0: tNow }); res(); } } });
      })(k);
    });
  }
  function broadcast(from) {
    if (!chars[from]) return Promise.resolve();
    if (!reduce) rings.push({ id: from, t0: tNow, color: STAFF[from].color });
    return new Promise(function (res) { setTimeout(function () { IDS.forEach(function (id) { if (id !== from) { react(id, '!'); pulseLink(from, id); } }); res(); }, reduce ? 200 : 700); });
  }
  function party() {
    partyUntil = tNow + 14;
    IDS.forEach(function (id, n) {
      if (id === 'owner') return;
      var ch = chars[id], a = n / (IDS.length - 1) * Math.PI * 2, spot = [PLAZA.x + Math.cos(a) * 2.15, PLAZA.y + Math.sin(a) * 2.15];
      ch.out = false;
      if (reduce) { ch.x = spot[0]; ch.y = spot[1]; } else { setPath(ch, route([ch.x, ch.y], spot)); ch.done = null; }
      ch.idleAt = tNow + 14.5;
    });
  }
  function drawParty(c) {
    if (tNow >= partyUntil) return;
    var s = cam.s, pp = P(PLAZA.x, PLAZA.y, LVL[1] + 54 + (reduce ? 0 : Math.sin(tAmb * 3) * 4)), k, cols = ['#E2533A', '#F3B92B', '#1F9E8F', '#8A5BD6', '#D9468A', '#FFFFFF'];
    disc(c, pp[0], pp[1], 21 * s, '#D99A3C'); disc(c, pp[0], pp[1], 17.5 * s, '#F7D56E');
    for (k = 0; k < 6; k++) disc(c, pp[0] + Math.cos(k * 1.05 + 0.4) * 10 * s, pp[1] + Math.sin(k * 1.05 + 0.4) * 10 * s, 3.3 * s, '#C9382A');
    for (k = 0; k < 4; k++) line(c, pp, [pp[0] + Math.cos(k * Math.PI / 4) * 17.5 * s, pp[1] + Math.sin(k * Math.PI / 4) * 17.5 * s], 'rgba(160,100,20,0.45)', 1 * s), line(c, pp, [pp[0] - Math.cos(k * Math.PI / 4) * 17.5 * s, pp[1] - Math.sin(k * Math.PI / 4) * 17.5 * s], 'rgba(160,100,20,0.45)', 1 * s);
    if (reduce) return;
    for (k = 0; k < 70; k++) {
      var ph = (tAmb * 0.42 + k * 0.137) % 1, fx = pp[0] + Math.sin(k * 12.9898) * 230 * s + Math.sin(tAmb * 2 + k) * 8 * s, fy = pp[1] - 150 * s + ph * 300 * s;
      c.save(); c.translate(fx, fy); c.rotate(tAmb * 3 + k); c.globalAlpha = Math.min(1, (1 - ph) * 3); c.fillStyle = cols[k % cols.length]; c.fillRect(-3 * s, -1.6 * s, 6 * s, 3.2 * s); c.restore();
    }
    c.globalAlpha = 1;
  }
  function react(id, icon) { var ch = chars[id]; if (!ch) return; ch.react = { icon: icon || '!', t0: tNow, until: tNow + 1.5 }; if (!reduce && ch.hop === 0) ch.hopV = 62; }
  function pulseLink(a, b) { var key = a < b ? a + '|' + b : b + '|' + a; links[key] = { a: a, b: b, t0: tNow }; }
  function anchor(id) { var s = STAFF[id]; return P(s.x, s.y, groundZ(s.x, s.y) + s.top * 0.62); }
  function drawRoutes(c) {
    var key, parts, a, b, mid, n;
    c.lineCap = 'round';
    if (showRoutes) for (key in routeCounts) {
      parts = key.split('|'); if (!STAFF[parts[0]] || !STAFF[parts[1]]) continue;
      a = anchor(parts[0]); b = anchor(parts[1]); n = routeCounts[key];
      mid = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - Math.hypot(b[0] - a[0], b[1] - a[1]) * 0.16];
      c.strokeStyle = night ? 'rgba(255,255,255,0.26)' : 'rgba(21,50,74,0.26)'; c.lineWidth = Math.min(5, 1.1 + Math.log2(1 + n) * 0.75) * cam.s; c.setLineDash([2 * cam.s, 7 * cam.s]);
      c.beginPath(); c.moveTo(a[0], a[1]); c.quadraticCurveTo(mid[0], mid[1], b[0], b[1]); c.stroke();
    }
    for (key in links) {
      var L = links[key], age = tNow - L.t0; if (age > 6) { delete links[key]; continue; }
      a = anchor(L.a); b = anchor(L.b); mid = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - Math.hypot(b[0] - a[0], b[1] - a[1]) * 0.16];
      c.strokeStyle = STAFF[L.a].color; c.globalAlpha = clamp(1 - age / 6, 0, 1) * 0.9; c.lineWidth = 3.4 * cam.s; c.setLineDash([9 * cam.s, 9 * cam.s]); c.lineDashOffset = reduce ? 0 : -tAmb * 46 * cam.s;
      c.beginPath(); c.moveTo(a[0], a[1]); c.quadraticCurveTo(mid[0], mid[1], b[0], b[1]); c.stroke();
    }
    c.setLineDash([]); c.lineDashOffset = 0; c.globalAlpha = 1;
  }
  function drawFx(c) {
    var s = cam.s, i, k;
    for (i = rings.length - 1; i >= 0; i--) {
      var R = rings[i], age = tNow - R.t0; if (age > 1.8) { rings.splice(i, 1); continue; }
      var ch = chars[R.id], p = P(ch.x, ch.y, ch.z), rad = age / 1.8 * 15;
      c.strokeStyle = R.color; c.globalAlpha = 0.7 * (1 - age / 1.8); c.lineWidth = 4 * s;
      c.beginPath(); c.ellipse(p[0], p[1], rad * TW * Math.SQRT1_2 * s, rad * TH * Math.SQRT1_2 * s, 0, 0, Math.PI * 2); c.stroke(); c.globalAlpha = 1;
    }
    for (i = couriers.length - 1; i >= 0; i--) {
      var C = couriers[i], kk = (tNow - C.t0) / C.dur; if (kk < 0) continue;
      if (kk >= 1) { couriers.splice(i, 1); C.done(); continue; }
      var e = kk < 0.5 ? 2 * kk * kk : 1 - Math.pow(-2 * kk + 2, 2) / 2, b = headPos(C.to), q = bez(C.a0, b, e), q2 = bez(C.a0, b, Math.min(1, e + 0.02));
      for (k = 1; k <= 7; k++) { var tr = bez(C.a0, b, Math.max(0, e - k * 0.035)); disc(c, tr[0], tr[1], (2.6 - k * 0.25) * s, C.color); }
      if (C.type === 'coin') { disc(c, q[0], q[1], 7 * s, '#D99A12'); disc(c, q[0], q[1], 5.2 * s, '#FFD45C'); c.fillStyle = '#9A6A00'; c.font = '700 ' + Math.round(8 * s) + 'px Figtree, system-ui, sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('$', q[0], q[1] + 0.5 * s); }
      else {
        c.save(); c.translate(q[0], q[1]); c.rotate(Math.atan2(q2[1] - q[1], q2[0] - q[0])); var ps = Math.max(0.8, s) * 1.15;
        poly(c, [[13 * ps, 0], [-10 * ps, -8 * ps], [-5 * ps, 0], [-10 * ps, 8 * ps]], '#FFFFFF', C.color, 2 * ps);
        poly(c, [[13 * ps, 0], [-5 * ps, 0], [-10 * ps, 8 * ps]], shade(C.color, 0.55)); c.restore();
      }
    }
    for (i = bursts.length - 1; i >= 0; i--) {
      var B = bursts[i], ag = tNow - B.t0; if (ag > 0.7) { bursts.splice(i, 1); continue; }
      var hp = headPos(B.id); c.strokeStyle = B.color; c.globalAlpha = 1 - ag / 0.7; c.lineWidth = 3 * s;
      c.beginPath(); c.arc(hp[0], hp[1], (10 + ag * 46) * s, 0, Math.PI * 2); c.stroke(); c.globalAlpha = 1;
    }
    for (i = floaters.length - 1; i >= 0; i--) {
      var F = floaters[i], fa = tNow - F.t0; if (fa > 2.6) { floaters.splice(i, 1); continue; }
      var fp = anchor(F.id); c.globalAlpha = clamp(2.6 - fa, 0, 1); c.font = Math.round(22 * Math.max(0.8, s)) + 'px "Bagel Fat One", "Arial Rounded MT Bold", system-ui, sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle';
      c.lineWidth = 5 * s; c.strokeStyle = '#15324A'; c.strokeText(F.text, fp[0], fp[1] - 30 * s - fa * 22 * s); c.fillStyle = '#FFD45C'; c.fillText(F.text, fp[0], fp[1] - 30 * s - fa * 22 * s); c.globalAlpha = 1;
    }
  }
  function drawWaves(c) {
    if (reduce) return;
    c.strokeStyle = night ? 'rgba(180,215,255,0.16)' : 'rgba(255,255,255,0.4)'; c.lineWidth = 2; c.lineCap = 'round';
    for (var k = 0; k < 34; k++) {
      var bx = ((k * 197.3) % 1) * 0 + (k * 137.5) % W, by = (k * 91.7 + 31) % H, ph = (tAmb * 0.22 + k * 0.37) % 1, x = (bx + ph * 46) % W, len = 9 + (k % 4) * 4;
      c.globalAlpha = Math.sin(ph * Math.PI); c.beginPath(); c.moveTo(x, by); c.quadraticCurveTo(x + len / 2, by - 4, x + len, by); c.stroke();
    }
    c.globalAlpha = 1;
  }
  function drawNight(c) {
    var s = cam.s, i;
    c.globalCompositeOperation = 'multiply'; c.globalAlpha = dark; c.fillStyle = '#5767B8'; c.fillRect(0, 0, W, H);
    c.globalCompositeOperation = 'source-over'; c.globalAlpha = 1;
    if (!night) return;
    for (i = 0; i < litPolys.length; i++) poly(c, litPolys[i], '#FFD86B');
    c.globalCompositeOperation = 'lighter';
    for (i = 0; i < litPolys.length; i++) { var pts = litPolys[i], cx = (pts[0][0] + pts[2][0]) / 2, cy = (pts[0][1] + pts[2][1]) / 2; lights.push([cx, cy, 20 * s, 'rgba(255,200,90,0.32)']); }
    for (i = 0; i < lights.length; i++) { var L = lights[i], gr = c.createRadialGradient(L[0], L[1], 0, L[0], L[1], L[2]); gr.addColorStop(0, L[3]); gr.addColorStop(1, 'rgba(255,200,90,0)'); c.fillStyle = gr; c.fillRect(L[0] - L[2], L[1] - L[2], L[2] * 2, L[2] * 2); }
    var lp = P(4.5, 4.5, LVL[3] + 126), ang = reduce ? 0.6 : tAmb * 0.55, len = 420 * s, fx = lp[0] + Math.cos(ang) * len, fy = lp[1] + Math.sin(ang) * len * 0.5, nx = -Math.sin(ang) * 46 * s, ny = Math.cos(ang) * 23 * s;
    var bg = c.createLinearGradient(lp[0], lp[1], fx, fy); bg.addColorStop(0, 'rgba(255,236,170,0.5)'); bg.addColorStop(1, 'rgba(255,236,170,0)');
    poly(c, [lp, [fx + nx, fy + ny], [fx - nx, fy - ny]], bg);
    c.globalCompositeOperation = 'source-over';
  }

  /* ---------- frame ---------- */
  function draw() {
    if (terrainDirty) drawTerrain();
    g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, W, H);
    litPolys.length = 0; lights.length = 0;
    if (tNow - darkAt > 60) skyNow();
    if (themeDark) { var sea = g.createRadialGradient(W / 2, H * 0.45, 0, W / 2, H * 0.45, Math.max(W, H) * 0.75); sea.addColorStop(0, '#2A6FA0'); sea.addColorStop(1, '#123F66'); g.fillStyle = sea; g.fillRect(0, 0, W, H); }
    else if (dark > 0) { var sea2 = g.createRadialGradient(W / 2, H * 0.45, 0, W / 2, H * 0.45, Math.max(W, H) * 0.75); sea2.addColorStop(0, '#45BEDD'); sea2.addColorStop(1, '#1E8FBC'); g.fillStyle = sea2; g.fillRect(0, 0, W, H); }
    drawWaves(g);
    g.drawImage(terrain, 0, 0, W, H);
    var ents = [], i;
    Object.keys(BUILD).forEach(function (id) { var s = id === 'plaza' ? PLAZA : PLACES[id] || STAFF[id]; ents.push({ k: id === 'owner' ? 99 : id === 'contractor' ? JETTY.x + JETTY.y : s.x + s.y + (id === 'ceo' ? -0.6 : 0.35), b: id }); });
    for (i = 0; i < deco.length; i++) ents.push({ k: deco[i].x + deco[i].y, d: deco[i] });
    IDS.forEach(function (id) { var ch = chars[id]; ents.push({ k: id === 'owner' ? 99.5 : ch.x + ch.y + 0.02, c: ch }); });
    ents.sort(function (a, b) { return a.k - b.k; });
    for (i = 0; i < ents.length; i++) { var e = ents[i]; if (e.b) BUILD[e.b](g); else if (e.d) drawDeco(g, e.d); else drawResident(g, e.c); }
    if (dark > 0) drawNight(g);
    drawRoutes(g); drawFx(g); drawParty(g);
    layoutBubbles();
  }
  function frame(ts) {
    requestAnimationFrame(frame);
    if (document.hidden || !W) return;
    if (ts - lastDraw < (reduce ? 120 : 26)) return;
    var dt = Math.min(0.06, (ts - lastTs) / 1000 || 0.016); lastTs = ts; lastDraw = ts;
    tNow += dt; if (!reduce) tAmb += dt;
    updateChars(dt); draw();
  }

  /* ---------- DOM overlays ---------- */
  function makeSigns() {
    IDS.forEach(function (id) {
      var s = STAFF[id], b = document.createElement('button');
      b.type = 'button'; b.className = 'sign'; b.style.setProperty('--c', s.color); b.setAttribute('aria-pressed', 'false'); b.dataset.id = id;
      var dot = document.createElement('i'), strong = document.createElement('b'), sp = document.createElement('span');
      strong.textContent = s.role; sp.textContent = s.name;
      b.appendChild(dot); b.appendChild(strong); b.appendChild(sp);
      b.setAttribute('aria-label', s.role + ', ' + s.name + ', at the ' + s.place);
      b.addEventListener('click', function () { select(id, true); });
      overlay.appendChild(b); signs[id] = b;
    });
    PIDS.forEach(function (id) {
      var q = PLACES[id], b = document.createElement('button'), dot = document.createElement('i'), strong = document.createElement('b');
      b.type = 'button'; b.className = 'sign place'; b.style.setProperty('--c', q.color); b.dataset.place = id;
      strong.textContent = q.name; b.appendChild(dot); b.appendChild(strong);
      b.setAttribute('aria-label', q.name + ': open its panel');
      b.addEventListener('click', function () { if (onPlace) onPlace(id, q); });
      overlay.appendChild(b); signs['place:' + id] = b;
    });
  }
  function layoutSigns() {
    IDS.concat(PIDS.map(function (id) { return 'place:' + id; })).forEach(function (id) {
      var b = signs[id]; if (!b) return; var sg = (id.indexOf('place:') === 0 ? PLACES[id.slice(6)] : STAFF[id]).sign, p = P(sg[0], sg[1], sg[2]);
      b.style.transform = 'translate(' + Math.round(p[0]) + 'px,' + Math.round(p[1]) + 'px) translate(' + (sg[3] === 3 ? '8px,-50%' : sg[3] === 2 ? '-100%,-50%' : sg[3] ? '-50%,8px' : '-50%,-100%') + ')';
    });
  }
  function say(id, text, toLabel, ms) {
    var ch = chars[id]; if (!ch) return;
    if (bubbles[id]) { clearTimeout(bubbles[id].timer); bubbles[id].el.remove(); }
    var el = document.createElement('div'); el.className = 'bubble'; el.style.setProperty('--c', STAFF[id].color);
    if (toLabel) { var sm = document.createElement('small'); sm.textContent = toLabel; el.appendChild(sm); }
    var tx = document.createElement('div'); var lim = W && W <= 560 && zoom <= 1.01 ? 72 : 150; tx.textContent = text.length > lim ? text.slice(0, lim - 3).trimEnd() + '…' : text; el.appendChild(tx);
    overlay.appendChild(el);
    ch.talkUntil = tNow + ms / 1000;
    var rec = { el: el, timer: setTimeout(function () { el.classList.remove('on'); setTimeout(function () { el.remove(); if (bubbles[id] === rec) delete bubbles[id]; }, 220); }, ms) };
    bubbles[id] = rec; layoutBubbles();
    requestAnimationFrame(function () { el.classList.add('on'); });
  }
  /* Small standing bubbles: the start of the last radio line of the three most recent speakers. */
  function setChatter(list) {
    var keep = {};
    (list || []).forEach(function (it) {
      if (!chars[it.id]) return;
      keep[it.id] = 1;
      var rec = chatter[it.id];
      if (!rec) { var el = document.createElement('div'); el.className = 'chat'; el.style.setProperty('--c', STAFF[it.id].color); overlay.appendChild(el); rec = chatter[it.id] = { el: el }; }
      var t = String(it.text || '').replace(/\s+/g, ' ').trim(), short = t.length > 34 ? t.slice(0, 32).replace(/[\s,.;:]+\S*$/, '').trimEnd() + '…' : t;
      rec.el.textContent = short; rec.el.title = STAFF[it.id].name + ': ' + t.slice(0, 200);
    });
    Object.keys(chatter).forEach(function (id) { if (!keep[id]) { chatter[id].el.remove(); delete chatter[id]; } });
    layoutBubbles();
  }
  function layoutBubbles() {
    for (var cid in chatter) {
      var ce = chatter[cid].el, busy = !!bubbles[cid];
      ce.classList.toggle('off', busy); if (busy || !W) continue;
      var chp = headPos(cid), cw = ce.offsetWidth || 120, ch2 = ce.offsetHeight || 22, cx = clamp(chp[0], cw / 2 + 6, W - cw / 2 - 6), cy = Math.max(ch2 + 6, chp[1] - 16 * charK());
      ce.style.transform = 'translate(' + Math.round(cx - cw / 2) + 'px,' + Math.round(cy - ch2 - 6) + 'px)';
      ce.style.setProperty('--tail', clamp(chp[0] - (cx - cw / 2), 10, cw - 10) + 'px');
    }
    for (var id in bubbles) {
      var el = bubbles[id].el, hp = headPos(id), k = charK(), w = el.offsetWidth || 160, x = clamp(hp[0], w / 2 + 8, W - w / 2 - 8), y = Math.max(el.offsetHeight + 12, hp[1] - 22 * k);
      el.style.transform = 'translate(' + Math.round(x - w / 2) + 'px,' + Math.round(y - el.offsetHeight - 10) + 'px)';
      el.style.setProperty('--tail', clamp(hp[0] - (x - w / 2), 16, w - 16) + 'px');
    }
  }
  function select(id, fromUser) {
    selected = id;
    IDS.forEach(function (k) { signs[k].setAttribute('aria-pressed', String(k === id)); });
    if (onSelect && fromUser) onSelect(id);
  }
  function hit(mx, my) {
    var best = null, k = charK();
    IDS.forEach(function (id) { var ch = chars[id], p = P(ch.x, ch.y, ch.z); if (Math.abs(mx - p[0]) < 14 * k && my > p[1] - 46 * k && my < p[1] + 6 * k) best = id; });
    if (best) return best;
    IDS.forEach(function (id) { var s = STAFF[id], gz = groundZ(s.x, s.y), base = P(s.x, s.y, gz), top = P(s.x, s.y, gz + s.top); if (Math.abs(mx - base[0]) < 44 * cam.s && my > top[1] && my < base[1] + 22 * cam.s) best = id; });
    return best;
  }
  function hitPlace(mx, my) {
    var best = null;
    PIDS.forEach(function (id) { var q = PLACES[id], gz = groundZ(q.x, q.y), base = P(q.x, q.y, gz), top = P(q.x, q.y, gz + q.top); if (Math.abs(mx - base[0]) < 40 * cam.s && my > top[1] && my < base[1] + 20 * cam.s) best = id; });
    return best;
  }
  function wirePointer() {
    var drag = null;
    canvas.addEventListener('pointerdown', function (e) { drag = { x: e.clientX, y: e.clientY, fx: focus[0], fy: focus[1], moved: false }; canvas.setPointerCapture(e.pointerId); });
    canvas.addEventListener('pointermove', function (e) {
      var r = canvas.getBoundingClientRect();
      if (drag && zoom > 1.01) {
        var dx = e.clientX - drag.x, dy = e.clientY - drag.y; if (Math.abs(dx) + Math.abs(dy) > 5) drag.moved = true;
        focus = [clamp(drag.fx - dx / cam.s, -420, 420), clamp(drag.fy - dy / cam.s, -60, 580)]; applyCam();
      } else canvas.style.cursor = hit(e.clientX - r.left, e.clientY - r.top) || hitPlace(e.clientX - r.left, e.clientY - r.top) ? 'pointer' : (zoom > 1.01 ? 'grab' : 'default');
    });
    canvas.addEventListener('pointerup', function (e) {
      var r = canvas.getBoundingClientRect(), was = drag; drag = null;
      if (was && was.moved) return;
      var id = hit(e.clientX - r.left, e.clientY - r.top), pl = id ? null : hitPlace(e.clientX - r.left, e.clientY - r.top);
      if (id) select(id, true); else if (pl && onPlace) onPlace(pl, PLACES[pl]); else { select(null, false); if (onSelect) onSelect(null); }
    });
    canvas.addEventListener('pointercancel', function () { drag = null; });
  }
  function setZoom(z) { zoom = clamp(z, 1, 3); if (zoom === 1) focus = [0, 243]; canvas.style.touchAction = zoom > 1.01 ? 'none' : 'auto'; applyCam(); }
  function detectTheme() {
    var t = document.documentElement.getAttribute('data-theme');
    themeDark = t === 'dark' || (t !== 'light' && window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches);
    darkAt = -1e9; skyNow();
  }
  /* How dark the island is: 0 in full daylight, 1 at night. Follows the viewer's own clock;
     the dark theme stays dusky all day. Signs, bubbles and panels are not dimmed, so text stays readable. */
  function clockDark() {
    var d = new Date(), h = d.getHours() + d.getMinutes() / 60;
    if (h >= 8 && h <= 17) return 0;
    if (h >= 21 || h <= 5) return 1;
    return h > 17 ? (h - 17) / 4 : 1 - (h - 5) / 3;
  }
  function skyNow() {
    var td = clockDark();
    dark = themeDark ? 0.8 + 0.2 * td : td * 0.55;
    night = themeDark || td > 0.72;
    darkAt = tNow;
    if (mapEl) mapEl.dataset.sky = themeDark ? 'dark' : td > 0.72 ? 'night' : td > 0 ? 'dusk' : 'day';
  }
  function portrait(id, size) {
    var c = document.createElement('canvas'), px = (size || 34) * 2; c.width = px; c.height = px;
    var x = c.getContext('2d'), cfg = STAFF[id]; if (!cfg) return c;
    if (cfg.vacant) { x.globalAlpha = 0.28; } /* an open seat is shown as a faint outline */
    drawChar(x, px / 2, px * 1.42, px / 30, cfg, { noShadow: true, t: 1 });
    c.setAttribute('aria-hidden', 'true'); return c;
  }

  function init(opts) {
    canvas = opts.canvas; overlay = opts.overlay; mapEl = opts.map; g = canvas.getContext('2d'); onSelect = opts.onSelect || null; onPlace = opts.onPlace || null;
    if (!g.roundRect) { CanvasRenderingContext2D.prototype.roundRect = function (x, y, w, h) { this.rect(x, y, w, h); }; }
    reduce = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
    buildModel(); makeChars(); makeSigns(); detectTheme(); layout(); wirePointer();
    if (window.ResizeObserver) new ResizeObserver(layout).observe(mapEl); else window.addEventListener('resize', layout);
    new MutationObserver(detectTheme).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
    if (window.matchMedia) { var mq = window.matchMedia('(prefers-color-scheme: dark)'); if (mq.addEventListener) mq.addEventListener('change', detectTheme); }
    requestAnimationFrame(frame);
  }

  window.World = {
    STAFF: STAFF, IDS: IDS, init: init, say: say, send: send, coins: coins, broadcast: broadcast, walkTo: walkTo, goHome: goHome, react: react, pulse: pulseLink, party: party,
    select: function (id) { select(id, false); }, portrait: portrait,
    setStatus: setStatus,
    setRoutes: function (counts) { routeCounts = counts || {}; }, showRoutes: function (on) { showRoutes = !!on; },
    setBank: function (p) { bankProgress = p || 0; }, setMail: function (n) { mailCount = n || 0; }, setProducts: function (n) { productCount = n || 0; },
    zoomBy: function (f) { setZoom(zoom * f); }, zoomFit: function () { setZoom(1); },
    PLACES: PLACES, setChatter: setChatter,
    isReduced: function () { return reduce; }
  };
})();
