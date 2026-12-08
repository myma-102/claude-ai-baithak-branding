// Renders the 1080x1350 Session 8 designs in session8.html, session8b.html, session8c.html and session8d.html to img/.
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1200, height: 1500 }, deviceScaleFactor: 1 });
  const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  p.on('requestfailed', r => errs.push('failed ' + r.url().slice(0, 80)));
  const sets = {
    'session8.html': { t: 'session8-ticket', b: 'session8-beyond-the-frame', d: 'session8-diff', p: 'session8-back-at-colabs' },
    'session8b.html': { c: 'session8-chat', m: 'session8-route-map', o: 'session8-orange-stickers', k: 'session8-clock' },
    'session8c.html': { h: 'session8-min-horizon', l: 'session8-min-highlighter', e: 'session8-min-off-the-edge', u: 'session8-min-cursor' },
    'session8d.html': { g: 'session8-portal', st: 'session8-steps', ec: 'session8-echo', gl: 'session8-glass' }
  };
  for (const file of Object.keys(sets)) {
    await p.goto('file://' + path.join(__dirname, file));
    await p.evaluate(() => document.fonts.ready);
    await p.waitForTimeout(1200);
    for (const id of Object.keys(sets[file])) {
      await p.locator('#' + id).screenshot({ path: path.join(__dirname, 'img', sets[file][id] + '.png') });
    }
  }
  console.log('fonts', await p.evaluate(() => [document.fonts.check("900 40px Poppins"), document.fonts.check("800 40px 'JetBrains Mono'")]), errs);
  await b.close();
})();
