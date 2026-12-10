// packs/_example.js - the smallest working pack, to copy. Owner: render track (core), as an example.
// Adds one prop ('trash_can'), one hair style ('mohawk'), one accessory ('star_clip'), one costume ('cape'),
// one effect ('hearts') and one set ('rooftop'). Rules: STUDIO_SPEC.md section 7, and the header of stage.js.
// Draw in units, colours from S.pal / S.tone, outlines only through S.shape, one soft S.shadow per object,
// randomness only from S.rand('fixed-seed'), movement only from o.t / o.T / o.f.
(function (S) {
  'use strict';
  var P = S.pal;
  S.prop('trash_can', {
    size: [24, 34], anchor: 'bottom', slot: 'floor', text: { max: 10 },
    draw: function (c, o) {
      if (!o.held) S.contact(c, 28);
      S.shape(c, P.grey, function () { c.moveTo(-11, -30); c.lineTo(11, -30); c.lineTo(9, 0); c.lineTo(-9, 0); c.closePath(); });
      S.shadow(c, function () { c.moveTo(4, -30); c.lineTo(11, -30); c.lineTo(9, 0); c.lineTo(3, 0); c.closePath(); });
      S.shape(c, P.grey_dark, function () { S.rr(c, -13, -34, 26, 5, 2); });
      if (o.text) S.text(c, o.text, -8, -24, 16, 12, { color: P.ink });
    }
  });
  S.hair('mohawk', {
    front: function (c, o) {
      S.shape(c, o.color, function () { c.moveTo(-10, -30); c.quadraticCurveTo(-14, -70, 0, -74); c.quadraticCurveTo(14, -70, 10, -30); c.closePath(); });
    }
  });
  S.accessory('star_clip', {
    slot: 'head',
    draw: function (c, o) {
      S.shape(c, P.gold, function () {
        for (var i = 0; i < 10; i++) { var a = i * Math.PI / 5 - Math.PI / 2, r = i % 2 ? 5 : 11; c.lineTo(-34 + Math.cos(a) * r, -40 + Math.sin(a) * r); }
        c.closePath();
      });
    }
  });
  S.costume('cape', {
    sleeves: 'top', legs: 'bottom',
    back: function (c, o) { S.shape(c, P.coral, function () { c.moveTo(-40, 0); c.lineTo(40, 0); c.lineTo(70, 150); c.lineTo(-70, 150); c.closePath(); }); },
    front: function (c, o) { S.shape(c, P.gold, function () { c.arc(0, 6, 6, 0, Math.PI * 2); }); }
  });
  S.effect('hearts', {
    layer: 'screen',
    draw: function (c, o) {
      var r = S.rand('hearts');
      for (var i = 0; i < 12; i++) {
        var x = r() * 900 + 40, y = 1500 - ((r() * 1400 + o.t * 300) % 1400), s = 18 + r() * 20;
        S.shape(c, P.rose, function () { c.moveTo(x, y + s * 0.6); c.bezierCurveTo(x - s * 1.2, y - s * 0.2, x - s * 0.4, y - s, x, y - s * 0.3); c.bezierCurveTo(x + s * 0.4, y - s, x + s * 1.2, y - s * 0.2, x, y + s * 0.6); });
      }
    }
  });
  S.set('rooftop', {
    size: [800, 400],
    far: function (c, o) { S.sky(c, o); S.flat(c, S.mix(P.teal_light, P.sky, 0.5), function () { for (var i = -6; i < 6; i++) S.rr(c, i * 110, -180 - (i % 3) * 40, 90, 400, 3); }); },
    mid: function (c, o) { S.soft(c, P.grey_light, function () { S.rr(c, -400, -40, 800, 26, 3); }); S.soft(c, P.grey, function () { S.rr(c, 160, -110, 60, 96, 4); }); },
    floor: function (c, o) { S.flat(c, S.mix(P.grey_light, P.sand_light, 0.4), function () { c.rect(-1000, -14, 2000, 600); }); }
  });
})(window.Studio);
