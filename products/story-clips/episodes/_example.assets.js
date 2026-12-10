// Drawings that only episodes/_example.json needs. An assets file follows the same rules as a pack
// (STUDIO_SPEC.md section 7): draw in units (1 unit = 1/100 of an adult's height), colours from S.pal,
// outlines through S.shape, one soft shadow shape, no randomness except S.rand.
(function (S) {
  'use strict';

  S.prop('jar', {
    size: [26, 34],            // width, height in units
    anchor: 'bottom',          // (0, 0) is the middle of its base; up is negative y
    states: ['empty', 'full'],
    text: { max: 20 },         // longest text this prop can show
    draw: function (c, o) {
      var P = S.pal;
      if (!o.held) S.contact(c, 28);                                                   // soft shadow on the floor
      S.shape(c, P.sky, function () { S.rr(c, -13, -30, 26, 30, 7); });                // glass: flat fill + the house outline
      if (o.state === 'full') {                                                        // coins: flat shapes, no outline
        var r = S.rand('jar-coins');
        for (var i = 0; i < 14; i++) {
          var x = -9 + r() * 18, y = -4 - r() * 14;
          S.flat(c, i % 3 ? P.gold : P.gold_dark, function () { c.arc(x, y, 2.6, 0, Math.PI * 2); });
        }
      }
      S.shadow(c, function () { S.rr(c, 3, -30, 10, 30, 7); });                        // the one soft shadow shape, on the right
      S.shape(c, P.wood, function () { S.rr(c, -10, -34, 20, 5, 2); });                // lid
      if (o.text) {
        S.shape(c, P.cream, function () { S.rr(c, -10, -23, 20, 13, 2); });            // paper label
        S.text(c, o.text, -9, -22, 18, 11, { color: P.ink });                          // fitted text in the house lettering
      }
    }
  });
})(window.Studio);
