// sets.js - the 12 core sets of vocab.json. Owner: render track.
// Each set: far (wall or sky, no outline), mid (furniture, soft outline), floor (plain, captions sit over it),
// optional lights (drawn after the time-of-day grade; this is the only place that may look at o.time).
// Units: x from -400 to 400 is the set; characters stand between -200 and 200; the wall meets the floor at y = -14.
// far is drawn from y = -420 to +40 and x -700..700 (see stage.js header). Coral and gold are kept for the story.
// Options: classroom {board: "TEXT"}, shop {sign: "TEXT"}, void {color: palette name or hex}.
(function (S) {
  'use strict';
  var P = S.pal, PI = Math.PI;
  function wall(c, col) { S.flat(c, col, function () { c.rect(-900, -700, 1800, 760); }); }
  function floorFill(c, col, line) {
    S.flat(c, col, function () { c.rect(-1000, -14, 2000, 600); });
    S.flat(c, S.tone(col, -0.12), function () { c.rect(-1000, -14, 2000, 3); });
    S.flat(c, S.tone(col, -0.05), function () { c.rect(-1000, -11, 2000, 12); });
  }
  function base(c, col) { S.soft(c, S.tone(col, -0.12), function () { c.rect(-900, -24, 1800, 10); }); }
  function windowAt(c, o, x, y, w, h, frame) {
    c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip(); S.sky(c, o);
    S.flat(c, S.mix(P.leaf, P.sky, 0.45), function () { S.blob(c, x - 20, y + h * 0.62, w * 0.7, h * 0.6); S.blob(c, x + w * 0.45, y + h * 0.7, w * 0.8, h * 0.5); });
    c.restore();
    var fc = frame || P.cream;
    S.flat(c, fc, function () { c.rect(x - 4, y - 4, w + 8, 6); c.rect(x - 4, y + h - 2, w + 8, 7); c.rect(x - 4, y - 4, 6, h + 8); c.rect(x + w - 2, y - 4, 6, h + 8); c.rect(x + w / 2 - 2, y, 4, h); c.rect(x, y + h / 2 - 2, w, 4); });
  }
  function windowGlow(c, o, x, y, w, h) {
    if (o.time === 'day') return;
    S.light(c, x + w / 2, y + h / 2, Math.max(w, h) * 0.9, P.gold_light, o.time === 'night' ? 0.35 : 0.18);
  }
  function lampGlow(c, o, x, y, r) { if (o.time !== 'day') S.light(c, x, y, r, P.gold_light, o.time === 'night' ? 0.55 : 0.3); }
  function frameArt(c, x, y, w, h, col) {
    S.soft(c, P.wood, function () { S.rr(c, x, y, w, h, 2); });
    S.flat(c, col, function () { S.rr(c, x + 3, y + 3, w - 6, h - 6, 1); });
    S.flat(c, S.tone(col, 0.35), function () { S.blob(c, x + w * 0.2, y + h * 0.45, w * 0.6, h * 0.4); });
  }
  function plant(c, x, y, s) {
    S.soft(c, P.leaf, function () { S.blob(c, x - 12 * s, y - 34 * s, 24 * s, 26 * s); S.blob(c, x - 18 * s, y - 24 * s, 16 * s, 16 * s); S.blob(c, x + 2 * s, y - 26 * s, 16 * s, 16 * s); });
    S.soft(c, P.brick, function () { S.rr(c, x - 8 * s, y - 14 * s, 16 * s, 14 * s, 3); });
  }

  S.set('void', {
    size: [800, 400], options: ['color'],
    far: function (c, o) {
      var col = (o.opt && o.opt.color) ? (P[o.opt.color] || o.opt.color) : S.mix(P.teal_light, P.cream, 0.35);
      wall(c, col);
      S.flat(c, S.tone(col, 0.25), function () { c.arc(0, -90, 150, 0, PI * 2); });
    },
    floor: function (c, o) {
      var col = (o.opt && o.opt.color) ? (P[o.opt.color] || o.opt.color) : S.mix(P.teal_light, P.cream, 0.35);
      S.flat(c, S.tone(col, -0.08), function () { c.rect(-1000, -14, 2000, 600); });
    }
  });

  S.set('bedroom', {
    size: [800, 400], base: '#DCEBEA',
    far: function (c, o) {
      wall(c, S.mix(P.sky, P.cream, 0.35));
      S.flat(c, S.mix(P.sky, P.teal_light, 0.5), function () { for (var x = -700; x < 700; x += 60) c.rect(x, -420, 26, 420); });
      windowAt(c, o, 40, -150, 90, 80);
    },
    mid: function (c, o) {
      // curtains
      S.soft(c, P.rose, function () { S.rr(c, 22, -160, 22, 100, 8); S.rr(c, 126, -160, 22, 100, 8); });
      base(c, S.mix(P.sky, P.cream, 0.35));
      // bed
      S.soft(c, P.wood, function () { S.rr(c, -330, -80, 16, 68, 4); });
      S.soft(c, P.teal, function () { S.rr(c, -320, -46, 160, 34, 10); });
      S.soft(c, P.cream, function () { S.blob(c, -314, -62, 44, 20); });
      S.soft(c, S.tone(P.teal, 0.3), function () { S.rr(c, -270, -50, 110, 12, 6); });
      // shelf with books
      S.soft(c, P.wood, function () { S.rr(c, -150, -128, 70, 6, 2); });
      [P.teal_dark, P.sand_dark, P.plum, P.leaf].forEach(function (col, i) { S.soft(c, col, function () { S.rr(c, -144 + i * 12, -152, 10, 24, 2); }); });
      frameArt(c, 220, -150, 44, 56, P.teal_light);
      // dresser
      S.soft(c, S.tone(P.wood, 0.25), function () { S.rr(c, 240, -70, 90, 56, 5); });
      S.soft(c, S.tone(P.wood, 0.1), function () { S.rr(c, 248, -62, 74, 18, 3); S.rr(c, 248, -38, 74, 18, 3); });
      S.soft(c, P.gold_light, function () { S.rr(c, 296, -96, 16, 26, 6); });
    },
    floor: function (c, o) { floorFill(c, S.mix(P.wood, P.sand_light, 0.55)); S.flat(c, S.mix(P.teal_light, P.cream, 0.4), function () { c.ellipse(0, 40, 170, 26, 0, 0, PI * 2); }); },
    lights: function (c, o) { windowGlow(c, o, 40, -150, 90, 80); lampGlow(c, o, 304, -96, 70); }
  });

  S.set('kitchen', {
    size: [800, 400], base: '#F3E7CB',
    far: function (c, o) {
      wall(c, P.sand_light);
      S.flat(c, S.mix(P.teal_light, P.cream, 0.45), function () { for (var x = -700; x < 700; x += 20) for (var y = -100; y < -54; y += 20) c.rect(x + 1, y + 1, 18, 18); });
      windowAt(c, o, -60, -190, 100, 70);
    },
    mid: function (c, o) {
      base(c, P.sand_light);
      S.soft(c, P.teal, function () { S.rr(c, -300, -150, 140, 46, 4); S.rr(c, 120, -150, 150, 46, 4); });
      S.soft(c, S.tone(P.teal, 0.2), function () { S.rr(c, -300, -56, 570, 44, 4); });
      S.soft(c, P.cream, function () { S.rr(c, -306, -60, 582, 7, 3); });
      for (var i = 0; i < 6; i++) S.soft(c, S.tone(P.teal, 0.35), function () { S.rr(c, -292 + i * 94, -48, 84, 30, 4); });
      S.soft(c, P.grey_light, function () { S.rr(c, 290, -170, 70, 156, 8); });
      S.soft(c, S.tone(P.grey_light, -0.1), function () { S.rr(c, 296, -112, 58, 4, 2); });
      S.soft(c, P.grey, function () { S.rr(c, 344, -160, 4, 30, 2); S.rr(c, 344, -104, 4, 40, 2); });
      S.soft(c, P.grey_dark, function () { S.rr(c, -40, -64, 70, 6, 3); });
      S.soft(c, P.coral_light, function () { S.rr(c, -230, -80, 26, 20, 5); });
      plant(c, 160, -60, 1);
    },
    floor: function (c, o) {
      floorFill(c, S.mix(P.sand, P.cream, 0.4));
    },
    lights: function (c, o) { windowGlow(c, o, -60, -190, 100, 70); }
  });

  S.set('living_room', {
    size: [800, 400], base: '#E3EBD8',
    far: function (c, o) {
      wall(c, S.mix(P.leaf, P.cream, 0.72));
      windowAt(c, o, -260, -180, 110, 100);
    },
    mid: function (c, o) {
      base(c, S.mix(P.leaf, P.cream, 0.72));
      frameArt(c, 40, -170, 60, 46, P.sky); frameArt(c, 112, -160, 34, 34, P.sand);
      S.soft(c, P.teal, function () { S.rr(c, -10, -66, 210, 52, 16); });
      S.soft(c, S.tone(P.teal, 0.15), function () { S.rr(c, -2, -92, 194, 40, 14); });
      S.soft(c, S.tone(P.teal, 0.3), function () { S.rr(c, 18, -62, 80, 22, 8); S.rr(c, 104, -62, 80, 22, 8); });
      S.soft(c, P.grey_dark, function () { S.rr(c, -110, -150, 4, 136, 2); });
      S.soft(c, P.sand, function () { c.moveTo(-126, -150); c.lineTo(-90, -150); c.lineTo(-98, -176); c.lineTo(-118, -176); c.closePath(); });
      plant(c, 300, -14, 1.6);
    },
    floor: function (c, o) { floorFill(c, S.mix(P.wood, P.sand_light, 0.5)); },
    lights: function (c, o) { windowGlow(c, o, -260, -180, 110, 100); lampGlow(c, o, -108, -160, 90); }
  });

  S.set('front_door', {
    size: [800, 400], base: '#DDEFF0',
    far: function (c, o) {
      S.sky(c, o);
      S.flat(c, S.mix(P.leaf, P.sky, 0.4), function () { S.blob(c, -800, -120, 700, 200); S.blob(c, 100, -100, 800, 200); });
    },
    mid: function (c, o) {
      S.soft(c, S.mix(P.brick, P.sand_light, 0.35), function () { c.rect(-380, -300, 760, 290); });
      S.soft(c, P.navy, function () { c.moveTo(-420, -290); c.lineTo(0, -380); c.lineTo(420, -290); c.closePath(); });
      S.soft(c, P.wood, function () { S.rr(c, 70, -134, 62, 120, 4); });
      S.soft(c, P.gold, function () { c.arc(120, -72, 3.5, 0, PI * 2); });
      S.soft(c, P.cream, function () { S.rr(c, 60, -144, 82, 10, 3); });
      [[-260, -190], [-150, -190], [230, -190]].forEach(function (p) { windowAt(c, o, p[0], p[1], 70, 64, P.cream); });
      S.soft(c, P.leaf, function () { S.blob(c, -300, -60, 120, 50); S.blob(c, 200, -60, 140, 50); });
      S.soft(c, P.grey_light, function () { S.rr(c, 64, -18, 74, 8, 3); });
    },
    floor: function (c, o) {
      S.flat(c, S.mix(P.leaf, P.cream, 0.45), function () { c.rect(-1000, -14, 2000, 600); });
      S.flat(c, S.mix(P.sand, P.cream, 0.3), function () { c.moveTo(70, -14); c.lineTo(132, -14); c.lineTo(220, 400); c.lineTo(-20, 400); c.closePath(); });
    },
    lights: function (c, o) { if (o.time !== 'day') S.light(c, 100, -150, 90, P.gold_light, 0.45); }
  });

  S.set('classroom', {
    size: [800, 400], options: ['board'], base: '#F2E9D2',
    far: function (c, o) {
      wall(c, S.mix(P.sand_light, P.cream, 0.3));
      S.flat(c, S.mix(P.teal_light, P.cream, 0.4), function () { c.rect(-900, -60, 1800, 46); });
      windowAt(c, o, 260, -200, 90, 120);
    },
    mid: function (c, o) {
      base(c, S.mix(P.teal_light, P.cream, 0.4));
      S.soft(c, P.wood, function () { S.rr(c, -140, -236, 280, 116, 6); });
      S.soft(c, S.mix(P.teal_dark, P.leaf_dark, 0.5), function () { S.rr(c, -132, -228, 264, 100, 3); });
      if (o.opt && o.opt.board) { S._what = 'set board'; S.text(c, o.opt.board, -118, -222, 236, 50, { color: P.cream }); }
      else S.line(c, function () { c.moveTo(-100, -200); c.quadraticCurveTo(-70, -220, -40, -200); c.moveTo(-10, -190); c.lineTo(60, -190); }, P.cream);
      S.soft(c, P.cream, function () { S.rr(c, -150, -70, 40, 4, 2); });
      S.soft(c, P.cream, function () { c.arc(190, -200, 20, 0, PI * 2); });
      S.line(c, function () { c.moveTo(190, -200); c.lineTo(190, -212); c.moveTo(190, -200); c.lineTo(200, -196); });
      // desks along the back
      [-330, 300].forEach(function (x) {
        S.soft(c, P.wood, function () { S.rr(c, x - 40, -50, 80, 8, 3); });
        S.soft(c, P.grey_dark, function () { S.rr(c, x - 34, -42, 5, 28, 2); S.rr(c, x + 29, -42, 5, 28, 2); });
      });
    },
    floor: function (c, o) { floorFill(c, S.mix(P.grey_light, P.sand_light, 0.4)); },
    lights: function (c, o) { windowGlow(c, o, 260, -200, 90, 120); }
  });

  S.set('school_hall', {
    size: [800, 400], base: '#DDEDEA',
    far: function (c, o) { wall(c, S.mix(P.teal_light, P.cream, 0.5)); S.flat(c, S.mix(P.sand_light, P.cream, 0.3), function () { c.rect(-900, -700, 1800, 470); }); },
    mid: function (c, o) {
      base(c, S.mix(P.teal_light, P.cream, 0.5));
      for (var i = -8; i <= 7; i++) {
        var x = i * 46;
        if (x > -120 && x < -20) continue;
        S.soft(c, i % 5 === 2 ? S.tone(P.teal, 0.25) : P.teal, function () { S.rr(c, x, -190, 44, 172, 3); });
        S.soft(c, S.tone(P.teal, -0.15), function () { for (var k = 0; k < 4; k++) S.rr(c, x + 10, -178 + k * 6, 24, 3, 1); });
        S.soft(c, P.grey_light, function () { S.rr(c, x + 34, -110, 4, 16, 2); });
      }
      S.soft(c, P.wood, function () { S.rr(c, -112, -170, 84, 80, 4); });
      S.soft(c, P.cream, function () { S.rr(c, -104, -162, 30, 22, 1); S.rr(c, -68, -156, 32, 28, 1); S.rr(c, -98, -134, 36, 30, 1); });
      S.soft(c, P.gold_light, function () { S.rr(c, -60, -122, 22, 22, 1); });
    },
    floor: function (c, o) {
      floorFill(c, S.mix(P.grey_light, P.cream, 0.35));
      S.flat(c, S.mix(P.grey_light, P.cream, 0.6), function () { c.ellipse(-120, 40, 120, 6, 0, 0, PI * 2); c.ellipse(160, 70, 90, 5, 0, 0, PI * 2); });
    }
  });

  S.set('cafeteria', {
    size: [800, 400], base: '#F5E8C8',
    far: function (c, o) { wall(c, S.mix(P.gold_light, P.cream, 0.55)); windowAt(c, o, -330, -200, 100, 90); windowAt(c, o, 240, -200, 100, 90); },
    mid: function (c, o) {
      base(c, S.mix(P.gold_light, P.cream, 0.55));
      S.soft(c, P.teal_dark, function () { S.rr(c, -150, -220, 260, 90, 6); });
      [0, 1, 2].forEach(function (k) { S.soft(c, P.cream, function () { S.rr(c, -134, -206 + k * 26, 150, 8, 3); }); S.soft(c, P.gold_light, function () { S.rr(c, 40, -206 + k * 26, 50, 8, 3); }); });
      S.soft(c, P.grey_light, function () { S.rr(c, -220, -70, 400, 56, 6); });
      S.soft(c, P.grey, function () { S.rr(c, -230, -76, 420, 10, 4); });
      [[-180, P.coral_light], [-100, P.leaf], [-20, P.sand_dark], [60, P.teal_light]].forEach(function (p) { S.soft(c, p[1], function () { S.blob(c, p[0], -96, 50, 20); }); });
    },
    floor: function (c, o) { floorFill(c, S.mix(P.grey_light, P.sand_light, 0.6)); },
    lights: function (c, o) { windowGlow(c, o, -330, -200, 100, 90); windowGlow(c, o, 240, -200, 100, 90); }
  });

  S.set('office', {
    size: [800, 400], base: '#E3E7EA',
    far: function (c, o) {
      wall(c, S.mix(P.grey_light, P.cream, 0.4));
      windowAt(c, o, 120, -210, 140, 120);
      S.flat(c, S.mix(P.grey_light, P.cream, 0.2), function () { for (var y = -206; y < -96; y += 12) c.rect(120, y, 140, 5); });
    },
    mid: function (c, o) {
      base(c, S.mix(P.grey_light, P.cream, 0.4));
      S.soft(c, P.wood_dark, function () { S.rr(c, -330, -240, 120, 226, 4); });
      for (var r = 0; r < 4; r++) {
        S.soft(c, S.tone(P.wood, 0.1), function () { S.rr(c, -322, -230 + r * 54, 104, 46, 2); });
        [P.teal, P.coral_light, P.sand_dark, P.plum, P.leaf].forEach(function (col, i) { S.soft(c, col, function () { S.rr(c, -316 + i * 16, -220 + r * 54, 13, 34, 2); }); });
      }
      frameArt(c, -120, -200, 70, 50, P.cream);
      S.soft(c, P.wood, function () { S.rr(c, 40, -70, 240, 12, 4); });
      S.soft(c, S.tone(P.wood, -0.15), function () { S.rr(c, 50, -58, 220, 44, 4); });
      plant(c, 250, -70, 0.9);
    },
    floor: function (c, o) { floorFill(c, S.mix(P.navy, P.grey_light, 0.62)); },
    lights: function (c, o) { windowGlow(c, o, 120, -210, 140, 120); }
  });

  S.set('street', {
    size: [800, 400], base: '#D6EBEC',
    far: function (c, o) {
      S.sky(c, o);
      [[-640, 170, P.sand], [-460, 230, P.teal_light], [-250, 190, P.brick], [-80, 260, P.sand_dark], [120, 210, P.teal_light], [300, 240, P.sand], [480, 200, P.brick]].forEach(function (b) {
        S.flat(c, S.mix(b[2], P.sky, 0.35), function () { S.rr(c, b[0], -b[1] - 60, 160, b[1] + 100, 4); });
        S.flat(c, S.mix(S.tone(b[2], 0.4), P.sky, 0.3), function () { for (var y = -b[1] - 40; y < -40; y += 40) for (var x = b[0] + 20; x < b[0] + 140; x += 36) c.rect(x, y, 18, 22); });
      });
    },
    mid: function (c, o) {
      S.soft(c, S.mix(P.coral_light, P.sand_light, 0.5), function () { S.rr(c, -380, -200, 260, 186, 4); });
      S.soft(c, P.teal, function () { c.moveTo(-390, -150); c.lineTo(-110, -150); c.lineTo(-120, -124); c.lineTo(-380, -124); c.closePath(); });
      windowAt(c, o, -350, -108, 100, 70, P.cream);
      S.soft(c, P.wood, function () { S.rr(c, -224, -110, 56, 96, 3); });
      S.soft(c, S.mix(P.teal_light, P.cream, 0.3), function () { S.rr(c, 140, -220, 240, 206, 4); });
      windowAt(c, o, 170, -190, 70, 60, P.cream); windowAt(c, o, 280, -190, 70, 60, P.cream);
      S.soft(c, P.wood_dark, function () { S.rr(c, 254, -110, 50, 96, 3); });
      S.soft(c, P.grey_dark, function () { S.rr(c, 60, -230, 6, 216, 3); });
      S.soft(c, P.cream, function () { S.blob(c, 48, -246, 30, 20); });
      S.soft(c, P.wood_dark, function () { S.rr(c, -60, -110, 10, 96, 3); });
      S.soft(c, P.leaf, function () { S.blob(c, -100, -200, 90, 100); });
    },
    floor: function (c, o) {
      S.flat(c, S.mix(P.grey_light, P.sand_light, 0.4), function () { c.rect(-1000, -14, 2000, 600); });
      S.flat(c, S.mix(P.grey_light, P.sand_light, 0.2), function () { for (var x = -1000; x < 1000; x += 60) c.rect(x, -14, 2, 90); });
      S.flat(c, S.mix(P.grey, P.grey_light, 0.4), function () { c.rect(-1000, 76, 2000, 10); });
      S.flat(c, S.mix(P.grey, P.navy, 0.15), function () { c.rect(-1000, 86, 2000, 500); });
    },
    lights: function (c, o) { lampGlow(c, o, 63, -236, 110); windowGlow(c, o, -350, -108, 100, 70); windowGlow(c, o, 170, -190, 70, 60); }
  });

  S.set('park', {
    size: [800, 400], base: '#DCEFD9',
    far: function (c, o) {
      S.sky(c, o);
      S.flat(c, S.mix(P.leaf, P.sky, 0.3), function () { S.blob(c, -900, -160, 900, 300); S.blob(c, -100, -130, 1000, 260); });
      S.flat(c, S.mix(P.cream, P.sky, 0.3), function () { S.blob(c, -300, -330, 140, 40); S.blob(c, 200, -360, 180, 46); });
    },
    mid: function (c, o) {
      [[-320, 1.2], [-180, 0.9], [260, 1.3]].forEach(function (t) {
        S.soft(c, P.wood_dark, function () { S.rr(c, t[0] - 7 * t[1], -110 * t[1], 14 * t[1], 100 * t[1], 4); });
        S.soft(c, P.leaf_dark, function () { S.blob(c, t[0] - 60 * t[1], -230 * t[1], 120 * t[1], 130 * t[1]); });
        S.soft(c, P.leaf, function () { S.blob(c, t[0] - 52 * t[1], -226 * t[1], 92 * t[1], 100 * t[1]); });
      });
      S.soft(c, P.cream, function () { for (var x = -420; x < 420; x += 24) S.rr(c, x, -52, 8, 40, 3); S.rr(c, -420, -42, 840, 6, 3); });
      S.soft(c, P.wood, function () { S.rr(c, 60, -46, 130, 10, 4); S.rr(c, 60, -70, 130, 10, 4); });
      S.soft(c, P.grey_dark, function () { S.rr(c, 70, -36, 6, 22, 2); S.rr(c, 174, -36, 6, 22, 2); });
    },
    floor: function (c, o) {
      S.flat(c, S.mix(P.leaf, P.cream, 0.5), function () { c.rect(-1000, -14, 2000, 600); });
      S.flat(c, S.mix(P.sand, P.cream, 0.3), function () { c.ellipse(0, 60, 380, 40, 0, 0, PI * 2); });
    }
  });

  S.set('shop', {
    size: [800, 400], options: ['sign'], base: '#F4EBDA',
    far: function (c, o) { wall(c, S.mix(P.rose, P.cream, 0.78)); },
    mid: function (c, o) {
      base(c, S.mix(P.rose, P.cream, 0.78));
      var cols = [P.teal, P.gold_light, P.coral_light, P.leaf, P.sky, P.plum, P.sand_dark];
      [-330, 160].forEach(function (sx) {
        S.soft(c, P.wood, function () { S.rr(c, sx, -230, 180, 216, 4); });
        for (var r = 0; r < 4; r++) {
          S.soft(c, S.tone(P.wood, 0.35), function () { S.rr(c, sx + 6, -222 + r * 52, 168, 44, 2); });
          for (var i = 0; i < 6; i++) { var col = cols[(i + r * 2 + (sx > 0 ? 3 : 0)) % cols.length]; S.soft(c, col, function () { S.rr(c, sx + 12 + i * 27, -212 + r * 52 + (i % 2) * 6, 22, 34 - (i % 2) * 6, 3); }); }
        }
      });
      S.soft(c, P.teal_dark, function () { S.rr(c, -110, -232, 220, 50, 6); });
      S._what = 'set sign';
      S.text(c, (o.opt && o.opt.sign) || 'OPEN', -100, -226, 200, 38, { color: P.cream });
      S.soft(c, P.wood, function () { S.rr(c, -120, -60, 220, 46, 6); });
      S.soft(c, P.grey_light, function () { S.rr(c, 50, -84, 40, 26, 4); });
    },
    floor: function (c, o) { floorFill(c, S.mix(P.sand, P.cream, 0.5)); }
  });
})(window.Studio);
