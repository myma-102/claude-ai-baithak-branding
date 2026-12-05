// Renders the two 1080x1350 occasion posts in occasions.html to img/.
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1200, height: 1500 }, deviceScaleFactor: 1 });
  const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  p.on('requestfailed', r => errs.push('failed ' + r.url().slice(0, 80)));
  await p.goto('file://' + path.join(__dirname, 'occasions.html'));
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(1200);
  await p.locator('#q').screenshot({ path: path.join(__dirname, 'img', '20-quaid-e-azam-day.png') });
  await p.locator('#n').screenshot({ path: path.join(__dirname, 'img', '21-new-year-2027.png') });
  console.log('fonts', await p.evaluate(() => [document.fonts.check("800 40px 'Bricolage Grotesque'"), document.fonts.check("700 40px Manrope")]), errs);
  await b.close();
})();
