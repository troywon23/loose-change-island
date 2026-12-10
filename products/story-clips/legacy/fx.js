/* Per-frame compositor: moves the camera over the island, runs scripted actions, draws graphics, captions and labels. */
(function () {
  var World = window.World, STAFF = World.STAFF;
  var fx = document.getElementById('fx').getContext('2d'), map = document.getElementById('map');
  var TL, tNow = 0, stepN = 0, done = {};
  var MAPW = 1620, MAPH = document.getElementById('map').offsetHeight || 1300;
  var INK = '#15324A', GOLD = '#F3B92B', CORAL = '#E2533A', PANEL = 'rgba(14,38,64,0.96)';
  function ease(k) { k = Math.max(0, Math.min(1, k)); return k * k * (3 - 2 * k); }
  function lerp(a, b, k) { return a + (b - a) * k; }
  function rnd(seed) { var a = seed | 0; return function () { a = a + 0x6D2B79F5 | 0; var t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

  var X = World._x;                  // internals exposed in memory by render.js (drawChar, chars, setNight ...)
  var tint = document.getElementById('tint');
  var ISLAND_AY = 850, STAGE_AY = 1010;          // screen y (px) that the camera target is pinned to
  var CAP_Y = 1215;                               // caption centre: 63% of the frame height, well above the bottom 20%
  var LOC = { plaza: [9.5, 9.5], pier: [15.1, 16.6], dock: [15.1, 16.6], beach: [9.5, 16.8], lighthouse: [5.6, 5.8],
              archive: 'rec', observatory: 'scout', gazette: 'news', workshop: 'eng', radio: 'mkt', lab: 'qa', bank: 'bank', market: 'shop', greenhouse: 'idea' };

  function tile(at) {                // staff id | place name | [x, y]  ->  [x, y] tile
    if (typeof at === 'string') { if (LOC[at] !== undefined) return tile(LOC[at]); if (STAFF[at]) return STAFF[at].home.slice(); return [9.5, 9.5]; }
    return at;
  }
  function target(at) {              // map pixel of a staff home or tile (or follow: not used here)
    var x, y, z = 40;
    if (typeof at === 'string' && STAFF[at]) { x = STAFF[at].home[0]; y = STAFF[at].home[1]; z = STAFF[at].top * 0.45; }
    else { var t = tile(at); x = t[0]; y = t[1]; }
    var q = X.P(x, y, z); return [q[0], q[1]];
  }

  /* ---- time of day ---- */
  var TOD = {
    day:   { night: false, tint: 'none', a: 0, actor: 'none' },
    dusk:  { night: false, tint: 'linear-gradient(180deg,#ffd0a0 0%,#e79bb4 55%,#8d77c0 100%)', a: 0.62, actor: 'sepia(0.3) saturate(1.2) brightness(0.94) hue-rotate(-10deg)' },
    night: { night: true,  tint: 'linear-gradient(180deg,#3a4a95 0%,#2b3a80 100%)', a: 0.42, actor: 'brightness(0.7) saturate(0.85) hue-rotate(8deg)' }
  };

  /* ---- resolve every phrase once: camera, stage state, time of day ---- */
  function prepare() {
    var P = TL.phrases, stage = false, place = [9.5, 9.5], time = 'day', ground = 'grass', scale = 1, prevPlace = null;
    P.forEach(function (p, i) {
      var sc = p.scene || {};
      if (sc.off || sc.stage === false) stage = false;
      if (sc.cast || sc.props || sc.stage === true) stage = true;
      if (sc.time) time = sc.time;
      if (sc.ground) ground = sc.ground;
      var placeChanged = false;
      if (sc.place !== undefined) { var np = tile(sc.place); placeChanged = !prevPlace || np[0] !== prevPlace[0] || np[1] !== prevPlace[1]; place = np; prevPlace = np; }
      p._stage = stage; p._time = time; p._ground = ground; p._place = place;
      var c = p.cam || {}, mv = sc.move || c.move || 'none';
      var at = c.at !== undefined ? c.at : (stage || sc.place !== undefined ? place : [9.5, 9.5]);
      var z = c.zoom || (stage ? [1.5, 1.6] : [0.8, 0.85]);
      var to = c.to !== undefined ? c.to : at, zz = z.slice(), s0 = scale, s1 = scale, shift = [0, 0];
      if (mv === 'push') { zz = [z[0], z[1] * 1.1]; s1 = scale * 1.12; }
      else if (mv === 'pull') { zz = [z[0] * 1.08, z[1]]; s0 = scale * 1.1; }
      else if (mv === 'pan-left') { shift = [70, -70]; } else if (mv === 'pan-right') { shift = [-70, 70]; }
      scale = s1;
      p._cam = { a: target(at), b: target(to), z: zz, ay: stage ? STAGE_AY : ISLAND_AY, cut: stage && (placeChanged || sc.cut === true) || sc.cut === true };
      p._sc = [s0, s1]; p._shift = shift;
    });
    P.forEach(function (p, i) { p._prev = P[Math.max(0, i - 1)]; });
  }

  function camAt(t, i) {
    var p = TL.phrases[i], pv = p._prev, u = t - p.start, dur = p.end - p.start, k = Math.min(1, Math.max(0, u / Math.max(0.1, dur)));
    var e = (i === 0 || p._cam.cut) ? 1 : ease(u / 1.1), pc = pv._cam;
    var a = i === 0 ? p._cam.a : [lerp(pc.b[0], p._cam.a[0], e), lerp(pc.b[1], p._cam.a[1], e)];
    var tgt = [lerp(a[0], p._cam.b[0], k * e), lerp(a[1], p._cam.b[1], k * e)];
    var z = lerp(i === 0 ? p._cam.z[0] : pc.z[1], lerp(p._cam.z[0], p._cam.z[1], k), e);
    var ay = lerp(i === 0 ? p._cam.ay : pc.ay, p._cam.ay, e);
    var jx = shakeCam(t) ;
    var tx = 540 - z * tgt[0] + jx[0], ty = ay - z * tgt[1] + jx[1];     // no clamping: the sea div behind the map fills any gap
    map.style.transform = 'translate(' + tx + 'px,' + ty + 'px) scale(' + z + ')';
    return { tx: tx, ty: ty, z: z };
  }
  function phraseAt(t) { var P = TL.phrases, k = 0; for (var i = 0; i < P.length; i++) if (t >= P[i].start - 0.05) k = i; return k; }

  /* ================= stage: characters, props, bubbles acted out in front of a soft island backdrop ================= */
  var ST = { actors: {}, props: {}, camShake: [] };
  var UNIT = 124, BASEK = 4.1;                    // px per stage unit, character scale (character is about 42 * k px tall)
  function shakeCam(t) {
    var x = 0, y = 0;
    ST.camShake.forEach(function (b) { var d = t - b.t0; if (d >= 0 && d < 0.6) { var f = 1 - d / 0.6; x += Math.sin(d * 70) * 9 * f; y += Math.cos(d * 83) * 7 * f; } });
    return [x, y];
  }
  function actorPos(a, t) {
    if (!a.walk) return [a.x, a.y];
    var w = a.walk, u = Math.min(1, Math.max(0, (t - w.t0) / w.dur)), e = u < 1 ? u : 1;
    return [lerp(w.from[0], w.to[0], e), lerp(w.from[1], w.to[1], e)];
  }
  function actorMoving(a, t) { return !!a.walk && t >= a.walk.t0 && t < a.walk.t0 + a.walk.dur; }
  function startWalk(a, to, t0, dur) {
    var from = a.walk ? a.walk.to : [a.x, a.y];
    var d = Math.hypot(to[0] - from[0], to[1] - from[1]);
    a.walk = { from: from.slice(), to: to.slice(), t0: t0, dur: dur || Math.max(0.5, d / 1.9) };
    a.x = from[0]; a.y = from[1];
    if (Math.abs(to[0] - from[0]) > 0.05) a.face = to[0] > from[0] ? 1 : -1;
  }
  function stageEnter(i) {
    var p = TL.phrases[i], sc = p.scene || {};
    if (sc.off || sc.stage === false) { ST.actors = {}; ST.props = {}; }
    var cast = sc.cast || {};
    Object.keys(cast).forEach(function (id) {
      if (!STAFF[id]) return;
      var v = cast[id], spec = Array.isArray(v) ? { at: v } : v, a = ST.actors[id];
      if (!a) a = ST.actors[id] = { id: id, x: spec.at[0], y: spec.at[1], face: spec.face === 'left' ? -1 : 1, born: p.start, walk: null, beats: [], gone: false, order: Object.keys(ST.actors).length };
      else if (spec.at) { a.x = spec.at[0]; a.y = spec.at[1]; a.walk = null; a.gone = false; }
      if (spec.face) a.face = spec.face === 'left' ? -1 : 1;
    });
    var walk = sc.walk || {};
    Object.keys(walk).forEach(function (id) {
      var a = ST.actors[id]; if (!a) return; var v = walk[id], spec = Array.isArray(v) ? { to: v } : v;
      startWalk(a, spec.to, p.start + (spec.delay !== undefined ? spec.delay : 0.2), spec.dur);
    });
    var ex = sc.exit || {};
    Object.keys(ex).forEach(function (id) {
      var a = ST.actors[id]; if (!a) return; var left = ex[id] === 'left';
      startWalk(a, [left ? -5.2 : 5.2, a.walk ? a.walk.to[1] : a.y], p.start + 0.2, 1.8); a.exitAt = p.start + 0.2 + 1.8;
    });
    (sc.props || []).forEach(function (spec) {
      var id = spec.id || spec.kind;
      if (spec.hide) { delete ST.props[id]; return; }
      var o = ST.props[id] || (ST.props[id] = { id: id, kind: spec.kind || id, at: [0, 0.4], state: 'closed', born: p.start, scale: 1 });
      ['kind', 'state', 'scale', 'glow'].forEach(function (f) { if (spec[f] !== undefined) o[f] = spec[f]; });
      if (spec.at) { o.at = spec.at.slice(); o.move = null; }
      if (spec.carry !== undefined) o.carry = spec.carry || null;
      if (spec.move) o.move = { from: o.at.slice(), to: spec.move.to ? spec.move.to : spec.move, t0: p.start + (spec.move.delay || 0), dur: spec.move.dur || 1.2 };
      if (spec.flip !== undefined) o.flipAt = p.start + spec.flip;   // toggles open/closed (or lit/dark) at that moment
      if (o.flipAt === undefined) o.flipAt = null;
    });
    (sc.beat || []).forEach(function (b) {
      var kind = b[0], who = b[1], t0 = p.start + (b[2] || 0);
      if (who === 'cam') ST.camShake.push({ t0: t0 }); else if (ST.actors[who]) ST.actors[who].beats.push({ kind: kind, t0: t0 });
    });
    p._bubbles = (sc.bubbles || []).map(function (b) {
      if (Array.isArray(b)) b = { who: b[0], text: b[1], kind: b[2], t: b[3] };
      var t0 = p.start + (b.t || 0.15); return { who: b.who, text: b.text, kind: b.kind || 'speech', t0: t0, t1: b.dur ? t0 + b.dur : p.end + 0.35 };
    });
    p._speaker = sc.speaker;
  }

  /* ---- generic props, drawn in code (c = ctx, x/y = ground point, k = scale where a character is 42 * k tall) ---- */
  function glow(c, x, y, r, col, a) { var g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, col.replace('A', a)); g.addColorStop(1, col.replace('A', 0)); c.fillStyle = g; c.fillRect(x - r, y - r, r * 2, r * 2); }
  var PROPS = {
    door: function (c, x, y, k, o, t, tod) {
      var w = 30 * k, h = 52 * k; c.fillStyle = 'rgba(15,35,45,.22)'; c.beginPath(); c.ellipse(x, y + 1 * k, w * 0.75, 4 * k, 0, 0, 7); c.fill();
      c.fillStyle = '#6A4A32'; rr(c, x - w / 2 - 3 * k, y - h - 3 * k, w + 6 * k, h + 3 * k, 5 * k); c.fill();
      c.fillStyle = '#E6DCC6'; c.fillRect(x - w / 2 - 7 * k, y - 2 * k, w + 14 * k, 3 * k);
      if (o.state === 'open') {
        var g = c.createLinearGradient(x, y - h, x, y); g.addColorStop(0, '#1a2233'); g.addColorStop(1, tod === 'day' ? '#46506a' : '#f6c867');
        c.fillStyle = g; c.fillRect(x - w / 2, y - h, w, h);
        c.fillStyle = '#9C6B3F'; c.beginPath(); c.moveTo(x - w / 2, y - h); c.lineTo(x - w / 2 - 13 * k, y - h + 5 * k); c.lineTo(x - w / 2 - 13 * k, y - 2 * k); c.lineTo(x - w / 2, y); c.closePath(); c.fill();
        if (tod !== 'day') { c.globalCompositeOperation = 'lighter'; glow(c, x, y - 8 * k, 40 * k, 'rgba(255,200,100,A)', 0.35); c.globalCompositeOperation = 'source-over'; }
      } else {
        c.fillStyle = '#9C6B3F'; c.fillRect(x - w / 2, y - h, w, h); c.strokeStyle = '#7A5230'; c.lineWidth = 1.2 * k;
        for (var i = 1; i < 4; i++) { c.beginPath(); c.moveTo(x - w / 2 + i * w / 4, y - h); c.lineTo(x - w / 2 + i * w / 4, y); c.stroke(); }
        c.fillStyle = '#F3B92B'; c.beginPath(); c.arc(x + w / 2 - 6 * k, y - h * 0.46, 2.4 * k, 0, 7); c.fill();
        c.fillStyle = '#3A2B20'; c.fillRect(x - w / 2, y - h * 0.8, w, 2 * k); c.fillRect(x - w / 2, y - h * 0.25, w, 2 * k);
      }
    },
    chest: function (c, x, y, k, o, t, tod) {
      var w = 26 * k, h = 13 * k; c.fillStyle = 'rgba(15,35,45,.25)'; c.beginPath(); c.ellipse(x, y + 1 * k, w * 0.62, 4 * k, 0, 0, 7); c.fill();
      c.fillStyle = '#7B4F2C'; rr(c, x - w / 2, y - h, w, h, 2.5 * k); c.fill(); c.fillStyle = '#F3B92B'; c.fillRect(x - w / 2 + 3 * k, y - h, 3 * k, h); c.fillRect(x + w / 2 - 6 * k, y - h, 3 * k, h);
      if (o.state === 'open') {
        c.fillStyle = '#2B1A12'; c.beginPath(); c.ellipse(x, y - h, w / 2, 3.2 * k, 0, 0, 7); c.fill();
        c.globalCompositeOperation = 'lighter'; glow(c, x, y - h - 4 * k, 46 * k, 'rgba(255,214,110,A)', 0.55 + 0.1 * Math.sin(t * 6)); c.globalCompositeOperation = 'source-over';
        c.fillStyle = '#F3B92B'; for (var i = 0; i < 7; i++) { c.beginPath(); c.arc(x - 8 * k + i * 2.7 * k, y - h - 1 * k - (i % 3) * 1.2 * k, 2.3 * k, 0, 7); c.fill(); }
        c.fillStyle = '#6A4224'; c.beginPath(); c.moveTo(x - w / 2, y - h - 2 * k); c.lineTo(x + w / 2, y - h - 2 * k); c.lineTo(x + w / 2 - 3 * k, y - h - 14 * k); c.lineTo(x - w / 2 + 3 * k, y - h - 14 * k); c.closePath(); c.fill();
        c.fillStyle = '#F3B92B'; c.fillRect(x - w / 2 + 3 * k, y - h - 12 * k, 3 * k, 10 * k);
      } else {
        c.fillStyle = '#8F5E34'; c.beginPath(); c.moveTo(x - w / 2, y - h); c.quadraticCurveTo(x, y - h - 17 * k, x + w / 2, y - h); c.closePath(); c.fill();
        c.fillStyle = '#F3B92B'; c.fillRect(x - w / 2 + 3 * k, y - h - 8 * k, 3 * k, 8 * k); c.fillRect(x + w / 2 - 6 * k, y - h - 8 * k, 3 * k, 8 * k);
        c.fillStyle = '#F3B92B'; rr(c, x - 2.4 * k, y - h - 3 * k, 4.8 * k, 6 * k, 1.5 * k); c.fill(); c.fillStyle = '#7B4F2C'; c.fillRect(x - 0.6 * k, y - h - 0.5 * k, 1.2 * k, 2.6 * k);
      }
    },
    letter: function (c, x, y, k, o, t, tod) {
      var w = 17 * k, h = 11 * k; if (!o._held) { c.fillStyle = 'rgba(15,35,45,.22)'; c.beginPath(); c.ellipse(x, y + 1 * k, w * 0.6, 2.6 * k, 0, 0, 7); c.fill(); y -= 1 * k; }
      if (o.state === 'open') { c.fillStyle = '#FFFBEF'; rr(c, x - w * 0.42, y - h * 2.1, w * 0.84, h * 2.1, 1.5 * k); c.fill(); c.fillStyle = '#B8A98A'; for (var i = 0; i < 6; i++) c.fillRect(x - w * 0.32, y - h * 1.9 + i * 3 * k, w * (0.64 - (i % 3) * 0.12), 1 * k); return; }
      c.fillStyle = '#FFF4D6'; rr(c, x - w / 2, y - h, w, h, 1.5 * k); c.fill();
      c.fillStyle = '#F0DDB2'; c.beginPath(); c.moveTo(x - w / 2, y - h); c.lineTo(x, y - h * 0.38); c.lineTo(x + w / 2, y - h); c.closePath(); c.fill();
      c.strokeStyle = '#C8B488'; c.lineWidth = 0.9 * k; c.beginPath(); c.moveTo(x - w / 2, y); c.lineTo(x - 2 * k, y - h * 0.5); c.moveTo(x + w / 2, y); c.lineTo(x + 2 * k, y - h * 0.5); c.stroke();
      c.fillStyle = '#C9382A'; c.beginPath(); c.arc(x, y - h * 0.4, 2.2 * k, 0, 7); c.fill();
    },
    lantern: function (c, x, y, k, o, t, tod) {
      var lit = o.state !== 'off', fl = 1 + 0.06 * Math.sin(t * 13) + 0.04 * Math.sin(t * 7.3);
      if (!o._held) { c.fillStyle = 'rgba(15,35,45,.22)'; c.beginPath(); c.ellipse(x, y + 1 * k, 7 * k, 2.6 * k, 0, 0, 7); c.fill(); }
      var top = o._held ? y : y - 17 * k, base = o._held ? y + 16 * k : y;     // held: hangs below the hand
      c.strokeStyle = '#3A4656'; c.lineWidth = 1.5 * k; c.beginPath(); c.arc(x, top - 1 * k, 3.4 * k, Math.PI, 0); c.stroke();
      c.fillStyle = '#3A4656'; c.fillRect(x - 5 * k, top, 10 * k, 2.4 * k); c.fillRect(x - 5.6 * k, base - 2.4 * k, 11.2 * k, 2.6 * k);
      c.fillStyle = lit ? '#FFE6A0' : '#8FA7B6'; c.globalAlpha *= 0.92; c.fillRect(x - 4.4 * k, top + 2.4 * k, 8.8 * k, base - top - 4.8 * k); c.globalAlpha /= 0.92;
      if (lit) { c.fillStyle = '#FF9A2E'; c.beginPath(); c.ellipse(x, base - 7 * k, 2 * k * fl, 3.6 * k * fl, 0, 0, 7); c.fill();
        c.globalCompositeOperation = 'lighter'; glow(c, x, base - 8 * k, (tod === 'day' ? 30 : 78) * k * fl, 'rgba(255,205,110,A)', tod === 'day' ? 0.25 : 0.7); c.globalCompositeOperation = 'source-over'; }
      c.strokeStyle = '#3A4656'; c.lineWidth = 0.9 * k; for (var i = -1; i <= 1; i++) { c.beginPath(); c.moveTo(x + i * 2.6 * k, top + 2.4 * k); c.lineTo(x + i * 2.6 * k, base - 2.4 * k); c.stroke(); }
    },
    boat: function (c, x, y, k, o, t, tod) {
      var bob = Math.sin(t * 1.7) * 1.4 * k, tilt = Math.sin(t * 1.3) * 0.03;
      c.fillStyle = 'rgba(30,120,170,.55)'; c.beginPath(); c.ellipse(x, y, 52 * k, 9 * k, 0, 0, 7); c.fill();
      c.strokeStyle = 'rgba(255,255,255,.55)'; c.lineWidth = 1.2 * k; for (var i = 0; i < 3; i++) { c.beginPath(); c.ellipse(x + (i - 1) * 6 * k, y + 1 * k, (46 + 4 * Math.sin(t * 1.5 + i)) * k, (7.5 + i) * k, 0, 0.1 * Math.PI, 0.9 * Math.PI); c.stroke(); }
      c.save(); c.translate(x, y - 2 * k + bob); c.rotate(tilt);
      c.fillStyle = '#B5733A'; c.beginPath(); c.moveTo(-34 * k, -10 * k); c.quadraticCurveTo(-30 * k, 6 * k, -10 * k, 8 * k); c.lineTo(12 * k, 8 * k); c.quadraticCurveTo(32 * k, 6 * k, 38 * k, -12 * k); c.lineTo(-34 * k, -10 * k); c.fill();
      c.fillStyle = '#8F5628'; c.beginPath(); c.ellipse(2 * k, -10 * k, 36 * k, 3 * k, 0, 0, 7); c.fill();
      c.fillStyle = '#F3B92B'; c.beginPath(); c.moveTo(-32 * k, -6 * k); c.lineTo(36 * k, -8 * k); c.lineTo(35 * k, -4 * k); c.lineTo(-31 * k, -2 * k); c.fill();
      c.strokeStyle = '#7A5230'; c.lineWidth = 2 * k; c.lineCap = 'round'; c.beginPath(); c.moveTo(-6 * k, -12 * k); c.lineTo(22 * k, 4 * k); c.stroke();
      c.restore();
    },
    key: function (c, x, y, k, o, t, tod) {
      var held = o._held;
      if (!held) { c.fillStyle = 'rgba(15,35,45,.2)'; c.beginPath(); c.ellipse(x, y + 1 * k, 8 * k, 2.2 * k, 0, 0, 7); c.fill(); y -= 3 * k + Math.sin(t * 2.4) * 1.2 * k; }
      c.save(); c.translate(x, y); c.rotate(held ? -0.5 : -0.25);
      c.fillStyle = '#E0A21B'; c.beginPath(); c.arc(-8 * k, 0, 4.4 * k, 0, 7); c.arc(-8 * k, 0, 2 * k, 0, 7, true); c.fill('evenodd');
      c.fillRect(-4 * k, -1.2 * k, 15 * k, 2.4 * k); c.fillRect(7 * k, 0, 2.2 * k, 4.6 * k); c.fillRect(10.6 * k, 0, 2 * k, 3.4 * k);
      c.fillStyle = '#FFE08A'; c.fillRect(-4 * k, -1.2 * k, 15 * k, 0.9 * k); c.restore();
      if (o.state === 'glint' || o.state === 'closed') { var s = Math.max(0, Math.sin(t * 3.2)); c.fillStyle = 'rgba(255,255,255,' + (0.9 * s).toFixed(2) + ')'; c.beginPath(); c.moveTo(x + 6 * k, y - 8 * k * s - 2 * k); c.lineTo(x + 7 * k, y - 2 * k); c.lineTo(x + 12 * k * s + 6 * k, y - 1 * k); c.lineTo(x + 7 * k, y + 0 * k); c.lineTo(x + 6 * k, y + 4 * k * s); c.lineTo(x + 5 * k, y); c.lineTo(x * 0 + x + 0 * k, y - 1 * k); c.lineTo(x + 5 * k, y - 2 * k); c.fill(); }
    }
  };
  var GROUND = { grass: ['#78C464', '#5FA550'], sand: ['#F3DFAE', '#D9BE86'], stone: ['#D3CCBE', '#A9A294'], planks: ['#B98650', '#8C6238'], water: ['#3E9FCF', '#2A7FB0'], none: null };

  function drawGround(c, cx, cy, s, kind) {
    var g = GROUND[kind]; if (!g) return;
    c.save(); c.translate(cx, cy + 14 * s); c.scale(1, 0.26);
    var gr = c.createRadialGradient(0, 0, 40, 0, 0, 640 * s); gr.addColorStop(0, g[0]); gr.addColorStop(0.72, g[1]); gr.addColorStop(1, 'rgba(0,0,0,0)');
    c.globalAlpha = 0.92; c.fillStyle = gr; c.beginPath(); c.arc(0, 0, 640 * s, 0, 7); c.fill(); c.restore();
    if (kind === 'planks') { c.save(); c.globalAlpha = 0.35; c.strokeStyle = '#4C3220'; c.lineWidth = 3; for (var i = -5; i <= 5; i++) { c.beginPath(); c.moveTo(cx + i * 90 * s - 40, cy - 28 * s); c.lineTo(cx + i * 108 * s - 40, cy + 70 * s); c.stroke(); } c.restore(); }
  }

  function drawBubble(c, text, kind, hx, hy, age, color) {
    var pop = ease(age / 0.14) * (1 + 0.05 * Math.sin(age * 9) * Math.exp(-age * 2));
    if (pop <= 0) return;
    var big = text.length <= 2, size = big ? 118 : 46, lines = [text];
    c.font = '800 ' + size + 'px Inter, sans-serif';
    if (!big) { var ws = text.split(' '), best = [text]; if (c.measureText(text).width > 560 && ws.length > 1) { var h = Math.ceil(ws.length / 2); best = [ws.slice(0, h).join(' '), ws.slice(h).join(' ')]; } lines = best; }
    var w = Math.max.apply(null, lines.map(function (l) { return c.measureText(l).width; })) + (big ? 70 : 64), h2 = big ? 150 : lines.length * 56 + 40;
    var bx = Math.max(w / 2 + 24, Math.min(1080 - w / 2 - 24, hx)), by = Math.max(h2 + 330, hy);
    c.save(); c.translate(bx, by); c.scale(pop, pop);
    c.fillStyle = '#fff'; c.strokeStyle = INK; c.lineWidth = 6; c.lineJoin = 'round';
    if (kind === 'thought') {
      c.beginPath(); c.ellipse(0, -h2 / 2 - 34, w / 2, h2 / 2, 0, 0, 7); c.fill(); c.stroke();
      c.beginPath(); c.arc(-12, -26, 15, 0, 7); c.fill(); c.stroke(); c.beginPath(); c.arc(-26, 0, 8, 0, 7); c.fill(); c.stroke();
    } else {
      rr(c, -w / 2, -h2 - 34, w, h2, 34); c.fill(); c.stroke();
      c.beginPath(); c.moveTo(-26, -36); c.lineTo(Math.max(-w / 2 + 40, Math.min(w / 2 - 40, hx - bx)) * 0.5 + 6, 0); c.lineTo(20, -36); c.closePath(); c.fill(); c.stroke();
      c.fillStyle = '#fff'; c.fillRect(-24, -40, 42, 8);
    }
    c.fillStyle = color || INK; c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = '800 ' + size + 'px Inter, sans-serif';
    lines.forEach(function (l, j) { c.fillText(l, 0, -h2 / 2 - 34 + (j - (lines.length - 1) / 2) * 56 + (big ? 6 : 2)); });
    c.restore();
  }

  function drawStage(t, i, p) {
    var c = fx, s = lerp(p._sc[0], p._sc[1], Math.min(1, Math.max(0, (t - p.start) / Math.max(0.2, p.end - p.start))));
    var sh = ease((t - p.start) / Math.max(0.2, p.end - p.start)), jx = shakeCam(t);
    var cx = 540 + lerp(p._shift[0], p._shift[1], sh) + jx[0] * 0.5, cy = 1040 + jx[1] * 0.5, U = UNIT * s, K = BASEK * s;
    var tod = p._time, filt = TOD[tod].actor;
    // soft vignette so the figures read against the busy backdrop
    var vg = c.createRadialGradient(540, 960, 380, 540, 960, 1150); vg.addColorStop(0, 'rgba(8,20,36,0)'); vg.addColorStop(1, 'rgba(8,20,36,.5)'); c.fillStyle = vg; c.fillRect(0, 0, 1080, 1920);
    drawGround(c, cx, cy, s, p._ground);
    var list = [];
    Object.keys(ST.actors).forEach(function (id) {
      var a = ST.actors[id]; if (a.gone) return; if (a.exitAt && t > a.exitAt) { a.gone = true; return; }
      var q = actorPos(a, t); list.push({ y: q[1], a: a, q: q });
    });
    Object.keys(ST.props).forEach(function (id) {
      var o = ST.props[id], q = o.at;
      if (o.move) { var u = ease((t - o.move.t0) / o.move.dur); q = [lerp(o.move.from[0], o.move.to[0], u), lerp(o.move.from[1], o.move.to[1], u)]; }
      var yy = q[1];
      if (o.carry && ST.actors[o.carry]) yy = actorPos(ST.actors[o.carry], t)[1] + 0.02;
      list.push({ y: yy, o: o, q: q });
    });
    list.sort(function (m, n) { return m.y - n.y; });
    var heads = {};
    list.forEach(function (e) {
      var q = e.q, ds = 1 + q[1] * 0.05, k = K * ds, sx = cx + q[0] * U, sy = cy + q[1] * U * 0.55;
      c.save(); c.filter = filt;
      if (e.a) {
        var a = e.a, age = t - a.born; if (age < 0) { c.restore(); return; }
        var pop = ease(age / 0.28), hop = 0, off = 0, frozen = false, tA = t;
        a.beats.forEach(function (b) { var d = t - b.t0;
          if (b.kind === 'jump' && d >= 0 && d < 0.5) hop += Math.sin(Math.PI * d / 0.5) * 34 * k / 4; else if (b.kind === 'jump2' && d >= 0 && d < 0.9) hop += Math.abs(Math.sin(Math.PI * d / 0.45)) * 30 * k / 4;
          else if (b.kind === 'shake' && d >= 0 && d < 0.75) off += Math.sin(d * 58) * 7 * k / 4 * (1 - d / 0.75);
          else if (b.kind === 'freeze' && d >= 0 && d < 1.6) { frozen = true; tA = b.t0; } });
        if (frozen) c.filter = 'saturate(0.35) brightness(1.15) ' + (filt === 'none' ? '' : filt);
        c.globalAlpha = pop; c.translate(sx + off, 0); if (a.face < 0) c.scale(-1, 1);
        var moving = actorMoving(a, t) && !frozen, talk = p._speaker === a.id && t >= p.start && t <= p.end && !frozen;
        var hy = X.drawChar(c, 0, sy - hop, k * (0.75 + 0.25 * pop), STAFF[a.id], { t: tA, walk: moving, talk: talk, dir: 1, ph: a.order * 1.7 });
        heads[a.id] = [sx + off, sy - hop - 42 * k, k];
        c.restore();
        if (age < 2.0 && p._stage && TL.names !== false) {      // name tag for the first two seconds
          var nm = STAFF[a.id].name + '  ·  ' + STAFF[a.id].role; c.font = '800 30px Inter, sans-serif'; var nw = c.measureText(nm).width + 40, na = Math.min(1, age / 0.25, (2.0 - age) / 0.3);
          c.save(); c.globalAlpha = na; c.fillStyle = '#fff'; rr(c, sx - nw / 2, sy + 24, nw, 50, 25); c.fill(); c.fillStyle = STAFF[a.id].color; c.fillRect(sx - nw / 2 + 18, sy + 44, 10, 10);
          text(nm, sx + 10, sy + 50, 28, INK, 800); c.restore();
        }
      } else {
        var o = e.o, st = o.state;
        if (o.flipAt !== null && o.flipAt !== undefined && t >= o.flipAt) st = { open: 'closed', closed: 'open', lit: 'off', off: 'lit' }[o.state] || o.state;
        var oo = { state: st, _held: false }, kk = k * o.scale, px = sx, py = sy;
        if (o.carry && ST.actors[o.carry]) {
          var A = ST.actors[o.carry], aq = actorPos(A, t), ak = K * (1 + aq[1] * 0.05); oo._held = true;
          px = cx + aq[0] * U + (A.face || 1) * 9 * ak; py = cy + aq[1] * U * 0.55 - 15 * ak; kk = ak * o.scale * (o.kind === 'lantern' ? 0.8 : 0.7);
        }
        c.globalAlpha = Math.min(1, (t - o.born) / 0.25 + 0.001);
        PROPS[o.kind] && PROPS[o.kind](c, px, py, kk, oo, t, tod);
        c.restore();
      }
    });
    (p._bubbles || []).forEach(function (b) {
      if (t < b.t0 || t > b.t1 || !heads[b.who]) return;
      var h = heads[b.who]; drawBubble(c, b.text, b.kind, h[0] + 20, h[1] - 18 * h[2] / 4, t - b.t0, STAFF[b.who].color);
    });
  }

  function rr(c, x, y, w, h, r) { c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath(); }
  function text(s, x, y, size, col, weight, align) { fx.font = (weight || 800) + ' ' + size + 'px Inter, sans-serif'; fx.fillStyle = col; fx.textAlign = align || 'center'; fx.textBaseline = 'middle'; fx.fillText(s, x, y); }
  function panel(y, h, alpha) { fx.save(); fx.globalAlpha = alpha; fx.fillStyle = PANEL; rr(fx, 60, y, 960, h, 36); fx.fill(); fx.lineWidth = 4; fx.strokeStyle = 'rgba(243,185,43,.9)'; fx.stroke(); fx.restore(); }
  function fmt(n) { return Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ','); }

  /* ---- graphics scenes: u = seconds into the phrase, p = 0..1 ---- */
  var dots = (function () { var r = rnd(7), a = []; for (var i = 0; i < 45 * 33; i++) a.push(r()); return a; })();
  var SCENES = {
    ledger: function (u, p, ph) {
      var al = ease(u / 0.5); panel(400, 620, al); fx.save(); fx.globalAlpha = al;
      text("PENNY'S LEDGER", 540, 480, 44, GOLD, 800);
      fx.fillStyle = 'rgba(255,255,255,.14)'; for (var i = 0; i < 4; i++) { rr(fx, 130, 540 + i * 56, 820, 14, 7); fx.fill(); }
      text('$0.00', 540, 830, 230, '#fff', 800);
      text('earned so far', 540, 960, 40, '#9CC4DD', 600); fx.restore();
    },
    count: function (u, p, ph) {
      var al = ease(u / 0.5); panel(380, 760, al); fx.save(); fx.globalAlpha = al;
      var n = 135101 * ease(Math.min(1, u / ((ph.end - ph.start) * 0.8)));
      var cols = 45, rows = 28, shown = n / 135101 * cols * rows, gx = 130, gy = 440, cell = 18.2;
      for (var i = 0; i < cols * rows; i++) { if (i > shown) break; fx.fillStyle = dots[i] > 0.5 ? '#6FD3EA' : '#CBEFF7'; fx.fillRect(gx + (i % cols) * cell, gy + Math.floor(i / cols) * cell, 12, 12); }
      text(fmt(n), 540, 1010, 130, '#fff', 800); text('tools on one software marketplace', 540, 1100, 38, '#9CC4DD', 600); fx.restore();
    },
    niche: function (u, p) {
      var al = ease(u / 0.4); panel(380, 760, al); fx.save(); fx.globalAlpha = al;
      var cols = 45, rows = 28, gx = 130, gy = 440, cell = 18.2, pick = 14 * cols + 29;
      for (var i = 0; i < cols * rows; i++) { if (i === pick) continue; fx.fillStyle = 'rgba(160,215,235,0.35)'; fx.fillRect(gx + (i % cols) * cell, gy + Math.floor(i / cols) * cell, 12, 12); }
      var px = gx + (pick % cols) * cell + 6, py = gy + Math.floor(pick / cols) * cell + 6, k = ease((u - 0.6) / 0.8), pulse = 1 + 0.2 * Math.sin(u * 6);
      fx.fillStyle = GOLD; fx.beginPath(); fx.arc(px, py, (8 + 26 * k) * pulse, 0, 7); fx.fill();
      if (k > 0) { fx.globalAlpha = al * k; rr(fx, 190, 1010, 700, 100, 24); fx.fillStyle = GOLD; fx.fill(); text('bulk email checker', 540, 1060, 54, INK, 800); }
      fx.restore();
    },
    test: function (u, p, ph, blocked) {
      var al = ease(u / 0.4); panel(380, 760, al); fx.save(); fx.globalAlpha = al;
      // 11 mail servers on the right, gate in the middle
      var sx = 700, sy = 470;
      for (var i = 0; i < 11; i++) {
        var x = sx + (i % 3) * 100, y = sy + Math.floor(i / 3) * 112;
        fx.fillStyle = '#E8F4F9'; rr(fx, x, y, 80, 80, 12); fx.fill(); fx.fillStyle = '#6FA8C4'; fx.fillRect(x + 12, y + 14, 56, 12); fx.fillRect(x + 12, y + 36, 56, 12);
        fx.fillStyle = blocked ? '#8A9BA8' : '#6BE29A'; fx.beginPath(); fx.arc(x + 62, y + 62, 6, 0, 7); fx.fill();
      }
      var gx = 560; fx.fillStyle = blocked ? CORAL : '#8FA7B6'; rr(fx, gx, 470, 30, 480, 8); fx.fill();
      text('PORT', gx + 15, 410, 34, blocked ? '#FF9C86' : '#9CC4DD', 800);
      // envelopes try, bounce
      var r = rnd(3);
      for (var j = 0; j < 6; j++) {
        var ph2 = ((u * 0.7 + j / 6) % 1), yy = 500 + (j * 83) % 440, ex = 140 + ph2 * (gx - 200 - 140 + 60);
        var bounce = ph2 > 0.88 ? (ph2 - 0.88) * 8 * 90 : 0;
        var xx = Math.min(ex, gx - 70) - bounce * 0.3;
        fx.fillStyle = '#fff'; rr(fx, xx, yy, 62, 42, 6); fx.fill(); fx.strokeStyle = '#6FA8C4'; fx.lineWidth = 3; fx.beginPath(); fx.moveTo(xx + 3, yy + 5); fx.lineTo(xx + 31, yy + 26); fx.lineTo(xx + 59, yy + 5); fx.stroke();
      }
      text('email checker', 250, 1010, 36, '#9CC4DD', 700); text('11 mail servers', 800, 1010, 36, '#9CC4DD', 700);
      if (blocked) { var k = ease(u / 0.5); fx.globalAlpha = al * k; rr(fx, 230, 690, 620, 200, 30); fx.fillStyle = 'rgba(14,38,64,.96)'; fx.fill(); fx.lineWidth = 5; fx.strokeStyle = CORAL; fx.stroke();
        text('0 of 11', 540, 770, 110, '#fff', 800); text('reachable', 540, 850, 44, '#FF9C86', 700); }
      fx.restore();
    },
    cost: function (u, p) {
      var al = ease(u / 0.4); panel(480, 520, al); fx.save(); fx.globalAlpha = al;
      text('COST OF FINDING OUT', 540, 560, 40, GOLD, 800);
      text('< ½¢', 540, 760, 220, '#fff', 800);
      var b = 1 + 0.05 * Math.sin(u * 5); fx.fillStyle = GOLD; fx.beginPath(); fx.arc(540, 925, 28 * b, 0, 7); fx.fill(); fx.fillStyle = '#B97F00'; fx.beginPath(); fx.arc(540, 925, 16 * b, 0, 7); fx.fill();
      fx.restore();
    },
    question: function (u, p) {
      var k = ease(u / 1.0); fx.save(); fx.globalAlpha = 0.95 * k;
      text('?', 540, 640 - 14 * Math.sin(u * 2), 420, '#fff', 800); fx.restore();
    }
  };
  SCENES.test_blocked = function (u, p, ph) { SCENES.test(u + 2, p, ph, true); };

  function drawCaption(t) {
    var P = TL.phrases;
    for (var i = 0; i < P.length; i++) for (var j = 0; j < P[i].caps.length; j++) {
      var c = P[i].caps[j];
      if (t >= c.start && t < c.end) {
        var size = 92; fx.font = '800 ' + size + 'px Inter, sans-serif';
        var w = fx.measureText(c.text).width; if (w > 900) { size = Math.floor(size * 900 / w); fx.font = '800 ' + size + 'px Inter, sans-serif'; w = fx.measureText(c.text).width; }
        var pop = ease((t - c.start) / 0.09); var bw = w + 70, bh = size + 56, y = CAP_Y;
        fx.save(); fx.translate(540, y); fx.scale(0.94 + 0.06 * pop, 0.94 + 0.06 * pop);
        fx.fillStyle = 'rgba(10,22,40,0.84)'; rr(fx, -bw / 2, -bh / 2, bw, bh, 28); fx.fill();
        fx.lineJoin = 'round'; fx.lineWidth = 10; fx.strokeStyle = '#0A1628'; fx.textAlign = 'center'; fx.textBaseline = 'middle';
        fx.strokeText(c.text, 0, 4); fx.fillStyle = '#fff'; fx.fillText(c.text, 0, 4); fx.restore();
        return;
      }
    }
  }
  function drawHeader() {
    fx.font = '800 34px Inter, sans-serif'; var t1 = 'LOOSE CHANGE ISLAND  ·  EP. ' + TL.episode, w1 = fx.measureText(t1).width + 44;
    fx.fillStyle = 'rgba(10,22,40,.82)'; rr(fx, 48, 244, w1, 62, 31); fx.fill(); text(t1, 48 + w1 / 2, 276, 34, GOLD, 800);
    fx.font = '700 30px Inter, sans-serif'; var t2 = 'Made with AI', w2 = fx.measureText(t2).width + 40;
    fx.fillStyle = 'rgba(255,255,255,.92)'; rr(fx, 1032 - w2, 248, w2, 54, 27); fx.fill(); text(t2, 1032 - w2 / 2, 276, 30, INK, 700);
  }

  function actions(i) {
    var p = TL.phrases[i];
    if (done[i]) return; done[i] = 1;
    stageEnter(i);
    if (p._stage) return;
    (p.act || []).forEach(function (a) {
      if (a[0] === 'walk') World.walkTo(a[1], a[2]); else if (a[0] === 'home') World.goHome(a[1]);
      else if (a[0] === 'react') World.react(a[1], a[2]); else if (a[0] === 'send') World.send(a[1], a[2], a[3]);
    });
  }
  function step() { var cb = rafCb; rafCb = null; stepN++; if (cb) cb(stepN * 1000 / TL.fps + 1000); }
  function applyLook(i, t) {
    var p = TL.phrases[i], T = TOD[p._time], pv = TOD[p._prev._time];
    X.setNight(T.night);
    tint.style.background = T.tint;
    tint.style.opacity = String(lerp(i === 0 ? T.a : (pv.tint === T.tint ? T.a : pv.a * 0.4), T.a, ease((t - p.start) / 0.7)));
    var f = p._stage ? 'blur(7px) saturate(1.05)' : 'none'; if (map.style.filter !== f) map.style.filter = f;
    X.IDS.forEach(function (id) { X.chars[id].hidden = !!p._stage; });
  }

  window.startClip = function (tl) {
    TL = tl;
    var ov = document.getElementById('overlay');
    World.init({ canvas: document.getElementById('scene'), overlay: ov, map: map, onSelect: null });
    X.IDS = World.IDS;
    for (var k = 0; k < 90; k++) step();             // let the island settle
    prepare();
  };
  window.renderFrame = function (t) {
    step();
    var i = phraseAt(t); actions(i); applyLook(i, t); camAt(t, i);
    var p = TL.phrases[i];
    document.querySelectorAll('.sign').forEach(function (b) { b.classList.toggle('show', !p._stage && p.fx !== 'ledger' && (p.signs || []).indexOf(b.dataset.id) >= 0); });
    fx.clearRect(0, 0, 1080, 1920);
    var u = Math.max(0, t - p.start), dur = p.end - p.start;
    if (p._stage) drawStage(t, i, p);
    if (p.fx && SCENES[p.fx]) SCENES[p.fx](u, Math.min(1, u / dur), p);
    drawHeader(); drawCaption(t);
    if (t > TL.total - 0.5) { fx.fillStyle = 'rgba(10,22,40,' + (1 - (TL.total - t) / 0.5) + ')'; fx.fillRect(0, 0, 1080, 1920); }
  };
})();
