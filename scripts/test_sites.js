// Test demo pages: console errors + screenshots at 375px and 1280px.
// Usage: node scripts/test_sites.js [slug ...]   (no args = all folders in docs/)
const fs = require('fs');
const path = require('path');
const puppeteer = require('puppeteer-core');

const ROOT = path.join(__dirname, '..');
const DOCS = path.join(ROOT, 'docs');
const SHOTS = path.join(ROOT, 'leads', 'screenshots');
const EDGE = ['C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
              'C:/Program Files/Microsoft/Edge/Application/msedge.exe'].find(fs.existsSync);

(async () => {
  fs.mkdirSync(SHOTS, { recursive: true });
  let slugs = process.argv.slice(2);
  if (!slugs.length) slugs = fs.readdirSync(DOCS).filter(d => fs.existsSync(path.join(DOCS, d, 'index.html')));
  const browser = await puppeteer.launch({ executablePath: EDGE, headless: true });
  let failed = 0;
  for (const slug of slugs) {
    const errors = [];
    for (const [w, h] of [[375, 812], [1280, 800]]) {
      const page = await browser.newPage();
      page.on('console', m => { if (m.type() === 'error') errors.push(`${w}px console: ${m.text()}`); });
      page.on('pageerror', e => errors.push(`${w}px pageerror: ${e.message}`));
      await page.setViewport({ width: w, height: h });
      await page.goto('file:///' + path.join(DOCS, slug, 'index.html').replace(/\\/g, '/'), { waitUntil: 'networkidle0', timeout: 30000 });
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
      if (overflow) errors.push(`${w}px horizontal overflow`);
      const ld = await page.evaluate(() => { try { JSON.parse(document.querySelector('script[type="application/ld+json"]').textContent); return true; } catch (e) { return false; } });
      if (!ld) errors.push('invalid JSON-LD');
      const fontOk = await page.evaluate(() => !/times/i.test(getComputedStyle(document.body).fontFamily));
      if (!fontOk) errors.push(`${w}px body font falls back to Times`);
      await page.evaluate(async () => {
        for (let y = 0; y < document.body.scrollHeight; y += 400) { window.scrollTo(0, y); await new Promise(r => setTimeout(r, 60)); }
        window.scrollTo(0, 0);
      });
      await new Promise(r => setTimeout(r, 400));
      await page.screenshot({ path: path.join(SHOTS, `${slug}-${w}.png`), fullPage: w === 375 ? false : false });
      await page.close();
    }
    if (errors.length) { failed++; console.log(`FAIL ${slug}\n  ` + errors.join('\n  ')); }
    else console.log(`OK   ${slug}`);
  }
  await browser.close();
  process.exit(failed ? 1 : 0);
})();
