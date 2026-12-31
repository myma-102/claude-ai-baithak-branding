// node render.js stills [frame,frame,...]  -> out/stills/NNN.jpg (half size; default: the frames around every cut and through the type scenes)
// node render.js video [q=98]              -> out/frames/f00000.jpg ... (1080x1920, 30 fps)
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
(async () => {
  const [mode = 'stills', a] = process.argv.slice(2), out = path.join(__dirname, 'out'), video = mode === 'video';
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: video ? 1 : 0.5 });
  const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('requestfailed', r => errs.push('failed: ' + r.url().split('/').slice(-2).join('/')));
  await p.goto('file://' + path.join(__dirname, 'reel.html')); await p.evaluate(() => window.READY); await p.waitForTimeout(600);
  const info = await p.evaluate(() => ({ dur: window.DURATION, cuts: window.CUTS }));
  const total = Math.round(info.dur * 30);
  fs.mkdirSync(out, { recursive: true });
  if (!video) {
    const dir = path.join(out, 'stills'); fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
    let fr = a ? a.split(',').map(Number) : [];
    if (!a) { for (const c of info.cuts) fr.push(c - 2, c + 1, c + 4, c + 20); const e = info.cuts[info.cuts.length - 1] + 60; fr = [4, 14, 22, 40, 70, 100, 108, 112, 117].concat(fr); for (let n = e - 60; n < total; n += 12) fr.push(n); fr.push(total - 1); }
    fr = fr.filter(n => n >= 0 && n < total);
    for (let i = 0; i < fr.length; i++) { await p.evaluate(t => window.seek(t), (fr[i] + 0.5) / 30); await p.screenshot({ path: path.join(dir, String(i).padStart(3, '0') + '_f' + fr[i] + '.jpg'), type: 'jpeg', quality: 80 }); }
    console.log('stills', fr.length, errs.slice(0, 5));
  } else {
    const dir = path.join(out, 'frames'); fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
    for (let i = 0; i < total; i++) { await p.evaluate(t => window.seek(t), i / 30); await p.screenshot({ path: path.join(dir, 'f' + String(i).padStart(5, '0') + '.jpg'), type: 'jpeg', quality: +(a || 98) }); }
    console.log('frames', total, errs.slice(0, 5));
  }
  await b.close();
})();
