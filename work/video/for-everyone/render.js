// Renders one of the three 'AI Baithak is for everyone' reels.
//   node render.js <reel 1|2|3> stills          -> out/t<T>/stills/*.jpg (quarter size) and out/t<T>.sfx.json
//   node render.js <reel 1|2|3> video [quality] -> out/t<T>/frames/f00000.jpg ... (1080x1920, 30 fps)
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
(async () => {
  const [tp, mode = 'stills', q = '93'] = process.argv.slice(2);
  const tag = 't' + tp, out = path.join(__dirname, 'out', tag);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: mode === 'video' ? 1 : 0.25 });
  const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  p.on('requestfailed', r => errs.push('failed: ' + r.url().split('/').slice(-3).join('/')));
  await p.goto('file://' + path.join(__dirname, 'reel.html') + '?still=1&t=' + tp);
  await p.evaluate(() => window.READY);
  await p.waitForTimeout(700);
  const info = await p.evaluate(() => ({ dur: window.DURATION, sfx: window.SFX, bpm: window.BPM, beats: window.BEATS, endBeat: window.ENDBEAT, clips: window.CLIPS }));
  fs.mkdirSync(out, { recursive: true });
  fs.writeFileSync(path.join(__dirname, 'out', tag + '.sfx.json'), JSON.stringify({ duration: info.dur, bpm: info.bpm, beats: info.beats, endBeat: info.endBeat, sfx: info.sfx }));
  if (mode === 'stills') {
    const dir = path.join(out, 'stills'); fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
    let n = 0;
    for (const c of info.clips) for (const f of (c.e - c.s > 1.2 ? [0.3, 0.62, 0.96] : [0.45, 0.95])) {
      await p.evaluate(t => window.seek(t), c.s + (c.e - c.s) * f);
      await p.screenshot({ path: path.join(dir, String(n++).padStart(3, '0') + '.jpg'), type: 'jpeg', quality: 80 });
    }
    console.log(tag, 'stills', n, info.dur.toFixed(2) + 's', errs.slice(0, 5));
  } else {
    const dir = path.join(out, 'frames'); fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
    const total = Math.round(info.dur * 30);
    for (let i = 0; i < total; i++) {
      await p.evaluate(t => window.seek(t), i / 30);
      await p.screenshot({ path: path.join(dir, 'f' + String(i).padStart(5, '0') + '.jpg'), type: 'jpeg', quality: +q });
    }
    console.log(tag, 'frames', total, errs.slice(0, 5));
  }
  await b.close();
})();
