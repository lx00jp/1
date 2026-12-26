#!/usr/bin/env node
/* アニメ調のカット表から、指定した時刻のコマを PNG で書き出す（確認用）。
 *   node still.js plan.json OUTDIR 12.5 40 151.2 ...
 *   node still.js plan.json OUTDIR --sheet 6      各カットの頭を、横 6 枚ずつの一覧にする（--from 秒 --to 秒 で範囲）
 *   --tags 1 を付けると、作業用の札（右上の「ラフ」、仮の絵の下の枠の名前）を出す。
 */
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

(async () => {
  const argv = process.argv.slice(2);
  const opt = {}, pos = [];
  for (let i = 0; i < argv.length; i++) { if (argv[i].startsWith('--')) opt[argv[i].slice(2)] = argv[++i]; else pos.push(argv[i]); }
  const [planFile, outDir, ...ts] = pos;
  const plan = JSON.parse(fs.readFileSync(planFile, 'utf8'));
  fs.mkdirSync(outDir, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  const errs = [];
  page.on('pageerror', (e) => errs.push(String(e)));
  page.on('console', (m) => { if (m.type() === 'error') errs.push(m.text()); });
  await page.goto('file://' + path.resolve(__dirname, 'stage.html'));
  await page.evaluate(async (cfg) => { await MV.init(cfg); }, { fmt: 'wide', plan, tags: !!opt.tags });
  let times = ts.map(Number);
  if (opt.sheet) {
    const a = Number(opt.from || 0), b = Number(opt.to || plan.duration);
    times = plan.shots.filter((s) => s.a >= a && s.a < b).map((s) => s.a + Math.min(0.2, (s.b - s.a) * 0.6));
  }
  const shots = [];
  for (const t of times) {
    await page.evaluate(async (t) => { await MV.render(t); }, t);
    const f = path.join(outDir, `t${t.toFixed(2).padStart(7, '0')}.${opt.sheet ? 'jpg' : 'png'}`);
    await page.screenshot(opt.sheet ? { path: f, type: 'jpeg', quality: 80 } : { path: f });
    shots.push(f);
  }
  if (opt.sheet) {
    const cols = Number(opt.sheet), w = Math.floor(2400 / cols), h = Math.round((w * 9) / 16), rows = Math.ceil(shots.length / cols);
    const html = `<body style="margin:0;background:#111;width:${cols * w}px">${shots.map((f, i) => `<div style="float:left;position:relative;width:${w}px;height:${h}px"><img src="file://${path.resolve(f)}" width="${w}" height="${h}"><span style="position:absolute;left:4px;top:2px;font:14px monospace;color:#fff;background:#000a;padding:0 4px">${times[i].toFixed(1)}</span></div>`).join('')}</body>`;
    await page.setViewportSize({ width: cols * w, height: rows * h });
    await page.setContent(html);
    await page.waitForLoadState('networkidle');
    await page.screenshot({ path: path.join(outDir, 'sheet.jpg'), type: 'jpeg', quality: 86 });
    for (const f of shots) fs.unlinkSync(f);
    console.log('一覧:', path.join(outDir, 'sheet.jpg'), shots.length, '枚');
  } else console.log('書きました:', shots.length, '枚');
  if (errs.length) { console.error('ページのエラー:', errs.slice(0, 5).join(' / ')); process.exitCode = 1; }
  await browser.close();
})().catch((e) => { console.error(e); process.exit(1); });
