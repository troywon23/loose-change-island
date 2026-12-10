// captions.js - the narration captions (STUDIO_SPEC.md 5.9 and 6.5 item 9). Owner: render track, core.
// Draws plan.captions exactly: which words, which frames. Inter Display 900, 104 px, shrunk to fit 820 px, never under
// 72 px; white (key words gold #FFC83D); an ink outline 16 px wide (a 32 px round-joined stroke under the fill); a soft
// ink shadow below. Centre x = 508 px, centre y = 64% of the height. Pops in from 112% (key: 118%) over four frames.
// A caption never covers a face: the decision is made once per (caption, shot) against the feature boxes of every
// visible face at the start, middle and end of the shot; if any touches, the caption moves to 72%. cap:low forces 72%,
// cap:off hides captions for the shot.
(function (S) {
  'use strict';
  var V = S.V, W = S.W, H = S.H, CV = V.caption;
  var faceCache = {};
  S.onInit.push(function () { faceCache = {}; });

  function shotFaces(sh) {
    if (faceCache[sh.index]) return faceCache[sh.index];
    var boxes = [], keepCam = S._cam, keepScene = S._scene;
    var d = sh.end - sh.start;
    [0.02, 0.5, 0.98].forEach(function (k) {
      var T = sh.start + d * k;
      S._cam = S.camera(sh, T);
      var sc = S.layoutScene(sh, T); S._scene = sc;
      sc.chars.forEach(function (R) { if (!R.silhouette && !R.hide && R.view !== 'back') boxes.push(S.faceBoxes(R).features); });
    });
    S._cam = keepCam; S._scene = keepScene;
    faceCache[sh.index] = boxes; return boxes;
  }
  function touches(a, b, pad) {
    return a[0] < b[0] + b[2] + pad && b[0] < a[0] + a[2] + pad && a[1] < b[1] + b[3] + pad && b[1] < a[1] + a[3] + pad;
  }
  S.captionAt = function (f) {
    var cs = S.captions, a = 0, b = cs.length - 1;
    if (b < 0 || f < cs[0].f0) return null;
    while (a < b) { var m = (a + b + 1) >> 1; if (cs[m].f0 <= f) a = m; else b = m - 1; }
    return f < cs[a].f1 ? cs[a] : null;
  };

  S.captionLayout = function (c, cap, sh) {
    c.save(); c.font = CV.weight + ' 100px ' + S.FONT; var w100 = c.measureText(cap.text).width; c.restore();
    var size = Math.max(CV.min_size, Math.min(CV.size, CV.max_width / (w100 / 100)));
    var w = w100 * size / 100, h = size * 1.05;
    var y = CV.center_y * H, moved = false;
    var box = [CV.center_x - w / 2 - CV.outline_px, y - h / 2 - CV.outline_px, w + 2 * CV.outline_px, h + 2 * CV.outline_px];
    if (sh.cap === 'low') { y = CV.low_y * H; moved = true; }
    else {
      var faces = shotFaces(sh);
      for (var i = 0; i < faces.length; i++) if (touches(box, faces[i], 4)) { y = CV.low_y * H; moved = true; break; }
    }
    box[1] = y - h / 2 - CV.outline_px;
    // text on a prop is the picture: if the caption would cover it in this frame, drop to the low line
    if (!moved && S._texts) {
      for (var j = 0; j < S._texts.length; j++) {
        var t = S._texts[j]; if (!/^prop /.test(t.what)) continue;
        if (touches(box, t.box, 2)) { y = CV.low_y * H; moved = true; box[1] = y - h / 2 - CV.outline_px; break; }
      }
    }
    return { size: size, w: w, y: y, box: box, moved: moved };
  };

  S.drawCaptions = function (c, sh, f) {
    if (sh.cap === 'off') return;
    var cap = S.captionAt(f); if (!cap) return;
    var L = S.captionLayout(c, cap, sh);
    var k = f - cap.f0, pop = cap.key ? 1.18 : 1.12;
    var s = k < 4 ? pop + (1 - pop) * S.easeOut((k + 1) / 4) : 1;
    c.save();
    c.translate(CV.center_x, L.y); c.scale(s, s);
    c.font = CV.weight + ' ' + L.size + 'px ' + S.FONT; c.textAlign = 'center'; c.textBaseline = 'middle';
    c.lineJoin = 'round'; c.lineCap = 'round';
    c.shadowColor = S.rgba(V.palette.ink, 0.45); c.shadowBlur = 16; c.shadowOffsetY = 9;
    c.lineWidth = CV.outline_px * 2; c.strokeStyle = CV.outline; c.strokeText(cap.text, 0, L.size * 0.04);
    c.shadowColor = 'rgba(0,0,0,0)';
    c.fillStyle = cap.key ? CV.key : CV.fill; c.fillText(cap.text, 0, L.size * 0.04);
    c.restore();
    S._caps.push({ text: cap.text, box: L.box.map(Math.round), font_px: Math.round(L.size), y_share: +(L.y / H).toFixed(3), moved: L.moved });
  };
})(window.Studio);
