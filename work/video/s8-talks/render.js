// Renders one talking reel.
//   node render.js <id> stills          -> out/<id>/stills/*.jpg (quarter size) and out/<id>.sfx.json
//   node render.js <id> video [quality] -> out/<id>/frames/f00000.jpg ... (1080x1920, 30 fps)
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
(async () => {
  const [id, mode = 'stills', q = '97'] = process.argv.slice(2);
  const out = path.join(__dirname, 'out', id);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: mode === 'video' ? 1 : 0.25 });
  const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  p.on('requestfailed', r => errs.push('failed: ' + r.url().split('/').slice(-3).join('/')));
  await p.goto('file://' + path.join(__dirname, 'talk.html') + '?still=1&id=' + id);
  await p.evaluate(() => window.READY);
  await p.waitForTimeout(500);
  const info = await p.evaluate(() => ({ dur: window.DURATION, body: window.BODY, sfx: window.SFX, clips: window.CLIPS }));
  fs.mkdirSync(out, { recursive: true });
  fs.writeFileSync(path.join(__dirname, 'out', id + '.sfx.json'), JSON.stringify({ duration: info.dur, body: info.body, sfx: info.sfx }));
  if (mode === 'stills') {
    const dir = path.join(out, 'stills'); fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
    let n = 0;
    for (const c of info.clips) { await p.evaluate(t => window.seek(t), c.s + (c.e - c.s) * 0.6); await p.screenshot({ path: path.join(dir, String(n++).padStart(3, '0') + '.jpg'), type: 'jpeg', quality: 80 }); }
    console.log(id, 'stills', n, info.dur.toFixed(2) + 's', errs.slice(0, 5));
  } else {
    const dir = path.join(out, 'frames'); fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
    const total = Math.round(info.dur * 30);
    for (let i = 0; i < total; i++) { await p.evaluate(t => window.seek(t), i / 30); await p.screenshot({ path: path.join(dir, 'f' + String(i).padStart(5, '0') + '.jpg'), type: 'jpeg', quality: +q }); }
    console.log(id, 'frames', total, errs.slice(0, 5));
  }
  await b.close();
})();
