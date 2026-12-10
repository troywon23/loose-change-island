/* Per-frame compositor: moves the camera over the island, runs scripted actions, draws graphics, captions and labels. */
(function () {
  var World = window.World, STAFF = World.STAFF;
  var fx = document.getElementById('fx').getContext('2d'), map = document.getElementById('map');
  var TL, tNow = 0, stepN = 0, done = {};
  var MAPW = 1620, S0 = 1.5, OX = 810, OY = 78 + (2880 - 150) / 2 - 243 * 1.5;   // mirrors world.js layout()
  var INK = '#15324A', GOLD = '#F3B92B', CORAL = '#E2533A', PANEL = 'rgba(14,38,64,0.96)';
  function ease(k) { k = Math.max(0, Math.min(1, k)); return k * k * (3 - 2 * k); }
  function lerp(a, b, k) { return a + (b - a) * k; }
  function rnd(seed) { var a = seed | 0; return function () { a = a + 0x6D2B79F5 | 0; var t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

  function target(at) {              // screen-independent map pixel of a staff home or tile
    var x, y, z = 40;
    if (typeof at === 'string') { x = STAFF[at].home[0]; y = STAFF[at].home[1]; z = STAFF[at].top * 0.45; } else { x = at[0]; y = at[1]; }
    return [OX + (x - y) * 32 * S0, OY + ((x + y) * 16 - z) * S0];
  }
  function camAt(t, i) {
    var P = TL.phrases, p = P[i], prev = P[Math.max(0, i - 1)], u = t - p.start, dur = p.end - p.start;
    var a = target(prev.cam.at), b = target(p.cam.at), e = i === 0 ? 1 : ease(u / 1.1);
    var z = lerp(i === 0 ? p.cam.zoom[0] : prev.cam.zoom[1], lerp(p.cam.zoom[0], p.cam.zoom[1], Math.min(1, u / dur)), e);
    var m = [lerp(a[0], b[0], e), lerp(a[1], b[1], e)];
    var tx = Math.min(0, Math.max(1080 - MAPW * z, 540 - z * m[0])), ty = Math.min(0, Math.max(1920 - 2880 * z, 800 - z * m[1]));
    map.style.transform = 'translate(' + tx + 'px,' + ty + 'px) scale(' + z + ')';
  }
  function phraseAt(t) { var P = TL.phrases, k = 0; for (var i = 0; i < P.length; i++) if (t >= P[i].start - 0.05) k = i; return k; }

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
      var c = P[i].caps[j]; var end = j === P[i].caps.length - 1 ? c.end : P[i].caps[j + 1].start;
      if (t >= c.start && t < Math.max(end, c.end - 0.001)) {
        var size = 92; fx.font = '800 ' + size + 'px Inter, sans-serif';
        var w = fx.measureText(c.text).width; if (w > 900) { size = Math.floor(size * 900 / w); fx.font = '800 ' + size + 'px Inter, sans-serif'; w = fx.measureText(c.text).width; }
        var pop = ease((t - c.start) / 0.09); var bw = w + 70, bh = size + 56, y = 1290;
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
    (p.act || []).forEach(function (a) {
      if (a[0] === 'walk') World.walkTo(a[1], a[2]); else if (a[0] === 'home') World.goHome(a[1]);
      else if (a[0] === 'react') World.react(a[1], a[2]); else if (a[0] === 'send') World.send(a[1], a[2], a[3]);
    });
  }
  function step() { var cb = rafCb; rafCb = null; stepN++; if (cb) cb(stepN * 1000 / TL.fps + 1000); }

  window.startClip = function (tl) {
    TL = tl;
    var ov = document.getElementById('overlay');
    World.init({ canvas: document.getElementById('scene'), overlay: ov, map: map, onSelect: null });
    for (var k = 0; k < 90; k++) step();             // let the island settle
  };
  window.renderFrame = function (t) {
    step();
    var i = phraseAt(t); actions(i); camAt(t, i);
    var p = TL.phrases[i];
    document.querySelectorAll('.sign').forEach(function (b) { b.classList.toggle('show', p.fx !== 'ledger' && (p.signs || []).indexOf(b.dataset.id) >= 0); });
    fx.clearRect(0, 0, 1080, 1920);
    var u = Math.max(0, t - p.start), dur = p.end - p.start;
    if (p.fx && SCENES[p.fx]) SCENES[p.fx](u, Math.min(1, u / dur), p);
    drawHeader(); drawCaption(t);
    if (t > TL.total - 0.5) { fx.fillStyle = 'rgba(10,22,40,' + (1 - (TL.total - t) / 0.5) + ')'; fx.fillRect(0, 0, 1080, 1920); }
  };
})();
