// node render.js            -> blank template PNG (3508x2480) + PDF
// node render.js demo [name] -> preview PNG with sample values (for checking only)
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const demo = process.argv[2] === 'demo', name = process.argv[3];
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1754, height: 1240 }, deviceScaleFactor: 2 });
  let url = 'file://' + path.join(__dirname, 'certificate.html');
  if (demo) url += '?demo=1' + (name ? '&name=' + encodeURIComponent(name) : '');
  await p.goto(url, { waitUntil: 'networkidle' }); await p.evaluate(() => window.ready); await p.waitForTimeout(300);
  const base = path.join(__dirname, 'out', demo ? 'preview-with-sample-values' + (name ? '-long' : '') : 'ai-baithak-session8-certificate-template');
  await p.screenshot({ path: base + '.png' });
  if (!demo) await p.pdf({ path: base + '.pdf', printBackground: true, preferCSSPageSize: true });
  await b.close(); console.log(base);
})();
