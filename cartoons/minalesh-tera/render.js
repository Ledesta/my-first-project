const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const dir = __dirname;
  const scale = parseFloat(process.argv[2] || '2');
  const outName = process.argv[3] || 'minalesh-tera-3840x2160.png';
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: scale });
  await page.goto('file://' + path.join(dir, 'minalesh-tera.svg'));
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(400);
  await page.screenshot({ path: path.join(dir, outName) });
  await browser.close();
})();
