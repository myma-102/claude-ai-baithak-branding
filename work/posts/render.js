// Renders every 1080x1350 slide in posts.html to a PNG in img/.
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1200, height: 1500 }, deviceScaleFactor: 1 });
  const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  await p.goto('file://' + path.join(__dirname, 'posts.html'));
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(800);
  const names = {
    'p1-1': 'post1-story-slide1', 'p1-2': 'post1-story-slide2', 'p1-3': 'post1-story-slide3',
    'p2-1': 'post2-prompt-slide1', 'p2-2': 'post2-prompt-slide2', 'p2-3': 'post2-prompt-slide3',
    'p3': 'post3-send-to-a-friend', 'p4': 'post4-poll', 'p5': 'post5-baithak-definition'
  };
  for (const id of Object.keys(names)) {
    const el = p.locator('#' + id);
    const over = await el.evaluate(e => e.scrollHeight - e.clientHeight);
    await el.screenshot({ path: path.join(__dirname, 'img', names[id] + '.png') });
    console.log(id, 'overflow', over);
  }
  console.log('fonts', await p.evaluate(() => document.fonts.check('800 40px Poppins')), errs);
  await b.close();
})();
