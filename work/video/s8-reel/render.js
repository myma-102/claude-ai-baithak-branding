// Renders reel.html to frames, or to a contact sheet of stills.
// node render.js stills            -> one still per shot into out/stills/
// node render.js video [fps] [scale] [jpeg quality] -> frames into out/frames/ (default 20 fps at half size, 540x960)
// Full HD: node render.js video 30 1 96
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
(async () => {
  const mode = process.argv[2] || 'stills';
  const fps = +(process.argv[3] || 20);
  const scale = +(process.argv[4] || 0.5);
  const quality = +(process.argv[5] || 82);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: mode === 'video' ? scale : 0.25 });
  const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  await p.goto('file://' + path.join(__dirname, 'reel.html') + '?still=1');
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(1200);
  const dur = await p.evaluate(() => window.DURATION);
  if (mode === 'stills') {
    const dir = path.join(__dirname, 'out', 'stills'); fs.mkdirSync(dir, { recursive: true });
    const times = await p.evaluate(() => SHOTS.map(s => [s.s, s.e]));
    let n = 0;
    for (const [s, e] of times) {
      for (const f of [0.35, 0.92]) {
        const t = s + (e - s) * f;
        await p.evaluate(tt => window.seek(tt), t);
        await p.screenshot({ path: path.join(dir, String(n++).padStart(3, '0') + '.jpg'), type: 'jpeg', quality: 80 });
      }
    }
    console.log('stills', n, errs);
  } else {
    const dir = path.join(__dirname, 'out', 'frames'); fs.mkdirSync(dir, { recursive: true });
    const total = Math.round(dur * fps);
    for (let i = 0; i < total; i++) {
      await p.evaluate(tt => window.seek(tt), i / fps);
      await p.screenshot({ path: path.join(dir, 'f' + String(i).padStart(5, '0') + '.jpg'), type: 'jpeg', quality });
    }
    console.log('frames', total, errs);
  }
  await b.close();
})();
