// node render.js stills [t,t,...]  -> out/stills/NNN.jpg (half size; default: checkpoints through the reel)
// node render.js video [q=98]      -> out/frames/f00000.jpg ... (1080x1920, 30 fps)
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
(async () => {
  const [mode = 'stills', a] = process.argv.slice(2), out = path.join(__dirname, 'out'), video = mode === 'video';
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: video ? 1 : 0.5 });
  const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('requestfailed', r => errs.push('failed: ' + r.url().split('/').slice(-2).join('/')));
  await p.goto('file://' + path.join(__dirname, 'reel.html')); await p.evaluate(() => window.READY); await p.waitForTimeout(500);
  const info = await p.evaluate(() => ({ dur: window.DURATION, t0: window.T0 }));
  fs.mkdirSync(out, { recursive: true });
  if (!video) {
    const dir = path.join(out, 'stills'); fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
    const F = n => (n + 0.5) / 30;
    const ts = a ? a.split(',').map(Number) : [0, 3, 8, 14, 25, 31, 33, 35, 36, 38, 41, 50, 75, 95, 199, 205, 208, 210, 212, 215, 225, 245, 252, 254, 262, 290, 304, 306, 325, 360, 380, 393, 396, 415].map(F)
      .concat([0.02, 0.1, 0.2, 0.35, 0.6, 1.0, 1.6, 2.6, 3.9, 5.0, info.dur - info.t0 - 0.05].map(x => info.t0 + x));
    for (let i = 0; i < ts.length; i++) { await p.evaluate(t => window.seek(t), ts[i]); await p.screenshot({ path: path.join(dir, String(i).padStart(3, '0') + '.jpg'), type: 'jpeg', quality: 82 }); }
    console.log('stills', ts.length, errs.slice(0, 5));
  } else {
    const dir = path.join(out, 'frames'); fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
    const total = Math.round(info.dur * 30);
    for (let i = 0; i < total; i++) { await p.evaluate(t => window.seek(t), i / 30); await p.screenshot({ path: path.join(dir, 'f' + String(i).padStart(5, '0') + '.jpg'), type: 'jpeg', quality: +(a || 98) }); }
    console.log('frames', total, errs.slice(0, 5));
  }
  await b.close();
})();
