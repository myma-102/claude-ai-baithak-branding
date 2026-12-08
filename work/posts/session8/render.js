// Renders the four 1080x1350 Session 8 designs in session8.html to img/.
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1200, height: 1500 }, deviceScaleFactor: 1 });
  const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  p.on('requestfailed', r => errs.push('failed ' + r.url().slice(0, 80)));
  await p.goto('file://' + path.join(__dirname, 'session8.html'));
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(1200);
  const names = { t: 'session8-ticket', b: 'session8-beyond-the-frame', d: 'session8-diff', p: 'session8-back-at-colabs' };
  for (const id of Object.keys(names)) {
    await p.locator('#' + id).screenshot({ path: path.join(__dirname, 'img', names[id] + '.png') });
  }
  console.log('fonts', await p.evaluate(() => [document.fonts.check("900 40px Poppins"), document.fonts.check("800 40px 'JetBrains Mono'")]), errs);
  await b.close();
})();
