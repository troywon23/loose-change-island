// gallery.js - style sheets and the review gallery (STUDIO_SPEC.md 9.4). Owner: render track, core.
//   node studio/render/render.js --gallery DIR
// writes DIR/characters.png (6 cast x 12 expressions, close-ups), framings.png (one two-character moment in every
// framing, with a caption), sets.png (core sets at day/dusk/night, the rest at day, each with a character),
// props.png (every prop as an insert with sample text, and the overlays), thumb.png (every expression with the whole
// character 120 px tall), expressions.png (26 expressions on a child and an adult at close-up), poses.png (19 poses
// and 17 actions), wardrobe.png (12 hair styles, 12 accessories, 10 costumes), packs.png (every name added by packs).
// Every sheet is drawn by the real renderer from synthetic plans, so it shows exactly what an episode would get.
'use strict';
const fs = require('fs');
const path = require('path');

module.exports.gallery = async function (a, ctx) {
  const { openPage, chromium, VOCAB } = ctx;
  const t0 = Date.now();
  const out = path.resolve(a.gallery); fs.mkdirSync(out, { recursive: true });
  const P = VOCAB.palette, hx = n => P[n] || VOCAB.skin[n] || VOCAB.hair_color[n] || n;
  const castDef = {
    nell:    { age: 'child', skin: 'tan', hair: ['pigtails', 'ginger'], outfit: ['coral', 'navy', 'grey_dark'], acc: ['bow'], costume: 'hoodie' },
    grandpa: { age: 'elder', skin: 'light', hair: ['bald', 'white'], outfit: ['teal', 'sand_dark', 'wood_dark'], acc: ['glasses', 'mustache'], costume: 'shirt' },
    mom:     { age: 'adult', skin: 'brown', hair: ['bun', 'black'], outfit: ['plum', 'grey_dark', 'navy'], acc: ['scarf'], costume: 'tee' },
    jay:     { age: 'teen', skin: 'olive', hair: ['spiky', 'black'], outfit: ['gold', 'navy', 'coral'], acc: ['headphones'], costume: 'hoodie' },
    boss:    { age: 'adult', skin: 'pale', hair: ['side_part', 'chestnut'], outfit: ['grey_dark', 'grey_dark', 'ink'], acc: ['tie'], costume: 'suit' },
    kai:     { age: 'child', skin: 'deep', hair: ['afro', 'black'], outfit: ['leaf', 'sand_dark', 'coral'], acc: ['backpack'], costume: 'tee' },
  };
  function castEntry(id, d) {
    return { id, name: id, age: d.age, skin: hx(d.skin), hair: { style: d.hair[0], color: hx(d.hair[1]) },
      outfit: { top: hx(d.outfit[0]), bottom: hx(d.outfit[1]), shoes: hx(d.outfit[2]) }, accessories: d.acc, costume: d.costume, height: 1 };
  }
  const cast = {}; Object.keys(castDef).forEach(k => { cast[k] = castEntry(k, castDef[k]); });

  const ch = (id, expr, o) => Object.assign({ id, expr, mods: [], pose: 'stand', x: 0, depth: 'mid', face: 'front', look: null, holds: null, talk: false, scale: 1, actions: [] }, o || {});
  const prop = (id, o) => Object.assign({ id, type: id, text: '', state: null, slot: null, x: 0, y: null, scale: 1, held_by: null }, o || {});
  function makePlan(extraCast, shots) {
    let f = 0; const caps = [];
    const sh = shots.map((s, i) => {
      const n = s.frames || 24;
      const o = { index: i, n: i + 1, id: null, at: '', set: s.set || { name: 'void' }, time: s.time || 'day', tint: s.tint || 'none',
        chars: s.chars || [], props: s.props || [], cam: Object.assign({ frame: 'cu', move: 'static', on: null, over: null, tilt: 0 }, s.cam || {}),
        overlays: (s.overlays || []).map(x => Object.assign({ start: f / 30, end: (f + n) / 30 }, x)),
        fx: (s.fx || []).map(x => Object.assign({ on: null, color: null, strength: 1, start: f / 30, end: (f + n) / 30 }, x)),
        transition: 'cut', cap: s.cap || 'auto', start: f / 30, end: (f + n) / 30, f0: f, f1: f + n, words: [0, 0] };
      if (s.caption) caps.push({ text: s.caption, words: [], key: !!s.key, sentence: 0, start: f / 30, end: (f + n) / 30, f0: f, f1: f + n });
      f += n; return o;
    });
    return { version: 1, id: '_gallery', title: 'gallery', ai_tag: 'off', gallery: true, timeline_id: 'gallery', timing: 'estimate', fps: 30, width: 1080, height: 1920,
      frames: f, duration: f / 30, cast: Object.assign({}, cast, extraCast || {}), shots: sh, captions: caps };
  }

  const browser = await chromium.launch();
  const page = await openPage(browser, null, null, 1);
  const written = [];
  // draws cells (frames of the current plan, cropped) onto a sheet; or figures (whole characters at a given height)
  async function sheet(name, plan, cells, o) {
    await page.evaluate(([p]) => window.Studio.init(p, { words: [] }, { scale: 1 }), [plan]);
    const url = await page.evaluate(args => {
      const S = window.Studio, { cells, cols, cw, chh, title, figure } = args;
      const pad = 8, lab = 24, head = 50, rows = Math.ceil(cells.length / cols);
      const sh = document.createElement('canvas'); sh.width = cols * cw + (cols + 1) * pad; sh.height = head + rows * (chh + lab + pad) + pad;
      const g = sh.getContext('2d');
      g.fillStyle = '#16243F'; g.fillRect(0, 0, sh.width, sh.height);
      g.fillStyle = '#FFF8EA'; g.font = '800 26px "Inter Display"'; g.textBaseline = 'middle'; g.fillText(title, pad + 4, head / 2);
      cells.forEach((c, i) => {
        const x = pad + (i % cols) * (cw + pad), y = head + Math.floor(i / cols) * (chh + lab + pad);
        if (figure) {
          g.fillStyle = c.bg || '#EAD7A9'; g.fillRect(x, y, cw, chh);
          const shot = S.shots[c.shot], chr = shot.chars[0], T = shot.start + (c.t || 0.3);
          const R = S.rig(chr, shot, T), A = S.V.age[S.cast[chr.id].age];
          const ppu = c.px / A.height;
          S._rs = 1; S._olpx = Math.min(12, Math.max(3, 1.1 * ppu));
          S._cam = { ppu, cx: 0, cy: 0, ax: x + cw / 2, ay: y + chh - 10, dx: 0, dy: 0, rot: 0 };
          g.save(); g.setTransform(ppu, 0, 0, ppu, x + cw / 2, y + chh - 10); S._faces = []; S._texts = [];
          g.save(); g.translate(0, 0.5); S.contact(g, R.g.BW * 1.7); g.restore();
          S.drawCharacter(g, R); g.restore();
        } else {
          S.draw(c.f);
          const cr = c.crop || [0, 0, 1080, 1920];
          g.drawImage(S.canvas, cr[0], cr[1], cr[2], cr[3], x, y, cw, chh);
        }
        g.fillStyle = '#FFF8EA'; g.font = '700 15px "Inter"'; g.textAlign = 'center';
        g.fillText(c.label || '', x + cw / 2, y + chh + lab / 2 + 1); g.textAlign = 'left';
      });
      return sh.toDataURL('image/png');
    }, Object.assign({ cells }, o));
    const file = path.join(out, name);
    fs.writeFileSync(file, Buffer.from(url.slice(url.indexOf(',') + 1), 'base64'));
    written.push(name);
  }
  const reg = await page.evaluate(() => { const S = window.Studio, o = {}; Object.keys(S.registry).forEach(k => { o[k] = Object.keys(S.registry[k]).filter(n => n[0] !== '_').sort(); }); return o; });
  const coreProps = Object.keys(VOCAB.prop.core);
  const faceCrop = [40, 40, 1000, 1000];

  // 1. characters.png: 6 cast x 12 expressions
  {
    const ex = ['neutral', 'happy', 'laugh', 'sad', 'cry', 'shock', 'scared', 'angry', 'smug', 'thinking', 'embarrassed', 'determined'];
    const ids = Object.keys(castDef), shots = [], cells = [];
    ids.forEach(id => ex.forEach(e => { cells.push({ f: shots.length * 24 + 12, crop: faceCrop, label: id + ' ' + e }); shots.push({ set: { name: 'void' }, chars: [ch(id, e)], cam: { frame: 'cu' } }); }));
    await sheet('characters.png', makePlan(null, shots), cells, { cols: 12, cw: 108, chh: 108, title: 'characters: six cast members x twelve expressions (close-ups, cropped to the head)' });
  }
  // 2. framings.png
  {
    const two = (o) => Object.assign({ set: { name: 'kitchen' } }, o);
    const shots = [
      two({ chars: [ch('nell', 'shock', { x: -28, face: 'right' }), ch('grandpa', 'smug', { x: 28, face: 'left', holds: 'note' })], props: [prop('note', { text: 'YOU OWE ME $5', held_by: 'grandpa', x: null })], cam: { frame: 'ecu', on: 'nell' }, caption: 'WHAT', key: true }),
      two({ chars: [ch('nell', 'shock', { x: -28, face: 'right' }), ch('grandpa', 'smug', { x: 28, face: 'left', holds: 'note' })], props: [prop('note', { text: 'YOU OWE ME $5', held_by: 'grandpa', x: null })], cam: { frame: 'cu', on: 'grandpa' }, caption: 'he grinned' }),
      two({ chars: [ch('nell', 'shock', { x: -28, face: 'right', pose: 'point' }), ch('grandpa', 'smug', { x: 28, face: 'left', holds: 'note' })], props: [prop('note', { text: 'YOU OWE ME $5', held_by: 'grandpa', x: null })], cam: { frame: 'medium', on: 'all' }, caption: 'five dollars' }),
      two({ set: { name: 'street' }, chars: [ch('nell', 'angry', { x: -28, face: 'right', pose: 'fists' }), ch('grandpa', 'laugh', { x: 28, face: 'left', holds: 'note' })], props: [prop('note', { text: 'YOU OWE ME $5', held_by: 'grandpa', x: null })], cam: { frame: 'wide', on: 'all' }, caption: 'outside' }),
      two({ chars: [ch('nell', 'shock', { x: -28, face: 'right' }), ch('grandpa', 'smug', { x: 28, face: 'left', holds: 'note' })], props: [prop('note', { text: 'YOU OWE ME $5', held_by: 'grandpa', x: null })], cam: { frame: 'ots', on: 'grandpa', over: 'nell' }, caption: 'pay up' }),
      two({ chars: [], props: [prop('note', { text: 'YOU OWE ME $5', slot: 'floor' })], cam: { frame: 'insert' }, caption: 'the note' }),
    ];
    const lab = ['ecu', 'cu', 'medium', 'wide', 'ots', 'insert'];
    await sheet('framings.png', makePlan(null, shots), shots.map((s, i) => ({ f: i * 24 + 20, label: lab[i] })), { cols: 6, cw: 220, chh: 391, title: 'framings: one moment in every framing, with a caption' });
  }
  // 3. sets.png
  {
    const core6 = ['bedroom', 'school_hall', 'kitchen', 'street', 'classroom', 'void'], rest = VOCAB.set.core.filter(s => !core6.includes(s));
    const shots = [], cells = [];
    core6.forEach(s => ['day', 'dusk', 'night'].forEach(t => { cells.push({ f: shots.length * 24 + 12, label: s + ' ' + t }); shots.push({ set: { name: s, board: 'MATH TEST' }, time: t, chars: [ch('jay', 'happy', { x: 30, pose: 'wave' })], cam: { frame: 'wide' } }); }));
    rest.forEach(s => { cells.push({ f: shots.length * 24 + 12, label: s }); shots.push({ set: { name: s }, time: 'day', chars: [ch('jay', 'happy', { x: 30, pose: 'wave' })], cam: { frame: 'wide' } }); });
    await sheet('sets.png', makePlan(null, shots), cells, { cols: 8, cw: 160, chh: 284, title: 'sets: the six core sets at day, dusk and night; the other six at day (wide shots, one character)' });
  }
  // 4. props.png
  {
    const sample = { note: 'BACK AT 5', paper: 'CONTRACT\nTEN THOUSAND DOLLARS FOR YOUR SISTER\'S TOY', letter: 'DEAR NELL, YOU WON', sign: 'SPEED LIMIT 12', poster: 'SPACE RACE', banner: 'HAPPY BIRTHDAY',
      phone: 'MOM: WHERE ARE YOU??', laptop: 'GRADE: F', book: 'SECRETS', box: 'FRAGILE', coin: '1', cash: '$20', clock: '3:00', calendar: 'FRIDAY 13', door: 'PRINCIPAL', cup: 'BOSS', trophy: '1ST PLACE', vending_machine: 'SNACKS' };
    const states = { letter: 'open', laptop: 'open', door: 'closed', plate: 'full', lamp: 'on', gift: 'closed', box: 'closed' };
    const shots = [], cells = [];
    coreProps.forEach(p => { cells.push({ f: shots.length * 24 + 12, label: p }); shots.push({ set: { name: 'void' }, props: [prop(p, { text: sample[p] || '', state: states[p] || null, slot: 'floor' })], cam: { frame: 'insert' } }); });
    const ov = [
      ['label', { type: 'label', on: 'nell', text: '1 in 1,000,000', color: P.cream }],
      ['words title', { type: 'words', text: 'THREE DAYS LATER', style: 'title', pos: 'top' }],
      ['words stamp', { type: 'words', text: 'DENIED', style: 'stamp', pos: 'top' }],
      ['words shout', { type: 'words', text: 'NOTHING.', style: 'shout', pos: 'top' }],
      ['words whisper', { type: 'words', text: 'or so I thought', style: 'whisper', pos: 'top' }],
      ['counter', { type: 'counter', from: 0, to: 10000, prefix: '$', suffix: '', decimals: 0, title: 'SAVED', on: null, color: P.gold }],
      ['meter', { type: 'meter', from: 0.1, to: 0.8, title: 'TRUST', on: null, color: P.coral }],
    ];
    ov.forEach(([l, o]) => { cells.push({ f: shots.length * 24 + 22, label: l }); shots.push({ set: { name: 'bedroom' }, chars: [ch('nell', 'shock')], cam: { frame: 'medium' }, overlays: [o] }); });
    await sheet('props.png', makePlan(null, shots), cells, { cols: 11, cw: 120, chh: 213, title: 'props as inserts with sample text, and the overlays' });
  }
  // 5. thumb.png and expressions.png
  {
    const ex = VOCAB.expr, shots = [], cells = [], big = [];
    ['nell', 'boss'].forEach(id => ex.forEach(e => { cells.push({ shot: shots.length, px: 120, label: e, bg: '#EAD7A9' }); shots.push({ chars: [ch(id, e)] }); }));
    await sheet('thumb.png', makePlan(null, shots), cells, { cols: 13, cw: 100, chh: 132, figure: true, title: 'every expression with the whole character 120 px tall (child, adult)' });
    const sh2 = [];
    ['nell', 'boss'].forEach(id => ex.forEach(e => { big.push({ f: sh2.length * 24 + 12, crop: faceCrop, label: e }); sh2.push({ set: { name: 'void' }, chars: [ch(id, e)], cam: { frame: 'cu' } }); }));
    await sheet('expressions.png', makePlan(null, sh2), big, { cols: 13, cw: 100, chh: 100, title: 'all 26 expressions at close-up (child, adult)' });
  }
  // 6. poses.png
  {
    const shots = [], cells = [];
    VOCAB.pose.forEach(p => { cells.push({ shot: shots.length, px: 190, label: p, bg: '#D8ECEA' }); shots.push({ chars: [ch('jay', 'happy', { pose: p, holds: p === 'hold' ? 'cup' : null, face: p === 'run' || p === 'point' ? 'right' : 'front' })], props: p === 'hold' ? [prop('cup', { held_by: 'jay', x: null })] : [] }); });
    VOCAB.action.forEach(a2 => { cells.push({ shot: shots.length, px: 190, t: 0.15, label: a2, bg: '#F6EBCD' }); shots.push({ chars: [ch('mom', 'neutral', { face: 'right', actions: [{ do: a2, t: null }] })] }); });
    await sheet('poses.png', makePlan(null, shots), cells, { cols: 12, cw: 112, chh: 220, figure: true, title: '19 poses (teen), then 17 actions caught 0.15 s in (adult)' });
  }
  // 7. wardrobe.png
  {
    const shots = [], cells = [];
    VOCAB.hair.core.forEach(h => { const id = 'h_' + h; cast[id] = castEntry(id, { age: 'adult', skin: 'tan', hair: [h, 'chestnut'], outfit: ['teal', 'navy', 'grey_dark'], acc: [], costume: 'tee' }); cells.push({ f: shots.length * 24 + 12, crop: faceCrop, label: h }); shots.push({ chars: [ch(id, 'happy')], cam: { frame: 'cu' } }); });
    VOCAB.accessory.core.forEach(h => { const id = 'a_' + h; cast[id] = castEntry(id, { age: 'adult', skin: 'light', hair: ['crop', 'brown'], outfit: ['sky', 'navy', 'grey_dark'], acc: [h], costume: 'tee' }); cells.push({ f: shots.length * 24 + 12, crop: faceCrop, label: h }); shots.push({ chars: [ch(id, 'neutral')], cam: { frame: 'cu' } }); });
    VOCAB.costume.core.forEach(h => { const id = 'c_' + h; cast[id] = castEntry(id, { age: 'adult', skin: 'olive', hair: ['bob', 'auburn'], outfit: ['teal', 'sand_dark', 'wood_dark'], acc: [], costume: h }); cells.push({ shot: shots.length, px: 190, label: h, figure: true }); shots.push({ chars: [ch(id, 'neutral')], cam: { frame: 'medium' } }); });
    const plan = makePlan(null, shots);
    // costumes as medium shots cropped to the body
    cells.forEach(c => { if (c.figure) { c.f = c.shot * 24 + 12; c.crop = [140, 280, 800, 1100]; delete c.figure; } });
    await sheet('wardrobe.png', plan, cells, { cols: 12, cw: 108, chh: 120, title: '12 hair styles, 12 accessories, 10 costumes' });
  }
  // 8. packs.png: anything registered beyond the core
  {
    const extra = [];
    reg.set.filter(n => !VOCAB.set.core.includes(n)).forEach(n => extra.push({ s: { set: { name: n }, chars: [ch('jay', 'happy', { x: 30 })], cam: { frame: 'wide' } }, label: 'set ' + n }));
    reg.prop.filter(n => !coreProps.includes(n)).forEach(n => extra.push({ s: { set: { name: 'void' }, props: [prop(n, { text: 'SAMPLE', slot: 'floor' })], cam: { frame: 'insert' } }, label: 'prop ' + n }));
    reg.hair.filter(n => !VOCAB.hair.core.includes(n)).forEach(n => { const id = 'ph_' + n; cast[id] = castEntry(id, { age: 'teen', skin: 'tan', hair: [n, 'blue'], outfit: ['teal', 'navy', 'grey_dark'], acc: [], costume: 'tee' }); extra.push({ s: { chars: [ch(id, 'happy')], cam: { frame: 'cu' } }, label: 'hair ' + n }); });
    reg.accessory.filter(n => !VOCAB.accessory.core.includes(n)).forEach(n => { const id = 'pa_' + n; cast[id] = castEntry(id, { age: 'teen', skin: 'tan', hair: ['crop', 'brown'], outfit: ['teal', 'navy', 'grey_dark'], acc: [n], costume: 'tee' }); extra.push({ s: { chars: [ch(id, 'happy')], cam: { frame: 'cu' } }, label: 'accessory ' + n }); });
    reg.costume.filter(n => !VOCAB.costume.core.includes(n)).forEach(n => { const id = 'pc_' + n; cast[id] = castEntry(id, { age: 'teen', skin: 'tan', hair: ['crop', 'brown'], outfit: ['teal', 'navy', 'grey_dark'], acc: [], costume: n }); extra.push({ s: { chars: [ch(id, 'happy')], cam: { frame: 'medium' } }, label: 'costume ' + n }); });
    reg.effect.filter(n => !VOCAB.effect.core.includes(n)).forEach(n => extra.push({ s: { set: { name: 'bedroom' }, chars: [ch('nell', 'love')], cam: { frame: 'medium' }, fx: [{ type: n }] }, label: 'effect ' + n }));
    VOCAB.effect.core.forEach(n => extra.push({ s: { set: { name: 'bedroom' }, chars: [ch('nell', 'happy')], cam: { frame: 'medium' }, fx: [{ type: n, on: (n === 'glow' || n === 'spotlight' || n === 'sparkles') ? 'nell' : null }] }, label: 'effect ' + n }));
    if (extra.length) await sheet('packs.png', makePlan(null, extra.map(e => e.s)), extra.map((e, i) => ({ f: i * 24 + 4, label: e.label })), { cols: 9, cw: 140, chh: 249, title: 'effects, and every name added by packs and assets files' });
  }
  await browser.close();
  console.log(`render: gallery ${written.join(', ')} in ${out} in ${((Date.now() - t0) / 1000).toFixed(1)} s`);
};
