// characters.js - the "paper people" rig. Owner: render track, core.
//
// What is here: the figure (head, pear body, stubby limbs, mitten hands), all 26 expressions and 7 face extras,
// 19 poses, 17 actions, blinking, breathing and talking, facing front / left / right / back, and the core
// hair styles (12), accessories (12) and costumes (10), registered through the same API a pack uses.
//
// RULES FOR PACKS THAT ADD HAIR, ACCESSORIES OR COSTUMES (as implemented here):
//   hair:      S.hair(<name>, { back(c,o), front(c,o) }) in HEAD SPACE: (0,0) = head centre, the head is 100 wide and
//              92 high (x -50..50, y -46..46). back() is drawn behind the head, front() over it. Keep out of the face
//              zone x -36..36, y -14..40. Reach at least 6 units beyond the head somewhere. o.color = hair colour,
//              o.view = 'front' | 'side' | 'back'. In the back view the core covers the skull in o.color, then calls
//              back() and front() again on top unless you give backView(c,o).
//   accessory: S.accessory(<name>, { slot, draw(c,o), behind(c,o)? }). head/face/chin slots: head space; neck/back:
//              TORSO SPACE. o.eyes = [[x,y],[x,y]] eye centres (head space), o.colors = outfit colours, o.view.
//              chin accessories are drawn before the mouth, so the mouth always shows.
//   costume:   S.costume(<name>, { sleeves: 'top'|'short'|'skin', legs: 'bottom'|'skin', back(c,o)?, front(c,o) })
//              in TORSO SPACE: (0,0) = base of the neck, torso 100 wide at the hips, 100 from neck to hip (y = 100).
//              The core draws the torso in colors.top with a waistband in colors.bottom; you add what makes it a coat.
// Draw with S.shape / S.flat / S.line / S.shadow so the outline and the colour grade stay consistent.
(function (S) {
  'use strict';
  var V = S.V, P = S.pal, PI = Math.PI;
  var MOUTH = '#A3303B', TONGUE = '#F08A86', TEETH = '#FFF8EA', TEAR = '#A9DDF0';

  // ---------------------------------------------------------------------------------------------------------------
  // Expressions: eyes, brows ([dy, inner-end raise in degrees] or per side), mouth, extras.
  var E = {
    neutral:     { eyes: 'open', brows: [0, 0], mouth: 'line' },
    happy:       { eyes: 'open', brows: [-3, -6], mouth: 'smile', blush: 0.25 },
    grin:        { eyes: 'arc', brows: [-7, 0], mouth: 'grin', blush: 0.3 },
    laugh:       { eyes: 'squeeze', brows: [-7, 4], mouth: 'laugh', tilt: -8, lift: -2, blush: 0.4 },
    smug:        { eyes: 'half', browsL: [1, -6], browsR: [-8, -14], mouth: 'smirk', look: [3, 0] },
    love:        { eyes: 'love', brows: [-7, 10], mouth: 'small_open', blush: 0.6 },
    proud:       { eyes: 'shut_up', brows: [-4, -6], mouth: 'pleased', tilt: -4, lift: -2 },
    determined:  { eyes: 'narrow', brows: [3, -26], mouth: 'firm' },
    thinking:    { eyes: 'open', look: [4, -5], browsL: [1, 0], browsR: [-8, -10], mouth: 'small_off' },
    suspicious:  { eyes: 'narrow', look: [5, 0], browsL: [6, -22], browsR: [-4, 2], mouth: 'smirk_down' },
    worried:     { eyes: 'wide', brows: [-3, 24], mouth: 'wavy' },
    scared:      { eyes: 'white_tiny', brows: [-10, 26], mouth: 'o', tremble: 1, pale: 0.22 },
    shock:       { eyes: 'white', brows: [-14, 8], mouth: 'huge_o' },
    sad:         { eyes: 'lowered', brows: [0, 24], mouth: 'frown', look: [0, 2] },
    teary:       { eyes: 'wet', brows: [-2, 26], mouth: 'wobbly' },
    cry:         { eyes: 'cry', brows: [-2, 28], mouth: 'wail', tears: 1 },
    angry:       { eyes: 'narrow', brows: [4, -30], mouth: 'teeth_frown' },
    rage:        { eyes: 'narrow', brows: [4, -36], mouth: 'rage', flush: 0.42 },
    shout:       { eyes: 'big', brows: [-10, 6], mouth: 'shout' },
    embarrassed: { eyes: 'aside', look: [-5, 3], browsL: [-2, 16], browsR: [-6, 24], mouth: 'wavy', blush: 1 },
    disgust:     { eyesL: 'open', eyesR: 'squint', browsL: [-5, 8], browsR: [4, -22], mouth: 'zigzag' },
    tired:       { eyes: 'half_bags', brows: [4, 16], mouth: 'flat_small', tilt: 5, look: [0, 2] },
    relieved:    { eyes: 'shut', brows: [-4, 14], mouth: 'sigh' },
    blank:       { eyes: 'dots', brows: null, mouth: 'flat' },
    wink:        { eyesL: 'open', eyesR: 'arc', browsL: [-6, -4], browsR: [2, 0], mouth: 'small_smile', blush: 0.25 },
    asleep:      { eyes: 'shut', brows: [0, 4], mouth: 'small_o', zzz: 1 }
  };
  Object.keys(V.expr_alias || {}).forEach(function (a) { if (!E[a]) E[a] = E[V.expr_alias[a]]; });
  S.EXPR = E;

  // ---------------------------------------------------------------------------------------------------------------
  // Blink tables (pure: built from the plan), one seeded pattern per character
  var blinkCache = {};
  function blinkAt(id, T) {
    var list = blinkCache[id];
    if (!list) {
      list = []; var r = S.rand('blink-' + id); var t = 0.4 + r() * 1.6, end = (S.plan && S.plan.duration || 200) + 10;
      while (t < end) { list.push(t); t += 2.5 + r() * 2.0; }
      blinkCache[id] = list;
    }
    var a = 0, b = list.length - 1;
    if (b < 0 || T < list[0]) return 1;
    while (a < b) { var m = (a + b + 1) >> 1; if (list[m] <= T) a = m; else b = m - 1; }
    var k = Math.floor((T - list[a]) * S.FPS + 1e-6);
    return k >= 0 && k < 4 ? [0.45, 0.06, 0.06, 0.45][k] : 1;
  }
  function phaseOf(id) { return S.rand('phase-' + id)() * 6.283; }

  function talkingAt(sh, T) {
    if (!sh.words) return false;
    var w = S.words;
    for (var i = sh.words[0]; i < sh.words[1] && i < w.length; i++) {
      var s = w[i].start, e = w[i].end;
      if (T >= s && T < s + 0.6 * (e - s)) return true;
      if (s > T) break;
    }
    return false;
  }

  // ---------------------------------------------------------------------------------------------------------------
  // The rig: geometry for one character at one moment, in its own local units (feet at 0,0, facing right).
  var DEPTH = { near: { s: 1.12, y: 8 }, mid: { s: 1, y: 0 }, far: { s: 0.8, y: -8 } };
  var LEGS = { sit: 'sit', kneel: 'kneel', lie: 'lie', cower: 'cower', run: 'run' };

  S.castOf = function (id) {
    var c = S.cast[id] || {};
    return { age: c.age || 'adult', skin: c.skin || P.sand, hair: c.hair || { style: 'short', color: '#5A3A28' },
      outfit: c.outfit || { top: P.teal, bottom: P.navy, shoes: P.grey_dark }, acc: c.accessories || [],
      costume: c.costume || 'tee', height: c.height || 1 };
  };

  // the moment's state from the actions (pure function of T)
  function actionState(ch, T, sh) {
    var st = { ox: 0, oy: 0, rot: 0, sc: 1, face: null, freeze: -1, walk: 0, walkPhase: 0, headDy: 0, headRot: 0,
      lean: 0, slump: 0, scaleX: 1, hide: false, fallK: 0 };
    var acts = ch.actions || [];
    var dir = ch.face === 'left' ? -1 : 1;
    for (var i = 0; i < acts.length; i++) {
      var a = acts[i], t0 = a.t === undefined || a.t === null ? sh.start : a.t, u = T - t0;
      switch (a.do) {
        case 'walk_in': case 'run_in': {
          var d = a.do === 'walk_in' ? 0.6 : 0.3, dist = a.do === 'walk_in' ? 60 : 90;
          if (u < 0) { st.hide = true; break; }
          if (u < d) { var k = u / d; st.ox += -dir * dist * (1 - S.easeOut(k)); st.walk = a.do === 'walk_in' ? 1 : 2; st.walkPhase = u * (a.do === 'walk_in' ? 9 : 16); }
          break; }
        case 'walk_out': case 'run_out': {
          var d2 = a.do === 'walk_out' ? 0.6 : 0.3, dist2 = a.do === 'walk_out' ? 70 : 110;
          if (u < 0) break;
          var k2 = S.clamp(u / d2, 0, 1); st.ox += dir * dist2 * k2 * k2; if (k2 < 1) { st.walk = a.do === 'walk_out' ? 1 : 2; st.walkPhase = u * 12; } else st.hide = true;
          break; }
        case 'pop_in':
          if (u < 0) { st.hide = true; break; }
          if (u < 0.25) st.sc *= S.easeBack(u / 0.25);
          break;
        case 'jump': if (u >= 0 && u < 0.4) st.oy -= 16 * Math.sin(PI * u / 0.4); break;
        case 'bounce': if (u >= 0 && u < 0.9) st.oy -= 7 * Math.abs(Math.sin(PI * u / 0.3)); break;
        case 'shake': if (u >= 0 && u < 0.7) st.ox += 1.8 * Math.sin(u * 70) * (1 - u / 0.7); break;
        case 'freeze': if (u >= 0) st.freeze = u; break;
        case 'nod': if (u >= 0 && u < 0.7) st.headDy += 2.6 * Math.max(0, Math.sin(u * PI * 2 / 0.35)); break;
        case 'shake_head': if (u >= 0 && u < 0.8) st.headRot += 0.12 * Math.sin(u * PI * 2 / 0.27) * (1 - u / 0.8); break;
        case 'turn_away': if (u >= 0.12) st.face = 'back'; else if (u >= 0) st.scaleX = 1 - u / 0.12 * 0.6; break;
        case 'turn_to': if (u >= 0.12) st.face = 'toward'; else if (u >= 0) st.scaleX = 1 - u / 0.12 * 0.6; break;
        case 'lean_in': if (u >= 0) st.lean += 0.12 * S.ease(u / 0.3); break;
        case 'slump': if (u >= 0) st.slump = S.ease(u / 0.45); break;
        case 'fall': if (u >= 0) st.fallK = S.easeOut(u / 0.4); break;
        case 'spin': if (u >= 0 && u < 0.5) st.scaleX *= Math.cos(u / 0.5 * PI * 2); break;
      }
    }
    return st;
  }

  function ik(sh, tg, a, b, side) {
    var dx = tg[0] - sh[0], dy = tg[1] - sh[1], d = Math.sqrt(dx * dx + dy * dy);
    d = S.clamp(d, Math.abs(a - b) + 0.01, a + b - 0.01);
    var th = Math.atan2(dy, dx), al = Math.acos(S.clamp((a * a + d * d - b * b) / (2 * a * d), -1, 1));
    var e1 = [sh[0] + a * Math.cos(th + al), sh[1] + a * Math.sin(th + al)];
    var e2 = [sh[0] + a * Math.cos(th - al), sh[1] + a * Math.sin(th - al)];
    var el = (e1[0] * side > e2[0] * side) ? e1 : e2;
    var hand = [sh[0] + d * Math.cos(th), sh[1] + d * Math.sin(th)];
    return { sh: sh, el: el, hand: hand };
  }

  // hand targets per pose. g = geometry; returns {R, L, fR, fL, ...}; x is toward the facing side (+ = right).
  function poseTargets(pose, g, T, ch) {
    var sx = g.shX, sy = g.shY, A = g.arm, hc = g.hc, hw = g.hw, hh = g.hh, BW = g.BW, TL = g.TL;
    var hang = function (s) { return [s * (sx + 0.14 * BW), sy + 0.92 * A]; };
    var p = { R: hang(1), L: hang(-1), fR: false, fL: false };
    switch (pose) {
      case 'hold': p.R = [0.40 * BW, sy + 0.62 * TL]; p.fR = true; break;
      case 'arms_up': p.R = [sx + 0.5 * A, sy - 0.85 * A]; p.L = [-sx - 0.5 * A, sy - 0.85 * A]; break;
      case 'arms_crossed': p.R = [-0.26 * BW, sy + 0.40 * TL]; p.L = [0.26 * BW, sy + 0.46 * TL]; p.fR = p.fL = true; p.crossed = true; break;
      case 'hands_hips': p.R = [sx + 0.06 * BW, g.hipY - 0.05 * TL]; p.L = [-sx - 0.06 * BW, g.hipY - 0.05 * TL]; break;
      case 'point': p.R = [sx + 1.0 * A, sy + 0.02 * A]; p.finger = true; break;
      case 'wave': p.R = [sx + 0.5 * A + 2.2 * Math.sin(T * 9), sy - 0.8 * A]; break;
      case 'shrug': p.R = [sx + 0.8 * A, sy + 0.18 * A]; p.L = [-sx - 0.8 * A, sy + 0.18 * A]; p.shrug = true; break;
      case 'facepalm': p.R = [hc[0] + 0.30 * hw, hc[1] + 0.10 * hh]; p.fR = true; break;
      case 'hands_face': p.R = [hc[0] + 0.50 * hw, hc[1] + 0.26 * hh]; p.L = [hc[0] - 0.50 * hw, hc[1] + 0.26 * hh]; p.fR = p.fL = true; break;
      case 'think': p.R = [hc[0] + 0.12 * hw, hc[1] + 0.50 * hh]; p.fR = true; p.L = [-0.05 * BW, sy + 0.55 * TL]; p.fL = true; break;
      case 'fists': p.R = [sx + 0.05 * BW, sy + 0.38 * TL]; p.L = [-sx - 0.05 * BW, sy + 0.38 * TL]; p.fR = p.fL = true; p.fist = true; break;
      case 'reach':
        if (g.view === 'side') { p.R = [sx + 0.95 * A, sy - 0.1 * A]; p.L = [sx + 0.80 * A, sy]; p.fR = true; }
        else { p.R = [sx + 0.85 * A, sy - 0.25 * A]; p.L = [-sx - 0.85 * A, sy - 0.25 * A]; }
        break;
      case 'hug': p.R = [0.12 * BW, sy + 0.34 * TL]; p.L = [-0.12 * BW, sy + 0.40 * TL]; p.fR = p.fL = true; break;
      case 'sit': p.R = [0.30 * BW, g.hipY - 0.06 * TL]; p.L = [-0.30 * BW, g.hipY - 0.06 * TL]; p.fR = p.fL = true; break;
      case 'cower': p.R = [hc[0] + 0.30 * hw, hc[1] - 0.30 * hh]; p.L = [hc[0] - 0.30 * hw, hc[1] - 0.30 * hh]; p.fR = p.fL = true; break;
      case 'run': p.R = [sx + 0.55 * A, sy + 0.4 * A]; p.L = [-sx - 0.5 * A, sy + 0.55 * A]; break;
    }
    if (ch.holds && pose !== 'hold' && !p.fR && (pose === 'stand' || pose === 'kneel' || pose === 'lie')) { p.R = [0.40 * BW, sy + 0.62 * TL]; p.fR = true; }
    return p;
  }

  S.rig = function (ch, sh, T, opts) {
    opts = opts || {};
    var cs = S.castOf(ch.id), A = V.age[cs.age] || V.age.adult;
    var Hh = A.height, hh = A.head, dp = DEPTH[ch.depth] || DEPTH.mid;
    var st = opts.base ? actionState({ actions: [] }, T, sh) : actionState(ch, T, sh);
    var sc = cs.height * (ch.scale || 1) * dp.s * st.sc;
    var face = ch.face || 'front';
    if (st.face === 'back') face = 'back';
    if (st.face === 'toward') face = (ch.x > 0 ? 'left' : 'right');
    if (opts.forceFace) face = opts.forceFace;
    var view = face === 'front' ? 'front' : face === 'back' ? 'back' : 'side';
    var mir = face === 'left' ? -1 : 1;
    var pose = ch.pose || (ch.holds ? 'hold' : 'stand');
    var frozen = st.freeze >= 0;
    var breath = frozen || opts.base ? 0 : 0.6 * Math.sin(2 * PI * T / 3 + phaseOf(ch.id));
    var bodyH = Hh - hh, legLen = bodyH * 0.36, BW = hh * 0.84;
    var legs = LEGS[pose] || (st.walk ? 'walk' : 'stand');
    var drop = { sit: legLen * 0.45, kneel: legLen * 0.62, cower: legLen * 0.5 }[legs] || 0;
    var hipY = -legLen + drop, neckY = -bodyH + 2 + drop;
    var TL = hipY - neckY + 3;
    var hs = hh / 92, hw = 50 * hs;
    var slump = st.slump;
    var hc = [0, -bodyH + drop - hh / 2 + 3 - breath + st.headDy + slump * 3.5];
    var shrugUp = pose === 'shrug' ? 2.2 : 0;
    var g = { hh: hh, hs: hs, hw: hw, BW: BW, TL: TL, legLen: legLen, hipY: hipY, neckY: neckY, hc: hc, view: view,
      shX: BW * 0.36, shY: neckY + TL * 0.14 - shrugUp + slump * 2, arm: TL * 0.86 };
    var ua = g.arm * 0.52, la = g.arm * 0.48;
    var pt = poseTargets(pose, g, T, ch);
    var armR = ik([g.shX, g.shY], pt.R, ua, la, 1), armL = ik([-g.shX, g.shY], pt.L, ua, la, -1);
    var rot = st.rot, lean = st.lean + (legs === 'run' ? 0.14 : 0) + slump * 0.05;
    if (pose === 'lie') rot = -PI / 2;
    if (st.fallK) rot = -PI / 2 * st.fallK;
    var e = E[ch.expr] || E.neutral;
    var tremble = (e.tremble && !frozen) ? 0.7 * Math.sin(T * 63) : 0;
    var R = { ch: ch, cs: cs, sc: sc, mir: mir * st.scaleX, face: face, view: view, pose: pose, legs: legs, g: g,
      armR: armR, armL: armL, pt: pt, ua: ua, la: la,
      wx: ch.x + st.ox + tremble, wy: dp.y + st.oy, rot: rot, lean: lean, headRot: st.headRot + (e.tilt || 0) * PI / 180 * 0 + (slump ? 0.06 * slump : 0),
      expr: e, exprName: ch.expr, frozen: frozen, freezeK: frozen ? S.clamp(st.freeze / 0.5, 0, 1) : 0,
      walk: st.walk, walkPhase: st.walkPhase, hide: st.hide, T: T, sh: sh, breath: breath };
    if (pose === 'lie') { R.wy -= BW * 0.55 * sc; R.wx += Hh * 0.45 * sc; }
    return R;
  };

  // local -> world
  S.rigToWorld = function (R, lx, ly) {
    var x = lx * R.sc * R.mir, y = ly * R.sc;
    var a = R.rot + R.lean * (R.mir < 0 ? -1 : 1);
    if (a) { var c = Math.cos(a), s = Math.sin(a); var t = x * c - y * s; y = x * s + y * c; x = t; }
    return [R.wx + x, R.wy + y];
  };
  // head geometry in the world (for the camera, reports, labels)
  S.rigHead = function (R) {
    var g = R.g, c = S.rigToWorld(R, g.hc[0], g.hc[1]);
    var hH = g.hh * R.sc;
    return { cx: c[0], cy: c[1], h: hH, w: hH * 100 / 92, eyeY: c[1] + 6 * g.hs * R.sc, top: c[1] - hH / 2 };
  };

  // ---------------------------------------------------------------------------------------------------------------
  // drawing
  function colfFor(R) {
    var sil = R.silhouette, drain = R.freezeK * 0.85, far = R.ch.depth === 'far' ? 0.22 : 0, pale = R.pale || 0;
    if (!sil && !drain && !far && !pale) return null;
    return function (col) {
      var r = col;
      if (drain) r = S.mix(r, S.grey(r), drain);
      if (far) r = S.mix(r, P.cream, far);
      if (sil) r = S.mix(r, P.ink, 0.80);
      return r;
    };
  }

  function torsoPath(c) {
    c.moveTo(-30, 2);
    c.bezierCurveTo(-46, 4, -53, 50, -51, 80);
    c.quadraticCurveTo(-49, 104, -22, 104);
    c.lineTo(22, 104);
    c.quadraticCurveTo(49, 104, 51, 80);
    c.bezierCurveTo(53, 50, 46, 4, 30, 2);
    c.quadraticCurveTo(0, -5, -30, 2);
    c.closePath();
  }
  S.torsoPath = torsoPath;

  function drawLegs(c, R) {
    var g = R.g, BW = g.BW, ll = g.legLen, cs = R.cs, cos = S.costume ? S.registry.costume[cs.costume] : null;
    var legCol = cos && cos.legs === 'skin' ? cs.skin : cs.outfit.bottom, shoe = cs.outfit.shoes || P.grey_dark;
    var lw = BW * 0.32, hy = g.hipY - 1, fwd = R.view === 'side' ? 1 : 0;
    var shoeW = BW * 0.40, shoeH = BW * 0.21;
    function leg(sx, hip, foot, knee) {
      var pts = knee ? [hip, knee, foot] : [hip, foot];
      S.limb(c, pts, lw, legCol);
    }
    function shoeAt(x, y, dir) { S.shape(c, shoe, function () { S.blob(c, x - shoeW / 2 + dir * shoeW * 0.18, y - shoeH, shoeW, shoeH + 1); }); }
    var xs = BW * 0.21;
    if (R.legs === 'sit') {
      if (R.view === 'side') {
        leg(0, [xs * 0.2, hy], [ll * 0.75, 0 - shoeH * 0.6], [ll * 0.75, hy + 1]);
        leg(0, [-xs * 0.2, hy], [ll * 0.60, 0 - shoeH * 0.6], [ll * 0.60, hy + 2]);
        shoeAt(ll * 0.75, 0, 1);
      } else {
        leg(0, [xs, hy], [xs * 1.1, -shoeH * 0.6]); leg(0, [-xs, hy], [-xs * 1.1, -shoeH * 0.6]);
        S.shape(c, legCol, function () { S.blob(c, xs * 1.1 - lw * 0.62, hy - lw * 0.55, lw * 1.24, lw * 1.1); });
        S.shape(c, legCol, function () { S.blob(c, -xs * 1.1 - lw * 0.62, hy - lw * 0.55, lw * 1.24, lw * 1.1); });
        shoeAt(xs * 1.1, 0, 0); shoeAt(-xs * 1.1, 0, 0);
      }
      return;
    }
    if (R.legs === 'kneel' || R.legs === 'cower') {
      var ky = -lw * 0.45;
      leg(0, [xs, hy], [xs * 1.15, ky]); leg(0, [-xs, hy], [-xs * 1.15, ky]);
      if (R.legs === 'kneel') { shoeAt(-xs * 1.5 - (fwd ? 3 : 0), 0, -fwd); }
      else { shoeAt(xs * 1.2, 0, fwd); shoeAt(-xs * 1.2, 0, fwd); }
      return;
    }
    if (R.legs === 'run' || R.walk) {
      var ph = R.walk ? R.walkPhase : 1.1, amp = (R.legs === 'run' || R.walk === 2) ? 0.65 : 0.38;
      for (var s = -1; s <= 1; s += 2) {
        var a = Math.sin(ph + (s > 0 ? 0 : PI)) * amp;
        var hip = [s * xs * 0.35, hy];
        var foot = [hip[0] + Math.sin(a) * ll * 0.95, hy + Math.cos(a) * ll * 0.95 - Math.max(0, -Math.sin(a)) * 2];
        leg(0, hip, foot); shoeAt(foot[0], foot[1] + shoeH * 0.4, 1);
      }
      return;
    }
    leg(0, [xs, hy], [xs * 1.05, -shoeH * 0.6]); leg(0, [-xs, hy], [-xs * 1.05, -shoeH * 0.6]);
    shoeAt(xs * 1.05, 0, fwd ? 1 : 0.35); shoeAt(-xs * 1.05, 0, fwd ? 1 : -0.35);
  }

  function torsoSpace(c, R, fn) {
    var g = R.g; c.save(); c.translate(0, g.neckY); c.scale(g.BW / 100, g.TL / 100); fn(); c.restore();
  }
  function headSpace(c, R, fn) {
    var g = R.g; c.save(); c.translate(g.hc[0], g.hc[1]);
    var tilt = (R.expr.tilt || 0) * PI / 180 + (R.headRot || 0);
    if (tilt) c.rotate(tilt);
    c.scale(g.hs, g.hs); fn(); c.restore();
  }

  function drawTorso(c, R) {
    var cs = R.cs, cos = S.registry.costume[cs.costume] || S.registry.costume.tee;
    var o = { colors: { top: cs.outfit.top, bottom: cs.outfit.bottom, shoes: cs.outfit.shoes, skin: cs.skin }, view: R.view, t: R.T, rand: S.rand };
    torsoSpace(c, R, function () {
      S.shape(c, cs.outfit.top, function () { torsoPath(c); });
      if (cos.legs !== 'skin') {
        c.save(); c.beginPath(); torsoPath(c); c.clip();
        S.flat(c, cs.outfit.bottom, function () { c.rect(-60, 84, 120, 30); });
        c.restore();
        S.line(c, function () { c.moveTo(-49, 84); c.quadraticCurveTo(0, 88, 49, 84); });
      }
      S.shadow(c, function () { c.moveTo(51, 40); c.bezierCurveTo(54, 70, 52, 100, 22, 104); c.lineTo(14, 104); c.bezierCurveTo(36, 90, 40, 60, 51, 40); });
      if (cos.front && R.view !== 'back') cos.front(c, o);
      if (cos.backView && R.view === 'back') cos.backView(c, o);
    });
  }

  function sleeveOf(R) { var cos = S.registry.costume[R.cs.costume] || {}; return cos.sleeves || 'top'; }
  function drawArm(c, R, arm, side, isFront) {
    var cs = R.cs, g = R.g, aw = g.BW * 0.27, sl = sleeveOf(R);
    var col = sl === 'skin' ? cs.skin : cs.outfit.top;
    S.limb(c, [arm.sh, arm.el, arm.hand], aw, sl === 'short' ? cs.skin : col);
    if (sl === 'short') {
      var mx = arm.sh[0] + (arm.el[0] - arm.sh[0]) * 0.7, my = arm.sh[1] + (arm.el[1] - arm.sh[1]) * 0.7;
      S.limb(c, [arm.sh, [mx, my]], aw * 1.12, cs.outfit.top);
    }
    drawHand(c, R, arm, side);
  }
  function drawHand(c, R, arm, side) {
    var g = R.g, r = g.BW * 0.19 * (R.pt.fist ? 1.2 : 1), skin = R.cs.skin, hx = arm.hand[0], hy = arm.hand[1];
    var dx = arm.hand[0] - arm.el[0], dy = arm.hand[1] - arm.el[1], dl = Math.sqrt(dx * dx + dy * dy) || 1;
    var ux = dx / dl, uy = dy / dl;
    if (R.pt.finger && side > 0) {
      S.limb(c, [[hx, hy], [hx + ux * r * 1.9, hy + uy * r * 1.9]], r * 0.62, skin);
    }
    S.shape(c, skin, function () { S.blob(c, hx - r, hy - r, r * 2, r * 2); });
    // the mitten thumb
    var tx = hx - uy * r * 0.85 * side, ty = hy + ux * r * 0.85 * side;
    S.shape(c, skin, function () { c.arc(tx, ty, r * 0.42, 0, PI * 2); });
  }
  S.drawHandOnly = function (c, R, which) {
    c.save(); applyRig(c, R); var cf = colfFor(R); S._colf = cf;
    drawHand(c, R, which === 'L' ? R.armL : R.armR, which === 'L' ? -1 : 1);
    S._colf = null; c.restore();
  };

  // ---- the face ------------------------------------------------------------------------------------------------
  function eye(c, type, x, y, s, lk, open, isRight, R) {
    var rx = 8.2 * s, ry = 10.8 * s, lx = lk[0], ly = lk[1];
    var spark = R.mods.sparkle;
    function hl(hx, hy, r2) {
      if (spark) { star(c, hx, hy, r2 * 1.9, P.gold_light); return; }
      S.flat(c, '#FFFFFF', function () { c.arc(hx, hy, r2, 0, PI * 2); });
    }
    function oval(rx2, ry2, dy2) {
      var o = open; if (o < 0.99) ry2 = Math.max(0.9, ry2 * o);
      if (R.darkSkin) S.flat(c, S.mix(R.skinNow, P.cream, 0.75), function () { c.ellipse(x + lx, y + ly + (dy2 || 0), rx2 + 2.4, ry2 + 2.4, 0, 0, PI * 2); });
      S.flat(c, P.ink, function () { c.ellipse(x + lx, y + ly + (dy2 || 0), rx2, ry2, 0, 0, PI * 2); });
      if (o > 0.4) hl(x + lx - rx2 * 0.32, y + ly - ry2 * 0.38, rx2 * 0.36);
    }
    switch (type) {
      case 'open': oval(rx, ry); break;
      case 'big': oval(rx * 1.15, ry * 1.12); break;
      case 'wide': oval(rx * 1.1, ry * 1.15); if (open > 0.4) S.flat(c, '#FFFFFF', function () { c.arc(x + lx + 2.5, y + ly + 4, 1.4, 0, PI * 2); }); break;
      case 'love': oval(rx * 1.2, ry * 1.18); if (open > 0.4) S.flat(c, '#FFFFFF', function () { c.arc(x + lx + 3, y + ly + 4.5, 2, 0, PI * 2); }); break;
      case 'white': case 'white_tiny': {
        var wx = rx * 1.45, wy = ry * 1.3;
        if (open < 0.99) wy *= Math.max(0.12, open);
        S.shape(c, '#FFFFFF', function () { c.ellipse(x, y - 1, wx, wy, 0, 0, PI * 2); });
        if (open > 0.4) {
          var pr = type === 'white' ? 4.6 : 2.6, j = type === 'white_tiny' ? 0.7 * Math.sin(R.T * 47 + (isRight ? 1 : 0)) : 0;
          S.flat(c, P.ink, function () { c.arc(x + lx * 0.6 + j, y + ly * 0.6, pr, 0, PI * 2); });
        }
        break; }
      case 'arc': S.stroke(c, P.ink, 3.6, function () { c.moveTo(x - 7.5, y + 3); c.quadraticCurveTo(x, y - 9, x + 7.5, y + 3); }); break;
      case 'shut_up': case 'shut': S.stroke(c, P.ink, 3.4, function () { c.moveTo(x - 7.5, y); c.quadraticCurveTo(x, y + 7, x + 7.5, y); }); break;
      case 'squeeze': {
        var d = isRight ? -1 : 1; // chevrons pointing to the nose: > <
        S.stroke(c, P.ink, 3.6, function () { c.moveTo(x - d * 6.5, y - 6); c.lineTo(x + d * 5, y); c.lineTo(x - d * 6.5, y + 6); });
        break; }
      case 'cry':
        S.stroke(c, P.ink, 3.6, function () { c.moveTo(x - 7.5, y + 4); c.quadraticCurveTo(x, y - 6, x + 7.5, y + 4); });
        break;
      case 'half': case 'half_bags': {
        c.save(); c.beginPath(); c.rect(x - 12, y - 1 + ly, 24, 20); c.clip(); oval(rx, ry); c.restore();
        S.stroke(c, P.ink, 3, function () { c.moveTo(x - rx - 1.5, y - 1 + ly); c.lineTo(x + rx + 1.5, y - 1 + ly); });
        if (type === 'half_bags') S.stroke(c, S.tone(R.cs.skin, -0.45), 1.8, function () { c.moveTo(x - 6, y + 13); c.quadraticCurveTo(x, y + 16.5, x + 6, y + 13); });
        break; }
      case 'narrow': case 'squint': {
        var inner = isRight ? -1 : 1; // inner corner side, sign toward the nose
        var squint = type === 'squint';
        c.save(); c.beginPath();
        // slanted lid: low at the inner corner
        var yIn = y + (squint ? 2 : -1), yOut = y + (squint ? 2 : -6);
        c.moveTo(x + inner * 13, yIn); c.lineTo(x - inner * 13, yOut); c.lineTo(x - inner * 13, y + 20); c.lineTo(x + inner * 13, y + 20); c.closePath(); c.clip();
        oval(rx, ry * (squint ? 0.5 : 0.9), 1); c.restore();
        if (squint) S.stroke(c, P.ink, 3.4, function () { c.moveTo(x - 7, y + 1); c.lineTo(x + 7, y + 1); });
        break; }
      case 'lowered': {
        var inn = isRight ? -1 : 1;
        c.save(); c.beginPath(); c.moveTo(x + inn * 13, y - 7); c.lineTo(x - inn * 13, y - 1); c.lineTo(x - inn * 13, y + 20); c.lineTo(x + inn * 13, y + 20); c.closePath(); c.clip();
        oval(rx * 0.95, ry * 0.95, 1); c.restore();
        break; }
      case 'wet': {
        oval(rx * 1.12, ry * 1.12);
        if (open > 0.4) {
          S.flat(c, TEAR, function () { c.ellipse(x + lx, y + ly + ry * 0.7, rx * 1.05, ry * 0.42, 0, 0, PI); });
          S.flat(c, '#FFFFFF', function () { c.arc(x + lx + 3, y + ly + 3, 1.6, 0, PI * 2); });
        }
        break; }
      case 'aside': oval(rx, ry); break;
      case 'dots': S.flat(c, P.ink, function () { c.arc(x, y, 3.2, 0, PI * 2); }); break;
      default: oval(rx, ry);
    }
  }
  function star(c, x, y, r, col) {
    S.flat(c, col, function () {
      for (var i = 0; i < 8; i++) { var a = i * PI / 4 - PI / 2, rr = i % 2 ? r * 0.35 : r; var px = x + Math.cos(a) * rr, py = y + Math.sin(a) * rr; if (i) c.lineTo(px, py); else c.moveTo(px, py); }
      c.closePath();
    });
  }
  function brow(c, x, y, raise, isRight, col) {
    var a = raise * PI / 180 * (isRight ? 1 : -1);
    S.stroke(c, col, 6.4, function () {
      var L = 8.5, ca = Math.cos(a), sa = Math.sin(a);
      c.moveTo(x - L * ca, y - L * sa); c.quadraticCurveTo(x, y - 2.2, x + L * ca, y + L * sa);
    });
  }

  function mouth(c, type, mx, my, R, talk) {
    var sh = function (fn) { S.shape(c, MOUTH, fn); };
    var ink = P.ink;
    if (talk) {
      var open = { smile: 'grin_s', happy: 'grin_s', pleased: 'grin_s', small_smile: 'grin_s', grin: 'grin', laugh: 'laugh', smirk: 'grin_s',
        frown: 'wail_s', wobbly: 'wail_s', wavy: 'o', teeth_frown: 'teeth_open', line: 'talk', flat: 'talk', flat_small: 'talk',
        firm: 'teeth_open', tight: 'talk', small_off: 'talk', small_open: 'talk' }[type];
      type = open || type;
    }
    switch (type) {
      case 'line': S.stroke(c, ink, 4.3, function () { c.moveTo(mx - 7, my); c.lineTo(mx + 7, my); }); break;
      case 'flat': S.stroke(c, ink, 4.3, function () { c.moveTo(mx - 9, my + 1); c.lineTo(mx + 9, my + 1); }); break;
      case 'flat_small': S.stroke(c, ink, 4.1, function () { c.moveTo(mx - 5, my + 1); c.lineTo(mx + 5, my + 1); }); break;
      case 'smile': S.stroke(c, ink, 4.5, function () { c.moveTo(mx - 10, my - 3); c.quadraticCurveTo(mx, my + 8, mx + 10, my - 3); }); break;
      case 'small_smile': S.stroke(c, ink, 4.3, function () { c.moveTo(mx - 7, my - 1); c.quadraticCurveTo(mx, my + 5, mx + 7, my - 1); }); break;
      case 'pleased': S.stroke(c, ink, 4.5, function () { c.moveTo(mx - 12, my - 4); c.quadraticCurveTo(mx, my + 7, mx + 12, my - 4); }); break;
      case 'smirk': S.stroke(c, ink, 4.5, function () { c.moveTo(mx - 9, my + 2); c.quadraticCurveTo(mx + 3, my + 4, mx + 11, my - 5); }); break;
      case 'smirk_down': S.stroke(c, ink, 4.3, function () { c.moveTo(mx - 6, my - 1); c.quadraticCurveTo(mx + 3, my - 2, mx + 9, my + 3); }); break;
      case 'firm': S.stroke(c, ink, 4.2, function () { c.moveTo(mx - 10, my + 1); c.lineTo(mx + 10, my + 1); }); break;
      case 'tight': S.stroke(c, ink, 4, function () { c.moveTo(mx - 5, my + 1); c.lineTo(mx + 5, my + 1); }); break;
      case 'small_off': S.stroke(c, ink, 4.3, function () { c.moveTo(mx + 1, my + 2); c.quadraticCurveTo(mx + 6, my, mx + 10, my - 1); }); break;
      case 'frown': S.stroke(c, ink, 4.5, function () { c.moveTo(mx - 10, my + 5); c.quadraticCurveTo(mx, my - 5, mx + 10, my + 5); }); break;
      case 'wobbly': S.stroke(c, ink, 4.3, function () { c.moveTo(mx - 11, my + 4); c.quadraticCurveTo(mx - 6, my - 2, mx - 2, my + 1); c.quadraticCurveTo(mx + 3, my + 4, mx + 6, my - 1); c.quadraticCurveTo(mx + 9, my - 3, mx + 11, my + 4); }); break;
      case 'wavy': S.stroke(c, ink, 4.3, function () { c.moveTo(mx - 10, my + 1); c.quadraticCurveTo(mx - 5, my - 4, mx, my + 1); c.quadraticCurveTo(mx + 5, my + 6, mx + 10, my + 1); }); break;
      case 'zigzag':
        S.shape(c, TONGUE, function () { c.moveTo(mx + 1, my + 2); c.lineTo(mx + 9, my + 2); c.quadraticCurveTo(mx + 10, my + 12, mx + 5, my + 12); c.quadraticCurveTo(mx, my + 12, mx + 1, my + 2); });
        S.stroke(c, ink, 4.3, function () { c.moveTo(mx - 11, my + 2); c.lineTo(mx - 6, my - 2); c.lineTo(mx - 1, my + 3); c.lineTo(mx + 4, my - 1); c.lineTo(mx + 9, my + 3); c.lineTo(mx + 12, my); });
        break;
      case 'small_open': sh(function () { c.moveTo(mx - 6, my - 1); c.quadraticCurveTo(mx, my - 2, mx + 6, my - 1); c.quadraticCurveTo(mx + 5, my + 8, mx, my + 8); c.quadraticCurveTo(mx - 5, my + 8, mx - 6, my - 1); }); break;
      case 'talk': sh(function () { c.ellipse(mx, my + 2, 6, 5, 0, 0, PI * 2); }); break;
      case 'o': sh(function () { c.ellipse(mx, my + 3, 5, 6.5, 0, 0, PI * 2); }); break;
      case 'small_o': sh(function () { c.ellipse(mx, my + 2, 3.4, 3.8, 0, 0, PI * 2); }); break;
      case 'sigh':
        sh(function () { c.ellipse(mx, my + 2, 4.5, 4, 0, 0, PI * 2); });
        S.soft(c, '#FFFFFF', function () { S.blob(c, mx + 10, my - 6, 12, 10); S.blob(c, mx + 19, my - 13, 10, 9); });
        break;
      case 'grin_s': case 'grin': {
        var w = type === 'grin' ? 16 : 11, h = type === 'grin' ? 15 : 10;
        sh(function () { c.moveTo(mx - w, my - 4); c.quadraticCurveTo(mx, my - 6, mx + w, my - 4); c.quadraticCurveTo(mx + w * 0.8, my + h, mx, my + h); c.quadraticCurveTo(mx - w * 0.8, my + h, mx - w, my - 4); });
        c.save(); c.beginPath(); c.moveTo(mx - w, my - 4); c.quadraticCurveTo(mx, my - 6, mx + w, my - 4); c.quadraticCurveTo(mx + w * 0.8, my + h, mx, my + h); c.quadraticCurveTo(mx - w * 0.8, my + h, mx - w, my - 4); c.clip();
        S.flat(c, TEETH, function () { c.rect(mx - w, my - 8, w * 2, 8.5); });
        S.flat(c, TONGUE, function () { c.ellipse(mx, my + h, w * 0.55, h * 0.4, 0, 0, PI * 2); });
        c.restore();
        S.stroke(c, ink, S.outlineWidth(c), function () { c.moveTo(mx - w, my - 4); c.quadraticCurveTo(mx, my - 6, mx + w, my - 4); c.quadraticCurveTo(mx + w * 0.8, my + h, mx, my + h); c.quadraticCurveTo(mx - w * 0.8, my + h, mx - w, my - 4); });
        break; }
      case 'laugh': {
        var path = function () { c.moveTo(mx - 17, my - 6); c.quadraticCurveTo(mx, my - 8, mx + 17, my - 6); c.quadraticCurveTo(mx + 15, my + 20, mx, my + 20); c.quadraticCurveTo(mx - 15, my + 20, mx - 17, my - 6); };
        sh(path);
        c.save(); c.beginPath(); path(); c.clip();
        S.flat(c, TEETH, function () { c.rect(mx - 17, my - 10, 34, 7); });
        S.flat(c, TONGUE, function () { c.ellipse(mx, my + 20, 10, 8, 0, 0, PI * 2); });
        c.restore();
        S.stroke(c, ink, S.outlineWidth(c), path);
        break; }
      case 'huge_o': {
        var p2 = function () { c.ellipse(mx, my + 4, 14, 16, 0, 0, PI * 2); };
        sh(p2);
        c.save(); c.beginPath(); p2(); c.clip(); S.flat(c, TONGUE, function () { c.ellipse(mx, my + 20, 9, 6, 0, 0, PI * 2); }); c.restore();
        S.stroke(c, ink, S.outlineWidth(c), p2);
        break; }
      case 'shout': case 'rage': {
        var big = type === 'rage';
        var p3 = big ? function () { c.moveTo(mx - 18, my - 4); c.lineTo(mx + 18, my - 4); c.quadraticCurveTo(mx + 15, my + 22, mx, my + 22); c.quadraticCurveTo(mx - 15, my + 22, mx - 18, my - 4); }
                     : function () { c.ellipse(mx, my + 5, 13, 16, 0, 0, PI * 2); };
        sh(p3);
        c.save(); c.beginPath(); p3(); c.clip();
        if (big) { S.flat(c, TEETH, function () { c.rect(mx - 18, my - 8, 36, 7); }); S.flat(c, TEETH, function () { c.rect(mx - 10, my + 17, 20, 6); }); }
        S.flat(c, TONGUE, function () { c.ellipse(mx, my + (big ? 22 : 21), 9, 6, 0, 0, PI * 2); });
        c.restore();
        S.stroke(c, ink, S.outlineWidth(c), p3);
        break; }
      case 'wail': case 'wail_s': {
        var s2 = type === 'wail' ? 1 : 0.6;
        var p4 = function () { c.moveTo(mx - 16 * s2, my + 12 * s2); c.quadraticCurveTo(mx - 12 * s2, my - 6 * s2, mx, my - 6 * s2); c.quadraticCurveTo(mx + 12 * s2, my - 6 * s2, mx + 16 * s2, my + 12 * s2); c.quadraticCurveTo(mx, my + 16 * s2, mx - 16 * s2, my + 12 * s2); };
        sh(p4);
        c.save(); c.beginPath(); p4(); c.clip(); S.flat(c, TONGUE, function () { c.ellipse(mx, my + 15 * s2, 9 * s2, 5 * s2, 0, 0, PI * 2); }); c.restore();
        S.stroke(c, ink, S.outlineWidth(c), p4);
        break; }
      case 'teeth_frown': case 'teeth_open': {
        var hgt = type === 'teeth_open' ? 12 : 9;
        var p5 = function () { c.moveTo(mx - 13, my + 6); c.quadraticCurveTo(mx, my - hgt * 0.5 - 2, mx + 13, my + 6); c.quadraticCurveTo(mx, my + 3 + hgt * 0.4, mx - 13, my + 6); };
        S.shape(c, TEETH, p5);
        S.line(c, function () { c.moveTo(mx - 11, my + 3.5); c.quadraticCurveTo(mx, my - 1, mx + 11, my + 3.5); });
        break; }
      default: S.stroke(c, ink, 4.3, function () { c.moveTo(mx - 7, my); c.lineTo(mx + 7, my); });
    }
  }

  function drawFace(c, R) {
    var e = R.expr, view = R.view, fx = view === 'side' ? 9 : 0, T = R.T;
    var mods = R.mods, skin = R.skinNow;
    var lk = (R.look || [0, 0]).slice();
    if (e.look) { lk[0] += e.look[0]; lk[1] += e.look[1]; }
    var blink = (R.frozen || R.noBlink || (S.plan && S.plan.gallery)) ? 1 : blinkAt(R.ch.id, T);
    var eyesY = 4, sp = view === 'side' ? 15.5 : 17.5;
    var exL = fx - sp + (view === 'side' ? 2.5 : 0), exR = fx + sp;
    var sL = view === 'side' ? 0.88 : 1;
    // blush
    var blush = Math.max(e.blush || 0, mods.blush ? 0.9 : 0, (R.cs.age === 'child' || R.cs.age === 'teen') && !e.flush ? 0.12 : 0);
    if (blush) {
      var bc = S.mix(skin, P.coral, 0.32 + 0.3 * blush);
      S.flat(c, bc, function () { c.ellipse(exL - 7, 21, 9, 5.5, 0, 0, PI * 2); });
      S.flat(c, bc, function () { c.ellipse(exR + 7, 21, 9, 5.5, 0, 0, PI * 2); });
      if (blush >= 0.9) {
        [exL - 7, exR + 7].forEach(function (bx) { S.stroke(c, S.mix(skin, P.coral_dark, 0.7), 1.6, function () { for (var i = -1; i <= 1; i++) { c.moveTo(bx + i * 4 - 1.5, 24); c.lineTo(bx + i * 4 + 1.5, 18.5); } }); });
      }
    }
    if (R.cs.age === 'elder') {
      S.stroke(c, S.tone(skin, -0.4), 1.6, function () { c.moveTo(exR + 11, eyesY - 1); c.lineTo(exR + 15, eyesY - 3); c.moveTo(exR + 11, eyesY + 3); c.lineTo(exR + 15, eyesY + 4); });
    }
    // nose: a small soft nub
    S.flat(c, S.tone(skin, -0.28), function () { c.ellipse(fx * 1.25, 15, 3.4, 2.6, 0, 0, PI * 2); });
    // eyes
    var tL = e.eyesL || e.eyes, tR = e.eyesR || e.eyes;
    eye(c, tL, exL, eyesY, sL, lk, blink, false, R);
    eye(c, tR, exR, eyesY, 1, lk, blink, true, R);
    // brows
    var bcol = P.ink;
    var bL = e.browsL || e.brows, bR = e.browsR || e.brows;
    if (bL) brow(c, exL, -13 + bL[0], bL[1], false, bcol);
    if (bR) brow(c, exR, -13 + bR[0], bR[1], true, bcol);
    // mouth
    var talk = R.talk && talkingAt(R.sh, T) && !R.frozen;
    mouth(c, e.mouth, fx * 0.9, 28, R, talk);
    // extras
    if (e.eyes === 'wet') S.shape(c, TEAR, function () { var x = exR + 2, y0 = 20; c.moveTo(x, y0); c.quadraticCurveTo(x + 5, y0 + 9, x, y0 + 11); c.quadraticCurveTo(x - 5, y0 + 9, x, y0); });
    if (e.tears || mods.tears) {
      [exL, exR].forEach(function (x) {
        var wob = Math.sin(T * 7 + x) * 0.8;
        S.shape(c, TEAR, function () { c.moveTo(x - 4, 10); c.quadraticCurveTo(x - 6 + wob, 30, x - 3, 46); c.lineTo(x + 3, 46); c.quadraticCurveTo(x + 5 + wob, 30, x + 4, 10); c.closePath(); });
      });
    }
    if (mods.sweat) {
      var sy = -24 + ((T * 6) % 6);
      S.shape(c, TEAR, function () { c.moveTo(43, sy - 9); c.quadraticCurveTo(50, sy + 1, 46, sy + 4); c.quadraticCurveTo(40, sy + 5, 40, sy); c.quadraticCurveTo(40, sy - 4, 43, sy - 9); });
    }
    if (mods.vein || e.vein) {
      S.stroke(c, P.coral_dark, 3, function () {
        var x = 30, y = -30;
        c.moveTo(x - 7, y - 2); c.quadraticCurveTo(x - 2, y - 2, x - 2, y - 7);
        c.moveTo(x + 2, y - 7); c.quadraticCurveTo(x + 2, y - 2, x + 7, y - 2);
        c.moveTo(x + 7, y + 2); c.quadraticCurveTo(x + 2, y + 2, x + 2, y + 7);
        c.moveTo(x - 2, y + 7); c.quadraticCurveTo(x - 2, y + 2, x - 7, y + 2);
      });
    }
    if (mods.gloom) {
      S.stroke(c, S.rgba(P.navy, 0.55), 2.6, function () { for (var i = -2; i <= 2; i++) { c.moveTo(i * 9, -40); c.lineTo(i * 9, -22 + Math.abs(i) * 2); } });
    }
    if (e.zzz && R.zzzLate) {
      c.save(); c.fillStyle = P.navy; c.font = '900 16px ' + S.FONT; c.textAlign = 'center';
      var bob = Math.sin(T * 2) * 2;
      c.fillText('z', 30, -30 + bob); c.font = '900 24px ' + S.FONT; c.fillText('Z', 42, -46 + bob); c.restore();
    }
  }

  var SHEEN = { short: [-26, -46], crop: [-24, -44], side_part: [-20, -50], bob: [-28, -48], long: [-28, -46], ponytail: [-24, -44], pigtails: [-24, -44], bun: [-24, -44] };
  function zzz(c, R) {
    var bob = Math.sin(R.T * 2) * 2;
    c.save(); c.fillStyle = P.navy; c.strokeStyle = P.cream; c.lineWidth = 3; c.lineJoin = 'round';
    c.font = '900 18px ' + S.FONT; c.textAlign = 'center';
    c.strokeText('z', 34, -26 + bob); c.fillText('z', 34, -26 + bob);
    c.font = '900 26px ' + S.FONT; c.strokeText('Z', 46, -44 + bob); c.fillText('Z', 46, -44 + bob); c.restore();
  }
  // ---- head ------------------------------------------------------------------------------------------------------
  function drawHead(c, R) {
    var cs = R.cs, view = R.view, e = R.expr, mods = R.mods;
    var skin = cs.skin;
    if (e.flush) skin = S.mix(skin, P.coral, e.flush);
    if (e.pale || mods.pale) skin = S.mix(skin, '#E4ECF0', 0.35);
    if (mods.gloom) skin = S.mix(skin, P.grey, 0.3);
    R.skinNow = skin; R.darkSkin = S.lum(cs.skin) < 0.5;
    var hair = S.registry.hair[cs.hair.style] || S.registry.hair.short;
    var ho = { color: cs.hair.color, view: view, t: R.T, rand: S.rand, colors: { top: cs.outfit.top, bottom: cs.outfit.bottom, skin: cs.skin } };
    var acc = cs.acc.map(function (n) { return S.registry.accessory[n]; }).filter(Boolean);
    var fx = view === 'side' ? 9 : 0, sp = view === 'side' ? 15.5 : 17.5;
    var ao = { colors: ho.colors, view: view, t: R.T, eyes: [[fx - sp + (view === 'side' ? 2.5 : 0), 4], [fx + sp, 4]], color: cs.hair.color, rand: S.rand, hairStyle: cs.hair.style };
    headSpace(c, R, function () {
      if (hair.back && view !== 'back') hair.back(c, ho);
      acc.forEach(function (a) { if (a.behind && (a.slot === 'head' || a.slot === 'face')) a.behind(c, ao); });
      // ears
      if (view === 'side') S.shape(c, skin, function () { c.ellipse(-44, 8, 8, 10, 0, 0, PI * 2); });
      else { S.shape(c, skin, function () { c.ellipse(-48, 8, 8, 10, 0, 0, PI * 2); }); S.shape(c, skin, function () { c.ellipse(48, 8, 8, 10, 0, 0, PI * 2); }); }
      S.shape(c, skin, function () { S.headPath(c); });
      // the one soft shadow: a crescent on the lower right
      c.save(); c.beginPath(); S.headPath(c); c.clip();
      c.beginPath(); c.rect(-60, -60, 120, 120); c.ellipse(-7, -9, 54, 52, 0, 0, PI * 2);
      c.fillStyle = 'rgba(22,36,63,0.13)'; c.fill('evenodd'); c.restore();
      if (view === 'back') {
        if (cs.hair.style !== 'bald') {
          c.save(); c.beginPath(); c.rect(-70, -80, 140, 96); c.clip();
          S.shape(c, cs.hair.color, function () { c.save(); c.scale(1.05, 1.05); S.headPath(c); c.restore(); });
          c.restore();
        }
        if (hair.backView) hair.backView(c, ho); else { if (hair.back) hair.back(c, ho); if (hair.front) hair.front(c, ho); }
        acc.forEach(function (a) { if (a.slot === 'head') a.draw(c, ao); });
        return;
      }
      acc.forEach(function (a) { if (a.slot === 'chin') a.draw(c, ao); });
      R.zzzLate = false; drawFace(c, R);
      if (hair.front) hair.front(c, ho);
      if (SHEEN[cs.hair.style]) { var sp2 = SHEEN[cs.hair.style]; S.flat(c, S.tone(cs.hair.color, 0.45), function () { c.ellipse(sp2[0], sp2[1], 10, 3.6, -0.45, 0, PI * 2); }); }
      if (R.expr.zzz) { R.zzzLate = true; zzz(c, R); }
      acc.forEach(function (a) { if (a.slot === 'face' || a.slot === 'head') a.draw(c, ao); });
    });
  }

  function applyRig(c, R) {
    c.translate(R.wx, R.wy);
    var a = R.rot + R.lean * (R.mir < 0 ? -1 : 1);
    if (a) c.rotate(a);
    c.scale(R.sc * R.mir, R.sc);
  }
  S.applyRig = applyRig;

  S.drawCharacter = function (c, R, opts) {
    opts = opts || {};
    if (R.hide) return null;
    var cs = R.cs, ch = R.ch, g = R.g;
    R.mods = {}; (ch.mods || []).forEach(function (m) { R.mods[m] = true; });
    R.talk = ch.talk; R.look = lookVec(R);
    var cos = S.registry.costume[cs.costume] || S.registry.costume.tee;
    var colorsO = { colors: { top: cs.outfit.top, bottom: cs.outfit.bottom, shoes: cs.outfit.shoes, skin: cs.skin }, view: R.view, t: R.T, rand: S.rand };
    var acc = cs.acc.map(function (n) { return S.registry.accessory[n]; }).filter(Boolean);
    c.save();
    applyRig(c, R);
    S._colf = colfFor(R);
    var back = R.view === 'back';
    // things behind the body
    if (!back) acc.forEach(function (a) { if (a.slot === 'back' && a.behind) torsoSpace(c, R, function () { a.behind(c, colorsO); }); });
    if (cos.back && !back) torsoSpace(c, R, function () { cos.back(c, colorsO); });
    if (!R.pt.fL) drawArm(c, R, R.armL, -1, false);
    if (!R.pt.fR) drawArm(c, R, R.armR, 1, false);
    drawLegs(c, R);
    drawTorso(c, R);
    acc.forEach(function (a) { if (a.slot === 'neck' && !back) torsoSpace(c, R, function () { a.draw(c, colorsO); }); });
    if (back) acc.forEach(function (a) { if (a.slot === 'back') torsoSpace(c, R, function () { (a.backView || a.behind || a.draw)(c, colorsO); }); });
    drawHead(c, R);
    if (!back) acc.forEach(function (a) { if (a.slot === 'back') torsoSpace(c, R, function () { a.draw(c, colorsO); }); });
    if (R.pt.crossed) { drawArm(c, R, R.armL, -1, true); drawArm(c, R, R.armR, 1, true); }
    else { if (R.pt.fL) drawArm(c, R, R.armL, -1, true); if (R.pt.fR) drawArm(c, R, R.armR, 1, true); }
    S._colf = null;
    c.restore();
    // report the face
    var info = null;
    if (!back && !R.silhouette) {
      var m = headMatrix(R);
      info = { id: ch.id, head: boxOf(m, -50, -46, 100, 92), features: boxOf(m, -36, -24, 72, 66) };
    }
    return info;
  };

  function lookVec(R) {
    var l = R.ch.look; if (!l) return [0, 0];
    if (l === 'left') return [R.mir > 0 ? -4 : 4, 0];
    if (l === 'right') return [R.mir > 0 ? 4 : -4, 0];
    if (l === 'up') return [0, -4]; if (l === 'down') return [0, 4]; if (l === 'camera') return [0, 0];
    var tg = R.sh && S._scene && S._scene.byId[l];
    if (tg) { var dx = tg.x - R.wx; return [Math.sign(dx) * 4 * (R.mir > 0 ? 1 : -1), tg.isProp ? 2 : 0]; }
    return [0, 0];
  }

  // head-space -> full-size screen px matrix (computed, not read from a canvas, so it works without drawing)
  function headMatrix(R) {
    var cam = S._cam; var g = R.g;
    var hc = S.rigToWorld(R, g.hc[0], g.hc[1]);
    var s = g.hs * R.sc * cam.ppu;
    var p = S.toScreen(cam, hc[0], hc[1]);
    return { x: p[0], y: p[1], s: s };
  }
  function boxOf(m, x, y, w, h) { return [Math.round(m.x + x * m.s), Math.round(m.y + y * m.s), Math.round(w * m.s), Math.round(h * m.s)]; }
  S.faceBoxes = function (R) { var m = headMatrix(R); return { head: boxOf(m, -50, -46, 100, 92), features: boxOf(m, -36, -24, 72, 66) }; };
  S.handWorld = function (R, which) { var a = which === 'L' ? R.armL : R.armR; return S.rigToWorld(R, a.hand[0], a.hand[1]); };

  // ======================================================================================================================
  // core hair styles (head space)
  function hairShade(c, o, fn) { S.shadow(c, fn); }
  S.hair('short', {
    front: function (c, o) {
      S.shape(c, o.color, function () {
        c.moveTo(-51, 6); c.bezierCurveTo(-58, -44, -28, -59, 2, -58); c.bezierCurveTo(34, -58, 59, -42, 51, 6);
        c.lineTo(45, 4); c.quadraticCurveTo(42, -16, 24, -20); c.quadraticCurveTo(12, -12, 6, -22); c.quadraticCurveTo(-6, -14, -18, -22);
        c.quadraticCurveTo(-38, -20, -45, 4); c.closePath();
      });
      hairShade(c, o, function () { c.moveTo(51, 4); c.bezierCurveTo(56, -30, 44, -46, 30, -52); c.quadraticCurveTo(48, -30, 45, 4); c.closePath(); });
    }
  });
  S.hair('crop', {
    front: function (c, o) {
      S.shape(c, o.color, function () {
        c.moveTo(-50, -2); c.bezierCurveTo(-53, -44, -26, -54, 0, -54); c.bezierCurveTo(26, -54, 53, -44, 50, -2);
        c.lineTo(46, -4); c.bezierCurveTo(44, -22, 30, -28, 0, -28); c.bezierCurveTo(-30, -28, -44, -22, -46, -4); c.closePath();
      });
    }
  });
  S.hair('side_part', {
    front: function (c, o) {
      S.shape(c, o.color, function () {
        c.moveTo(-51, 8); c.bezierCurveTo(-60, -46, -22, -64, 10, -61); c.bezierCurveTo(42, -59, 62, -36, 52, 6);
        c.lineTo(46, 4); c.bezierCurveTo(46, -14, 40, -20, 30, -22); c.bezierCurveTo(6, -26, -20, -14, -32, -32);
        c.quadraticCurveTo(-42, -16, -45, 8); c.closePath();
      });
      S.line(c, function () { c.moveTo(-14, -55); c.quadraticCurveTo(-20, -44, -28, -36); });
    }
  });
  S.hair('spiky', {
    front: function (c, o) {
      S.shape(c, o.color, function () {
        var p = [[-50, 2], [-60, -26], [-48, -36], [-58, -58], [-34, -54], [-30, -76], [-10, -60], [2, -80], [16, -60], [34, -74], [35, -54], [58, -60], [48, -36], [60, -24], [50, 2],
          [45, 2], [40, -18], [30, -24], [24, -16], [14, -24], [4, -14], [-6, -24], [-16, -14], [-28, -24], [-40, -18], [-45, 2]];
        c.moveTo(p[0][0], p[0][1]); for (var i = 1; i < p.length; i++) c.lineTo(p[i][0], p[i][1]); c.closePath();
      });
    }
  });
  function bumps(c, fill, list) {
    // union of circles with one outline: strokes first, then fills
    c.beginPath(); list.forEach(function (b) { c.moveTo(b[0] + b[2], b[1]); c.arc(b[0], b[1], b[2], 0, PI * 2); });
    c.lineWidth = S.outlineWidth(c); c.strokeStyle = S._ink || P.ink; c.stroke();
    c.fillStyle = S._colf ? S._colf(fill) : fill; c.fill();
  }
  S.hair('curly', {
    back: function (c, o) { S.shape(c, o.color, function () { S.blob(c, -60, -56, 120, 80); }); },
    front: function (c, o) {
      var l = []; for (var i = 0; i <= 10; i++) { var a = PI + i * PI / 10; l.push([Math.cos(a) * 46, -10 + Math.sin(a) * 44, 13]); }
      l.push([-50, 6, 11], [50, 6, 11]);
      l.push([-24, -22, 11], [-4, -24, 11], [16, -23, 11], [33, -20, 10]);
      bumps(c, o.color, l);
    }
  });
  S.hair('afro', {
    back: function (c, o) {
      var l = []; for (var i = 0; i < 16; i++) { var a = i * PI / 8; l.push([Math.cos(a) * 54, -16 + Math.sin(a) * 50, 18]); }
      l.push([0, -16, 56]); bumps(c, o.color, l);
    },
    front: function (c, o) {
      var l = [[-40, -24, 12], [-22, -28, 12], [-2, -30, 12], [18, -28, 12], [36, -24, 12]];
      bumps(c, o.color, l);
    }
  });
  S.hair('bob', {
    back: function (c, o) { S.shape(c, o.color, function () { S.rr(c, -60, -58, 120, 92, 40); }); },
    front: function (c, o) {
      S.shape(c, o.color, function () {
        c.moveTo(-56, 30); c.bezierCurveTo(-62, -48, -30, -60, 0, -60); c.bezierCurveTo(30, -60, 62, -48, 56, 30);
        c.lineTo(44, 30); c.lineTo(42, -18); c.quadraticCurveTo(0, -12, -42, -18); c.lineTo(-44, 30); c.closePath();
      });
      S.shadow(c, function () { c.moveTo(56, 28); c.bezierCurveTo(60, -10, 52, -40, 36, -52); c.quadraticCurveTo(52, -20, 46, 28); c.closePath(); });
    }
  });
  S.hair('long', {
    back: function (c, o) { S.shape(c, o.color, function () { S.rr(c, -58, -56, 116, 140, 44); }); },
    front: function (c, o) {
      S.shape(c, o.color, function () {
        c.moveTo(-53, 26); c.bezierCurveTo(-60, -46, -30, -60, 0, -59); c.bezierCurveTo(30, -60, 60, -46, 53, 26);
        c.lineTo(44, 22); c.bezierCurveTo(44, -16, 22, -30, 3, -36); c.bezierCurveTo(-16, -28, -44, -18, -44, 22); c.closePath();
      });
    }
  });
  S.hair('ponytail', {
    back: function (c, o) {
      S.shape(c, o.color, function () { c.moveTo(34, -40); c.bezierCurveTo(70, -50, 84, -12, 70, 26); c.bezierCurveTo(64, 6, 52, -18, 30, -22); c.closePath(); });
    },
    front: function (c, o) {
      S.shape(c, o.color, function () {
        c.moveTo(-50, 0); c.bezierCurveTo(-54, -46, -26, -56, 0, -56); c.bezierCurveTo(28, -56, 55, -44, 50, 0);
        c.lineTo(45, -2); c.bezierCurveTo(42, -20, 24, -24, 6, -24); c.quadraticCurveTo(-28, -26, -46, 0); c.closePath();
      });
      S.shape(c, o.colors.top, function () { S.blob(c, 38, -44, 11, 11); });
    }
  });
  S.hair('pigtails', {
    back: function (c, o) {
      S.shape(c, o.color, function () { S.blob(c, -82, -16, 32, 44); });
      S.shape(c, o.color, function () { S.blob(c, 50, -16, 32, 44); });
    },
    front: function (c, o) {
      S.shape(c, o.color, function () {
        c.moveTo(-50, 2); c.bezierCurveTo(-54, -46, -26, -56, 0, -56); c.bezierCurveTo(26, -56, 54, -46, 50, 2);
        c.lineTo(45, 0); c.quadraticCurveTo(40, -22, 2, -26); c.quadraticCurveTo(-40, -22, -45, 0); c.closePath();
      });
      S.line(c, function () { c.moveTo(2, -56); c.lineTo(2, -30); });
      S.shape(c, P.gold, function () { S.blob(c, -58, -12, 12, 12); });
      S.shape(c, P.gold, function () { S.blob(c, 46, -12, 12, 12); });
    }
  });
  S.hair('bun', {
    front: function (c, o) {
      S.shape(c, o.color, function () { c.arc(0, -60, 17, 0, PI * 2); });
      S.shape(c, o.color, function () {
        c.moveTo(-50, 0); c.bezierCurveTo(-54, -46, -26, -54, 0, -54); c.bezierCurveTo(26, -54, 54, -46, 50, 0);
        c.lineTo(45, -2); c.bezierCurveTo(42, -22, 24, -28, 0, -28); c.bezierCurveTo(-24, -28, -42, -22, -45, -2); c.closePath();
      });
    }
  });
  S.hair('bald', {
    back: function (c, o) {
      var col = S.mix(o.color, P.grey, 0.25);
      S.shape(c, col, function () { c.moveTo(-46, -24); c.quadraticCurveTo(-62, -20, -58, -4); c.quadraticCurveTo(-64, 0, -54, 8); c.lineTo(-44, 6); c.closePath(); });
      S.shape(c, col, function () { c.moveTo(46, -24); c.quadraticCurveTo(62, -20, 58, -4); c.quadraticCurveTo(64, 0, 54, 8); c.lineTo(44, 6); c.closePath(); });
    },
    front: function (c, o) {
      if (o.view === 'back') { S.shape(c, o.color, function () { S.blob(c, -58, -10, 116, 30); }); return; }
      S.flat(c, '#FFFFFF', function () { c.ellipse(-16, -34, 9, 4, -0.3, 0, PI * 2); });
    },
    backView: function (c, o) { S.shape(c, o.color, function () { S.blob(c, -56, -6, 112, 26); }); }
  });

  // ======================================================================================================================
  // core accessories
  function accentOf(o) { return o.colors.bottom; }
  S.accessory('glasses', { slot: 'face', draw: function (c, o) {
    var e = o.eyes; if (o.view === 'back') return;
    S.stroke(c, P.ink, 3.4, function () { c.moveTo(e[0][0] + 14, e[0][1] + 1); c.arc(e[0][0], e[0][1] + 1, 14, 0, PI * 2); c.moveTo(e[1][0] + 14, e[1][1] + 1); c.arc(e[1][0], e[1][1] + 1, 14, 0, PI * 2); });
    S.stroke(c, P.ink, 3.4, function () { c.moveTo(e[0][0] + 14, e[0][1]); c.quadraticCurveTo((e[0][0] + e[1][0]) / 2, e[0][1] - 5, e[1][0] - 14, e[1][1]); });
  } });
  S.accessory('cap', { slot: 'head', draw: function (c, o) {
    var col = accentOf(o);
    S.shape(c, col, function () { c.moveTo(-52, -18); c.bezierCurveTo(-54, -56, -24, -64, 2, -64); c.bezierCurveTo(28, -64, 54, -56, 52, -18); c.quadraticCurveTo(0, -26, -52, -18); });
    if (o.view !== 'back') S.shape(c, S.tone(col, -0.25), function () { c.moveTo(-30, -22); c.quadraticCurveTo(30, -32, 70, -20); c.quadraticCurveTo(74, -12, 62, -12); c.quadraticCurveTo(20, -18, -30, -14); c.closePath(); });
    S.shape(c, P.cream, function () { c.arc(2, -63, 4, 0, PI * 2); });
  } });
  S.accessory('beanie', { slot: 'head', draw: function (c, o) {
    var col = S.tone(o.colors.top, -0.15);
    S.shape(c, col, function () { c.moveTo(-52, -16); c.bezierCurveTo(-56, -62, -24, -68, 0, -68); c.bezierCurveTo(24, -68, 56, -62, 52, -16); c.closePath(); });
    S.shape(c, S.tone(col, -0.2), function () { S.rr(c, -55, -28, 110, 16, 7); });
    S.shape(c, P.cream, function () { c.arc(0, -72, 9, 0, PI * 2); });
  } });
  S.accessory('bow', { slot: 'head', draw: function (c, o) {
    var col = P.rose, x = 30, y = -50;
    S.shape(c, col, function () { c.moveTo(x, y); c.quadraticCurveTo(x - 22, y - 20, x - 20, y + 2); c.quadraticCurveTo(x - 18, y + 14, x, y); });
    S.shape(c, col, function () { c.moveTo(x, y); c.quadraticCurveTo(x + 22, y - 20, x + 20, y + 2); c.quadraticCurveTo(x + 18, y + 14, x, y); });
    S.shape(c, S.tone(col, -0.2), function () { S.blob(c, x - 5, y - 5, 10, 10); });
  } });
  S.accessory('headband', { slot: 'head', draw: function (c, o) {
    S.shape(c, P.rose, function () { c.moveTo(-50, -22); c.bezierCurveTo(-44, -58, 44, -58, 50, -22); c.lineTo(45, -20); c.bezierCurveTo(40, -48, -40, -48, -45, -20); c.closePath(); });
  } });
  S.accessory('headphones', { slot: 'head', draw: function (c, o) {
    S.stroke(c, P.ink, 9, function () { c.arc(0, -4, 58, PI * 1.04, PI * 1.96); });
    S.stroke(c, P.grey_dark, 5.5, function () { c.arc(0, -4, 58, PI * 1.04, PI * 1.96); });
    S.shape(c, P.coral, function () { S.rr(c, -66, -6, 18, 30, 8); });
    S.shape(c, P.coral, function () { S.rr(c, 48, -6, 18, 30, 8); });
  } });
  S.accessory('crown', { slot: 'head', draw: function (c, o) {
    S.shape(c, P.gold, function () { c.moveTo(-30, -44); c.lineTo(-34, -76); c.lineTo(-17, -60); c.lineTo(0, -82); c.lineTo(17, -60); c.lineTo(34, -76); c.lineTo(30, -44); c.quadraticCurveTo(0, -50, -30, -44); c.closePath(); });
    S.shape(c, P.coral, function () { c.arc(0, -54, 4, 0, PI * 2); });
  } });
  S.accessory('mustache', { slot: 'chin', draw: function (c, o) {
    if (o.view === 'back') return;
    var fx = o.view === 'side' ? 8 : 0;
    S.shape(c, o.color, function () {
      c.moveTo(fx, 17); c.bezierCurveTo(fx - 6, 12, fx - 20, 13, fx - 22, 23); c.quadraticCurveTo(fx - 12, 20, fx, 22);
      c.quadraticCurveTo(fx + 12, 20, fx + 22, 23); c.bezierCurveTo(fx + 20, 13, fx + 6, 12, fx, 17); c.closePath();
    });
  } });
  S.accessory('beard', { slot: 'chin', draw: function (c, o) {
    if (o.view === 'back') return;
    S.shape(c, o.color, function () {
      c.moveTo(-48, 4); c.bezierCurveTo(-46, 44, -24, 62, 0, 62); c.bezierCurveTo(24, 62, 46, 44, 48, 4);
      c.lineTo(40, 10); c.bezierCurveTo(36, 30, 24, 44, 0, 44); c.bezierCurveTo(-24, 44, -36, 30, -40, 10); c.closePath();
    });
  } });
  S.accessory('scarf', { slot: 'neck', draw: function (c, o) {
    var col = P.coral;
    S.shape(c, col, function () { S.rr(c, -40, -10, 80, 22, 11); });
    S.shape(c, S.tone(col, -0.15), function () { S.rr(c, 12, 4, 18, 44, 7); });
  } });
  S.accessory('tie', { slot: 'neck', draw: function (c, o) {
    var col = P.coral_dark;
    S.shape(c, col, function () { c.moveTo(-6, 4); c.lineTo(6, 4); c.lineTo(9, 60); c.lineTo(0, 70); c.lineTo(-9, 60); c.closePath(); });
    S.shape(c, col, function () { S.rr(c, -8, -2, 16, 11, 3); });
  } });
  S.accessory('backpack', { slot: 'back',
    behind: function (c, o) { S.shape(c, P.gold_dark, function () { S.rr(c, -62, 10, 124, 90, 26); }); },
    backView: function (c, o) {
      S.shape(c, P.gold, function () { S.rr(c, -44, 14, 88, 84, 22); });
      S.shape(c, P.gold_dark, function () { S.rr(c, -30, 52, 60, 34, 12); });
    },
    draw: function (c, o) {
      S.shape(c, P.gold_dark, function () { S.rr(c, -36, -2, 14, 70, 6); });
      S.shape(c, P.gold_dark, function () { S.rr(c, 22, -2, 14, 70, 6); });
    } });

  // ======================================================================================================================
  // core costumes (torso space)
  S.costume('tee', { sleeves: 'short', front: function (c, o) {
    S.line(c, function () { c.moveTo(-16, 1); c.quadraticCurveTo(0, 14, 16, 1); });
  } });
  S.costume('hoodie', { sleeves: 'top',
    back: function (c, o) { S.shape(c, S.tone(o.colors.top, -0.12), function () { S.blob(c, -58, -26, 116, 46); }); },
    front: function (c, o) {
      S.shape(c, S.tone(o.colors.top, -0.1), function () { c.moveTo(-28, 58); c.lineTo(28, 58); c.quadraticCurveTo(34, 82, 24, 84); c.lineTo(-24, 84); c.quadraticCurveTo(-34, 82, -28, 58); c.closePath(); });
      S.line(c, function () { c.moveTo(-10, 6); c.lineTo(-12, 34); c.moveTo(10, 6); c.lineTo(12, 34); });
    } });
  S.costume('shirt', { sleeves: 'top', front: function (c, o) {
    S.shape(c, S.tone(o.colors.top, 0.5), function () { c.moveTo(-22, -2); c.lineTo(0, 12); c.lineTo(-6, 24); c.closePath(); });
    S.shape(c, S.tone(o.colors.top, 0.5), function () { c.moveTo(22, -2); c.lineTo(0, 12); c.lineTo(6, 24); c.closePath(); });
    S.line(c, function () { c.moveTo(0, 14); c.lineTo(0, 82); });
    S.flat(c, P.ink, function () { c.arc(5, 40, 2.4, 0, PI * 2); c.moveTo(7.4, 62); c.arc(5, 62, 2.4, 0, PI * 2); });
  } });
  S.costume('dress', { sleeves: 'short', legs: 'skin', front: function (c, o) {
    S.shape(c, o.colors.top, function () { c.moveTo(-46, 62); c.lineTo(46, 62); c.quadraticCurveTo(66, 110, 70, 130); c.quadraticCurveTo(0, 142, -70, 130); c.quadraticCurveTo(-66, 110, -46, 62); c.closePath(); });
    S.shape(c, o.colors.bottom, function () { S.rr(c, -48, 56, 96, 12, 6); });
    S.line(c, function () { c.moveTo(-16, 1); c.quadraticCurveTo(0, 14, 16, 1); });
  } });
  S.costume('suit', { sleeves: 'top', front: function (c, o) {
    S.shape(c, P.cream, function () { c.moveTo(-18, 0); c.lineTo(18, 0); c.lineTo(0, 44); c.closePath(); });
    S.shape(c, S.tone(o.colors.top, -0.2), function () { c.moveTo(-26, 0); c.lineTo(-6, 46); c.lineTo(-20, 30); c.lineTo(-34, 16); c.closePath(); });
    S.shape(c, S.tone(o.colors.top, -0.2), function () { c.moveTo(26, 0); c.lineTo(6, 46); c.lineTo(20, 30); c.lineTo(34, 16); c.closePath(); });
    S.flat(c, P.ink, function () { c.arc(0, 60, 2.6, 0, PI * 2); c.moveTo(2.6, 76); c.arc(0, 76, 2.6, 0, PI * 2); });
  } });
  S.costume('apron', { sleeves: 'short', front: function (c, o) {
    S.line(c, function () { c.moveTo(-20, 22); c.lineTo(-14, -2); c.moveTo(20, 22); c.lineTo(14, -2); });
    S.shape(c, P.cream, function () { c.moveTo(-24, 20); c.lineTo(24, 20); c.lineTo(34, 112); c.quadraticCurveTo(0, 118, -34, 112); c.closePath(); });
    S.shape(c, S.tone(P.cream, -0.1), function () { S.rr(c, -14, 60, 28, 18, 5); });
  } });
  S.costume('uniform', { sleeves: 'top', front: function (c, o) {
    S.shape(c, P.cream, function () { c.moveTo(-24, -2); c.lineTo(0, 16); c.lineTo(24, -2); c.lineTo(14, -4); c.lineTo(0, 8); c.lineTo(-14, -4); c.closePath(); });
    S.shape(c, P.gold, function () { c.moveTo(-30, 30); c.lineTo(-20, 30); c.lineTo(-20, 42); c.lineTo(-25, 46); c.lineTo(-30, 42); c.closePath(); });
    S.shape(c, P.ink, function () { S.rr(c, -50, 76, 100, 7, 3); });
  } });
  S.costume('pajamas', { sleeves: 'top', front: function (c, o) {
    var r = S.rand('pj');
    for (var i = 0; i < 9; i++) { var x = -36 + r() * 72, y = 14 + r() * 62; S.flat(c, S.tone(o.colors.top, 0.55), function () { c.arc(x, y, 4, 0, PI * 2); }); }
    S.line(c, function () { c.moveTo(-16, 1); c.quadraticCurveTo(0, 12, 16, 1); });
  } });
  S.costume('coat', { sleeves: 'top', front: function (c, o) {
    S.shape(c, o.colors.top, function () { c.moveTo(-50, 70); c.lineTo(50, 70); c.lineTo(56, 124); c.quadraticCurveTo(0, 130, -56, 124); c.closePath(); });
    S.line(c, function () { c.moveTo(0, 6); c.lineTo(0, 126); });
    S.flat(c, P.ink, function () { [30, 54, 78].forEach(function (y) { c.moveTo(-6, y); c.arc(-8, y, 2.6, 0, PI * 2); }); });
    S.shape(c, S.tone(o.colors.top, -0.18), function () { c.moveTo(-24, 0); c.lineTo(0, 22); c.lineTo(24, 0); c.lineTo(30, 10); c.lineTo(0, 34); c.lineTo(-30, 10); c.closePath(); });
  } });
  S.costume('overalls', { sleeves: 'short', front: function (c, o) {
    S.shape(c, o.colors.bottom, function () { c.moveTo(-28, 40); c.lineTo(28, 40); c.lineTo(34, 90); c.lineTo(-34, 90); c.closePath(); });
    S.shape(c, o.colors.bottom, function () { S.rr(c, -30, -2, 10, 46, 4); });
    S.shape(c, o.colors.bottom, function () { S.rr(c, 20, -2, 10, 46, 4); });
    S.shape(c, P.gold, function () { c.arc(-24, 44, 4, 0, PI * 2); });
    S.shape(c, P.gold, function () { c.arc(24, 44, 4, 0, PI * 2); });
  } });
})(window.Studio);
