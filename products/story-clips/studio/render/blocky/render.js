#!/usr/bin/env node
// render.js - renders the blocky-figure style test stills with Playwright (software WebGL is fine).
//   node studio/render/blocky/render.js                 every image
//   node studio/render/blocky/render.js shots thumb     only some (characters framings poses thumb hair shots vs time parallel)
// Writes out/style/blocky-*.png. Deterministic: the page has no clock and no randomness.
'use strict';
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const HERE = __dirname;
const RENDER = path.resolve(HERE, '..');
const ROOT = path.resolve(RENDER, '..', '..');
const OUT = path.join(ROOT, 'out', 'style');
const VOCAB = JSON.parse(fs.readFileSync(path.join(ROOT, 'studio', 'vocab.json'), 'utf8'));
const CORE = ['stage.js', 'characters.js', 'camera.js', 'captions.js', 'overlays.js', 'sets.js', 'props.js'];

async function openPage(browser) {
  const page = await browser.newPage({ viewport: { width: 400, height: 400 } });
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
  await page.goto('file://' + path.join(HERE, 'stage.html'));
  await page.addScriptTag({ path: path.join(HERE, 'node_modules', 'three', 'build', 'three.min.js') });
  await page.evaluate(v => { window.STUDIO_VOCAB = v; }, VOCAB);
  const files = CORE.map(f => path.join(RENDER, f));
  const pdir = path.join(RENDER, 'packs');
  fs.readdirSync(pdir).filter(f => f.endsWith('.js')).sort().forEach(f => files.push(path.join(pdir, f)));
  for (const f of files) {
    await page.evaluate(n => { if (window.Studio) window.Studio._file = n; }, path.relative(ROOT, f));
    await page.addScriptTag({ path: f });
  }
  // the studio forbids Math.random; three.js only uses it for object ids, so give it a seeded generator
  await page.evaluate(() => { const r = window.Studio.rand('three-ids'); Math.random = r; });
  for (const f of ['figure.js', 'blocky.js']) await page.addScriptTag({ path: path.join(HERE, f) });
  await page.evaluate(async () => { await document.fonts.ready; window.Blocky.init(); });
  if (errors.length) throw new Error(errors.join('; '));
  page._errors = errors;
  return page;
}

function save(name, url) {
  const file = path.join(OUT, name);
  fs.writeFileSync(file, Buffer.from(url.slice(url.indexOf(',') + 1), 'base64'));
  console.log('wrote', path.relative(ROOT, file));
}

const EXPRS = ['neutral', 'happy', 'laugh', 'sad', 'cry', 'shock', 'scared', 'angry', 'smug', 'thinking', 'embarrassed', 'determined'];
const CAST6 = ['nico', 'mom', 'walt', 'lulu', 'gran', 'kai'];

