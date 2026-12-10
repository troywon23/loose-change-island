// Drawings only episodes/demo-studio.json needs: the school's strange machine (STUDIO_SPEC.md section 7).
// text:  "BUTTON 1|BUTTON 2|BUTTON 3|PRICE 1|PRICE 2|PRICE 3"   (lines split at "|"; prices are optional)
// state: plain (buttons only), hl1 hl2 hl3 (that button lit gold, no prices), priced (all prices), price1 (prices, first one lit)
(function (S) {
  'use strict';
  S.prop('wish_machine', {
    size: [90, 100], anchor: 'bottom', slot: 'floor',
    states: ['far', 'plain', 'hl1', 'hl2', 'hl3', 'priced', 'price1'],
    text: { max: 150 },
    draw: function (c, o) {
      var P = S.pal, ls = String(o.text || '').split('|').map(function (s) { return s.trim(); });
      var st = o.state || 'plain', far = st === 'far', hl = /^hl(\d)$/.test(st) ? +st.slice(2) : st === 'price1' ? 1 : 0, priced = st === 'priced' || st === 'price1';
      S.contact(c, 96);
      S.shape(c, P.teal, function () { S.rr(c, -45, -100, 90, 100, 5); });
      S.shadow(c, function () { S.rr(c, 38, -97, 7, 94, 3); });
      for (var i = 0; i < 3; i++) {
        var y = -98 + i * 30.8, lit = hl === i + 1;
        S.shape(c, lit ? P.gold : P.cream, function () { S.rr(c, -41, y, 82, 13.6, 3); });
        if (!far) S.text(c, ls[i] || '', -39.5, y + 0.3, 79, 13, { color: P.ink });
        if (priced) {
          S.flat(c, P.sand_light, function () { S.rr(c, -41, y + 14.2, 82, 15, 2); });
          S.text(c, ls[3 + i] || '', -39.5, y + 14.6, 79, 14.2, { color: P.coral_dark });
        } else S.flat(c, P.teal_dark, function () { S.rr(c, -30, y + 18, 60, 5, 2); });
      }
      S.flat(c, P.grey_dark, function () { S.rr(c, -30, -6, 60, 4, 2); });
    },
    lights: function (c, o) { if (o.time !== 'day') S.light(c, 0, -55, 80, S.pal.cream, 0.3); }
  });
})(window.Studio);
