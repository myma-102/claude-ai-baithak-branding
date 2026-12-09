// Renders notalecture.html to frames, or to stills for checking.
// node render.js stills                 -> a few stills per clip into out/stills/ (quarter size)
// node render.js at 12.3 [name]         -> one full-size frame at that second into out/at-<name>.jpg
// node render.js video [fps] [scale] [jpeg quality] -> frames into out/frames/   (Full HD: video 30 1 95)
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
(async () => {
  const mode = process.argv[2] || 'stills';
  const fps = +(process.argv[3] || 30);
  const scale = +(process.argv[4] || 0.5);
  const quality = +(process.argv[5] || 85);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: mode === 'video' ? scale : mode === 'at' ? 0.5 : 0.25 });
  const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  p.on('requestfailed', r => errs.push('failed: ' + r.url()));
  await p.goto('file://' + path.join(__dirname, 'notalecture.html') + '?still=1');
  await p.evaluate(() => window.READY);
  await p.waitForTimeout(800);
  const dur = await p.evaluate(() => window.DURATION);
  const out = path.join(__dirname, 'out');
  if (mode === 'stills') {
    const dir = path.join(out, 'stills'); fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
    const times = await p.evaluate(() => CLIPS.map(c => [c.s, c.e]));
    let n = 0;
    for (const [s, e] of times) {
      const fr = e - s > 2 ? [0.03, 0.2, 0.45, 0.7, 0.97] : [0.08, 0.5, 0.95];
      for (const f of fr) {
        await p.evaluate(tt => window.seek(tt), s + (e - s) * f);
        await p.screenshot({ path: path.join(dir, String(n++).padStart(3, '0') + '.jpg'), type: 'jpeg', quality: 80 });
      }
    }
    console.log('stills', n, errs);
  } else if (mode === 'at') {
    fs.mkdirSync(out, { recursive: true });
    await p.evaluate(tt => window.seek(tt), +process.argv[3]);
    await p.screenshot({ path: path.join(out, 'at-' + (process.argv[4] || 'x') + '.jpg'), type: 'jpeg', quality: 88 });
    console.log('at', process.argv[3], errs);
  } else {
    const dir = path.join(out, 'frames'); fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
    const total = Math.round(dur * fps);
    for (let i = 0; i < total; i++) {
      await p.evaluate(tt => window.seek(tt), i / fps);
      await p.screenshot({ path: path.join(dir, 'f' + String(i).padStart(5, '0') + '.jpg'), type: 'jpeg', quality });
    }
    console.log('frames', total, errs);
  }
  await b.close();
})();
