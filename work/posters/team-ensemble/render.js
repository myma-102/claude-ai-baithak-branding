// Renders poster.html to out/: the portrait poster (2160 x 2700) and the 16:9 cover (3840 x 2160), PNG and JPG.
//   node render.js
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch();
  for (const [q, w, h, name] of [['', 2160, 2700, 'ai-baithak-team-poster'], ['?wide', 3840, 2160, 'ai-baithak-team-cover']]) {
    const p = await (await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1 })).newPage();
    p.on('pageerror', (e) => console.log('error', String(e)));
    await p.goto('file://' + path.join(__dirname, 'poster.html') + q);
    await p.evaluate(() => window.ready);
    await p.waitForTimeout(400);
    const el = p.locator('#poster');
    await el.screenshot({ path: path.join(__dirname, 'out', name + '.png') });
    await el.screenshot({ path: path.join(__dirname, 'out', name + '.jpg'), type: 'jpeg', quality: 92 });
    await p.close();
  }
  await b.close();
})();
