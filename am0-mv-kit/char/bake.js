// SVG / HTML を PNG に書き出す。
// 使い方: node bake.js IN.svg OUT.png [幅] [高さ] [--transparent] [--scale=2]
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

(async () => {
  const args = process.argv.slice(2);
  const flags = args.filter(a => a.startsWith('--'));
  const pos = args.filter(a => !a.startsWith('--'));
  const [inp, out, w = '1000', h = '1300'] = pos;
  const transparent = flags.includes('--transparent');
  const scale = Number((flags.find(f => f.startsWith('--scale=')) || '--scale=1').split('=')[1]);
  const fontDir = path.resolve(__dirname, '..', 'fonts');
  const face = (fam, file, wt) => `@font-face{font-family:"${fam}";src:url("file://${fontDir}/${file}");font-weight:${wt};}`;
  const css = [
    face('Zen Maru Gothic', 'ZenMaruGothic-Black.ttf', 900),
    face('Zen Maru Gothic', 'ZenMaruGothic-Bold.ttf', 700),
    face('DotGothic16', 'DotGothic16-Regular.ttf', 400),
    face('Klee One', 'KleeOne-SemiBold.ttf', 600),
  ].join('\n');
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: Number(w), height: Number(h) }, deviceScaleFactor: scale });
  const src = fs.readFileSync(inp, 'utf8');
  const isHtml = /\.html?$/.test(inp);
  const html = isHtml ? src.replace('/*FONTS*/', css)
    : `<!doctype html><html><head><meta charset="utf-8"><style>${css} html,body{margin:0;background:transparent} svg{display:block}</style></head><body>${src}</body></html>`;
  const tmp = path.join(path.dirname(path.resolve(out)), '.bake_' + path.basename(out) + '.html');
  fs.writeFileSync(tmp, html);
  await page.goto('file://' + tmp);
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(150);
  await page.screenshot({ path: out, omitBackground: transparent, fullPage: false });
  fs.unlinkSync(tmp);
  await browser.close();
  console.log('baked', out);
})().catch(e => { console.error(e); process.exit(1); });
