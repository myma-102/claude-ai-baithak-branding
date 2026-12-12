// Renders the four posts in speakers.html to img/session8-speaker-<a|b|c|d>-2160x2700.png (and a small preview jpg each).
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 2300, height: 1500 }, deviceScaleFactor: 2 });
  await p.goto('file://' + path.join(__dirname, 'speakers.html'));
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(900);
  for (const id of ['a', 'b', 'c', 'd']) {
    const el = await p.$('#' + id);
    await el.screenshot({ path: path.join(__dirname, 'img', 'session8-speaker-' + id + '-2160x2700.png') });
  }
  await b.close();
  console.log('done');
})();
