// jobs.json の SVG をまとめて PNG にする。 使い方: node bake_all.js out/jobs.json
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
(async () => {
  const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const fontDir = path.resolve(__dirname, '..', 'fonts');
  const face = (fam, file, wt) => `@font-face{font-family:"${fam}";src:url("file://${fontDir}/${file}");font-weight:${wt};}`;
  const css = [face('Zen Maru Gothic', 'ZenMaruGothic-Black.ttf', 900), face('Zen Maru Gothic', 'ZenMaruGothic-Bold.ttf', 700),
    face('DotGothic16', 'DotGothic16-Regular.ttf', 400)].join('\n');
  const browser = await chromium.launch();
  const page = await browser.newPage();
  for (const j of jobs) {
    await page.setViewportSize({ width: j.w, height: j.h });
    const html = `<!doctype html><html><head><meta charset="utf-8"><style>${css} html,body{margin:0;background:transparent} svg{display:block}</style></head><body>${fs.readFileSync(j.svg, 'utf8')}</body></html>`;
    const tmp = path.resolve(j.png) + '.html';
    fs.writeFileSync(tmp, html);
    await page.goto('file://' + tmp);
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({ path: path.resolve(j.png), omitBackground: !!j.transparent });
    fs.unlinkSync(tmp);
  }
  await browser.close();
  console.log('baked', jobs.length);
})().catch(e => { console.error(e); process.exit(1); });