const JOBS = {
  async characters(page) {
    const cells = [];
    CAST6.forEach(id => EXPRS.forEach(e => cells.push({ label: id + ' ' + e, spec: { vw: 108, vh: 108, set: { name: 'void' }, frame: 'cu', chars: [{ cast: id, expr: e, pose: 'stand', turn: 0 }], camAdj: { zoom: 1.9, ax: 0.5, ay: 0.54 }, camLow: 0.15, ss: 3 } })));
    const url = await page.evaluate(o => window.Blocky.sheet(o), { title: 'blocky characters: six cast members x twelve expressions (close-ups, cropped to the head)', cols: 12, cw: 108, ch: 108, cells });
    save('blocky-characters.png', url);
  },
  async framings(page) {
    const base = {
      set: { name: 'kitchen' },
      chars: [
        { cast: 'lulu', id: 'lulu', x: -24, expr: 'shock', pose: 'hands_face', face: 18 },
        { cast: 'gran', id: 'gran', x: 22, expr: 'smug', pose: 'hold', face: -22, turn: -8 }
      ],
      tprops: [{ type: 'note', text: 'YOU OWE ME $5', hand: 'gran', scale: 1.15, dy: 3 }]
    };
    const cells = [
      { label: 'ecu', spec: Object.assign({}, base, { frame: 'ecu', on: 'lulu', tprops: [], caption: { text: 'WHAT', key: true } }) },
      { label: 'cu', spec: Object.assign({}, base, { frame: 'cu', on: 'gran', tprops: [{ type: 'note', text: 'YOU OWE ME $5', hand: 'gran', scale: 1.0, dx: 14, dy: 2 }], caption: { text: 'she grinned' } }) },
      { label: 'medium', spec: Object.assign({}, base, { frame: 'medium', caption: { text: 'five dollars' } }) },
      { label: 'wide', spec: Object.assign({}, base, { set: { name: 'street' }, frame: 'wide', caption: { text: 'outside' } }) },
      { label: 'ots', spec: Object.assign({}, base, { chars: [Object.assign({}, base.chars[0], { pose: 'stand', expr: 'neutral' }), base.chars[1]], frame: 'ots', on: 'gran', over: 'lulu', overSide: -1, caption: { text: 'pay up' } }) },
      { label: 'insert', spec: { set: { name: 'kitchen' }, frame: 'insert', chars: [], tprops: [{ type: 'note', text: 'YOU OWE ME $5', x: 0, y: -60, scale: 1 }], caption: { text: 'the note' } } }
    ];
    cells.forEach(c => { c.spec.vw = 1080; c.spec.vh = 1920; c.spec.ss = 2; });
    const url = await page.evaluate(o => window.Blocky.sheet(o), { title: 'blocky framings: one moment in every framing, with a caption', cols: 6, cw: 220, ch: 391, cells });
    save('blocky-framings.png', url);
    const info = await page.evaluate(() => window.Blocky.sheetInfo);
    info.forEach(i => console.log('  ', i.label, JSON.stringify(i.faces.map(f => [f.id, f.features]))));
    const bad = info.filter(i => i.problems.length);
    if (bad.length) throw new Error('layout test failed: ' + bad.map(i => i.label + ': ' + i.problems.join(', ')).join('; '));
  },
  async poses(page) {
    const poses = [['stand', {}], ['walk', { face: 35 }], ['sit', { face: 20 }], ['arms_up', { expr: 'laugh' }], ['point', { expr: 'determined', face: 10 }],
      ['hold2', { expr: 'happy', hold3d: { type: 'shoebox' } }], ['hands_face', { expr: 'shock' }], ['think', { expr: 'thinking' }], ['hands_hips', { expr: 'smug' }], ['wave', { expr: 'happy' }]];
    const cells = poses.map(([p, o]) => {
      const props3d = []; // a sitting figure gets its seat automatically
      const ch = Object.assign({ cast: 'nico', expr: 'neutral', pose: p, face: 0 }, o);
      return { label: p, spec: { vw: 270, vh: 400, set: { name: 'living_room' }, chars: [ch], props3d,
        cam: { ppu: 400 * 0.78 / 88, cx: 0, cy: -44, ax: 135, ay: 400 * 0.47 }, camLow: 1.0, ss: 2 } };
    });
    const url = await page.evaluate(o => window.Blocky.sheet(o), { title: 'blocky poses: one figure, every pose (joint rotations), full body', cols: 5, cw: 270, ch: 400, cells });
    save('blocky-poses.png', url);
  },
  async thumb(page) {
    const cells = [];
    ['nico', 'lulu'].forEach(id => EXPRS.forEach(e => {
      const h = id === 'nico' ? 88 : 74;
      cells.push({ label: e, spec: { vw: 106, vh: 150, set: { name: 'shop' }, chars: [{ cast: id, expr: e, pose: 'stand' }],
        cam: { ppu: 120 / h, cx: 0, cy: -h / 2, ax: 53, ay: 150 - 14 - 60 }, camLow: 1.2, ss: 3 } });
    }));
    const url = await page.evaluate(o => window.Blocky.sheet(o), { title: 'blocky thumb test: the whole figure 120 px tall in every expression (teen, then child)', cols: 12, cw: 106, ch: 150, cells });
    save('blocky-thumb.png', url);
  },
  async hair(page) {
    const styles = ['short', 'spiky', 'side_part', 'long', 'wavy', 'bob', 'bun', 'ponytail', 'pigtails', 'afro', 'curly', 'bald_ring'];
    const cols = ['#24222E', '#E2B04A', '#6A3F24', '#9C4A2F', '#6A3F24', '#1F1A22', '#D7D9DE', '#D9742B', '#1F1A22', '#1E1A1C', '#5A3A28', '#9EA3AD'];
    const tops = ['#3D7DD8', '#FF7A1A', '#2FA39A', '#8E5BB8', '#2FA39A', '#E8435A', '#8E5BB8', '#3FBF5B', '#E8435A', '#3FBF5B', '#F5B83D', '#D9C49A'];
    const cells = styles.map((s, i) => ({ label: s, spec: { vw: 160, vh: 170, set: { name: 'void' }, frame: 'cu', camAdj: { zoom: 1.25, ax: 0.5, ay: 0.55 }, camLow: 0.2, ss: 2,
      chars: [{ cast: { id: 'h' + i, age: 'adult', skin: ['#F1C7A3', '#DDA77B', '#9A6841', '#C68E5E'][i % 4], hair: { style: s, color: cols[i] }, outfit: { top: tops[i], bottom: '#3A3D5C', shoes: '#222' }, costume: 'tee' }, expr: 'happy', turn: 28, pose: 'stand' }] } }));
    const url = await page.evaluate(o => window.Blocky.sheet(o), { title: 'blocky hair: twelve block hair shapes', cols: 6, cw: 160, ch: 170, cells });
    save('blocky-hair.png', url);
  },
  async shots(page) {
    // framed tight: the speaker's head is 40 to 50% of the frame width, figures cut at the shins or behind a counter
    const shots = [
      ['blocky-shot-1.png', { set: { name: 'shop', sign: 'SHOES' }, on: 'nico',
        chars: [{ cast: 'nico', x: 240, expr: 'shock', pose: 'hands_face', face: -16, turn: -6 }],
        props3d: [{ type: 'plinth', id: 'plinth', x: 209, z: -12, h: 46, w: 30, d: 20 }, { type: 'sneaker', on: 'plinth', x: 211, z: -9, ry: 158, color: '#E8435A', accent: '#FFD23F', scale: 1.12 }],
        tprops: [{ type: 'label', text: '$2,400', x: 211, y: -80, scale: 0.6 }],
        caption: { text: 'two thousand', key: true, y: 0.63 },
        cam: { ppu: 15.5, cx: 230.5, cy: -74, ax: 540, ay: 700 }, camLow: 0.45 }],
      ['blocky-shot-2.png', { set: { name: 'shop', sign: 'SHOES' },
        chars: [{ cast: 'nico', x: 172, expr: 'shock', pose: 'stand', face: 26, turn: 10, look: [0.7, 0] },
          { cast: 'walt', x: 226, expr: 'bored', pose: 'hold2', face: -14, turn: -4, hold3d: { type: 'shoebox_open', color: '#C9C2B4', lid: '#8C8478', tag: '$3', tagX: -6 } }],
        props3d: [{ type: 'counter', x: 199, z: 60, w: 150, h: 30, d: 14, base: -40 }],
        caption: { text: 'paid three', y: 0.66 },
        cam: { ppu: 11, cx: 199, cy: -77, ax: 540, ay: 640 }, camLow: 0.45 }],
      ['blocky-shot-3.png', { set: { name: 'kitchen' }, frame: 'cu', on: 'mom',
        chars: [{ cast: 'mom', x: 0, expr: 'laugh', pose: 'hands_face', face: -14, turn: -6, tilt: -4 }],
        caption: { text: 'everybody loves' }, camLow: 0.3 }]
    ];
    for (const [name, spec] of shots) {
      const r = await page.evaluate(s => { const t0 = performance.now(); const cv = window.Blocky.shot(s); const t1 = performance.now(); const url = cv.toDataURL('image/png'); return { url, ms: t1 - t0, png: performance.now() - t1, faces: window.Blocky.last.faces, problems: window.Blocky.last.problems }; }, spec);
      if (r.problems.length) throw new Error(name + ' layout test failed: ' + r.problems.join(', '));
      save(name, r.url);
      console.log('   draw', r.ms.toFixed(0), 'ms, png', r.png.toFixed(0), 'ms, faces', JSON.stringify(r.faces));
    }
  },
  async debug(page) { // one spec at full size: BLOCKY_SPEC='{...}' BLOCKY_OUT=/path/to.png node render.js debug
    page.on('console', m => console.log('page:', m.text()));
    const r = await page.evaluate(s => { const cv = window.Blocky.shot(s); return { url: cv.toDataURL('image/png'), last: window.Blocky.last }; }, JSON.parse(process.env.BLOCKY_SPEC));
    fs.writeFileSync(process.env.BLOCKY_OUT, Buffer.from(r.url.slice(r.url.indexOf(',') + 1), 'base64'));
    console.log(JSON.stringify({ faces: r.last.faces, problems: r.last.problems }));
  },
  async time(page) {
    const spec = { set: { name: 'shop', sign: 'SHOES' }, frame: 'medium', chars: [{ cast: 'nico', x: -26, expr: 'shock', face: 28 }, { cast: 'walt', x: 24, expr: 'bored', pose: 'hold', face: -14 }], caption: { text: 'paid three' } };
    const r = await page.evaluate(s => {
      const out = [];
      for (let i = 0; i < 6; i++) { const t0 = performance.now(); const cv = window.Blocky.shot(s); const t1 = performance.now(); cv.toDataURL('image/jpeg', 0.92); out.push([t1 - t0, performance.now() - t1]); }
      return out;
    }, spec);
    console.log('1080x1920 still, two figures (draw ms, jpeg ms):', r.map(x => x.map(v => v.toFixed(0)).join('/')).join('  '));
  },
  async vs(page) {
    const a = 'data:image/png;base64,' + fs.readFileSync(path.join(OUT, 'framings.png')).toString('base64');
    const b = 'data:image/png;base64,' + fs.readFileSync(path.join(OUT, 'blocky-framings.png')).toString('base64');
    const url = await page.evaluate(async ([a, b]) => {
      const load = s => new Promise(r => { const i = new Image(); i.onload = () => r(i); i.src = s; });
      const A = await load(a), B2 = await load(b);
      const w = Math.max(A.width, B2.width), cv = document.createElement('canvas'); cv.width = w; cv.height = A.height + B2.height + 8;
      const g = cv.getContext('2d'); g.fillStyle = '#FFC83D'; g.fillRect(0, 0, w, cv.height);
      g.drawImage(A, 0, 0); g.drawImage(B2, 0, A.height + 8); return cv.toDataURL('image/png');
    }, [a, b]);
    save('blocky-vs-paper.png', url);
  }
};

