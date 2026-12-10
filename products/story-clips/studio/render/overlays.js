// overlays.js - overlays (label, words, counter, meter) and the 10 core effects. Owner: render track, core.
// Loaded after captions.js and before sets.js (an addition to the load order of STUDIO_SPEC.md 6.5 item 6).
// Overlays are drawn in full-size screen pixels over the scene and under the captions. All text is 48 px or larger.
// Everything stays inside x 5%..88% and below the top 10% of the frame.
// Effects registered here follow the plug-in rules in stage.js: world effects get stage units, screen effects pixels.
(function (S) {
  'use strict';
  var V = S.V, W = S.W, H = S.H, P = S.pal, PI = Math.PI, FONT = S.FONT;
  var SAFE_X0 = 0.05 * W, SAFE_X1 = 0.88 * W, SAFE_Y0 = 0.105 * H;

  function otext(c, str, x, y, size, fill, ow, weight) {
    c.save(); c.font = (weight || 900) + ' ' + size + 'px ' + FONT; c.textAlign = 'center'; c.textBaseline = 'middle';
    c.lineJoin = 'round';
    if (ow) { c.lineWidth = ow * 2; c.strokeStyle = P.ink; c.strokeText(str, x, y + size * 0.04); }
    c.fillStyle = fill; c.fillText(str, x, y + size * 0.04); c.restore();
    c.save(); c.font = (weight || 900) + ' ' + size + 'px ' + FONT; var w = c.measureText(str).width; c.restore();
    S._texts.push({ what: S._what || 'overlay', text: str, box: [Math.round(x - w / 2), Math.round(y - size / 2), Math.round(w), Math.round(size)], font_px: Math.round(size) });
    return w;
  }
  function width(c, str, size, weight) { c.save(); c.font = (weight || 900) + ' ' + size + 'px ' + FONT; var w = c.measureText(str).width; c.restore(); return w; }
  function clampX(x, w) { return S.clamp(x, SAFE_X0 + w / 2, SAFE_X1 - w / 2); }
  function anchorAbove(scene, cam, on) {
    var it = on && scene.byId[on]; if (!it) return null;
    if (it.isChar) {
      if (it.R.silhouette) return null;
      var hd = S.rigHead(it.R); var p = S.toScreen(cam, hd.cx, hd.top);
      return { x: p[0], y: p[1] };
    }
    var b = it.box; var q = S.toScreen(cam, b[0] + b[2] / 2, b[1]); return { x: q[0], y: q[1] };
  }
  // move a box [x-w/2, y-h/2, w, h] up above any face it touches (faces of this frame are already drawn)
  function avoidFaces(x, y, w, h) {
    var fs = S._faces || [];
    for (var pass = 0; pass < 3; pass++) {
      var hit = null;
      fs.forEach(function (f) { var b = f.features; if (x - w / 2 < b[0] + b[2] && b[0] < x + w / 2 && y - h / 2 < b[1] + b[3] + 10 && b[1] - 10 < y + h / 2) hit = hit && hit[1] < b[1] ? hit : b; });
      if (!hit) break;
      var ny = hit[1] - 18 - h / 2;
      if (ny < SAFE_Y0 + h / 2) { ny = SAFE_Y0 + h / 2; if (ny === y) break; }
      y = ny;
    }
    return y;
  }
  function popK(T, start) { var k = (T - start) * S.FPS / 6; return k >= 1 ? 1 : S.easeBack(k); }
  function lumText(col) { return S.lum(col) > 0.55 ? P.ink : P.cream; }
  function fmt(v, dec) {
    var s = v.toFixed(dec || 0), parts = s.split('.');
    parts[0] = parts[0].replace(/\B(?=(\d{3})+(?!\d))/g, ',');
    return parts.join('.');
  }

  var OV = {
    label: function (c, o, T, scene, cam) {
      var a = anchorAbove(scene, cam, o.on); if (!a) a = { x: 0.47 * W, y: 0.25 * H };
      var size = 60, w = width(c, o.text, size) + 56, h = size + 34;
      var x = clampX(a.x, w), y = Math.max(SAFE_Y0 + h / 2, a.y - h / 2 - 34 + 5 * Math.sin(T * 3));
      if (scene.byId[o.on] && scene.byId[o.on].isProp) y = avoidFaces(x, y, w, h + 20);
      var s = popK(T, o.start), col = o.color || P.cream;
      c.save(); c.translate(x, y); c.scale(s, s);
      c.fillStyle = col; c.strokeStyle = P.ink; c.lineWidth = 7; c.lineJoin = 'round';
      c.beginPath(); S.rr(c, -w / 2, -h / 2, w, h, 22); c.moveTo(-14, h / 2); c.lineTo(0, h / 2 + 20); c.lineTo(14, h / 2); c.fill(); c.stroke();
      c.fillStyle = col; c.fillRect(-12, h / 2 - 6, 24, 8);
      c.restore();
      S._what = 'label'; otext(c, o.text, x, y, size * s, lumText(col), 0);
    },
    words: function (c, o, T) {
      var style = o.style || 'title', y = o.pos === 'center' ? 0.42 * H : 0.21 * H, x = 0.47 * W;
      var maxW = 0.78 * W, k = (T - o.start) * S.FPS;
      S._what = 'words';
      if (style === 'stamp') {
        var size = Math.min(150, maxW / (width(c, o.text, 100) / 100) * 0.86), w = width(c, o.text, size) + 70, h = size + 50;
        y = avoidFaces(x, y, w, h); var s = k < 5 ? 1.7 - 0.7 * S.easeOut(k / 5) : 1;
        c.save(); c.translate(x, y); c.rotate(-0.12); c.scale(s, s);
        c.fillStyle = S.rgba(P.cream, 0.92); c.strokeStyle = P.coral_dark; c.lineWidth = 12; c.lineJoin = 'round';
        c.beginPath(); S.rr(c, -w / 2, -h / 2, w, h, 16); c.fill(); c.stroke();
        c.lineWidth = 4; c.beginPath(); S.rr(c, -w / 2 + 14, -h / 2 + 14, w - 28, h - 28, 10); c.stroke();
        c.restore();
        c.save(); c.translate(x, y); c.rotate(-0.12); c.scale(s, s); otext(c, o.text, 0, 0, size, P.coral_dark, 0); c.restore();
        return;
      }
      if (style === 'shout') {
        var sz = Math.min(190, maxW / (width(c, o.text, 100) / 100));
        y = avoidFaces(x, y, width(c, o.text, sz), sz * 1.05);
        var sk = k < 8 ? 1.35 - 0.35 * S.easeOut(k / 8) : 1, j = k < 12 ? (12 - k) * 1.2 : 0;
        c.save(); c.translate(x + j * Math.sin(k * 2.1), y + j * Math.cos(k * 1.7)); c.rotate(-0.05); c.scale(sk, sk);
        otext(c, o.text, 0, 0, sz, P.gold, 14); c.restore();
        return;
      }
      if (style === 'whisper') {
        var sw = Math.min(84, maxW / (width(c, o.text, 100, 700) / 100));
        y = avoidFaces(x, y, width(c, o.text, sw, 700), sw);
        c.save(); c.globalAlpha = S.clamp(k / 8, 0, 1); otext(c, o.text, x, y, sw, P.cream, 8, 700); c.restore();
        return;
      }
      // title: ink letters on a cream card
      var st = Math.min(120, (maxW - 60) / (width(c, o.text, 100) / 100)), tw2 = width(c, o.text, st) + 60, th = st + 44;
      y = avoidFaces(x, y, tw2, th); var ts = popK(T, o.start);
      c.save(); c.translate(x, y); c.scale(ts, ts); c.fillStyle = P.cream; c.strokeStyle = P.ink; c.lineWidth = 8; c.lineJoin = 'round';
      c.beginPath(); S.rr(c, -tw2 / 2, -th / 2, tw2, th, 26); c.fill(); c.stroke(); c.restore();
      c.save(); c.translate(x, y); c.scale(ts, ts); otext(c, o.text, 0, 0, st, P.ink, 0); c.restore();
    },
    counter: function (c, o, T, scene, cam) {
      var k = S.ease((T - o.start) / Math.max(0.05, o.end - o.start) * 1.15);
      var v = o.from + (o.to - o.from) * k;
      var str = (o.prefix || '') + fmt(v, o.decimals || 0) + (o.suffix || '');
      var full = (o.prefix || '') + fmt(Math.max(Math.abs(o.from), Math.abs(o.to)), o.decimals || 0) + (o.suffix || '');
      var size = Math.min(124, 0.74 * W / (width(c, full, 100) / 100));
      var a = anchorAbove(scene, cam, o.on), titleH = o.title ? 64 : 0;
      var w = width(c, full, size) + 64, h = size + 36 + titleH;
      var x = a ? clampX(a.x, w) : 0.47 * W, y = a ? Math.max(SAFE_Y0 + h / 2, a.y - h / 2 - 30) : 0.19 * H;
      y = avoidFaces(x, Math.max(SAFE_Y0 + h / 2, y), w, h);
      var s = popK(T, o.start), col = o.color || P.gold;
      c.save(); c.translate(x, y); c.scale(s, s);
      c.fillStyle = S.rgba(P.ink, 0.78); c.beginPath(); S.rr(c, -w / 2, -h / 2, w, h, 30); c.fill();
      c.restore();
      c.save(); c.translate(x, y); c.scale(s, s);
      S._what = 'counter';
      if (o.title) otext(c, o.title, 0, -h / 2 + 40, 50, P.cream, 0, 800);
      otext(c, str, 0, titleH / 2 + 2, size, col, 8);
      c.restore();
    },
    meter: function (c, o, T, scene, cam) {
      var k = S.ease((T - o.start) / Math.max(0.05, o.end - o.start) * 1.15);
      var lv = S.clamp(o.from + (o.to - o.from) * k, 0, 1);
      var w = 600, bh = 58, titleH = o.title ? 70 : 0, h = bh + titleH;
      var a = anchorAbove(scene, cam, o.on);
      var x = a ? clampX(a.x, w + 40) : 0.47 * W, y = a ? a.y - h / 2 - 30 : 0.19 * H;
      y = avoidFaces(x, Math.max(SAFE_Y0 + h / 2, y), w + 40, h);
      var col = o.color || P.coral, s = popK(T, o.start);
      c.save(); c.translate(x, y); c.scale(s, s);
      S._what = 'meter';
      if (o.title) otext(c, o.title, -w / 2 + width(c, o.title, 54, 900) / 2, -h / 2 + 28, 54, P.cream, 8);
      var by = -h / 2 + titleH;
      c.fillStyle = P.cream; c.strokeStyle = P.ink; c.lineWidth = 8; c.lineJoin = 'round';
      c.beginPath(); S.rr(c, -w / 2, by, w, bh, bh / 2); c.fill(); c.stroke();
      if (lv > 0.01) { c.fillStyle = col; c.beginPath(); S.rr(c, -w / 2 + 7, by + 7, Math.max(bh - 14, (w - 14) * lv), bh - 14, (bh - 14) / 2); c.fill(); }
      c.restore();
    }
  };

  S.drawOverlays = function (c, sh, T, scene, cam) {
    (sh.overlays || []).forEach(function (o) {
      if (T < o.start - 1e-6 || T >= o.end - 1e-6) return;
      var fn = OV[o.type]; if (fn) fn(c, o, T, scene, cam);
    });
  };

  // ---- core effects ------------------------------------------------------------------------------------------------
  S.effect('flash', { layer: 'screen', draw: function (c, o) {
    var u = o.t - (o.e.start - (o.T - o.t)) ; var a = S.clamp(1 - (o.T - o.e.start) / 0.3, 0, 1) * o.strength;
    if (a <= 0) return; c.globalAlpha = a; c.fillStyle = o.color || '#FFFFFF'; c.fillRect(0, 0, W, H);
  } });
  S.effect('glow', { layer: 'world', draw: function (c, o) {
    var col = o.color || P.gold_light, pulse = 1 + 0.06 * Math.sin(o.T * 4);
    if (o.target) {
      var b = o.target, r = Math.max(b.w, b.h) * 1.05 * pulse;
      S.light(c, b.x + b.w / 2, b.y + b.h / 2, r, col, 0.65 * o.strength);
      var rr = S.rand('glow-rays');
      c.save(); c.globalCompositeOperation = 'screen'; c.globalAlpha = 0.35 * o.strength; c.fillStyle = col;
      c.translate(b.x + b.w / 2, b.y + b.h / 2); c.rotate(o.T * 0.3);
      for (var i = 0; i < 10; i++) { c.rotate(PI / 5); c.beginPath(); c.moveTo(0, 0); c.lineTo(r * 1.2, -r * 0.08); c.lineTo(r * 1.2, r * 0.08); c.closePath(); c.fill(); }
      c.restore();
    } else {
      var cam = o.cam; // a warm room glow around the middle of the picture
      var cx = cam.cx, cy = cam.cy, r2 = 0.6 * H / cam.ppu;
      S.light(c, cx, cy, r2, col, 0.38 * o.strength * pulse);
    }
  } });
  function fall(o, n, seed, fn) { var r = S.rand(seed); for (var i = 0; i < n; i++) fn(r(), r(), r(), r(), i); }
  S.effect('rain', { layer: 'screen', draw: function (c, o) {
    c.strokeStyle = S.rgba('#9CC7DA', 0.8 * o.strength); c.lineWidth = 6; c.lineCap = 'round';
    c.beginPath();
    fall(o, 110, 'rain', function (a, b, d) {
      var sp = 1700 + d * 900, x = a * (W + 300) - 150, y = ((b * (H + 300) + o.T * sp) % (H + 300)) - 150;
      c.moveTo(x, y); c.lineTo(x - 18, y + 70);
    });
    c.stroke();
  } });
  S.effect('snow', { layer: 'screen', draw: function (c, o) {
    c.fillStyle = S.rgba(P.cream, 0.9 * o.strength);
    fall(o, 80, 'snow', function (a, b, d, e) {
      var x = a * W + Math.sin(o.T * (0.8 + d) + e * 6) * 40, y = ((b * (H + 100) + o.T * (120 + d * 120)) % (H + 100)) - 50;
      c.beginPath(); c.arc(x, y, 6 + d * 9, 0, PI * 2); c.fill();
    });
  } });
  S.effect('confetti', { layer: 'screen', draw: function (c, o) {
    var cols = [P.gold, P.coral, P.teal, P.rose, P.sky, P.leaf];
    fall(o, 90, 'confetti', function (a, b, d, e, i) {
      var x = a * W + Math.sin(o.T * 2 + e * 9) * 50, y = ((b * (H + 200) + o.T * (380 + d * 300)) % (H + 200)) - 100;
      c.save(); c.translate(x, y); c.rotate(o.T * (2 + d * 4) + e * 6); c.scale(1, Math.cos(o.T * 5 + e * 7));
      c.fillStyle = cols[i % cols.length]; c.fillRect(-13, -7, 26, 14); c.restore();
    });
  } });
  S.effect('darken', { layer: 'screen', draw: function (c, o) {
    var g = c.createRadialGradient(0.47 * W, 0.36 * H, 0.1 * H, 0.47 * W, 0.4 * H, 0.8 * H);
    g.addColorStop(0, S.rgba(P.ink, 0.35 * o.strength)); g.addColorStop(1, S.rgba(P.ink, 0.85 * o.strength));
    c.fillStyle = g; c.fillRect(0, 0, W, H);
  } });
  S.effect('vignette', { layer: 'screen', draw: function (c, o) {
    var g = c.createRadialGradient(0.47 * W, 0.4 * H, 0.32 * H, 0.47 * W, 0.42 * H, 0.85 * H);
    g.addColorStop(0, S.rgba(P.ink, 0)); g.addColorStop(1, S.rgba(P.ink, 0.6 * o.strength));
    c.fillStyle = g; c.fillRect(0, 0, W, H);
  } });
  S.effect('spotlight', { layer: 'screen', draw: function (c, o) {
    var b = o.target || { x: 0.3 * W, y: 0.25 * H, w: 0.34 * W, h: 0.3 * H };
    var cx = b.x + b.w / 2, cy = b.y + b.h / 2, rx = Math.max(b.w, b.h) * 0.9;
    c.fillStyle = S.rgba(P.ink, 0.62 * o.strength);
    c.beginPath(); c.rect(0, 0, W, H); c.ellipse(cx, cy + rx * 0.3, rx, rx * 1.4, 0, 0, PI * 2); c.fill('evenodd');
    var g = c.createRadialGradient(cx, cy, 0, cx, cy, rx * 1.2);
    g.addColorStop(0, S.rgba(P.cream, 0.22 * o.strength)); g.addColorStop(1, S.rgba(P.cream, 0));
    c.fillStyle = g; c.fillRect(cx - rx * 1.3, cy - rx * 1.3, rx * 2.6, rx * 2.6);
  } });
  S.effect('speed_lines', { layer: 'screen', draw: function (c, o) {
    var r = S.rand('speed' + o.f), cx = 0.47 * W, cy = 0.38 * H;
    c.fillStyle = S.rgba(P.navy, 0.32 * o.strength);
    for (var i = 0; i < 46; i++) {
      var a = r() * PI * 2, r0 = 0.30 * H + r() * 0.1 * H, r1 = 1.2 * H, w = 0.006 + r() * 0.012;
      c.beginPath(); c.moveTo(cx + Math.cos(a) * r0, cy + Math.sin(a) * r0);
      c.lineTo(cx + Math.cos(a - w) * r1, cy + Math.sin(a - w) * r1); c.lineTo(cx + Math.cos(a + w) * r1, cy + Math.sin(a + w) * r1); c.closePath(); c.fill();
    }
  } });
  S.effect('sparkles', { layer: 'screen', draw: function (c, o) {
    var b = o.target || { x: 0.1 * W, y: 0.12 * H, w: 0.75 * W, h: 0.45 * H };
    fall(o, 16, 'sparkles', function (a, d, e) {
      var tw = 0.45 + 0.55 * Math.abs(Math.sin(o.T * 3 + e * 10)), x = b.x - 40 + a * (b.w + 80), y = b.y - 40 + d * (b.h + 80), r = (26 + e * 40) * tw;
      if (r < 2) return;
      c.fillStyle = P.gold_light; c.strokeStyle = P.ink; c.lineWidth = 4; c.lineJoin = 'round';
      c.beginPath();
      for (var i = 0; i < 8; i++) { var an = i * PI / 4, rr = i % 2 ? r * 0.3 : r; c.lineTo(x + Math.cos(an) * rr, y + Math.sin(an) * rr); }
      c.closePath(); c.fill(); c.stroke();
    });
  } });
})(window.Studio);
