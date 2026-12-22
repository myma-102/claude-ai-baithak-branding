// node render.js stills [t,t,...]  -> out/stills/NNN.jpg  (half size, skit shown underneath; default: a set of checkpoints)
// node render.js video            -> out/frames/f00000.png ... (1080x1920, 30 fps, transparent until the end card)
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
(async () => {
  const [mode = 'stills', a] = process.argv.slice(2), out = path.join(__dirname, 'out');
  const video = mode === 'video';
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: video ? 1 : 0.5 });
  const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('requestfailed', r => errs.push('failed: ' + r.url().split('/').slice(-2).join('/')));
  await p.goto('file://' + path.join(__dirname, 'reel.html') + (video ? '' : '?pv')); await p.evaluate(() => window.READY); await p.waitForTimeout(500);
  const info = await p.evaluate(() => ({ dur: window.DURATION, t0: window.T0 }));
  fs.mkdirSync(out, { recursive: true });
  if (!video) {
    const dir = path.join(out, 'stills'); fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
    const ts = a ? a.split(',').map(Number) : [0.6, 1.7, 2.1, 2.7, 3.3, 7.3, 8.0, 8.7, 9.6, 10.4, 11.1, 12.4, 13.2, 13.8, info.t0 - 0.05, info.t0 + 0.05, info.t0 + 0.2, info.t0 + 0.5, info.t0 + 1.0, info.t0 + 1.7, info.t0 + 2.3, info.t0 + 3.0, info.t0 + 3.8, info.t0 + 4.6, info.dur - 0.05];
    for (let i = 0; i < ts.length; i++) { await p.evaluate(t => window.seek(t), ts[i]); await p.screenshot({ path: path.join(dir, String(i).padStart(3, '0') + '.jpg'), type: 'jpeg', quality: 82 }); }
    console.log('stills', ts.length, errs.slice(0, 5));
  } else {
    const dir = path.join(out, 'frames'); fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
    const total = Math.round(info.dur * 30);
    for (let i = 0; i < total; i++) { await p.evaluate(t => window.seek(t), i / 30); await p.screenshot({ path: path.join(dir, 'f' + String(i).padStart(5, '0') + '.png'), omitBackground: true }); }
    console.log('frames', total, errs.slice(0, 5));
  }
  await b.close();
})();
