// packs/props-a.js - props and effects pack A. Owner: packs track (illustrator-engineer). Adds 29 props to the core ones:
//   snack_machine (price grid), alarm_clock, timer (running digits), birthday_cake, treasure_chest, envelope, coin_stack,
//   bill_stack, crown, mirror, notebook, photo_frame, bed, dining_set, television, monitor, calendar_page, tree, car,
//   bicycle, dog, cat, fries, cereal_bowl, test_paper, price_tag, ticket, marker, shoes
// and 5 effects: floating_stars, fireflies, bubbles, falling_leaves, dizzy.
// Text rules: text goes only through S.text into a fixed box, so it fits and wraps. Moving parts are functions of o.t / o.T.
// Not repeated here because the core already has them: backpack, trophy, door, key, book, gift, table, chair, coin, cash,
// calendar, clock, laptop, plate, letter, paper, vending_machine; effects glow, sparkles, flash, darken, vignette, rain,
// confetti, spotlight. (A "jar" is drawn by episodes/_example.assets.js; registering it here would clash.)
(function (S) {
  'use strict';
  var P = S.pal, PI = Math.PI, TAU = PI * 2;
  function lines(str) { return String(str || '').split(/\||\n/).map(function (s) { return s.trim(); }).filter(Boolean); }
  function tube(c, x1, y1, x2, y2, w) {          // a rounded bar between two points, as a closed path
    var dx = x2 - x1, dy = y2 - y1, l = Math.sqrt(dx * dx + dy * dy) || 1, nx = -dy / l * w / 2, ny = dx / l * w / 2;
    c.moveTo(x1 + nx, y1 + ny); c.lineTo(x2 + nx, y2 + ny); c.arc(x2, y2, w / 2, Math.atan2(ny, nx), Math.atan2(ny, nx) + PI, true);
    c.lineTo(x1 - nx, y1 - ny); c.arc(x1, y1, w / 2, Math.atan2(-ny, -nx), Math.atan2(-ny, -nx) + PI, true); c.closePath();
  }
  function ring(c, x, y, r, w) { c.moveTo(x + r, y); c.arc(x, y, r, 0, TAU); c.moveTo(x + r - w, y); c.arc(x, y, r - w, 0, TAU, true); }
  function star(c, x, y, r, rot) { for (var i = 0; i < 10; i++) { var a = i * PI / 5 - PI / 2 + (rot || 0), q = i % 2 ? r * 0.45 : r; c.lineTo(x + Math.cos(a) * q, y + Math.sin(a) * q); } c.closePath(); }
  function plateOval(c, w) { S.shape(c, P.grey_light, function () { c.ellipse(0, -2.4, w / 2, 3.2, 0, 0, TAU); }); }

  // ================================================================================================================
  // VENDING AND MACHINES
  // text: lines separated by "|" or newline. A line holding a price ("CHIPS $2", "$1.50") becomes one cell of the grid (nine at
  // most) and the price is printed under the product; a line with no price is the header on top (default SNACKS).
  var PRODUCT_COLS = [P.gold, P.coral_light, P.leaf, P.plum, P.sky, P.rose, P.wood, P.teal_light, P.sand_dark];
  S.prop('snack_machine', { size: [72, 100], slot: 'floor', states: ['on', 'off', 'broken'], text: { max: 90 }, draw: function (c, o) {
    S.contact(c, 78);
    var ls = lines(o.text), head = 'SNACKS', items = [], given = true;
    ls.forEach(function (l) { var m = l.match(/(\$\s?\d+(?:[.,]\d+)?|\d+(?:[.,]\d+)?\s?\$|\d+(?:[.,]\d+)?)\s*$/); if (m && (/\$/.test(l) || /\s\d|^\d/.test(l))) items.push(m[1].replace(/\s/g, '')); else head = l; });
    if (!items.length) { given = false; items = ['$1', '$2', '$1', '$3', '$2', '$1', '$2', '$1', '$3']; }
    S.shape(c, P.teal, function () { S.rr(c, -36, -100, 72, 100, 5); });
    S.shadow(c, function () { S.rr(c, 28, -97, 8, 94, 4); });
    S.shape(c, P.cream, function () { S.rr(c, -33, -97, 66, 11, 3); });
    S.text(c, head, -31, -96.4, 62, 9.4, { color: P.ink, max: 8 });
    S.shape(c, o.state === 'off' ? P.grey_dark : P.sand_light, function () { S.rr(c, -33, -83, 52, 60, 3); });
    for (var r = 0; r < 3; r++) for (var i = 0; i < 3; i++) {
      var k = r * 3 + i, x = -32 + i * 16.8, y = -81 + r * 19.2, col = PRODUCT_COLS[k % PRODUCT_COLS.length];
      if (o.state === 'off' || (given && k >= items.length)) continue;
      S.flat(c, col, function () { if (k % 3 === 0) S.rr(c, x + 4, y + 1, 7.4, 9, 2); else if (k % 3 === 1) S.rr(c, x + 5.2, y, 5, 10, 1.6); else S.blob(c, x + 3.4, y + 2.6, 9, 7); });
      S.flat(c, P.wood_dark, function () { S.rr(c, x, y + 10.6, 15, 1.4, 0.6); });
      S.flat(c, P.cream, function () { S.rr(c, x + 0.2, y + 12, 14.6, 6.8, 1.6); });
      if (items[k]) S.text(c, items[k], x + 0.8, y + 12.3, 13.4, 6.2, { color: P.ink });
    }
    // keypad of labelled buttons, display, coin slot, tray
    S.flat(c, P.cream, function () { S.rr(c, 20.5, -82, 12.5, 7.4, 1.5); });
    S.text(c, items[0] || '$1', 21, -81.6, 11.5, 6.6, { color: P.ink });
    var key = '123456789';
    for (var bb = 0; bb < 9; bb++) { (function (bx, by, ch) { S.flat(c, P.cream, function () { S.rr(c, bx, by, 3.6, 3.6, 1); }); S.text(c, ch, bx + 0.2, by + 0.2, 3.2, 3.2, { color: P.ink, noReport: true }); })(20.7 + (bb % 3) * 4.2, -72 + Math.floor(bb / 3) * 4.3, key[bb]); }
    S.flat(c, P.grey_dark, function () { S.rr(c, 23, -56, 6, 9, 1.5); });
    S.flat(c, P.gold, function () { S.rr(c, 25.1, -54, 1.8, 4.6, 0.8); });
    S.shape(c, P.grey_dark, function () { S.rr(c, -32, -19, 64, 14, 3); });
    S.flat(c, S.tone(P.grey_dark, -0.25), function () { S.rr(c, -27, -15, 54, 8, 2); });
    if (o.state === 'broken') {
      S.line(c, function () { c.moveTo(-20, -82); c.lineTo(-11, -66); c.lineTo(-17, -58); c.lineTo(-3, -40); });
      S.shape(c, P.cream, function () { c.moveTo(-24, -62); c.lineTo(10, -66); c.lineTo(12, -50); c.lineTo(-22, -46); c.closePath(); });
      S.text(c, 'OUT OF ORDER', -20, -62, 28, 12, { color: P.coral_dark });
    }
  }, lights: function (c, o) { if (o.state === 'on' && o.time !== 'day') S.light(c, -6, -52, 64, P.cream, 0.35); } });

  S.prop('alarm_clock', { size: [28, 30], slot: 'table', states: ['idle', 'ringing'], text: { max: 5 }, draw: function (c, o) {
    if (!o.held) S.contact(c, 28);
    var ring_ = o.state === 'ringing', sh = ring_ ? Math.sin(o.T * 60) * 0.9 : 0;
    c.save(); c.translate(sh, -13); c.rotate(sh * 0.03);
    S.shape(c, P.gold_dark, function () { c.arc(-9, -11, 6, PI * 1.05, PI * 1.95); c.closePath(); c.moveTo(15, -11); c.arc(9, -11, 6, PI * 1.05, PI * 1.95); c.closePath(); });
    S.shape(c, P.coral, function () { c.arc(0, 0, 13, 0, TAU); });
    S.shadow(c, function () { c.arc(1.5, 1.5, 11.5, -0.5, 1.9); c.lineTo(0, 0); c.closePath(); });
    S.shape(c, P.cream, function () { c.arc(0, 0, 10, 0, TAU); });
    if (o.text) S.text(c, o.text, -8.4, -4.4, 16.8, 8.8, { color: P.ink });
    else { S.line(c, function () { c.moveTo(0, 0); c.lineTo(0, -6); c.moveTo(0, 0); c.lineTo(4, 2); }); }
    S.shape(c, P.grey_dark, function () { S.rr(c, -3.4, -17.5, 6.8, 3.6, 1.5); });
    c.restore();
    S.shape(c, P.coral_dark, function () { S.rr(c, -11, -3, 5, 3, 1.2); S.rr(c, 6, -3, 5, 3, 1.2); });
    if (ring_) S.line(c, function () { c.moveTo(-17, -28); c.lineTo(-21, -31); c.moveTo(-19, -22); c.lineTo(-24, -22); c.moveTo(17, -28); c.lineTo(21, -31); c.moveTo(19, -22); c.lineTo(24, -22); });
  } });

  // timer: text is the start time, "M:SS" or plain seconds; the digits count down with the shot (o.t) until 0:00.
  // states: run (default), stop (frozen at the start time).
  S.prop('timer', { size: [34, 26], slot: 'table', states: ['run', 'stop'], text: { max: 5 }, draw: function (c, o) {
    if (!o.held) S.contact(c, 36);
    var m = String(o.text || '1:00').match(/^(\d+):(\d\d)$/), start = m ? (+m[1]) * 60 + (+m[2]) : (parseInt(o.text, 10) || 60);
    var left = o.state === 'stop' ? start : Math.max(0, start - Math.floor(o.t)), mm = Math.floor(left / 60), ss = left % 60;
    var shown = mm + ':' + (ss < 10 ? '0' : '') + ss, over = left === 0 && o.state !== 'stop', blink = over && Math.floor(o.T * 4) % 2 === 0;
    S.shape(c, P.teal, function () { S.rr(c, -17, -24, 34, 24, 6); });
    S.shadow(c, function () { S.rr(c, 8, -22, 8, 20, 4); });
    S.shape(c, blink ? P.coral : P.grey_dark, function () { S.rr(c, -14, -21, 28, 12.5, 2.5); });
    S.text(c, shown, -12.5, -20, 25, 10.4, { color: P.cream });
    S.flat(c, P.coral, function () { c.arc(-9, -4.4, 2.6, 0, TAU); });
    S.flat(c, P.gold, function () { c.arc(-1.5, -4.4, 2.6, 0, TAU); });
    S.flat(c, P.cream, function () { c.arc(6, -4.4, 2.6, 0, TAU); });
  }, lights: function (c, o) { if (o.time !== 'day') S.light(c, 0, -14, 26, P.cream, 0.25); } });

  // ================================================================================================================
  // CELEBRATION, MONEY AND TREASURE
  S.prop('birthday_cake', { size: [38, 46], slot: 'table', states: ['lit', 'unlit'], text: { max: 12 }, draw: function (c, o) {
    if (!o.held) S.contact(c, 40);
    plateOval(c, 38);
    S.shape(c, P.sand_light, function () { S.rr(c, -17, -17, 34, 15, 4); });
    S.flat(c, P.coral_light, function () { S.rr(c, -17, -17, 34, 6, 3); });
    S.shape(c, P.coral_light, function () { S.rr(c, -17, -17, 34, 6, 3); c.moveTo(-12, -11); c.quadraticCurveTo(-11, -5, -9, -9); c.moveTo(1, -11); c.quadraticCurveTo(2, -6, 4, -11); c.moveTo(11, -11); c.quadraticCurveTo(12, -7, 14, -11); });
    S.shadow(c, function () { S.rr(c, 14, -15, 3, 12, 1.5); });
    S.shape(c, P.cream, function () { S.rr(c, -11, -28, 22, 11, 4); });
    S.flat(c, P.rose, function () { S.rr(c, -11, -28, 22, 4, 2); });
    if (o.text) S.text(c, o.text, -14.5, -10, 29, 7.4, { color: P.ink });
    [[-5.5, P.teal], [0, P.gold], [5.5, P.coral]].forEach(function (p, i) {
      S.shape(c, p[1], function () { S.rr(c, p[0] - 1.2, -37, 2.4, 9.4, 1); });
      if (o.state !== 'unlit') {
        var fl = 1 + Math.sin(o.T * 17 + i * 2) * 0.12;
        S.shape(c, P.gold_light, function () { c.moveTo(p[0], -37.4 - 7 * fl); c.quadraticCurveTo(p[0] + 3.4, -41, p[0], -37.4); c.quadraticCurveTo(p[0] - 3.4, -41, p[0], -37.4 - 7 * fl); });
      }
    });
  }, lights: function (c, o) { if (o.state !== 'unlit') S.light(c, 0, -42, 36, P.gold_light, o.time === 'day' ? 0.2 : 0.45); } });

  S.prop('treasure_chest', { size: [46, 36], slot: 'floor', states: ['closed', 'open'], text: { max: 6 }, draw: function (c, o) {
    if (!o.held) S.contact(c, 54);
    var open = o.state === 'open';
    if (open) {
      S.shape(c, P.wood_dark, function () { S.rr(c, -21, -42, 42, 18, 6); });
      S.flat(c, P.gold_dark, function () { S.rr(c, -21, -33, 42, 3.4, 1.4); });
    }
    S.shape(c, P.wood, function () { S.rr(c, -22, -19, 44, 19, 3); });
    S.shadow(c, function () { S.rr(c, 12, -17, 9, 16, 2); });
    S.shape(c, P.gold, function () { S.rr(c, -22, -12, 44, 3.6, 1); S.rr(c, -18, -19, 4.6, 19, 1.4); S.rr(c, 13.4, -19, 4.6, 19, 1.4); });
    if (open) {
      S.shape(c, P.gold, function () { S.blob(c, -18, -27, 36, 12); });
      var r = S.rand('chest-coins');
      for (var i = 0; i < 6; i++) { var x = -14 + r() * 28, y = -25 - r() * 5; S.flat(c, i % 2 ? P.gold_light : P.gold_dark, function () { c.arc(x, y, 2.6, 0, TAU); }); }
      S.shape(c, P.rose, function () { c.moveTo(-6, -29); c.lineTo(-3, -34); c.lineTo(0, -29); c.lineTo(3, -34); c.lineTo(6, -29); c.lineTo(5, -26); c.lineTo(-5, -26); c.closePath(); });
    } else {
      S.shape(c, P.wood, function () { c.moveTo(-22, -19); c.lineTo(-22, -26); c.quadraticCurveTo(0, -42, 22, -26); c.lineTo(22, -19); c.closePath(); });
      S.shape(c, P.gold, function () { S.rr(c, -18, -34, 4.6, 15, 1.4); S.rr(c, 13.4, -34, 4.6, 15, 1.4); });
      S.shape(c, P.gold, function () { S.rr(c, -5, -24, 10, 9, 2.5); });
      if (o.text) S.text(c, o.text, -4.2, -22.8, 8.4, 6.6, { color: P.ink });
      else S.flat(c, P.ink, function () { c.arc(0, -20.4, 1.2, 0, TAU); });
    }
  }, lights: function (c, o) { if (o.state === 'open') S.light(c, 0, -30, 40, P.gold_light, 0.4); } });

  S.prop('envelope', { size: [30, 30], slot: 'held', anchor: 'center', states: ['closed', 'open'], text: { max: 24 }, draw: function (c, o) {
    var open = o.state === 'open';
    if (open) {
      S.shape(c, S.tone(P.sand_light, -0.1), function () { c.moveTo(-14, -2); c.lineTo(0, -16); c.lineTo(14, -2); c.closePath(); });
      S.shape(c, P.cream, function () { S.rr(c, -11, -22, 22, 26, 1.5); });
      if (o.text) S.text(c, o.text, -9.4, -20.6, 18.8, 17, { color: P.ink });
    }
    S.shape(c, P.sand_light, function () { S.rr(c, -14, -3, 28, 19, 2); });
    S.shadow(c, function () { c.moveTo(14, 4); c.lineTo(14, 16); c.lineTo(5, 16); c.closePath(); });
    if (open) { S.line(c, function () { c.moveTo(-13.4, -2.4); c.lineTo(0, 8); c.lineTo(13.4, -2.4); }); return; }
    S.shape(c, S.tone(P.sand_light, -0.06), function () { c.moveTo(-14, -1); c.lineTo(0, 5.4); c.lineTo(14, -1); c.lineTo(14, -3); c.lineTo(-14, -3); c.closePath(); });
    S.shape(c, P.coral, function () { c.arc(0, 5.4, 2.4, 0, TAU); });
    if (o.text) S.text(c, o.text, -12, 8.6, 18, 6.6, { color: P.ink });
  } });

  // coin_stack: text is the number of coins (1 to 14, default 6)
  S.prop('coin_stack', { size: [18, 30], slot: 'table', text: { max: 2 }, draw: function (c, o) {
    if (!o.held) S.contact(c, 20);
    var n = Math.max(1, Math.min(14, parseInt(o.text, 10) || 6));
    for (var i = 0; i < n; i++) {
      var y = -i * 2.1, dx = Math.sin(i * 2.3) * 0.7;
      S.shape(c, i % 2 ? P.gold : P.gold_light, function () { c.moveTo(-8 + dx, y - 2.6); c.lineTo(-8 + dx, y - 0.2); c.ellipse(dx, y - 0.2, 8, 3, 0, PI, 0, true); c.lineTo(8 + dx, y - 2.6); c.ellipse(dx, y - 2.6, 8, 3, 0, 0, TAU, true); });
    }
    S.flat(c, P.gold_dark, function () { c.ellipse(0, -n * 2.1 - 0.4, 3.4, 1.2, 0, 0, TAU); });
  } });

  // bill_stack: text is printed on the paper band ("$100"); states: one, stack (default)
  S.prop('bill_stack', { size: [34, 22], slot: 'table', states: ['stack', 'one'], text: { max: 8 }, draw: function (c, o) {
    if (!o.held) S.contact(c, 36);
    var n = o.state === 'one' ? 1 : 3;
    for (var i = 0; i < n; i++) {
      var y = -i * 5;
      S.shape(c, i % 2 ? S.tone(P.leaf, 0.1) : P.leaf, function () { S.rr(c, -16 + i * 0.8, y - 11, 32, 11, 2); });
      S.flat(c, P.leaf_dark, function () { c.arc(-9 + i * 0.8, y - 5.5, 2.6, 0, TAU); c.arc(9 + i * 0.8, y - 5.5, 2.6, 0, TAU); });
    }
    var ty = -(n - 1) * 5;
    S.flat(c, S.tone(P.leaf_dark, 0.15), function () { S.rr(c, -5, ty - 10, 10, 9, 2); });
    if (o.text) { S.shape(c, P.cream, function () { S.rr(c, -9, ty - 13.5, 18, 8, 2); }); S.text(c, o.text, -8, ty - 13, 16, 7, { color: P.ink }); }
  } });

  S.prop('crown', { size: [28, 22], slot: 'held', anchor: 'center', draw: function (c, o) {
    S.shape(c, P.gold, function () { c.moveTo(-12, 9); c.lineTo(-14, -9); c.lineTo(-6, -2); c.lineTo(0, -11); c.lineTo(6, -2); c.lineTo(14, -9); c.lineTo(12, 9); c.closePath(); });
    S.shadow(c, function () { c.moveTo(6, 9); c.lineTo(6, -2); c.lineTo(14, -9); c.lineTo(12, 9); c.closePath(); });
    S.shape(c, P.gold_dark, function () { S.rr(c, -12.4, 4.6, 24.8, 5, 1.5); });
    S.flat(c, P.coral, function () { c.arc(-7, 7.1, 1.4, 0, TAU); });
    S.flat(c, P.sky, function () { c.arc(0, 7.1, 1.4, 0, TAU); });
    S.flat(c, P.plum, function () { c.arc(7, 7.1, 1.4, 0, TAU); });
    S.flat(c, P.coral, function () { c.arc(0, 0, 2.6, 0, TAU); });
    [[-14, -9], [0, -11], [14, -9]].forEach(function (p) { S.shape(c, P.gold_light, function () { c.arc(p[0], p[1], 2.3, 0, TAU); }); });
  } });

  S.prop('mirror', { size: [34, 62], slot: 'floor', draw: function (c, o) {
    if (!o.held) S.contact(c, 30);
    S.shape(c, P.wood_dark, function () { tube(c, -9, -22, -13, 0, 3); tube(c, 9, -22, 13, 0, 3); });
    S.shape(c, P.wood, function () { c.ellipse(0, -38, 16, 23, 0, 0, TAU); });
    S.shape(c, P.sky, function () { c.ellipse(0, -38, 12.4, 19.4, 0, 0, TAU); });
    var sl = Math.sin(o.T * 0.9) * 1.5;
    c.save(); c.beginPath(); c.ellipse(0, -38, 12.4, 19.4, 0, 0, TAU); c.clip();
    S.flat(c, S.mix(P.sky, P.cream, 0.7), function () { c.moveTo(-9 + sl, -22); c.lineTo(-4 + sl, -22); c.lineTo(5 + sl, -55); c.lineTo(0 + sl, -55); c.closePath(); c.moveTo(3 + sl, -26); c.lineTo(5.6 + sl, -26); c.lineTo(11 + sl, -50); c.lineTo(8.4 + sl, -50); c.closePath(); });
    c.restore();
    S.shadow(c, function () { c.arc(0, -38, 16, -0.4, 1.4); c.lineTo(0, -38); c.closePath(); });
  } });

  // notebook: text is on the cover (closed, max 16 shown big) or the right page (open)
  S.prop('notebook', { size: [30, 26], slot: 'held', anchor: 'center', states: ['closed', 'open'], text: { max: 60 }, draw: function (c, o) {
    if (o.state === 'open') {
      S.shape(c, P.cream, function () { S.rr(c, -15, -12, 15, 24, 2); S.rr(c, 0, -12, 15, 24, 2); });
      S.shadow(c, function () { S.rr(c, 7, -10, 7, 21, 2); });
      S.line(c, function () { c.moveTo(0, -12); c.lineTo(0, 12); for (var i = 0; i < 5; i++) { c.moveTo(-12, -7 + i * 4.6); c.lineTo(-3, -7 + i * 4.6); } });
      if (o.text) S.text(c, o.text, 2, -10, 11.6, 20, { color: P.ink });
      return;
    }
    S.shape(c, P.teal, function () { S.rr(c, -10, -13, 20, 26, 2.5); });
    S.shadow(c, function () { S.rr(c, 6, -11, 4, 23, 2); });
    S.shape(c, P.grey_dark, function () { for (var i = 0; i < 5; i++) c.arc(-9.5, -9 + i * 4.6, 1.5, 0, TAU), c.moveTo(-8, -9 + (i + 1) * 4.6); });
    S.shape(c, P.cream, function () { S.rr(c, -7, -8, 12.6, 11, 2); });
    if (o.text) S.text(c, o.text, -6.4, -7.4, 10.4, 9.8, { color: P.ink, max: 4 });
  } });

  // photo_frame: states family (default), pair, solo; text is an optional caption under the picture (max 12)
  S.prop('photo_frame', { size: [30, 36], slot: 'table', anchor: 'bottom', states: ['family', 'pair', 'solo'], text: { max: 12 }, draw: function (c, o) {
    if (!o.held) S.contact(c, 26);
    S.shape(c, P.wood_dark, function () { c.moveTo(7, -4); c.lineTo(15, 0); c.lineTo(4, 0); c.closePath(); });
    S.shape(c, P.wood, function () { S.rr(c, -14, -36, 28, 34, 3); });
    S.shape(c, S.mix(P.sky, P.cream, 0.35), function () { S.rr(c, -11, -33, 22, o.text ? 22 : 28, 1.5); });
    S.flat(c, S.mix(P.leaf, P.sky, 0.5), function () { S.blob(c, -11, o.text ? -17 : -11, 22, 8); });
    function person(x, h, col, hair) {
      var by = o.text ? -11 : -5;
      S.shape(c, col, function () { S.blob(c, x - h * 0.2, by - h * 0.52, h * 0.4, h * 0.52); });
      S.shape(c, P.sand, function () { c.arc(x, by - h * 0.66, h * 0.24, 0, TAU); });
      S.flat(c, hair, function () { c.arc(x, by - h * 0.7, h * 0.24, PI * 1.05, PI * 1.95); c.closePath(); });
    }
    var k = o.state || 'family';
    if (k === 'solo') person(0, 18, P.coral, P.wood_dark);
    else if (k === 'pair') { person(-4, 19, P.teal, P.ink); person(4.6, 15, P.coral, P.wood_dark); }
    else { person(-6, 19, P.teal, P.ink); person(6.6, 18, P.plum, P.gold_dark); person(0.4, 12, P.coral, P.wood_dark); }
    if (o.text) { S.flat(c, P.cream, function () { S.rr(c, -11, -10.6, 22, 7.2, 1.5); }); S.text(c, o.text, -10, -10, 20, 6, { color: P.ink }); }
  } });

  // bed: states made (default), lump (someone asleep under the blanket), messy
  S.prop('bed', { size: [100, 50], slot: 'floor', states: ['made', 'lump', 'messy'], text: { max: 0 }, draw: function (c, o) {
    S.contact(c, 108);
    S.shape(c, P.wood_dark, function () { S.rr(c, -48, -50, 7, 50, 3); S.rr(c, 40, -28, 7, 28, 3); });
    S.shape(c, P.wood, function () { S.rr(c, -45, -22, 90, 12, 3); });
    S.shape(c, P.cream, function () { S.rr(c, -43, -30, 84, 12, 6); });
    S.shape(c, P.cream, function () { S.blob(c, -40, -40, 30, 14); });
    S.shape(c, P.teal, function () { c.moveTo(-26, -30); c.quadraticCurveTo(-10, -39 - (o.state === 'lump' ? 4 : 0), 8, -33); c.lineTo(42, -28); c.lineTo(42, -14); c.lineTo(-26, -14); c.closePath(); });
    S.flat(c, S.tone(P.teal, 0.3), function () { S.rr(c, -26, -24, 68, 5, 2); });
    S.shadow(c, function () { S.rr(c, 20, -17, 22, 16, 4); });
    if (o.state === 'messy') { S.shape(c, P.teal, function () { c.moveTo(26, -17); c.quadraticCurveTo(38, -10, 35, 2); c.lineTo(21, 2); c.quadraticCurveTo(24, -8, 18, -14); c.closePath(); }); S.shape(c, P.teal, function () { S.blob(c, -6, -42, 26, 12); }); }
    if (o.state === 'lump') S.shape(c, P.gold_dark, function () { c.arc(-33, -40, 5.6, PI, 0); c.closePath(); });
  } });

  // dining_set: a table laid for two with two chairs; states set (default), bare, candle
  S.prop('dining_set', { size: [116, 58], slot: 'floor', states: ['set', 'bare', 'candle'], text: { max: 0 }, furniture: false, draw: function (c, o) {
    S.contact(c, 120);
    [[1, -58], [-1, 58]].forEach(function (q) {
      var d = q[0], x = q[1];
      S.shape(c, P.wood_dark, function () { S.rr(c, x - 7, -22, 3, 22, 1); S.rr(c, x + 4, -22, 3, 22, 1); });
      S.shape(c, P.wood, function () { S.rr(c, x - 9, -26, 18, 5, 2); S.rr(c, x - d * 10 - 2, -52, 4, 30, 2); });
    });
    S.shape(c, P.wood_dark, function () { S.rr(c, -34, -36, 6, 36, 2); S.rr(c, 28, -36, 6, 36, 2); });
    S.shape(c, S.tone(P.wood, 0.2), function () { S.rr(c, -44, -40, 88, 6, 3); });
    S.shape(c, P.teal_light, function () { c.moveTo(-34, -36); c.lineTo(34, -36); c.lineTo(38, -26); c.lineTo(-38, -26); c.closePath(); });
    S.shadow(c, function () { S.rr(c, 20, -40, 22, 5, 2); });
    if (o.state !== 'bare') [-22, 22].forEach(function (x) { S.shape(c, P.cream, function () { c.ellipse(x, -42, 9, 2.6, 0, 0, TAU); }); S.flat(c, P.grey_light, function () { c.ellipse(x, -42, 5, 1.4, 0, 0, TAU); }); });
    if (o.state === 'candle') { S.shape(c, P.cream, function () { S.rr(c, -1.6, -50, 3.2, 10, 1); }); S.shape(c, P.gold_light, function () { var f = Math.sin(o.T * 15) * 0.5; c.moveTo(0, -57 + f); c.quadraticCurveTo(3, -53, 0, -50); c.quadraticCurveTo(-3, -53, 0, -57 + f); }); }
  }, lights: function (c, o) { if (o.state === 'candle') S.light(c, 0, -52, 40, P.gold_light, o.time === 'day' ? 0.2 : 0.5); } });

  // ================================================================================================================
  // SCREENS AND PAPER
  S.prop('television', { size: [50, 46], slot: 'floor', states: ['on', 'off', 'static'], text: { max: 40 }, draw: function (c, o) {
    S.contact(c, 46);
    S.line(c, function () { c.moveTo(-6, -40); c.lineTo(-12, -48); c.moveTo(6, -40); c.lineTo(12, -48); });
    S.shape(c, P.grey_dark, function () { S.rr(c, -22, -9, 7, 9, 2); S.rr(c, 15, -9, 7, 9, 2); });
    S.shape(c, P.wood, function () { S.rr(c, -25, -40, 50, 34, 6); });
    S.shadow(c, function () { S.rr(c, 17, -38, 7, 30, 4); });
    var on = o.state !== 'off';
    S.shape(c, on ? P.teal_dark : P.grey_dark, function () { S.rr(c, -21, -36, 36, 26, 4); });
    if (o.state === 'static') { var r = S.rand('tv-static' + Math.floor(o.T * 12)); for (var i = 0; i < 12; i++) S.flat(c, i % 2 ? P.grey_light : P.grey, function () { c.rect(-21 + r() * 28, -36 + r() * 22, 4 + r() * 8, 3 + r() * 3); }); }
    else if (on) S.text(c, o.text || '', -19, -34, 32, 22, { color: P.cream });
    S.flat(c, P.gold, function () { c.arc(20, -32, 1.8, 0, TAU); }); S.flat(c, P.grey_light, function () { c.arc(20, -25, 1.8, 0, TAU); });
  }, lights: function (c, o) { if (o.state !== 'off' && o.time !== 'day') S.light(c, -3, -23, 44, P.sky, 0.35); } });

  S.prop('monitor', { size: [46, 42], slot: 'table', states: ['on', 'off', 'error'], text: { max: 40 }, draw: function (c, o) {
    if (!o.held) S.contact(c, 30);
    S.shape(c, P.grey, function () { S.rr(c, -3.4, -12, 6.8, 12, 2); S.rr(c, -11, -3.4, 22, 3.4, 1.7); });
    S.shape(c, P.grey_dark, function () { S.rr(c, -23, -42, 46, 31, 4); });
    S.shadow(c, function () { S.rr(c, 15, -40, 7, 27, 3); });
    var err = o.state === 'error';
    S.shape(c, o.state === 'off' ? S.tone(P.grey_dark, -0.2) : (err ? P.plum : P.teal_dark), function () { S.rr(c, -20, -39, 40, 25, 2); });
    if (o.state !== 'off') S.text(c, o.text || (err ? 'ERROR' : ''), -18, -37, 36, 21, { color: P.cream });
  }, lights: function (c, o) { if (o.state !== 'off' && o.time !== 'day') S.light(c, 0, -27, 42, P.sky, 0.35); } });

  // calendar_page: text "MAY 13": the last word is the big day number, the rest is the header
  S.prop('calendar_page', { size: [30, 36], slot: 'wall', anchor: 'center', text: { max: 14 }, draw: function (c, o) {
    var t = String(o.text || 'MON 1').trim(), m = t.match(/^(.*?)\s*(\S+)$/), head = m ? m[1] || '' : '', day = m ? m[2] : t;
    S.shape(c, P.cream, function () { S.rr(c, -15, -18, 30, 36, 3); });
    S.shadow(c, function () { S.rr(c, 8, -15, 6, 31, 2); });
    S.shape(c, P.coral, function () { S.rr(c, -15, -18, 30, 11, 3); c.rect(-15, -12, 30, 5); });
    S.flat(c, P.coral_dark, function () { c.rect(-15, -8, 30, 1.4); });
    S.shape(c, P.grey_light, function () { c.arc(-8, -18, 1.8, 0, TAU); c.moveTo(10, -18); c.arc(8, -18, 1.8, 0, TAU); });
    if (head) S.text(c, head, -12.5, -16.6, 25, 7.4, { color: P.cream });
    S.text(c, day, -12.5, -5.4, 25, 20, { color: P.ink });
  } });

  S.prop('test_paper', { size: [26, 34], slot: 'held', anchor: 'center', text: { max: 24 }, draw: function (c, o) {
    // text: the grade first ("F", "A+", "42%"), then an optional title: "A+|MATH QUIZ"
    var ls = lines(o.text), grade = ls[0] || 'A', title = ls.slice(1).join(' ') || '';
    S.shape(c, P.cream, function () { S.rr(c, -13, -17, 26, 34, 2); });
    S.shadow(c, function () { S.rr(c, 8, -15, 4, 30, 2); });
    if (title) S.text(c, title, -11, -15.4, 22, 5.6, { color: P.ink });
    S.line(c, function () { for (var i = 0; i < 4; i++) { c.moveTo(-10, (title ? -6 : -10) + i * 3.6); c.lineTo(4 - (i % 2) * 5, (title ? -6 : -10) + i * 3.6); } });
    S.shape(c, P.coral, function () { ring(c, -2, 8, 8.6, 1.6); });
    S.text(c, grade, -7.4, 3, 10.8, 10, { color: P.coral_dark });
  } });

  // held props are centred on the hand, which covers the right-hand middle: text sits left of centre and high
  S.prop('price_tag', { size: [20, 28], slot: 'held', anchor: 'center', text: { max: 10 }, draw: function (c, o) {
    S.line(c, function () { c.moveTo(0, -12); c.quadraticCurveTo(-8, -19, -3, -16); c.moveTo(0, -12); c.quadraticCurveTo(8, -19, 4, -15); });
    S.shape(c, P.gold_light, function () { c.moveTo(-9, -7); c.lineTo(-4, -14); c.lineTo(4, -14); c.lineTo(9, -7); c.lineTo(9, 13); c.quadraticCurveTo(9, 15, 7, 15); c.lineTo(-7, 15); c.quadraticCurveTo(-9, 15, -9, 13); c.closePath(); });
    S.shadow(c, function () { c.moveTo(5, -7); c.lineTo(9, -7); c.lineTo(9, 13); c.lineTo(6, 15); c.lineTo(5, 15); c.closePath(); });
    S.flat(c, P.cream, function () { c.arc(0, -9.4, 1.8, 0, TAU); });
    S.text(c, o.text || '$5', -8, -6.4, 14, 12, { color: P.ink });
    S.line(c, function () { for (var i = 0; i < 5; i++) { c.moveTo(-6 + i * 2.4, 9); c.lineTo(-6 + i * 2.4, 13); } });
  } });

  S.prop('ticket', { size: [44, 20], slot: 'held', anchor: 'center', text: { max: 24 }, draw: function (c, o) {
    c.save(); if (o.held) { c.scale(0.74, 0.74); c.translate(-9, 0); }      // the hand lands on the stub at the right, so the words stay in view
    S.shape(c, P.coral_light, function () { c.moveTo(-22, -9); c.lineTo(22, -9); c.arc(22, 0, 3.4, -PI / 2, PI / 2, true); c.lineTo(-22, 9); c.arc(-22, 0, 3.4, PI / 2, -PI / 2, true); c.closePath(); });
    S.shadow(c, function () { c.moveTo(12, 9); c.lineTo(22, 9); c.arc(22, 0, 3.4, PI / 2, -PI / 2, true); c.lineTo(12, -9); c.closePath(); });
    S.line(c, function () { for (var y = -7; y < 8; y += 3.6) { c.moveTo(12.4, y); c.lineTo(12.4, y + 1.8); } });
    S.text(c, String(o.text || 'ADMIT ONE').replace(/\|/g, '\n'), -19, -7.4, 29, 14.8, { color: P.ink });
    S.flat(c, P.coral, function () { star(c, 17.6, 0, 3.2, 0); });
    c.restore();
  } });

  S.prop('marker', { size: [30, 8], slot: 'held', anchor: 'center', states: ['capped', 'open'], draw: function (c, o) {
    var open = o.state === 'open';
    S.shape(c, P.cream, function () { S.rr(c, -9, -3.2, 21, 6.4, 3); });
    S.shadow(c, function () { S.rr(c, -9, 0.4, 21, 2.8, 1.4); });
    S.shape(c, P.coral, function () { S.rr(c, -3, -3.2, 10, 6.4, 1.5); });
    S.shape(c, P.ink, function () { c.moveTo(12, -2); c.lineTo(15.5, -0.8); c.lineTo(15.5, 0.8); c.lineTo(12, 2); c.closePath(); });
    S.shape(c, P.teal_dark, function () { S.rr(c, open ? -22 : -15, -3.8, 12, 7.6, 3); });
  } });

  // ================================================================================================================
  // OUTDOORS AND TRANSPORT
  S.prop('tree', { size: [62, 112], slot: 'floor', states: ['green', 'autumn', 'bare', 'blossom'], draw: function (c, o) {
    S.contact(c, 36);
    var st = o.state || 'green', col = st === 'autumn' ? P.gold : st === 'blossom' ? P.rose : P.leaf;
    S.shape(c, P.wood, function () { c.moveTo(-6, 0); c.quadraticCurveTo(-4, -30, -7, -56); c.lineTo(7, -56); c.quadraticCurveTo(4, -30, 7, 0); c.closePath(); });
    S.shadow(c, function () { c.moveTo(2, 0); c.quadraticCurveTo(2, -30, 1, -54); c.lineTo(7, -54); c.quadraticCurveTo(4, -30, 7, 0); c.closePath(); });
    if (st === 'bare') {
      S.shape(c, P.wood, function () { tube(c, 0, -50, -22, -86, 5); tube(c, 0, -56, 24, -90, 5); tube(c, -10, -70, -26, -66, 3.4); tube(c, 12, -74, 28, -76, 3.4); tube(c, 0, -60, 2, -106, 4); });
      return;
    }
    S.shape(c, col, function () { S.blob(c, -30, -108, 60, 52); S.blob(c, -31, -90, 34, 32); S.blob(c, -3, -92, 34, 32); });
    S.shadow(c, function () { S.blob(c, -4, -98, 32, 36); });
    S.flat(c, S.tone(col, st === 'green' ? 0.3 : 0.25), function () { S.blob(c, -22, -100, 14, 10); });
    if (st === 'autumn') S.flat(c, P.coral_light, function () { c.arc(-16, -86, 3.4, 0, TAU); c.arc(10, -80, 3.4, 0, TAU); c.arc(2, -98, 3, 0, TAU); });
  } });

  // car: states parked (default), headlights; text is the number plate (max 8)
  S.prop('car', { size: [150, 62], slot: 'floor', states: ['parked', 'headlights'], text: { max: 8 }, draw: function (c, o) {
    S.contact(c, 146);
    S.shape(c, P.teal, function () { c.moveTo(-72, -12); c.quadraticCurveTo(-76, -30, -60, -32); c.lineTo(-44, -33); c.quadraticCurveTo(-34, -58, -14, -58); c.lineTo(22, -58); c.quadraticCurveTo(38, -56, 46, -34); c.lineTo(62, -30); c.quadraticCurveTo(76, -26, 74, -12); c.lineTo(74, -8); c.lineTo(-72, -8); c.closePath(); });
    S.shadow(c, function () { c.moveTo(-72, -16); c.lineTo(74, -16); c.lineTo(74, -8); c.lineTo(-72, -8); c.closePath(); });
    S.shape(c, S.mix(P.sky, P.cream, 0.35), function () { c.moveTo(-38, -34); c.quadraticCurveTo(-30, -52, -14, -52); c.lineTo(-6, -52); c.lineTo(-6, -34); c.closePath(); c.moveTo(0, -52); c.lineTo(22, -52); c.quadraticCurveTo(32, -50, 38, -34); c.lineTo(0, -34); c.closePath(); });
    S.flat(c, P.teal_dark, function () { S.rr(c, -26, -27, 12, 3, 1.4); });
    S.shape(c, P.gold_light, function () { S.rr(c, 64, -26, 10, 8, 3); });
    S.shape(c, P.coral, function () { S.rr(c, -74, -24, 5, 8, 2); });
    if (o.text) { S.shape(c, P.cream, function () { S.rr(c, -64, -14, 26, 8, 2); }); S.text(c, o.text, -62.4, -13.4, 23, 6.8, { color: P.ink }); }
    [-44, 40].forEach(function (x) { S.shape(c, P.navy, function () { c.arc(x, -9, 13, 0, TAU); }); S.shape(c, P.grey_light, function () { c.arc(x, -9, 6, 0, TAU); }); S.flat(c, P.grey_dark, function () { c.arc(x, -9, 2, 0, TAU); }); });
  }, lights: function (c, o) { if (o.state === 'headlights') S.light(c, 76, -20, 60, P.gold_light, o.time === 'day' ? 0.25 : 0.6); } });

  S.prop('bicycle', { size: [72, 46], slot: 'floor', draw: function (c, o) {
    S.contact(c, 74);
    [-24, 24].forEach(function (x) { S.shape(c, P.navy, function () { ring(c, x, -14, 14, 2.6); }); S.flat(c, P.grey_light, function () { c.arc(x, -14, 11.4, 0, TAU); }); S.line(c, function () { c.moveTo(x - 11, -14); c.lineTo(x + 11, -14); c.moveTo(x, -25); c.lineTo(x, -3); }); });
    S.shape(c, P.coral, function () { tube(c, -24, -14, -6, -14, 3.2); tube(c, -6, -14, 4, -34, 3.2); tube(c, -24, -14, 4, -34, 3.2); tube(c, 4, -34, 20, -34, 3.2); tube(c, 20, -34, 24, -14, 3.2); tube(c, -6, -14, 14, -34, 3.2); });
    S.shape(c, P.grey_dark, function () { S.rr(c, -3, -41, 15, 5, 2.5); tube(c, 22, -34, 22, -40, 2.6); S.rr(c, 17, -44, 11, 3.6, 1.8); });
    S.shape(c, P.gold, function () { c.arc(-6, -14, 3.4, 0, TAU); });
  } });

  S.prop('shoes', { size: [34, 18], slot: 'floor', states: ['sneakers', 'boots'], draw: function (c, o) {
    var boots = o.state === 'boots';
    if (!o.held) S.contact(c, 38);
    [[-9, 0], [8, 1]].forEach(function (p, i) {
      c.save(); c.translate(p[0], -p[1] * 0 + 0);
      S.shape(c, boots ? P.wood : P.coral, function () { c.moveTo(-10, -(boots ? 17 : 13)); c.lineTo(-2, -(boots ? 17 : 13)); c.quadraticCurveTo(0, -8, 5, -7); c.quadraticCurveTo(11, -6, 11, -2); c.lineTo(11, -1); c.lineTo(-10, -1); c.closePath(); });
      S.shape(c, P.cream, function () { S.rr(c, -11, -4, 23, 4, 2); });
      S.shadow(c, function () { S.rr(c, 4, -5, 7, 4, 2); });
      S.flat(c, P.cream, function () { c.arc(-3, -9, 1, 0, TAU); c.arc(2, -8, 1, 0, TAU); });
      c.restore();
    });
  } });

  // ================================================================================================================
  // PETS AND FOOD
  function eye(c, x, y, r) { S.flat(c, P.ink, function () { c.ellipse(x, y, r, r * 1.2, 0, 0, TAU); }); S.flat(c, P.cream, function () { c.arc(x + r * 0.3, y - r * 0.4, r * 0.38, 0, TAU); }); }
  S.prop('dog', { size: [46, 44], slot: 'floor', states: ['sit', 'happy', 'sad'], draw: function (c, o) {
    S.contact(c, 40);
    var st = o.state || 'sit', wag = Math.sin(o.T * (st === 'happy' ? 18 : 3)) * (st === 'sad' ? 0.1 : 0.45), fur = P.wood, dark = P.wood_dark;
    c.save(); c.translate(-14, -8); c.rotate(wag - 0.4);
    S.shape(c, fur, function () { tube(c, 0, 0, -9, -9, 4.6); }); c.restore();
    S.shape(c, fur, function () { c.moveTo(-14, 0); c.quadraticCurveTo(-16, -22, -4, -26); c.quadraticCurveTo(8, -26, 10, -12); c.lineTo(14, 0); c.closePath(); });
    S.flat(c, S.tone(fur, 0.35), function () { S.blob(c, -2, -20, 11, 17); });
    S.shadow(c, function () { c.moveTo(6, 0); c.lineTo(8, -20); c.quadraticCurveTo(12, -14, 14, 0); c.closePath(); });
    S.shape(c, fur, function () { S.rr(c, 3, -5, 11, 5, 2.4); });
    var hy = st === 'sad' ? -28 : -32;
    S.shape(c, fur, function () { c.ellipse(4, hy, 14, 12.6, 0, 0, TAU); });
    S.shape(c, S.tone(fur, 0.35), function () { c.ellipse(15, hy + 4, 7.6, 5.6, 0, 0, TAU); });
    S.shape(c, dark, function () { c.ellipse(15.6, hy + 1.4, 2.4, 1.8, 0, 0, TAU); });
    S.shape(c, dark, function () { c.moveTo(-6, hy - 8); c.quadraticCurveTo(-14, hy - 2 + (st === 'sad' ? 6 : 0), -8, hy + 8); c.quadraticCurveTo(-2, hy + 2, -2, hy - 8); c.closePath(); });
    eye(c, 7, hy - 3, 2.3);
    if (st === 'sad') S.line(c, function () { c.moveTo(3, hy - 8); c.lineTo(10, hy - 6.6); });
    if (st === 'happy') S.shape(c, P.coral_light, function () { S.rr(c, 14, hy + 8, 4.6, 8 + Math.sin(o.T * 18) * 1, 2.3); });
    S.line(c, function () { c.moveTo(12, hy + 8); c.quadraticCurveTo(16, hy + 10.6, 19, hy + 8); });
  } });

  S.prop('cat', { size: [34, 44], slot: 'floor', states: ['sit', 'sleep'], draw: function (c, o) {
    S.contact(c, 30);
    var sleep = o.state === 'sleep', sw = Math.sin(o.T * 1.6) * 3, fur = P.gold, dk = P.gold_dark;
    S.shape(c, fur, function () { c.moveTo(-10, -2); c.quadraticCurveTo(-24 + sw, -6, -20 + sw, -20); c.quadraticCurveTo(-18, -28, -14 + sw * 0.5, -26); c.lineTo(-12 + sw * 0.5, -22); c.quadraticCurveTo(-16, -8, -6, -6); c.closePath(); });
    S.shape(c, fur, function () { c.moveTo(-11, 0); c.quadraticCurveTo(-14, -24, -2, -28); c.quadraticCurveTo(10, -26, 12, 0); c.closePath(); });
    S.flat(c, S.tone(fur, 0.4), function () { S.blob(c, -3, -18, 11, 16); });
    S.shadow(c, function () { c.moveTo(6, 0); c.quadraticCurveTo(9, -14, 6, -24); c.quadraticCurveTo(12, -16, 12, 0); c.closePath(); });
    S.flat(c, dk, function () { c.moveTo(-10, -16); c.lineTo(-6, -17); c.lineTo(-10, -13); c.closePath(); c.moveTo(-11, -9); c.lineTo(-6, -10); c.lineTo(-10, -6); c.closePath(); });
    S.shape(c, fur, function () { c.moveTo(-10, -39); c.lineTo(-8, -50); c.lineTo(-1, -42); c.lineTo(5, -42); c.lineTo(11, -50); c.lineTo(12, -39); c.quadraticCurveTo(14, -30, 1, -29); c.quadraticCurveTo(-12, -30, -10, -39); c.closePath(); });
    S.flat(c, P.coral_light, function () { c.moveTo(-8, -41); c.lineTo(-7, -46); c.lineTo(-3, -42); c.closePath(); c.moveTo(7, -42); c.lineTo(10, -46); c.lineTo(10, -41); c.closePath(); });
    S.flat(c, dk, function () { c.moveTo(0, -42); c.lineTo(2, -39); c.lineTo(-2, -39); c.closePath(); });
    if (sleep) S.line(c, function () { c.moveTo(-7, -36); c.quadraticCurveTo(-5, -34, -3, -36); c.moveTo(5, -36); c.quadraticCurveTo(7, -34, 9, -36); });
    else { eye(c, -5, -36, 2.1); eye(c, 7, -36, 2.1); }
    S.flat(c, P.coral, function () { c.arc(1, -32.4, 1.1, 0, TAU); });
    S.line(c, function () { c.moveTo(-9, -32); c.lineTo(-15, -33); c.moveTo(-9, -30.6); c.lineTo(-15, -29.6); c.moveTo(11, -32); c.lineTo(17, -33); c.moveTo(11, -30.6); c.lineTo(17, -29.6); });
    if (sleep) { S.text(c, 'z', 12, -56, 6, 6, { color: P.ink }); }
  } });

  S.prop('fries', { size: [36, 30], slot: 'table', text: { max: 8 }, draw: function (c, o) {
    if (!o.held) S.contact(c, 36);
    plateOval(c, 36);
    var r = S.rand('fries');
    for (var i = 0; i < 9; i++) { var x = -9 + i * 2.3, a = (r() - 0.5) * 0.6, h = 16 + r() * 8; S.shape(c, i % 2 ? P.gold_light : P.gold, function () { c.save(); c.translate(x, -5); c.rotate(a); S.rr(c, -1.5, -h, 3, h, 1.2); c.restore(); }); }
    S.shape(c, P.coral, function () { c.moveTo(-12, -4); c.lineTo(12, -4); c.lineTo(10, -14); c.lineTo(-10, -14); c.closePath(); });
    S.shadow(c, function () { c.moveTo(4, -4); c.lineTo(12, -4); c.lineTo(10, -14); c.lineTo(4, -14); c.closePath(); });
    S.flat(c, P.gold, function () { c.moveTo(-5, -4); c.lineTo(5, -4); c.lineTo(4, -13); c.lineTo(-4, -13); c.closePath(); });
    if (o.text) S.text(c, o.text, -4, -12, 8, 7.6, { color: P.coral_dark, max: 4 });
    S.shape(c, P.coral_dark, function () { S.blob(c, 13, -6, 8, 4); });
  } });

  S.prop('cereal_bowl', { size: [32, 20], slot: 'table', states: ['full', 'empty'], draw: function (c, o) {
    if (!o.held) S.contact(c, 32);
    S.shape(c, P.teal_light, function () { c.moveTo(-14, -12); c.lineTo(14, -12); c.quadraticCurveTo(12, 0, 0, 0); c.quadraticCurveTo(-12, 0, -14, -12); c.closePath(); });
    S.shadow(c, function () { c.moveTo(6, -11); c.lineTo(14, -11); c.quadraticCurveTo(12, 0, 2, 0); c.closePath(); });
    S.shape(c, P.cream, function () { c.ellipse(0, -12, 14, 3.6, 0, 0, TAU); });
    if (o.state !== 'empty') {
      var r = S.rand('cereal');
      for (var i = 0; i < 10; i++) { var x = -10 + r() * 20, y = -13.6 + r() * 3.4; S.flat(c, i % 3 ? P.gold : P.gold_dark, function () { c.arc(x, y, 2.4, 0, TAU); }); S.flat(c, P.cream, function () { c.arc(x, y, 0.8, 0, TAU); }); }
    }
    S.shape(c, P.grey_light, function () { tube(c, 4, -14, 16, -22, 2.2); c.moveTo(4, -14); c.ellipse(3, -13.4, 3.6, 2.2, 0.5, 0, TAU); });
  } });

  // ================================================================================================================
  // EFFECTS (screen layer, 1080x1920 px). Things drift at the edges so faces stay clear. With "on", they gather round the target.
  function edgeX(r, i) { return i % 2 ? 40 + r() * 230 : 810 + r() * 230; }
  S.effect('floating_stars', { layer: 'screen', draw: function (c, o) {
    var n = Math.max(1, Math.round(14 * o.strength)), r = S.rand('fstars'), col = [P.gold, P.gold_light, P.cream, P.rose];
    for (var i = 0; i < n; i++) {
      var s = 40 + r() * 40, ph = r() * 10, sp = 70 + r() * 80, x0 = edgeX(r, i), y0 = r() * 1300, rot = r() * 1.2 - 0.6, x, y;
      if (o.target) { var an = ph + o.t * (0.7 + i * 0.04), rad = 0.65 * Math.max(o.target.w, o.target.h) * (0.7 + (i % 3) * 0.25) + 40; x = o.target.x + o.target.w / 2 + Math.cos(an) * rad; y = o.target.y + o.target.h / 2 + Math.sin(an) * rad * 0.7; }
      else { x = x0 + Math.sin(o.t * 1.3 + ph) * 22; y = 1500 - ((y0 + o.t * sp) % 1300); }
      var sc = 0.85 + Math.sin(o.t * 4 + ph) * 0.15;
      S.shape(c, col[i % 4], function () { star(c, x, y, s * sc, rot + o.t * 0.5); });
    }
  } });

  S.effect('fireflies', { layer: 'screen', draw: function (c, o) {
    var n = Math.max(2, Math.round(16 * o.strength)), r = S.rand('flies');
    for (var i = 0; i < n; i++) {
      var ph = r() * 20, x = edgeX(r, i) + Math.sin(o.t * 0.9 + ph) * 60, y = 350 + r() * 1100 + Math.cos(o.t * 0.7 + ph) * 50, pulse = 0.55 + 0.45 * Math.sin(o.t * 3 + ph);
      S.light(c, x, y, 52 + pulse * 22, P.gold_light, 0.35 + 0.35 * pulse);
      S.flat(c, P.cream, function () { c.arc(x, y, 9, 0, TAU); });
    }
  } });

  S.effect('bubbles', { layer: 'screen', draw: function (c, o) {
    var n = Math.max(2, Math.round(12 * o.strength)), r = S.rand('bubbles');
    for (var i = 0; i < n; i++) {
      var rad = 36 + r() * 58, sp = 90 + r() * 120, y0 = r() * 1500, x = edgeX(r, i) + Math.sin(o.t * 1.5 + i) * 18, y = 1600 - ((y0 + o.t * sp) % 1500);
      S.shape(c, P.teal_light, function () { ring(c, x, y, rad, Math.max(16, rad * 0.26)); });
      S.flat(c, P.cream, function () { c.arc(x - rad * 0.5, y - rad * 0.5, rad * 0.14, 0, TAU); });
    }
  } });

  S.effect('falling_leaves', { layer: 'screen', draw: function (c, o) {
    var n = Math.max(2, Math.round(14 * o.strength)), r = S.rand('leaves'), col = o.color ? [o.color] : [P.coral, P.gold, P.leaf, P.coral_light];
    for (var i = 0; i < n; i++) {
      var s = 40 + r() * 34, sp = 110 + r() * 110, y0 = r() * 1900, ph = r() * 9, x = edgeX(r, i) + Math.sin(o.t * 1.6 + ph) * 46, y = -80 + ((y0 + o.t * sp) % 2000), rot = Math.sin(o.t * 1.8 + ph) * 1.1 + i;
      S.shape(c, col[i % col.length], function () { c.save(); c.translate(x, y); c.rotate(rot); c.moveTo(0, -s); c.quadraticCurveTo(s * 0.8, -s * 0.2, 0, s * 0.8); c.quadraticCurveTo(-s * 0.8, -s * 0.2, 0, -s); c.closePath(); c.restore(); });
    }
  } });

  // dizzy: three stars circling above the head of "on" (or the upper middle of the frame)
  S.effect('dizzy', { layer: 'screen', draw: function (c, o) {
    var t = o.target, cx = t ? t.x + t.w / 2 : 540, cy = t ? t.y + t.h * 0.02 : 420, rx = t ? Math.max(120, t.w * 0.42) : 200;
    for (var i = 0; i < 4; i++) {
      var a = o.t * 4 + i * PI / 2, x = cx + Math.cos(a) * rx, y = cy + Math.sin(a) * rx * 0.28, s = 46 + Math.sin(a) * 8;
      S.shape(c, i % 2 ? P.gold : P.gold_light, function () { star(c, x, y, s, a); });
    }
  } });
})(window.Studio);
