// Renders the portal design at 2x (2160x2700) for posting. Usage: node render-hires.js
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1200, height: 1500 }, deviceScaleFactor: 2 });
  const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  p.on('requestfailed', r => errs.push('failed ' + r.url().slice(0, 80)));
  await p.goto('file://' + path.join(__dirname, 'session8d.html'));
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(1500);
  await p.locator('#g').screenshot({ path: path.join(__dirname, 'img', 'session8-portal-2160x2700.png') });
  console.log('done', errs);
  await b.close();
})();
