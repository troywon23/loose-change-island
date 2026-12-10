#!/usr/bin/env node
// render.js - the Node driver of the renderer (STUDIO_SPEC.md 6.5). Owner: render track, core.
//
//   node studio/render/render.js --plan build/<id>/plan.json --out build/<id>/video.mp4
//                                [--workers 4] [--scale 0.5] [--step 2] [--frames A-B] [--force] [--preset medium]
//   node studio/render/render.js --plan PLAN --stills DIR [--at 0.6] [--scale 1]   one JPEG per shot: DIR/shot-001.jpg
//   node studio/render/render.js --plan PLAN --stills DIR --times 12.5,13           DIR/t-012.500.jpg
//   node studio/render/render.js --gallery DIR                                     style sheets (characters, framings ...)
//   node studio/render/render.js --registry                                         JSON of every registered name
//   node studio/render/render.js --check-determinism --plan PLAN                    30 frames twice, shuffled, compared
//
// Reads plan.json and words.json beside it (same timeline_id). Renders in chunks of 150 frames from a queue shared by
// the workers (one Chromium page each); each chunk is piped as JPEG (canvas.toDataURL 0.92) into its own x264 and
// becomes <outdir>/chunks/c0000.mp4 with a stamp; matching stamps are not rendered again; chunks are joined with
// stream copy. Writes the video (no audio) and <outdir>/render_report.json. Run from products/story-clips/.
'use strict';
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const { spawn } = require('child_process');
const { chromium } = require('playwright');

const RENDER = __dirname;
const ROOT = path.resolve(RENDER, '..', '..');
const CHUNK = 150;
const VOCAB = JSON.parse(fs.readFileSync(path.join(ROOT, 'studio', 'vocab.json'), 'utf8'));
const CORE = ['stage.js', 'characters.js', 'camera.js', 'captions.js', 'overlays.js', 'sets.js', 'props.js'];

function die(msg, code) { console.error('render.js: ' + msg); process.exit(code === undefined ? 1 : code); }
function parseArgs(argv) {
  const a = { workers: 4, scale: 1, step: 1, at: 0.6, force: false, preset: null };
  for (let i = 0; i < argv.length; i++) {
    const k = argv[i], v = () => { if (i + 1 >= argv.length) die('missing value for ' + k, 2); return argv[++i]; };
    switch (k) {
      case '--plan': a.plan = v(); break; case '--out': a.out = v(); break;
      case '--workers': a.workers = parseInt(v(), 10); break; case '--scale': a.scale = parseFloat(v()); break;
      case '--step': a.step = parseInt(v(), 10); break; case '--frames': a.frames = v(); break;
      case '--force': a.force = true; break; case '--stills': a.stills = v(); break;
      case '--at': a.at = parseFloat(v()); break; case '--times': a.times = v(); break;
      case '--gallery': a.gallery = v(); break; case '--registry': a.registry = true; break;
      case '--check-determinism': a.determinism = true; break; case '--preset': a.preset = v(); break;
      case '-h': case '--help': console.log(fs.readFileSync(__filename, 'utf8').split('\n').slice(1, 16).join('\n')); process.exit(0);
      default: die('unknown option ' + k, 2);
    }
  }
  if (!(a.workers >= 1 && a.workers <= 16)) die('--workers must be 1..16', 2);
  if (!(a.scale > 0.1 && a.scale <= 1)) die('--scale must be in (0.1, 1]', 2);
  if (!(a.step >= 1 && a.step <= 4)) die('--step must be 1..4', 2);
  return a;
}

function scriptFiles(plan) {
  const files = CORE.map(f => path.join(RENDER, f));
  const pdir = path.join(RENDER, 'packs');
  if (fs.existsSync(pdir)) fs.readdirSync(pdir).filter(f => f.endsWith('.js')).sort().forEach(f => files.push(path.join(pdir, f)));
  if (plan && plan.file) {
    const ep = path.resolve(ROOT, plan.file);
    const assets = ep.replace(/\.json$/, '') + '.assets.js';
    if (fs.existsSync(assets)) files.push(assets);
  }
  return files;
}

