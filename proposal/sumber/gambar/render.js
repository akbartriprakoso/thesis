// Render each SVG file given on the command line to PNG at 3x scale using the preinstalled Chromium.
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const browser = await chromium.launch();
  for (const f of process.argv.slice(2)) {
    const svg = fs.readFileSync(f, 'utf8');
    const w = parseFloat(svg.match(/width="([\d.]+)"/)[1]);
    const h = parseFloat(svg.match(/height="([\d.]+)"/)[1]);
    const page = await browser.newPage({ viewport: { width: Math.ceil(w), height: Math.ceil(h) }, deviceScaleFactor: 3 });
    await page.setContent(`<html><body style="margin:0">${svg}</body></html>`);
    await page.screenshot({ path: f.replace(/\.svg$/, '.png'), clip: { x: 0, y: 0, width: w, height: h } });
    await page.close();
    console.log('rendered', f, w, h);
  }
  await browser.close();
})();
