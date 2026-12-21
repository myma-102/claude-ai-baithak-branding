// node render.js stills        -> out/stills/NNN.jpg (quarter size, a few per shot)
// node render.js video [q=97]  -> out/frames/f00000.jpg ... (1080x1920, 30 fps);  `video png` writes lossless PNG frames
// node render.js at 12.5 0.9   -> out/at-12.50.jpg (one frame at the given second, optional scale)
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
(async () => {
  const [mode = 'stills', a = '97', sc = '1'] = process.argv.slice(2), out = path.join(__dirname, 'out');
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: mode === 'video' ? 1 : mode === 'at' ? +sc : 0.25 });
  const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('requestfailed', r => errs.push('failed: ' + r.url().split('/').slice(-2).join('/')));
  await p.goto('file://' + path.join(__dirname, 'reel.html')); await p.evaluate(() => window.READY); await p.waitForTimeout(600);
  const info = await p.evaluate(() => ({ dur: window.DURATION, shots: window.SHOTS }));
  fs.mkdirSync(out, { recursive: true });
  if (mode === 'at') { await p.evaluate(t => window.seek(t), +a); await p.screenshot({ path: path.join(out, 'at-' + (+a).toFixed(2) + '.jpg'), type: 'jpeg', quality: 92 }); }
  else if (mode === 'stills') {
    const dir = path.join(out, 'stills'); fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
    const ts = []; for (const s of info.shots) for (const f of (s.t1 - s.t0 > 1.5 ? [0.1, 0.5, 0.9] : [0.12, 0.8])) ts.push(s.t0 + (s.t1 - s.t0) * f);
    ts.push(41.2, 41.7, 42.3, 43.5);
    for (let i = 0; i < ts.length; i++) { await p.evaluate(t => window.seek(t), ts[i]); await p.screenshot({ path: path.join(dir, String(i).padStart(3, '0') + '.jpg'), type: 'jpeg', quality: 80 }); }
    fs.writeFileSync(path.join(out, 'stills.json'), JSON.stringify(ts)); console.log('stills', ts.length, errs.slice(0, 5));
  } else {
    const dir = path.join(out, 'frames'); fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
    const total = Math.round(info.dur * 30);
    const png = a === 'png';       // lossless frames for the master; a number gives JPEG at that quality
    for (let i = 0; i < total; i++) { await p.evaluate(t => window.seek(t), i / 30); await p.screenshot(png ? { path: path.join(dir, 'f' + String(i).padStart(5, '0') + '.png'), type: 'png' } : { path: path.join(dir, 'f' + String(i).padStart(5, '0') + '.jpg'), type: 'jpeg', quality: +a }); }
    console.log('frames', total, errs.slice(0, 5));
  }
  await b.close();
})();
