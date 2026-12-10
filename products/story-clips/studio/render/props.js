// props.js - the 26 core props of vocab.json. Owner: render track.
// Conventions (STUDIO_SPEC.md 7.2-7.5 as implemented): size [w,h] in units; anchor 'bottom' puts (0,0) at the middle
// of the base, 'center' at the middle; slot is where it goes when the episode gives no place; states, first = default;
// text {max}. Text is drawn only with S.text, which fits and wraps it into the box given. Held props are drawn at the
// holder's hand (centred on it) and the hand is drawn over them. `furniture: true` (table) is drawn in front of a
// character who sits at it. `lights(c,o)` runs after the time-of-day grade, for screens and lamps that glow.
(function (S) {
  'use strict';
  var P = S.pal, PI = Math.PI;
  function paperSheet(c, w, h, col) {
    S.shadow(c, function () { S.rr(c, -w / 2 + 2, -h + 2, w, h, 2); });
    S.shape(c, col || P.cream, function () { S.rr(c, -w / 2, -h, w, h, 2); });
  }

  S.prop('note', { size: [20, 16], slot: 'held', text: { max: 40 }, draw: function (c, o) {
    S.shape(c, P.gold_light, function () { S.rr(c, -10, -16, 20, 16, 1.5); });
    S.shadow(c, function () { c.moveTo(10, -6); c.lineTo(10, 0); c.lineTo(4, 0); c.closePath(); });
    S.text(c, o.text, -8.5, -14.8, 17, 13.6, { color: P.ink });
  } });
  S.prop('paper', { size: [24, 32], slot: 'held', text: { max: 90 }, draw: function (c, o) {
    paperSheet(c, 24, 32);
    if (o.text) S.text(c, o.text, -10.5, -30.5, 21, 27, { color: P.ink });
    else S.line(c, function () { for (var i = 0; i < 6; i++) { c.moveTo(-8, -26 + i * 4); c.lineTo(8 - (i % 3) * 3, -26 + i * 4); } });
  } });
  S.prop('letter', { size: [26, 18], slot: 'held', states: ['closed', 'open'], text: { max: 60 }, draw: function (c, o) {
    if (o.state === 'open') {
      paperSheet(c, 26, 30);
      if (o.text) S.text(c, o.text, -11.5, -28.5, 23, 25, { color: P.ink });
      return;
    }
    S.shape(c, P.cream, function () { S.rr(c, -13, -18, 26, 18, 1.5); });
    S.line(c, function () { c.moveTo(-12.5, -17.5); c.lineTo(0, -8); c.lineTo(12.5, -17.5); });
    S.shape(c, P.coral, function () { c.arc(0, -8, 2.6, 0, PI * 2); });
    if (o.text) S.text(c, o.text, -11, -6.5, 22, 5.5, { color: P.ink });
  } });
  S.prop('sign', { size: [46, 66], slot: 'floor', text: { max: 28 }, draw: function (c, o) {
    if (!o.held) S.contact(c, 18);
    S.shape(c, P.wood_dark, function () { S.rr(c, -2.5, -40, 5, 40, 2); });
    S.shape(c, P.cream, function () { S.rr(c, -23, -66, 46, 30, 4); });
    S.shadow(c, function () { S.rr(c, 14, -64, 7, 26, 3); });
    S.text(c, o.text, -20.5, -63.5, 41, 25, { color: P.ink });
  } });
  S.prop('poster', { size: [34, 46], slot: 'wall', anchor: 'center', text: { max: 36 }, draw: function (c, o) {
    S.shape(c, P.teal_light, function () { S.rr(c, -17, -23, 34, 46, 2); });
    S.flat(c, P.cream, function () { S.rr(c, -14, -20, 28, 40, 1.5); });
    S.text(c, o.text, -12.5, -18, 25, 36, { color: P.ink });
  } });
  S.prop('banner', { size: [100, 22], slot: 'wall', anchor: 'center', text: { max: 30 }, draw: function (c, o) {
    S.shape(c, P.teal, function () { c.moveTo(-50, -11); c.lineTo(50, -11); c.lineTo(45, 0); c.lineTo(50, 11); c.lineTo(-50, 11); c.lineTo(-45, 0); c.closePath(); });
    S.text(c, o.text, -42, -8.5, 84, 17, { color: P.cream });
  } });
  S.prop('phone', { size: [12, 21], slot: 'held', anchor: 'center', states: ['on', 'off', 'buzz'], text: { max: 48 }, draw: function (c, o) {
    var j = o.state === 'buzz' ? Math.sin(o.T * 70) * 0.6 : 0;
    c.save(); c.translate(j, 0);
    S.shape(c, P.navy, function () { S.rr(c, -6, -10.5, 12, 21, 2.4); });
    S.flat(c, o.state === 'off' ? P.grey_dark : P.cream, function () { S.rr(c, -5, -8.6, 10, 17, 1.2); });
    if (o.state !== 'off' && o.text) S.text(c, o.text, -4.4, -8, 8.8, 15.8, { color: P.ink });
    c.restore();
    if (o.state === 'buzz') S.line(c, function () { c.moveTo(-9, -6); c.lineTo(-11, -4); c.moveTo(9, -6); c.lineTo(11, -4); c.moveTo(-9, 4); c.lineTo(-11, 6); c.moveTo(9, 4); c.lineTo(11, 6); });
  }, lights: function (c, o) { if (o.state !== 'off' && o.time !== 'day') S.light(c, 0, 0, 20, P.cream, 0.4); } });
  S.prop('laptop', { size: [40, 28], slot: 'table', states: ['open', 'closed'], text: { max: 60 }, draw: function (c, o) {
    if (o.state === 'closed') { S.shape(c, P.grey, function () { S.rr(c, -20, -4, 40, 4, 1.5); }); return; }
    S.shape(c, P.grey_dark, function () { S.rr(c, -17, -28, 34, 24, 2.5); });
    S.flat(c, P.cream, function () { S.rr(c, -15, -26, 30, 20, 1.2); });
    S.shape(c, P.grey, function () { S.rr(c, -21, -4.5, 42, 4.5, 1.5); });
    if (o.text) S.text(c, o.text, -14, -25.5, 28, 19, { color: P.ink });
  }, lights: function (c, o) { if (o.state !== 'closed' && o.time !== 'day') S.light(c, 0, -16, 36, P.cream, 0.4); } });
  S.prop('book', { size: [18, 24], slot: 'held', anchor: 'center', states: ['closed', 'open'], text: { max: 20 }, draw: function (c, o) {
    if (o.state === 'open') {
      S.shape(c, P.cream, function () { c.moveTo(0, -10); c.quadraticCurveTo(-10, -13, -19, -10); c.lineTo(-19, 10); c.quadraticCurveTo(-10, 7, 0, 10); c.closePath(); });
      S.shape(c, P.cream, function () { c.moveTo(0, -10); c.quadraticCurveTo(10, -13, 19, -10); c.lineTo(19, 10); c.quadraticCurveTo(10, 7, 0, 10); c.closePath(); });
      if (o.text) S.text(c, o.text, -17, -7, 34, 14, { color: P.ink });
      return;
    }
    S.shape(c, P.plum, function () { S.rr(c, -9, -12, 18, 24, 2); });
    S.flat(c, S.tone(P.plum, -0.3), function () { c.rect(-9, -12, 3, 24); });
    if (o.text) { S.flat(c, P.cream, function () { S.rr(c, -5, -8, 12, 12, 1); }); S.text(c, o.text, -4.5, -7.5, 11, 11, { color: P.ink }); }
  } });
  S.prop('box', { size: [32, 26], slot: 'floor', states: ['closed', 'open'], text: { max: 16 }, draw: function (c, o) {
    if (!o.held) S.contact(c, 36);
    if (o.state === 'open') {
      S.shape(c, S.tone(P.sand_dark, -0.1), function () { c.moveTo(-16, -26); c.lineTo(-26, -34); c.lineTo(-18, -26); c.closePath(); });
      S.shape(c, S.tone(P.sand_dark, -0.1), function () { c.moveTo(16, -26); c.lineTo(26, -34); c.lineTo(18, -26); c.closePath(); });
    }
    S.shape(c, P.sand_dark, function () { S.rr(c, -16, -26, 32, 26, 2); });
    S.shadow(c, function () { S.rr(c, 6, -26, 10, 26, 2); });
    if (o.state !== 'open') S.flat(c, S.tone(P.sand_dark, -0.15), function () { c.rect(-3, -26, 6, 8); });
    if (o.text) { S.flat(c, P.cream, function () { S.rr(c, -12, -16, 24, 12, 1.5); }); S.text(c, o.text, -11, -15.5, 22, 11, { color: P.ink }); }
  } });
  S.prop('gift', { size: [24, 26], slot: 'floor', states: ['closed', 'open'], draw: function (c, o) {
    if (!o.held) S.contact(c, 28);
    S.shape(c, P.coral, function () { S.rr(c, -12, -20, 24, 20, 2); });
    S.flat(c, P.gold, function () { c.rect(-2.5, -20, 5, 20); });
    S.shadow(c, function () { S.rr(c, 5, -20, 7, 20, 2); });
    if (o.state === 'open') { S.shape(c, P.coral, function () { c.save(); c.translate(-14, -28); c.rotate(-0.5); S.rr(c, 0, 0, 26, 6, 2); c.restore(); }); return; }
    S.shape(c, P.coral_dark, function () { S.rr(c, -13.5, -25, 27, 6, 2); });
    S.shape(c, P.gold, function () { c.ellipse(-4, -28, 4.5, 3, -0.5, 0, PI * 2); });
    S.shape(c, P.gold, function () { c.ellipse(4, -28, 4.5, 3, 0.5, 0, PI * 2); });
  } });
  S.prop('backpack', { size: [24, 30], slot: 'floor', draw: function (c, o) {
    if (!o.held) S.contact(c, 26);
    S.shape(c, P.gold_dark, function () { c.arc(0, -26, 5, PI, 0); });
    S.shape(c, P.gold, function () { S.rr(c, -12, -28, 24, 28, 8); });
    S.shape(c, P.gold_dark, function () { S.rr(c, -8, -14, 16, 11, 3); });
    S.shadow(c, function () { S.rr(c, 4, -26, 7, 25, 4); });
  } });
  S.prop('key', { size: [16, 7], slot: 'held', anchor: 'center', draw: function (c, o) {
    S.shape(c, P.gold, function () { c.arc(-5, 0, 3.5, 0, PI * 2); });
    S.shape(c, P.gold, function () { S.rr(c, -2, -1.2, 10, 2.4, 1); });
    S.shape(c, P.gold, function () { S.rr(c, 5, 0, 2, 2.8, 0.8); });
    S.flat(c, P.gold_dark, function () { c.arc(-5, 0, 1.2, 0, PI * 2); });
  } });
  S.prop('coin', { size: [8, 8], slot: 'held', anchor: 'center', text: { max: 4 }, draw: function (c, o) {
    S.shape(c, P.gold, function () { c.arc(0, 0, 4, 0, PI * 2); });
    S.flat(c, P.gold_dark, function () { c.arc(0.6, 0.6, 2.8, 0, PI * 2); });
    S.flat(c, P.gold_light, function () { c.arc(-1.4, -1.4, 1, 0, PI * 2); });
    if (o.text) S.text(c, o.text, -2.6, -2, 5.2, 4, { color: P.ink });
  } });
  S.prop('cash', { size: [26, 13], slot: 'held', anchor: 'center', text: { max: 8 }, draw: function (c, o) {
    S.shape(c, S.mix(P.leaf, P.cream, 0.35), function () { S.rr(c, -13, -6.5, 26, 13, 1.5); });
    S.flat(c, S.mix(P.leaf, P.cream, 0.6), function () { c.ellipse(0, 0, 7.5, 4.6, 0, 0, PI * 2); });
    if (o.text) S.text(c, o.text, -11, -5, 22, 10, { color: P.leaf_dark === undefined ? P.ink : S.tone(P.leaf_dark, -0.5) });
    else S.flat(c, P.leaf_dark, function () { c.arc(0, 0, 2.4, 0, PI * 2); });
  } });
  S.prop('clock', { size: [24, 24], slot: 'wall', anchor: 'center', text: { max: 5 }, draw: function (c, o) {
    S.shape(c, P.cream, function () { c.arc(0, 0, 12, 0, PI * 2); });
    if (o.text) { S.text(c, o.text, -9, -4.5, 18, 9, { color: P.ink }); return; }
    var a = o.T * 0.4;
    S.line(c, function () { c.moveTo(0, 0); c.lineTo(Math.sin(a) * 8, -Math.cos(a) * 8); c.moveTo(0, 0); c.lineTo(Math.sin(a / 12) * 5, -Math.cos(a / 12) * 5); });
    S.flat(c, P.coral, function () { c.arc(0, 0, 1.2, 0, PI * 2); });
  } });
  S.prop('calendar', { size: [26, 30], slot: 'wall', anchor: 'center', text: { max: 14 }, draw: function (c, o) {
    S.shape(c, P.cream, function () { S.rr(c, -13, -15, 26, 30, 2); });
    S.flat(c, P.coral, function () { S.rr(c, -12.4, -14.4, 24.8, 8, 1.5); });
    S.text(c, o.text || '1', -11, -4, 22, 17, { color: P.ink });
  } });
  S.prop('door', { size: [54, 112], slot: 'floor', states: ['closed', 'open'], text: { max: 14 }, draw: function (c, o) {
    S.shape(c, P.cream, function () { S.rr(c, -27, -112, 54, 112, 2); });
    if (o.state === 'open') {
      S.flat(c, S.mix(P.navy, P.grey, 0.5), function () { c.rect(-24, -109, 48, 109); });
      S.shape(c, P.wood, function () { c.moveTo(-24, -109); c.lineTo(-8, -100); c.lineTo(-8, -8); c.lineTo(-24, 0); c.closePath(); });
    } else {
      S.shape(c, P.wood, function () { S.rr(c, -24, -109, 48, 109, 1.5); });
      S.flat(c, S.tone(P.wood, 0.15), function () { S.rr(c, -18, -100, 36, 36, 2); S.rr(c, -18, -56, 36, 46, 2); });
      S.shape(c, P.gold, function () { c.arc(16, -54, 2.8, 0, PI * 2); });
    }
    if (o.text) { S.shape(c, P.cream, function () { S.rr(c, -23, -100, 46, 22, 2); }); S.text(c, o.text, -21.5, -98.5, 43, 19, { color: P.ink }); }
  } });
  S.prop('table', { size: [84, 40], slot: 'floor', furniture: true, draw: function (c, o) {
    S.contact(c, 90);
    S.shape(c, P.wood_dark, function () { S.rr(c, -36, -34, 6, 34, 2); S.rr(c, 30, -34, 6, 34, 2); });
    S.shape(c, P.wood, function () { S.rr(c, -42, -40, 84, 8, 3); });
    S.shape(c, S.mix(P.cream, P.sand_light, 0.4), function () { c.moveTo(-40, -36); c.lineTo(40, -36); c.lineTo(36, -16); c.quadraticCurveTo(0, -12, -36, -16); c.closePath(); });
    S.shadow(c, function () { c.moveTo(10, -33); c.lineTo(40, -33); c.lineTo(36, -16); c.lineTo(14, -14); c.closePath(); });
  } });
  S.prop('chair', { size: [28, 52], slot: 'floor', draw: function (c, o) {
    S.contact(c, 30);
    S.shape(c, P.wood_dark, function () { S.rr(c, -12, -26, 4, 26, 1.5); S.rr(c, 8, -26, 4, 26, 1.5); });
    S.shape(c, P.wood, function () { S.rr(c, -12, -52, 6, 28, 2); });
    S.shape(c, P.wood, function () { S.rr(c, -14, -30, 28, 6, 2.5); });
  } });
  S.prop('cup', { size: [10, 12], slot: 'table', text: { max: 8 }, draw: function (c, o) {
    S.shape(c, P.cream, function () { c.arc(5.5, -7, 3, -PI / 2, PI / 2); });
    S.shape(c, P.teal_light, function () { S.rr(c, -5, -12, 10, 12, 2.5); });
    if (o.text) S.text(c, o.text, -4.2, -9.5, 8.4, 6, { color: P.ink });
  } });
  S.prop('plate', { size: [22, 8], slot: 'table', states: ['empty', 'full'], draw: function (c, o) {
    if (o.state === 'full') {
      S.shape(c, P.gold_light, function () { S.blob(c, -8, -9, 10, 7); });
      S.shape(c, P.leaf, function () { S.blob(c, -1, -8, 8, 6); });
      S.shape(c, P.coral_light, function () { S.blob(c, 4, -7, 6, 5); });
    }
    S.shape(c, P.cream, function () { c.ellipse(0, -2, 11, 3, 0, 0, PI * 2); });
  } });
  S.prop('ball', { size: [16, 16], slot: 'floor', draw: function (c, o) {
    if (!o.held) S.contact(c, 16);
    S.shape(c, P.coral, function () { c.arc(0, -8, 8, 0, PI * 2); });
    S.line(c, function () { c.moveTo(-8, -8); c.quadraticCurveTo(0, -3, 8, -8); c.moveTo(0, -16); c.quadraticCurveTo(-4, -8, 0, 0); });
  } });
  S.prop('trophy', { size: [20, 26], slot: 'held', text: { max: 12 }, draw: function (c, o) {
    S.shape(c, P.gold, function () { c.moveTo(-9, -26); c.lineTo(9, -26); c.quadraticCurveTo(9, -12, 0, -11); c.quadraticCurveTo(-9, -12, -9, -26); c.closePath(); });
    S.shape(c, P.gold, function () { S.rr(c, -2, -12, 4, 6, 1); });
    S.shape(c, P.wood_dark, function () { S.rr(c, -9, -7, 18, 7, 2); });
    if (o.text) S.text(c, o.text, -8, -6.2, 16, 5.6, { color: P.cream });
  } });
  S.prop('lamp', { size: [18, 32], slot: 'table', states: ['on', 'off'], draw: function (c, o) {
    S.shape(c, P.grey_dark, function () { S.rr(c, -1.5, -22, 3, 20, 1); });
    S.shape(c, P.grey_dark, function () { S.rr(c, -6, -3, 12, 3, 1); });
    S.shape(c, o.state === 'on' ? P.gold_light : P.sand, function () { c.moveTo(-6, -32); c.lineTo(6, -32); c.lineTo(9, -21); c.lineTo(-9, -21); c.closePath(); });
  }, lights: function (c, o) { if (o.state === 'on') S.light(c, 0, -24, 40, P.gold_light, o.time === 'day' ? 0.2 : 0.5); } });
  S.prop('vending_machine', { size: [46, 96], slot: 'floor', states: ['on', 'off', 'broken'], text: { max: 14 }, draw: function (c, o) {
    S.contact(c, 50);
    S.shape(c, P.coral, function () { S.rr(c, -23, -96, 46, 96, 4); });
    S.flat(c, P.cream, function () { S.rr(c, -19, -78, 26, 52, 2); });
    var cols = [P.teal, P.gold, P.leaf, P.plum];
    for (var r = 0; r < 4; r++) for (var i = 0; i < 3; i++) S.flat(c, cols[(r + i) % 4], function () { S.rr(c, -17 + i * 8, -75 + r * 12, 6, 9, 1.5); });
    S.flat(c, P.grey_dark, function () { S.rr(c, 10, -72, 9, 22, 2); S.rr(c, -18, -20, 36, 10, 2); });
    S.flat(c, P.cream, function () { S.rr(c, -19, -93, 38, 12, 2); });
    S.text(c, o.text || 'SNACKS', -18, -92.5, 36, 11, { color: P.ink });
    if (o.state === 'broken') S.line(c, function () { c.moveTo(-14, -70); c.lineTo(-4, -54); c.lineTo(-10, -46); c.lineTo(2, -32); });
  }, lights: function (c, o) { if (o.state === 'on' && o.time !== 'day') S.light(c, -6, -52, 46, P.cream, 0.35); } });

  // placeholder for an unknown prop type (never registered: the validator stops unknown names before we get here)
  S.registry.prop._missing = { size: [20, 20], draw: function (c, o) { S.shape(c, P.grey_light, function () { S.rr(c, -10, -20, 20, 20, 3); }); S.text(c, '?', -8, -18, 16, 16, {}); } };
})(window.Studio);
