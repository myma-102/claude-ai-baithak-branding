// Renders the six 1080x1350 slides in myths.html to img/13-myths-photo-slideN.png.
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1200, height: 1500 }, deviceScaleFactor: 1 });
  const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  p.on('requestfailed', r => errs.push('failed ' + r.url().slice(0, 80)));
  await p.goto('file://' + path.join(__dirname, 'myths.html'));
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(1200);
  for (let i = 1; i <= 6; i++) {
    await p.locator('#c' + i).screenshot({ path: path.join(__dirname, 'img', '13-myths-photo-slide' + i + '.png') });
  }
  console.log('fonts', await p.evaluate(() => [document.fonts.check("800 40px 'Bricolage Grotesque'"), document.fonts.check("700 40px Manrope")]), errs);
  await b.close();
})();
