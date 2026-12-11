// Renders speaker.html to img/session8-speaker-1080x1350.png and a 2160x2700 PNG and JPG.
// node render-speaker.js ["Speaker Name" ["One-line title"]]
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [name, role] = process.argv.slice(2);
  const q = name ? '?name=' + encodeURIComponent(name) + (role ? '&role=' + encodeURIComponent(role) : '') : '';
  const b = await chromium.launch();
  for (const scale of [1, 2]) {
    const p = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: scale });
    await p.goto('file://' + path.join(__dirname, 'speaker.html') + q);
    await p.evaluate(() => document.fonts.ready);
    await p.waitForTimeout(700);
    const base = path.join(__dirname, 'img', 'session8-speaker-' + 1080 * scale + 'x' + 1350 * scale);
    await p.screenshot({ path: base + '.png' });
    if (scale === 2) await p.screenshot({ path: base + '.jpg', type: 'jpeg', quality: 95 });
    await p.close();
  }
  await b.close();
  console.log('done');
})();
