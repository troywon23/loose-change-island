// node render.js timeline.json narration.wav out.mp4 : steps the island page frame by frame into ffmpeg.
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path'), fs = require('fs');
(async () => {
  const [tlPath, wav, out] = process.argv.slice(2);
  const tl = JSON.parse(fs.readFileSync(tlPath));
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  await page.goto('file://' + path.join(__dirname, 'render.html'));
  await page.evaluate(() => document.fonts.ready);
  await page.evaluate((t) => window.startClip(t), tl);
  const n = Math.ceil(tl.total * tl.fps);
  const frameDir = process.env.FRAMES_DIR;
  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(tl.fps), '-i', '-', '-i', wav,
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '25', '-maxrate', '1000k', '-bufsize', '2000k', '-pix_fmt', 'yuv420p', '-profile:v', 'high',
    '-c:a', 'aac', '-b:a', '96k', '-ar', '44100', '-ac', '1', '-af', 'apad', '-t', String(n / tl.fps), '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const closed = new Promise(r => ff.on('close', r));
  for (let f = 0; f < n; f++) {
    await page.evaluate((t) => window.renderFrame(t), f / tl.fps);
    const buf = await page.screenshot({ type: 'jpeg', quality: 93 });
    if (frameDir && f % 30 === 0) fs.writeFileSync(path.join(frameDir, 'f' + String(f).padStart(5, '0') + '.jpg'), buf);
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (f % 150 === 0) console.log('frame', f, '/', n);
  }
  ff.stdin.end(); await closed; await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