function loadPlan(p) {
  if (!p) die('--plan is required', 2);
  if (!fs.existsSync(p)) die(p + ': no such file');
  let plan; try { plan = JSON.parse(fs.readFileSync(p, 'utf8')); } catch (e) { die(p + ': not valid JSON: ' + e.message); }
  const wp = path.join(path.dirname(p), 'words.json');
  let words = { words: [] };
  if (fs.existsSync(wp)) {
    words = JSON.parse(fs.readFileSync(wp, 'utf8'));
    if (words.timeline_id && plan.timeline_id && words.timeline_id !== plan.timeline_id)
      die(wp + ': timeline_id ' + words.timeline_id + ' does not match the plan (' + plan.timeline_id + '). Re-run the planner.');
  } else if ((plan.captions || []).length) die(wp + ': missing (the plan has captions, so its words.json must sit beside it)');
  return { plan, words, wordsPath: wp };
}

async function openPage(browser, plan, words, scale) {
  const page = await browser.newPage({ viewport: { width: 320, height: 320 } });
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  await page.goto('file://' + path.join(RENDER, 'stage.html'));
  await page.evaluate(v => { window.STUDIO_VOCAB = v; }, VOCAB);
  for (const f of scriptFiles(plan)) {
    const rel = path.relative(ROOT, f);
    await page.evaluate(n => { if (window.Studio) window.Studio._file = n; }, rel);
    await page.addScriptTag({ path: f });
    if (errors.length) throw new Error(rel + ': ' + errors.join('; '));
  }
  const font = await page.evaluate(async () => {
    await document.fonts.ready;
    const c = document.createElement('canvas').getContext('2d');
    const m = f => { c.font = f; return c.measureText('Wqgy Made 123 NOTHING').width; };
    const black = m('900 100px "Inter Display", monospace'), mono = m('100px monospace'), reg = m('400 100px "Inter Display", monospace');
    const inter = m('600 100px "Inter", monospace');
    return { ok: black !== mono && black !== reg && inter !== mono, black, mono, reg };
  });
  if (!font.ok) throw new Error('the font Inter Display at weight 900 is not available in Chromium (measured ' + JSON.stringify(font) + '). Install fonts-inter; a fallback font would change every caption.');
  if (plan) await page.evaluate(([p, w, s]) => window.Studio.init(p, w, { scale: s }), [plan, words, scale]);
  if (errors.length) throw new Error(errors.join('; '));
  page._errors = errors;
  return page;
}

function hashFiles(files) {
  const h = crypto.createHash('sha1');
  files.forEach(f => h.update(f).update(fs.readFileSync(f)));
  h.update(fs.readFileSync(__filename)); h.update(fs.readFileSync(path.join(RENDER, 'stage.html')));
  return h.digest('hex');
}

function ffmpegChunk(file, scale, preset) {
  const args = ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-',
    '-vf', 'scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p',
    '-c:v', 'libx264', '-profile:v', 'high', '-preset', preset, '-crf', '20', '-g', '60', '-keyint_min', '60',
    '-sc_threshold', '0', '-flags', '+cgop', '-r', '30', '-pix_fmt', 'yuv420p',
    '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv',
    '-an', '-threads', '1', file];
  const p = spawn('ffmpeg', args, { stdio: ['pipe', 'inherit', 'inherit'] });
  p.done = new Promise((res, rej) => p.on('close', code => code === 0 ? res() : rej(new Error('ffmpeg failed on ' + file + ' (exit ' + code + ')'))));
  return p;
}
function write(stream, buf) { return new Promise(res => { if (stream.write(buf)) res(); else stream.once('drain', res); }); }

