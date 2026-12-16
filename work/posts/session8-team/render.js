// Renders the carousel:  node render.js  -> out/session8-team-01.jpg ... (2160x2700)
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
(async () => {
  const b = await chromium.launch(), out = path.join(__dirname, 'out'); fs.mkdirSync(out, { recursive: true });
  const p = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 2 });
  const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('requestfailed', r => errs.push('failed ' + r.url().split('/').pop()));
  let total = 1;
  for (let n = 1; n <= total; n++) {
    await p.goto('file://' + path.join(__dirname, 'carousel.html') + '?n=' + n);
    await p.evaluate(() => window.READY); await p.waitForTimeout(250);
    total = await p.evaluate(() => window.TOTAL);
    await p.screenshot({ path: path.join(out, 'session8-team-' + String(n).padStart(2, '0') + '.jpg'), type: 'jpeg', quality: 96 });
  }
  console.log('slides', total, errs);
  await b.close();
})();
