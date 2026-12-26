#!/usr/bin/env node
/* 確認用に、指定した時刻の絵を PNG で書き出す。
 *   node still.js --plan plan.json --fmt wide|tall --t 12.5[,30,45.2] --out DIR [--scale 0.5]   （--scale 0.5 で半分の大きさ）
 *   node still.js --scene city --variant 1 --fmt wide --t 0,2,4 --out DIR      （場面を 1 つだけ試す。12 秒の仮の構成で描く）
 * 場面のコードに誤りがあると、ここでエラーとして表示される。 */
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

function args() {
  const a = process.argv.slice(2), o = {};
  for (let i = 0; i < a.length; i++) if (a[i].startsWith('--')) { const k = a[i].slice(2); o[k] = a[i + 1] && !a[i + 1].startsWith('--') ? a[++i] : true; }
  return o;
}
function soloPlan(scene, variant, params) {
  const beats = []; for (let t = 0; t < 12; t += 0.6) beats.push(+t.toFixed(3));
  const lines = [0, 1, 2, 3].map((i) => ({ text: ['わすれものセンター 届いてませんか', 'ビニール傘 一本 それだけです', 'ほんとは もうひとつ あるんだけど', '用紙に 書く欄が ないんです'][i], start: 0.6 + i * 2.8, end: 0.6 + i * 2.8 + 2.3, kind: 'chorus', nth: 1, sec: 0, hook: i === 0 }));
  return { title: 'わすれものセンター', fps: 30, duration: 12, beats, downbeats: beats.filter((_, i) => i % 4 === 0), lines, shots: [{ scene, start: 0, end: 12, variant, params }], titleCard: null, hook: { start: 0, end: 12 }, clips: [] };
}

(async () => {
  const o = args();
  const fmt = o.fmt || 'wide';
  const outDir = path.resolve(o.out || 'stills');
  fs.mkdirSync(outDir, { recursive: true });
  const plan = o.scene ? soloPlan(o.scene, Number(o.variant || 0), o.params ? JSON.parse(o.params) : {}) : JSON.parse(fs.readFileSync(o.plan, 'utf8'));
  const times = String(o.t || '0').split(',').map(Number);
  const W = fmt === 'wide' ? 1920 : 1080, H = fmt === 'wide' ? 1080 : 1920;
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: Number(o.scale || 1) });
  const errs = [];
  page.on('pageerror', (e) => errs.push(String(e)));
  page.on('console', (m) => { if (m.type() === 'error') errs.push(m.text()); });
  await page.goto('file://' + path.resolve(__dirname, 'stage.html'));
  await page.evaluate(async (cfg) => { await MV.init(cfg); }, { fmt, plan, spriteDir: 'assets/rei', clean: !!o.clean });
  for (const t of times) {
    await page.evaluate(async (t) => { await MV.render(t); }, t);
    const name = `${o.scene || 'mv'}_${fmt}_${String(t.toFixed(2)).padStart(7, '0')}.png`;
    const file = path.join(outDir, name);
    await page.screenshot({ path: file });
    console.log('still', file);
  }
  await browser.close();
  const real = errs.filter((e) => !/ERR_FILE_NOT_FOUND|Failed to load resource/.test(e));
  if (real.length) { console.error('ページのエラー:\n' + real.join('\n')); process.exit(1); }
})().catch((e) => { console.error(e); process.exit(1); });
