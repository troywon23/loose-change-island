// node render.js timeline.json soundtrack.wav out.mp4 : steps the island page frame by frame into ffmpeg.
// island/js/world.js is never edited. It is read, a few hooks are added IN MEMORY (see PATCHES), and the result is injected.
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path'), fs = require('fs');

const DPR = +process.env.DPR || 1.5, MAPH = +process.env.MAPH || 1300;   // world canvas: 1620 x MAPH css px, DPR backing pixels per css px
const PATCHES = [   // [exact text in world.js, replacement]: expose internals, allow hidden residents, depth-sorted extras, freeze
  ['window.World = {\n    STAFF: STAFF,',
   'window.World = {\n    _x: { drawChar: drawChar, chars: chars, P: P, cam: cam, lights: lights, shade: shade, groundZ: groundZ, tileLevel: tileLevel, charK: charK,\n          setNight: function (v) { night = !!v; }, hooks: {} },\n    STAFF: STAFF,'],
  ["IDS.forEach(function (id) { var ch = chars[id]; ents.push({ k: id === 'owner' ? 99.5 : ch.x + ch.y + 0.02, c: ch }); });",
   "IDS.forEach(function (id) { var ch = chars[id]; if (ch.hidden) return; ents.push({ k: id === 'owner' ? 99.5 : ch.x + ch.y + 0.02, c: ch }); });"],
];

(async () => {
  const [tlPath, wav, out] = process.argv.slice(2);
  const tl = JSON.parse(fs.readFileSync(tlPath));
  let world = fs.readFileSync(path.join(__dirname, '../../island/js/world.js'), 'utf8');
  for (const [a, b] of PATCHES) {
    if (world.split(a).length !== 2) throw new Error('world.js changed: cannot apply hook: ' + a.slice(0, 60));
    world = world.replace(a, () => b);
  }
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  await page.addInitScript((d) => { Object.defineProperty(window, 'devicePixelRatio', { get: () => d }); }, DPR);   // crisper island art when zoomed
  page.on('pageerror', e => { console.error('PAGE ERROR', e.message); });
  page.on('console', m => { if (m.type() === 'error') console.error('PAGE CONSOLE', m.text()); });
  await page.goto('file://' + path.join(__dirname, 'render.html'));
  await page.addStyleTag({ content: '#map{height:' + MAPH + 'px !important}' });
  await page.evaluate(() => document.fonts.ready);
  await page.addScriptTag({ content: world });
  await page.addScriptTag({ path: path.join(__dirname, 'fx.js') });
  await page.evaluate((t) => window.startClip(t), tl);
  const n = Math.min(+process.env.MAX_FRAMES || 1e9, Math.ceil(tl.total * tl.fps));
  const frameDir = process.env.FRAMES_DIR, every = parseInt(process.env.FRAMES_EVERY || '30');
  const only = process.env.ONLY_FRAMES ? process.env.ONLY_FRAMES.split(',').map(Number) : null;   // quick look: render only these times (s)
  const ff = only ? null : spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(tl.fps), '-i', '-', '-i', wav,
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '24', '-maxrate', '1400k', '-bufsize', '2800k', '-pix_fmt', 'yuv420p', '-profile:v', 'high',
    '-c:a', 'aac', '-b:a', '128k', '-ar', '44100', '-ac', '2', '-t', String(n / tl.fps), '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const closed = ff ? new Promise(r => ff.on('close', r)) : null;
  const want = only ? new Set(only.map(s => Math.round(s * tl.fps))) : null;
  for (let f = 0; f < n; f++) {
    await page.evaluate((t) => window.renderFrame(t), f / tl.fps);
    if (want && !want.has(f)) continue;
    const buf = await page.screenshot({ type: 'jpeg', quality: 93 });
    if (frameDir && (want || f % every === 0)) fs.writeFileSync(path.join(frameDir, 'f' + String(f).padStart(5, '0') + '.jpg'), buf);
    if (ff && !ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (f % 150 === 0) console.log('frame', f, '/', n);
  }
  if (ff) { ff.stdin.end(); await closed; }
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