async function renderVideo(a) {
  const t0 = process.hrtime.bigint();
  const { plan, words, wordsPath } = loadPlan(a.plan);
  if (!a.out) die('--out is required', 2);
  const outDir = path.dirname(path.resolve(a.out));
  fs.mkdirSync(outDir, { recursive: true });
  let A = 0, B = plan.frames;
  if (a.frames) {
    const m = /^(\d+)-(\d+)$/.exec(a.frames); if (!m) die('--frames must be A-B (B exclusive)', 2);
    A = Math.max(0, +m[1]); B = Math.min(plan.frames, +m[2]); if (B <= A) die('--frames range is empty', 2);
  }
  const preset = a.preset || (a.scale < 1 ? 'veryfast' : 'medium');
  const tag = (a.scale === 1 && a.step === 1) ? '' : '-s' + a.scale + 'x' + a.step;
  const chunkDir = path.join(outDir, 'chunks' + tag);
  fs.mkdirSync(chunkDir, { recursive: true });
  const files = scriptFiles(plan);
  const srcHash = hashFiles(files);
  const planText = fs.readFileSync(a.plan, 'utf8'), wordsText = fs.existsSync(wordsPath) ? fs.readFileSync(wordsPath, 'utf8') : '';
  const jobs = [];
  for (let c0 = Math.floor(A / CHUNK) * CHUNK; c0 < B; c0 += CHUNK) {
    const s = Math.max(A, c0), e = Math.min(B, c0 + CHUNK, plan.frames), idx = c0 / CHUNK;
    const name = 'c' + String(idx).padStart(4, '0') + ((s === c0 && (e === c0 + CHUNK || e === plan.frames)) ? '' : '_' + s + '-' + e) + '.mp4';
    const stamp = crypto.createHash('sha1').update(srcHash).update(planText).update(wordsText).update([a.scale, a.step, s, e, preset].join('|')).digest('hex');
    const file = path.join(chunkDir, name);
    const fresh = !a.force && fs.existsSync(file) && fs.existsSync(file + '.stamp') && fs.readFileSync(file + '.stamp', 'utf8') === stamp;
    jobs.push({ s, e, file, stamp, fresh });
  }
  const todo = jobs.filter(j => !j.fresh);
  console.log(`render: ${plan.id} frames ${A}-${B} of ${plan.frames}, ${jobs.length} chunks (${jobs.length - todo.length} cached), ${a.workers} workers, scale ${a.scale}, step ${a.step}, preset ${preset}`);
  const browser = await chromium.launch();
  let drawn = 0, drawMs = 0;
  try {
    const nw = Math.max(1, Math.min(a.workers, todo.length));
    const pages = await Promise.all(Array.from({ length: nw }, () => openPage(browser, plan, words, a.scale)));
    let next = 0;
    await Promise.all(pages.map(async page => {
      while (next < todo.length) {
        const j = todo[next++];
        const enc = ffmpegChunk(j.file + '.part.mp4', a.scale, preset);
        const BATCH = 6;
        for (let f = j.s; f < j.e; f += BATCH) {
          const list = [];
          for (let g = f; g < Math.min(j.e, f + BATCH); g++) list.push(g);
          const uniq = [...new Set(list.map(g => g - (g % a.step)))];
          const t1 = Date.now();
          const urls = await page.evaluate(l => window.Studio.frames(l, 0.92), uniq);
          drawMs += Date.now() - t1; drawn += uniq.length;
          const map = {}; uniq.forEach((g, i) => { map[g] = Buffer.from(urls[i].slice(urls[i].indexOf(',') + 1), 'base64'); });
          for (const g of list) await write(enc.stdin, map[g - (g % a.step)]);
        }
        enc.stdin.end(); await enc.done;
        fs.renameSync(j.file + '.part.mp4', j.file); fs.writeFileSync(j.file + '.stamp', j.stamp);
        process.stdout.write(`  chunk ${path.basename(j.file)} done (${next}/${todo.length})\n`);
        if (page._errors.length) throw new Error('page error: ' + page._errors.join('; '));
      }
    }));
    // join
    const list = path.join(chunkDir, 'concat.txt');
    fs.writeFileSync(list, jobs.map(j => "file '" + j.file.replace(/'/g, "'\\''") + "'").join('\n') + '\n');
    await new Promise((res, rej) => {
      const p = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', list, '-c', 'copy', '-movflags', '+faststart', path.resolve(a.out)], { stdio: 'inherit' });
      p.on('close', c => c === 0 ? res() : rej(new Error('ffmpeg concat failed')));
    });
    // the render report
    const page = pages[0];
    const report = await makeReport(page, plan, A, B, a);
    const secs = Number(process.hrtime.bigint() - t0) / 1e9;
    report.seconds = +secs.toFixed(1); report.frames_drawn = drawn;
    report.ms_per_frame_per_worker = drawn ? +(drawMs / drawn).toFixed(1) : null;
    report.fps_overall = drawn ? +((B - A) / secs).toFixed(1) : null;
    fs.writeFileSync(path.join(outDir, 'render_report.json'), JSON.stringify(report, null, 1));
    console.log(`render: ${a.out}: ${B - A} frames (${drawn} drawn) in ${secs.toFixed(1)} s, ${(B - A) / secs >= 0 ? ((B - A) / secs).toFixed(1) : '?'} frames/s, ${report.ms_per_frame_per_worker} ms per drawn frame per worker, ${report.warnings.length} warnings`);
  } finally { await browser.close(); }
}

async function makeReport(page, plan, A, B, a) {
  const shots = [], warnings = [];
  const F = VOCAB.framing, SAFE = VOCAB.safe, W = 1080, H = 1920;
  for (const sh of plan.shots) {
    if (sh.f1 <= A || sh.f0 >= B) continue;
    const f = Math.min(sh.f1 - 1, sh.f0 + Math.floor(0.6 * (sh.f1 - sh.f0)));
    const r = await page.evaluate(ff => window.Studio.reportFrame(ff), f);
    const w = [];
    const fr = F[r.framing];
    const on = sh.cam.on && sh.cam.on !== 'all' ? sh.cam.on : null;
    const face = on ? r.faces.find(x => x.id === on) : r.faces[0];
    if (fr && fr.head_max > 0 && face && (r.framing !== 'medium' && r.framing !== 'wide' || on))
      if (face.head_share < fr.head_min - 0.005 || face.head_share > fr.head_max + 0.005) w.push(`head share ${face.head_share} outside ${fr.head_min}..${fr.head_max} for ${r.framing}`);
    if (['ecu', 'cu', 'ots', 'medium'].includes(r.framing)) r.faces.forEach(fc => {
      const [x, y, ww, hh] = fc.features;
      if (x < SAFE.face_box[0] * W || x + ww > SAFE.face_box[2] * W || y < SAFE.face_box[1] * H || y + hh > SAFE.face_box[3] * H) w.push(`face ${fc.id} features ${JSON.stringify(fc.features)} outside the safe area`);
    });
    r.captions.forEach(c => {
      if (c.font_px < 72) w.push(`caption "${c.text}" at ${c.font_px} px`);
      r.faces.forEach(fc => { const b = fc.features, k = c.box; if (k[0] < b[0] + b[2] && b[0] < k[0] + k[2] && k[1] < b[1] + b[3] && b[1] < k[1] + k[3]) w.push(`caption "${c.text}" touches the face of ${fc.id}`); });
    });
    r.texts.forEach(t => { if (t.font_px < 48 && t.text.trim()) w.push(`text "${t.text.replace(/\n/g, ' ')}" (${t.what}) at ${t.font_px} px, under 48`); });
    r.warnings = w; w.forEach(x => warnings.push(`shot ${sh.n}: ${x}`));
    shots.push(r);
  }
  return { plan: path.relative(ROOT, path.resolve(a.plan)), timeline_id: plan.timeline_id, frames: plan.frames, range: [A, B], scale: a.scale, step: a.step, shots, warnings };
}

async function renderStills(a) {
  const t0 = Date.now();
  const { plan, words } = loadPlan(a.plan);
  fs.mkdirSync(a.stills, { recursive: true });
  let items;
  if (a.times) items = a.times.split(',').map(s => parseFloat(s)).map(t => ({ f: Math.min(plan.frames - 1, Math.max(0, Math.round(t * 30))), name: 't-' + t.toFixed(3).padStart(7, '0') + '.jpg' }));
  else items = plan.shots.map(sh => ({ f: Math.min(sh.f1 - 1, sh.f0 + Math.floor(a.at * (sh.f1 - sh.f0))), name: 'shot-' + String(sh.n).padStart(3, '0') + '.jpg' }));
  const browser = await chromium.launch();
  try {
    const nw = Math.max(1, Math.min(a.workers, Math.ceil(items.length / 6)));
    const pages = await Promise.all(Array.from({ length: nw }, () => openPage(browser, plan, words, a.scale)));
    let next = 0;
    await Promise.all(pages.map(async page => {
      while (next < items.length) {
        const it = items[next++];
        const url = await page.evaluate(f => window.Studio.frame(f, 0.92), it.f);
        fs.writeFileSync(path.join(a.stills, it.name), Buffer.from(url.slice(url.indexOf(',') + 1), 'base64'));
      }
    }));
  } finally { await browser.close(); }
  const s = (Date.now() - t0) / 1000;
  console.log(`render: ${items.length} stills in ${a.stills} in ${s.toFixed(1)} s (${(s / items.length).toFixed(2)} s each, browser start included)`);
}

async function checkDeterminism(a) {
  const { plan, words } = loadPlan(a.plan);
  const r = (() => { let x = 12345; return () => (x = (x * 1103515245 + 12345) % 2147483648) / 2147483648; })();
  const frames = Array.from({ length: 30 }, (_, i) => Math.floor(i * (plan.frames - 1) / 29));
  const shuffled = frames.slice().sort(() => r() - 0.5);
  const browser = await chromium.launch();
  try {
    const p1 = await openPage(browser, plan, words, a.scale), p2 = await openPage(browser, plan, words, a.scale);
    const h = async (p, list) => { const out = {}; for (const f of list) { const u = await p.evaluate(ff => window.Studio.frame(ff, 0.92), f); out[f] = crypto.createHash('sha1').update(u).digest('hex'); } return out; };
    const A = await h(p1, frames), B = await h(p2, shuffled), C = await h(p1, shuffled.slice().reverse());
    const bad = frames.filter(f => A[f] !== B[f] || A[f] !== C[f]);
    console.log(bad.length ? `render: NOT deterministic on frames ${bad.join(', ')}` : `render: deterministic: 30 frames drawn three times in different orders on two pages, identical bytes`);
    process.exitCode = bad.length ? 1 : 0;
  } finally { await browser.close(); }
}

async function registry() {
  const browser = await chromium.launch();
  try {
    const page = await openPage(browser, null, null, 1);
    const reg = await page.evaluate(() => { const S = window.Studio, o = {}; Object.keys(S.registry).forEach(k => { o[k] = Object.keys(S.registry[k]).filter(n => n[0] !== '_').sort(); }); o.expr = Object.keys(S.EXPR).sort(); return o; });
    console.log(JSON.stringify(reg, null, 1));
  } finally { await browser.close(); }
}

async function main() {
  const a = parseArgs(process.argv.slice(2));
  if (a.registry) return registry();
  if (a.gallery) return require('./gallery.js').gallery(a, { openPage, chromium, VOCAB, ROOT });
  if (a.determinism) return checkDeterminism(a);
  if (a.stills) return renderStills(a);
  if (a.plan) return renderVideo(a);
  die('nothing to do: give --plan with --out or --stills, or --gallery, --registry, --check-determinism', 2);
}
main().catch(e => die(e.stack || e.message));
