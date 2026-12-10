// packs/sets-a.js - set pack A. Owner: packs track (illustrator-engineer). Adds 11 sets to the 13 core ones:
//   school_yard, shop_counter (option sign), shop_front (option sign), hospital_room, forest, beach,
//   rooftop_night (a skyline with stars at night), bus_interior, car_interior, porch, dream_void.
// Each draws far (flat, no outline), mid (soft outline), floor (plain: captions sit on it) and optional lights
// (windows and lamps that glow after the grade; the only place that looks at o.time). Moving things (bus scenery,
// dream stars) are functions of o.T only. Rules: STUDIO_SPEC.md section 7.5. Wall meets floor at y = -14.
(function (S) {
  'use strict';
  var P = S.pal, PI = Math.PI;
  function soften(col, k) { return S.mix(col, P.cream, k === undefined ? 0.3 : k); }
  function wall(c, col) { S.flat(c, col, function () { c.rect(-900, -700, 1800, 760); }); }
  function floorFill(c, col) {
    S.flat(c, col, function () { c.rect(-1000, -14, 2000, 600); });
    S.flat(c, S.tone(col, -0.12), function () { c.rect(-1000, -14, 2000, 3); });
    S.flat(c, S.tone(col, -0.05), function () { c.rect(-1000, -11, 2000, 12); });
  }
  function baseboard(c, col) { S.soft(c, S.tone(col, -0.12), function () { c.rect(-900, -24, 1800, 10); }); }
  function cloud(c, x, y, s, col) {
    S.flat(c, col || P.cream, function () { S.blob(c, x, y, 60 * s, 22 * s); S.blob(c, x + 14 * s, y - 12 * s, 36 * s, 26 * s); S.blob(c, x + 34 * s, y - 2 * s, 40 * s, 20 * s); });
  }
  function treeBlob(c, x, base, h, trunkW, col, trunkCol, soft) {
    var f = soft ? S.soft : S.flat;
    f(c, trunkCol, function () { S.rr(c, x - trunkW / 2, base - h * 0.55, trunkW, h * 0.55, trunkW * 0.3); });
    f(c, col, function () { S.blob(c, x - h * 0.32, base - h, h * 0.64, h * 0.6); S.blob(c, x - h * 0.46, base - h * 0.78, h * 0.5, h * 0.4); S.blob(c, x - h * 0.04, base - h * 0.8, h * 0.5, h * 0.4); });
  }
  function windowPane(c, x, y, w, h, col) {
    S.flat(c, col, function () { S.rr(c, x, y, w, h, 3); });
    S.flat(c, S.tone(col, 0.35), function () { c.moveTo(x + 4, y + h - 4); c.lineTo(x + w * 0.35, y + 4); c.lineTo(x + w * 0.5, y + 4); c.lineTo(x + 14, y + h - 4); c.closePath(); });
  }
  function glow(c, o, x, y, r, a) { if (o.time !== 'day') S.light(c, x, y, r, P.gold_light, o.time === 'night' ? a : a * 0.55); }

  // ---------------------------------------------------------------------------------------------------------------
  // Framing note: a wide shot shows about 235 x 420 units (x +-117, y -258..+160), a medium shot 112 x 200 (x +-56,
  // y -144..+56), a close-up only 60 x 105 (x +-30). So every set puts its meaning in a BAND (y -150..-14) that repeats along
  // x, so that any crop shows the place, and keeps single landmarks within x +-130.
  S.set('school_yard', {
    size: [800, 400], base: '#E5E9D0',
    far: function (c, o) {
      S.sky(c, o);
      cloud(c, -90, -250, 1.1, soften(P.sky, 0.5)); cloud(c, 110, -210, 0.8, soften(P.sky, 0.5));
      S.flat(c, soften(P.sand_dark, 0.45), function () { c.moveTo(-900, -166); c.lineTo(900, -166); c.lineTo(900, -14); c.lineTo(-900, -14); c.closePath(); });
      S.flat(c, soften(P.teal_dark, 0.5), function () { c.rect(-900, -172, 1800, 8); });
    },
    mid: function (c, o) {
      S.soft(c, soften(P.brick, 0.5), function () { c.rect(-900, -160, 1800, 130); });
      for (var x = -420; x < 420; x += 64) S.soft(c, soften(P.sky, 0.3), function () { S.rr(c, x, -146, 40, 46, 4); });
      for (var x2 = -420; x2 < 420; x2 += 64) S.flat(c, soften(P.cream, 0.1), function () { c.rect(x2 + 19, -146, 2, 46); });
      S.soft(c, soften(P.teal_dark, 0.35), function () { S.rr(c, -26, -108, 52, 94, 5); });   // school door
      S.soft(c, P.gold_light, function () { c.arc(16, -62, 3, 0, PI * 2); });
      // fence
      treeBlob(c, 104, -14, 190, 16, P.leaf, P.wood, true);
      S.soft(c, P.cream, function () { S.rr(c, -420, -62, 840, 7, 2); S.rr(c, -420, -38, 840, 7, 2); });
      for (var f = -420; f < 420; f += 22) S.soft(c, P.cream, function () { S.rr(c, f, -70, 8, 56, 3); });
      S.soft(c, P.wood, function () { S.rr(c, -170, -48, 70, 9, 3); S.rr(c, -170, -28, 70, 8, 3); S.rr(c, -164, -22, 7, 22, 2); S.rr(c, -108, -22, 7, 22, 2); });
    },
    floor: function (c, o) { floorFill(c, S.mix(P.sand, P.sky, 0.22)); S.flat(c, soften(P.cream, 0.25), function () { c.rect(-1000, 34, 2000, 4); }); }
  });

  // ---------------------------------------------------------------------------------------------------------------
  S.set('shop_counter', {
    size: [800, 400], options: ['sign'], base: '#F4EBDA',
    far: function (c, o) { wall(c, S.mix(P.rose, P.cream, 0.8)); S.flat(c, S.mix(P.rose, P.cream, 0.7), function () { for (var x = -700; x < 700; x += 48) c.rect(x, -420, 20, 410); }); },
    mid: function (c, o) {
      baseboard(c, S.mix(P.rose, P.cream, 0.8));
      var cols = [P.teal, P.gold_light, P.coral_light, P.leaf, P.sky, P.plum, P.rose], r = S.rand('sc');
      for (var k = 0; k < 2; k++) {
        S.soft(c, S.tone(P.wood, 0.3), function () { S.rr(c, -420, -176 + k * 46, 840, 40, 2); });
        for (var x = -410; x < 410; x += 19) { var col = cols[Math.floor(r() * cols.length)], hh = 20 + Math.floor(r() * 12); S.soft(c, col, function () { S.rr(c, x, -140 + k * 46 - hh, 15, hh, 3); }); }
        S.soft(c, P.wood, function () { S.rr(c, -420, -138 + k * 46, 840, 5, 1.5); });
      }
      S.soft(c, P.teal_dark, function () { S.rr(c, -78, -204, 156, 32, 6); });
      S.text(c, (o.opt && o.opt.sign) || 'OPEN', -72, -201, 144, 26, { color: P.cream });
      // the counter with a register and a bell
      S.soft(c, P.wood, function () { S.rr(c, -420, -62, 840, 48, 5); });
      S.soft(c, S.tone(P.wood, 0.35), function () { S.rr(c, -420, -70, 840, 12, 4); });
      for (var q = -400; q < 400; q += 62) S.soft(c, S.tone(P.wood, 0.15), function () { S.rr(c, q, -48, 52, 28, 4); });
      S.soft(c, P.grey_light, function () { S.rr(c, 60, -96, 40, 26, 4); });
      S.soft(c, P.teal, function () { S.rr(c, 66, -118, 26, 20, 4); });
      S.soft(c, P.gold_light, function () { c.arc(-70, -70, 8, PI, 0); c.closePath(); });
    },
    floor: function (c, o) { floorFill(c, S.mix(P.sand, P.cream, 0.5)); }
  });

  S.set('shop_front', {
    size: [800, 400], options: ['sign'], base: '#EAE4D2',
    far: function (c, o) {
      S.sky(c, o);
      var cols = [P.sand_dark, P.rose, P.sky, P.teal_light, P.sand];
      for (var i = 0; i < 12; i++) S.flat(c, soften(cols[i % 5], 0.55), function () { S.rr(c, -700 + i * 120, -300 + (i % 3) * 30, 108, 300, 4); });
    },
    mid: function (c, o) {
      S.soft(c, S.mix(P.rose, P.cream, 0.6), function () { c.rect(-900, -240, 1800, 226); });
      S.soft(c, P.teal_dark, function () { S.rr(c, -78, -204, 156, 30, 5); });
      S.text(c, (o.opt && o.opt.sign) || 'SHOP', -72, -201, 144, 24, { color: P.cream });
      for (var i = -14; i < 14; i++) S.soft(c, i % 2 ? P.cream : P.teal, function () { c.moveTo(i * 36, -174); c.lineTo(i * 36 + 36, -174); c.lineTo(i * 36 + 36, -158); c.arc(i * 36 + 18, -158, 18, 0, PI); c.closePath(); });
      // window band with displays, door
      S.soft(c, S.mix(P.sky, P.cream, 0.4), function () { S.rr(c, -420, -128, 540, 102, 6); });
      for (var k = -420; k < 110; k += 66) S.flat(c, S.mix(P.sky, P.cream, 0.7), function () { c.moveTo(k + 10, -30); c.lineTo(k + 30, -122); c.lineTo(k + 40, -122); c.lineTo(k + 20, -30); c.closePath(); });
      S.soft(c, P.wood, function () { S.rr(c, -420, -70, 540, 7, 2); });
      var gc = [P.coral_light, P.gold_light, P.leaf, P.plum, P.rose];
      for (var g = 0; g < 8; g++) S.soft(c, gc[g % 5], function () { S.rr(c, -396 + g * 62 - (g > 3 ? 0 : 0), -104 + (g % 2) * 4, 36, 34 - (g % 2) * 4, 9); });
      S.soft(c, P.wood, function () { S.rr(c, 140, -140, 96, 126, 6); });
      S.soft(c, S.mix(P.sky, P.cream, 0.4), function () { S.rr(c, 150, -128, 76, 66, 4); });
      S.soft(c, P.gold, function () { c.arc(154, -42, 4, 0, PI * 2); });
      S.soft(c, P.cream, function () { S.rr(c, 158, -112, 60, 20, 4); });
      S.text(c, 'OPEN', 162, -110, 52, 16, { color: P.teal_dark });
    },
    floor: function (c, o) { floorFill(c, S.mix(P.grey_light, P.sand_light, 0.45)); S.flat(c, P.grey_light, function () { c.rect(-1000, 22, 2000, 3); }); },
    lights: function (c, o) { glow(c, o, -100, -90, 130, 0.4); }
  });

  // ---------------------------------------------------------------------------------------------------------------
  S.set('hospital_room', {
    size: [800, 400], base: '#E1EEEA',
    far: function (c, o) {
      wall(c, S.mix(P.teal_light, P.cream, 0.72));
      S.flat(c, S.mix(P.teal_light, P.cream, 0.55), function () { c.rect(-900, -76, 1800, 7); });
      // privacy curtain: pleated, scalloped, runs along the whole wall
      S.flat(c, S.mix(P.teal_light, P.cream, 0.45), function () { c.rect(-900, -330, 1800, 200); for (var x = -900; x < 900; x += 40) c.arc(x + 20, -130, 20, 0, PI); });
      S.flat(c, S.mix(P.teal_light, P.cream, 0.7), function () { for (var x = -900; x < 900; x += 40) c.rect(x + 16, -330, 6, 200); });
    },
    mid: function (c, o) {
      baseboard(c, S.mix(P.teal_light, P.cream, 0.72));
      S.soft(c, P.cream, function () { c.arc(0, -250, 28, 0, PI * 2); });
      S.soft(c, P.teal, function () { S.rr(c, -5, -270, 10, 40, 2); S.rr(c, -20, -255, 40, 10, 2); });
      // bed on the left: headboard, mattress, blanket
      S.soft(c, P.grey_light, function () { S.rr(c, -150, -92, 8, 78, 3); S.rr(c, -12, -62, 7, 48, 3); });
      S.soft(c, P.cream, function () { S.rr(c, -144, -56, 130, 30, 9); });
      S.soft(c, P.teal_light, function () { S.rr(c, -90, -56, 76, 30, 9); });
      S.soft(c, P.cream, function () { S.blob(c, -142, -72, 44, 22); });
      // monitor on a stand with a heartbeat line, on the right
      S.soft(c, P.grey, function () { S.rr(c, 82, -112, 5, 98, 2); S.rr(c, 66, -18, 36, 6, 3); });
      S.soft(c, P.grey_dark, function () { S.rr(c, 50, -178, 74, 54, 6); });
      S.flat(c, P.teal_dark, function () { S.rr(c, 57, -171, 60, 40, 3); });
      S.flat(c, P.leaf, function () { c.moveTo(60, -152); c.lineTo(76, -152); c.lineTo(82, -166); c.lineTo(88, -138); c.lineTo(94, -152); c.lineTo(114, -152); c.lineTo(114, -150); c.lineTo(94, -150); c.lineTo(88, -134); c.lineTo(82, -162); c.lineTo(76, -150); c.lineTo(60, -150); c.closePath(); });
      // IV stand
      S.soft(c, P.grey, function () { S.rr(c, -20, -200, 4, 186, 2); S.rr(c, -32, -200, 28, 4, 2); });
      S.soft(c, P.sky, function () { S.rr(c, -34, -180, 16, 30, 7); });
    },
    floor: function (c, o) { floorFill(c, S.mix(P.grey_light, P.teal_light, 0.3)); },
    lights: function (c, o) { if (o.time !== 'day') S.light(c, 87, -150, 60, P.leaf, 0.3); }
  });

  // ---------------------------------------------------------------------------------------------------------------
  S.set('forest', {
    size: [800, 400], base: '#D8E6CF',
    far: function (c, o) {
      S.sky(c, o);
      S.flat(c, soften(P.leaf, 0.55), function () { S.blob(c, -400, -190, 300, 170); S.blob(c, -160, -210, 300, 190); S.blob(c, 100, -190, 320, 180); S.blob(c, 330, -200, 300, 180); });
      for (var i = -12; i <= 12; i++) treeBlob(c, i * 46 + (i % 2) * 14, -20, 160 + (i % 3) * 26, 10, soften(P.leaf_dark, 0.5), soften(P.wood_dark, 0.5), false);
    },
    mid: function (c, o) {
      var xs = [-118, -52, 44, 104, 184, -190];
      xs.forEach(function (x, i) {
        var w = 16 + (i % 3) * 5;
        S.soft(c, P.wood, function () { S.rr(c, x - w / 2, -340, w, 330, w * 0.4); });
        S.soft(c, S.tone(P.wood, 0.25), function () { S.rr(c, x - 2, -300 + i * 12, 4, 44, 2); S.rr(c, x - 1, -170 + i * 7, 3, 34, 2); });
        S.soft(c, i % 2 ? P.leaf : P.leaf_dark, function () { S.blob(c, x - 50, -300, 100, 70); });
      });
      for (var b = -400; b < 400; b += 74) S.soft(c, b % 2 ? P.leaf : P.leaf_dark, function () { S.blob(c, b, -52 - (b % 3) * 3, 62, 40); });
      [[-70, 0.9], [-58, 0.6], [86, 0.8]].forEach(function (m) { S.soft(c, P.cream, function () { S.rr(c, m[0] - 3 * m[1], -22 * m[1] - 6, 6 * m[1], 18 * m[1], 2); }); S.soft(c, P.coral_light, function () { c.arc(m[0], -24 * m[1] - 6, 14 * m[1], PI, 0); c.closePath(); }); });
    },
    near: function (c, o) {
      S.soft(c, P.leaf_dark, function () { S.blob(c, -128, 4, 40, 26); S.blob(c, -108, 12, 30, 18); S.blob(c, 92, 4, 42, 26); S.blob(c, 120, 12, 28, 18); });
    },
    floor: function (c, o) { floorFill(c, S.mix(P.leaf, P.sand, 0.55)); S.flat(c, S.mix(P.leaf, P.sand, 0.4), function () { c.ellipse(-50, 50, 120, 14, 0, 0, PI * 2); c.ellipse(120, 74, 90, 11, 0, 0, PI * 2); }); }
  });

  // ---------------------------------------------------------------------------------------------------------------
  S.set('beach', {
    size: [800, 400], base: '#F0E4C4',
    far: function (c, o) {
      S.sky(c, o);
      S.flat(c, soften(P.gold_light, 0.2), function () { c.arc(70, -190, 22, 0, PI * 2); });
      cloud(c, -80, -230, 1.1, soften(P.sky, 0.55)); cloud(c, 130, -170, 0.7, soften(P.sky, 0.55));
      S.flat(c, S.mix(P.teal, P.sky, 0.5), function () { c.rect(-900, -112, 1800, 100); });
      S.flat(c, S.mix(P.teal, P.sky, 0.32), function () { c.rect(-900, -112, 1800, 5); c.rect(-900, -84, 1800, 4); c.rect(-900, -60, 1800, 4); });
      S.flat(c, soften(P.cream, 0.1), function () { for (var i = -8; i < 8; i++) S.rr(c, i * 64 + (i % 2) * 20, -98 - (i % 3) * 3, 22, 4, 2); });
    },
    mid: function (c, o) {
      S.soft(c, S.mix(P.sand_dark, P.teal_light, 0.3), function () { c.moveTo(-420, -14); c.lineTo(-420, -46); c.quadraticCurveTo(-210, -60, 0, -44); c.quadraticCurveTo(210, -30, 420, -52); c.lineTo(420, -14); c.closePath(); });
      S.soft(c, P.cream, function () { c.moveTo(-420, -46); c.quadraticCurveTo(-210, -60, 0, -44); c.quadraticCurveTo(210, -30, 420, -52); c.lineTo(420, -44); c.quadraticCurveTo(210, -22, 0, -36); c.quadraticCurveTo(-210, -52, -420, -38); c.closePath(); });
      // palm tree
      S.soft(c, P.wood, function () { c.moveTo(-106, -14); c.quadraticCurveTo(-96, -90, -118, -150); c.lineTo(-106, -154); c.quadraticCurveTo(-80, -90, -90, -14); c.closePath(); });
      [[-1, -14], [1, -26], [-1, -40], [1, 6]].forEach(function (a, i) { S.soft(c, i % 2 ? P.leaf : P.leaf_dark, function () { c.moveTo(-112, -154); c.quadraticCurveTo(-112 + a[0] * 44, -190 + a[1], -112 + a[0] * 72, -132 + a[1]); c.quadraticCurveTo(-112 + a[0] * 36, -164 + a[1], -112, -154); c.closePath(); }); });
      // umbrella and towel
      S.soft(c, P.wood_dark, function () { S.rr(c, 92, -134, 4, 120, 2); });
      S.soft(c, P.coral, function () { c.moveTo(48, -128); c.quadraticCurveTo(94, -180, 142, -128); c.closePath(); });
      S.soft(c, P.cream, function () { c.moveTo(70, -150); c.quadraticCurveTo(94, -180, 118, -150); c.quadraticCurveTo(94, -160, 70, -150); c.closePath(); });
    },
    floor: function (c, o) { floorFill(c, S.mix(P.sand, P.cream, 0.35)); S.flat(c, S.mix(P.sand_dark, P.cream, 0.5), function () { c.ellipse(-40, 62, 100, 9, 0, 0, PI * 2); c.ellipse(130, 96, 70, 7, 0, 0, PI * 2); }); S.flat(c, S.mix(P.teal_light, P.cream, 0.4), function () { S.rr(c, 40, 26, 90, 14, 4); }); }
  });

  // ---------------------------------------------------------------------------------------------------------------
  var RT = [[-420, 70, 120], [-346, 56, 80], [-286, 80, 170], [-200, 60, 110], [-134, 84, 190], [-44, 64, 90], [26, 92, 150], [124, 60, 200], [190, 80, 100], [276, 70, 160], [352, 80, 120]];  // x, width, height above y=-14
  function rtTop(x) { for (var i = 0; i < RT.length; i++) if (x >= RT[i][0] && x <= RT[i][0] + RT[i][1]) return -14 - RT[i][2]; return 0; }
  S.set('rooftop_night', {
    size: [800, 400], base: '#CFD5E0',
    far: function (c, o) {
      S.sky(c, o);
      S.flat(c, P.cream, function () { c.arc(52, -226, 26, 0, PI * 2); });
      S.flat(c, S.mix(P.sky, P.gold_light, 0.35), function () { c.arc(62, -234, 21, 0, PI * 2); });
      RT.forEach(function (b, i) { S.flat(c, S.mix(P.grey_dark, P.plum, 0.15 + (i % 3) * 0.12), function () { S.rr(c, b[0], -14 - b[2], b[1], b[2] + 14, 3); }); });
      [[-134, 190], [124, 200]].forEach(function (b) { S.flat(c, P.grey_dark, function () { S.rr(c, b[0] + 38, -14 - b[1] - 30, 3, 30, 1); }); });
    },
    mid: function (c, o) {
      var r = S.rand('rn-mid');
      RT.forEach(function (b, i) {
        if (i % 2) return;
        for (var a = 0; a < Math.floor(b[1] / 22); a++) for (var q = 0; q < Math.floor(b[2] / 30); q++) if (r() > 0.4) S.flat(c, S.mix(P.gold_light, P.grey_dark, 0.55), function () { S.rr(c, b[0] + 8 + a * 22, -14 - b[2] + 10 + q * 30, 12, 16, 2); });
      });
      S.soft(c, P.grey, function () { S.rr(c, -420, -52, 840, 38, 3); });
      S.soft(c, P.grey_light, function () { S.rr(c, -420, -58, 840, 11, 3); });
      for (var x = -400; x < 400; x += 46) S.flat(c, S.tone(P.grey, -0.1), function () { c.rect(x, -46, 3, 32); });
      // water tank, vent, a string of bulbs
      S.soft(c, P.wood_dark, function () { S.rr(c, 150, -120, 44, 38, 5); S.rr(c, 154, -82, 5, 30, 2); S.rr(c, 184, -82, 5, 30, 2); });
      S.soft(c, S.tone(P.wood_dark, 0.2), function () { c.moveTo(146, -120); c.lineTo(172, -138); c.lineTo(198, -120); c.closePath(); });
      S.soft(c, P.grey_dark, function () { S.rr(c, -150, -108, 6, 56, 2); S.rr(c, -160, -96, 26, 4, 2); S.rr(c, -157, -82, 20, 4, 2); });
    },
    floor: function (c, o) { floorFill(c, S.mix(P.grey_light, P.sand_light, 0.35)); S.flat(c, P.grey_light, function () { c.rect(-1000, 40, 2000, 3); }); },
    lights: function (c, o) {
      if (o.time === 'day') return;
      var r = S.rand('rn-stars');
      for (var i = 0; i < 70; i++) {
        var x = -170 + r() * 340, y = -330 + r() * 250, tw = 0.5 + 0.5 * Math.sin(o.T * 2 + i * 1.7), top = rtTop(x);
        if (top && y > top - 8) continue;
        S.flat(c, P.cream, function () { c.arc(x, y, 1.3 + (i % 3) * 0.6 + tw * 0.4, 0, PI * 2); });
      }
      S.light(c, 52, -226, 80, P.cream, 0.25);
      RT.forEach(function (b, i) { if (i % 2 === 0) S.light(c, b[0] + b[1] / 2, -14 - b[2] / 2, b[1] * 0.7, P.gold_light, 0.12); });
    }
  });

  // ---------------------------------------------------------------------------------------------------------------
  function scenery(c, o, x0, y0, w, h, speed) {   // passing trees and houses, a function of o.T only
    c.save(); c.beginPath(); c.rect(x0, y0, w, h); c.clip();
    S.flat(c, S.mix(P.sky, P.cream, 0.4), function () { c.rect(x0, y0, w, h); });
    S.flat(c, soften(P.leaf, 0.5), function () { c.rect(x0, y0 + h * 0.7, w, h * 0.32); });
    var period = 64, off = (o.T * speed) % period;
    for (var i = -1; i < Math.ceil(w / period) + 2; i++) {
      var x = x0 + i * period - off + 18;
      if ((i + 1000) % 2) treeBlob(c, x + 12, y0 + h * 0.76, h * 0.62, 6, soften(P.leaf_dark, 0.45), soften(P.wood, 0.4), false);
      else { S.flat(c, soften(P.rose, 0.5), function () { S.rr(c, x - 16, y0 + h * 0.42, 32, h * 0.34, 3); }); S.flat(c, soften(P.brick, 0.4), function () { c.moveTo(x - 20, y0 + h * 0.43); c.lineTo(x, y0 + h * 0.22); c.lineTo(x + 20, y0 + h * 0.43); c.closePath(); }); }
    }
    c.restore();
  }
  S.set('bus_interior', {
    size: [800, 400], base: '#DCE6E0',
    far: function (c, o) {
      wall(c, S.mix(P.grey_light, P.cream, 0.45));
      for (var i = -6; i < 6; i++) { scenery(c, o, i * 100 - 44, -178, 88, 76, 40); }
      S.flat(c, S.mix(P.teal, P.cream, 0.55), function () { c.rect(-900, -340, 1800, 150); });
    },
    mid: function (c, o) {
      for (var i = -6; i < 6; i++) S.soft(c, P.cream, function () { S.rr(c, i * 100 - 50, -184, 100, 6, 2); S.rr(c, i * 100 - 50, -104, 100, 6, 2); S.rr(c, i * 100 + 40, -184, 10, 86, 2); });
      for (var s = -4; s < 4; s++) {
        S.soft(c, s % 2 ? P.teal : P.teal_dark, function () { S.rr(c, s * 112 - 50, -92, 100, 78, 12); });
        S.soft(c, S.tone(P.teal, 0.25), function () { S.rr(c, s * 112 - 36, -90, 72, 24, 9); });
      }
      S.soft(c, P.grey, function () { S.rr(c, -420, -208, 840, 6, 3); S.rr(c, -44, -208, 6, 200, 3); S.rr(c, 62, -208, 6, 200, 3); });
      [-100, 112].forEach(function (x) { S.soft(c, P.gold_light, function () { S.rr(c, x - 2, -202, 4, 34, 2); c.arc(x, -164, 9, 0, PI * 2); }); S.flat(c, S.mix(P.sky, P.cream, 0.6), function () { c.arc(x, -164, 5, 0, PI * 2); }); });
    },
    floor: function (c, o) { floorFill(c, S.mix(P.grey_light, P.sand_light, 0.25)); S.flat(c, S.mix(P.gold_light, P.grey_light, 0.6), function () { c.rect(-1000, 14, 2000, 5); }); }
  });

  S.set('car_interior', {
    size: [800, 400], base: '#D8DEDC',
    far: function (c, o) {
      wall(c, S.mix(P.grey, P.cream, 0.55));
      for (var i = -3; i < 3; i++) scenery(c, o, i * 150 + 4, -200, 142, 84, 60);
    },
    mid: function (c, o) {
      for (var i = -3; i < 3; i++) S.soft(c, S.mix(P.grey_dark, P.cream, 0.35), function () { S.rr(c, i * 150 - 4, -206, 150, 8, 3); S.rr(c, i * 150 - 4, -120, 150, 8, 3); S.rr(c, i * 150 - 4, -206, 8, 94, 3); });
      // door panel with an armrest and a handle
      S.soft(c, S.mix(P.plum, P.grey, 0.5), function () { c.rect(-900, -114, 1800, 100); });
      S.soft(c, S.tone(P.plum, 0.15), function () { S.rr(c, -420, -80, 840, 20, 10); });
      S.soft(c, P.grey_light, function () { S.rr(c, 40, -104, 30, 8, 4); });
      S.soft(c, P.grey_dark, function () { S.rr(c, -66, -98, 12, 14, 4); });
      // seat belt strap
      S.soft(c, P.grey_dark, function () { c.moveTo(-120, -206); c.lineTo(-102, -206); c.lineTo(-58, -14); c.lineTo(-76, -14); c.closePath(); });
      S.soft(c, P.gold_light, function () { S.rr(c, -92, -128, 14, 14, 3); });
    },
    near: function (c, o) {
      S.soft(c, P.plum, function () { S.rr(c, -160, -120, 46, 160, 20); S.rr(c, 114, -120, 46, 160, 20); });
    },
    floor: function (c, o) { floorFill(c, S.mix(P.grey, P.sand_light, 0.55)); }
  });

  // ---------------------------------------------------------------------------------------------------------------
  S.set('porch', {
    size: [800, 400], base: '#E6D8BC',
    far: function (c, o) {
      wall(c, S.mix(P.sand, P.cream, 0.55));
      S.flat(c, S.mix(P.sand, P.cream, 0.38), function () { for (var y = -410; y < -24; y += 22) c.rect(-900, y, 1800, 3); });
    },
    mid: function (c, o) {
      baseboard(c, S.mix(P.sand, P.cream, 0.55));
      S.soft(c, P.cream, function () { S.rr(c, -62, -176, 124, 164, 8); });
      S.soft(c, P.teal, function () { S.rr(c, -52, -166, 104, 154, 6); });
      S.soft(c, S.tone(P.teal, 0.2), function () { S.rr(c, -42, -154, 38, 56, 4); S.rr(c, 4, -154, 38, 56, 4); S.rr(c, -42, -90, 38, 66, 4); S.rr(c, 4, -90, 38, 66, 4); });
      S.soft(c, P.gold, function () { c.arc(40, -80, 4.6, 0, PI * 2); });
      S.soft(c, P.grey_light, function () { S.rr(c, 76, -128, 16, 26, 5); });
      S.soft(c, P.gold_light, function () { S.rr(c, 79, -123, 10, 16, 4); });
      S.soft(c, P.cream, function () { S.rr(c, -200, -150, 90, 90, 5); });
      S.flat(c, S.mix(P.sky, P.cream, 0.35), function () { S.rr(c, -193, -143, 76, 76, 3); });
      S.flat(c, P.cream, function () { c.rect(-157, -143, 3, 76); c.rect(-193, -107, 76, 3); });
      S.soft(c, P.brick, function () { S.rr(c, 114, -50, 34, 36, 6); });
      S.soft(c, P.leaf, function () { S.blob(c, 108, -104, 46, 58); S.blob(c, 124, -126, 30, 40); });
    },
    floor: function (c, o) {
      floorFill(c, S.mix(P.wood, P.sand_light, 0.55));
      S.flat(c, S.mix(P.wood, P.sand_light, 0.4), function () { for (var x = -520; x < 600; x += 90) c.rect(x, -11, 3, 160); });
      S.flat(c, S.mix(P.teal, P.cream, 0.55), function () { S.rr(c, -50, 12, 100, 24, 5); });
    },
    lights: function (c, o) { glow(c, o, 84, -115, 90, 0.55); }
  });

  // ---------------------------------------------------------------------------------------------------------------
  S.set('dream_void', {
    size: [800, 400], base: '#D8CFE0',
    far: function (c, o) {
      var a = S.mix(P.plum, P.cream, 0.6), b = S.mix(P.teal_light, P.cream, 0.4);
      wall(c, a);
      S.flat(c, S.mix(a, b, 0.5), function () { c.rect(-900, -190, 1800, 300); });
      S.flat(c, b, function () { c.rect(-900, -88, 1800, 120); });
      S.flat(c, S.tone(a, 0.3), function () { c.arc(0, -150, 120, 0, PI * 2); });
      S.flat(c, S.tone(a, 0.5), function () { c.arc(0, -150, 74, 0, PI * 2); });
      var r = S.rand('dream-stars');
      for (var i = 0; i < 30; i++) {
        var x = -170 + r() * 340, y = -330 + r() * 240 + Math.sin(o.T * 0.8 + i) * 5, s = 3 + r() * 4;
        S.flat(c, P.cream, function () { for (var k = 0; k < 8; k++) { var an = k * PI / 4 - PI / 2, rr = k % 2 ? s * 0.45 : s; c.lineTo(x + Math.cos(an) * rr, y + Math.sin(an) * rr); } c.closePath(); });
      }
    },
    mid: function (c, o) {
      [[-110, -90, 1.1], [30, -150, 0.8], [80, -70, 0.9], [-30, -220, 0.7], [-180, -160, 0.8], [170, -150, 0.8]].forEach(function (p, i) {
        var dy = Math.sin(o.T * 0.7 + i * 1.7) * 6;
        S.soft(c, P.cream, function () { S.blob(c, p[0], p[1] + dy, 90 * p[2], 30 * p[2]); S.blob(c, p[0] + 20 * p[2], p[1] - 16 * p[2] + dy, 54 * p[2], 34 * p[2]); S.blob(c, p[0] + 52 * p[2], p[1] - 2 * p[2] + dy, 60 * p[2], 26 * p[2]); });
      });
      S.soft(c, S.mix(P.rose, P.cream, 0.4), function () { S.blob(c, -150, -50, 130, 40); S.blob(c, 60, -46, 150, 36); });
    },
    floor: function (c, o) {
      floorFill(c, S.mix(P.teal_light, P.plum, 0.25));
      S.flat(c, S.mix(P.teal_light, P.cream, 0.5), function () { c.ellipse(0, 50, 190, 24, 0, 0, PI * 2); });
      S.flat(c, S.mix(P.teal_light, P.cream, 0.7), function () { c.ellipse(0, 50, 120, 14, 0, 0, PI * 2); });
    },
    lights: function (c, o) { S.light(c, 0, -150, 150, P.cream, 0.18); }
  });
})(window.Studio);