// frames per second with N pages drawing in parallel (one Chromium, software WebGL)
async function timeParallel(browser, n, frames) {
  const pages = await Promise.all(Array.from({ length: n }, () => openPage(browser)));
  const spec = { set: { name: 'shop', sign: 'SHOES' }, frame: 'medium', chars: [{ cast: 'nico', x: -26, expr: 'shock', face: 28 }, { cast: 'walt', x: 24, expr: 'bored', pose: 'hold', face: -14 }], caption: { text: 'paid three' } };
  await Promise.all(pages.map(p => p.evaluate(s => window.Blocky.shot(s), spec)));
  const t0 = Date.now();
  await Promise.all(pages.map(p => p.evaluate(([s, k]) => { for (let i = 0; i < k; i++) window.Blocky.shot(s).toDataURL('image/jpeg', 0.92); }, [spec, frames])));
  const sec = (Date.now() - t0) / 1000;
  console.log(n + ' pages x ' + frames + ' frames: ' + sec.toFixed(1) + ' s, ' + (n * frames / sec).toFixed(2) + ' frames/s');
  await Promise.all(pages.map(p => p.close()));
}

(async () => {
  const want = process.argv.slice(2);
  const names = want.length ? want : ['characters', 'framings', 'poses', 'thumb', 'hair', 'shots', 'vs', 'time'];
  const browser = await chromium.launch();
  try {
    const page = await openPage(browser);
    for (const n of names) {
      if (n === 'parallel') { await timeParallel(browser, 1, 10); await timeParallel(browser, 4, 10); continue; }
      if (!JOBS[n]) throw new Error('unknown job ' + n);
      const t0 = Date.now(); await JOBS[n](page);
      if (page._errors.length) throw new Error(n + ': ' + page._errors.join('; '));
      console.log(n, ((Date.now() - t0) / 1000).toFixed(1) + ' s');
    }
  } finally { await browser.close(); }
})().catch(e => { console.error(e); process.exit(1); });
