#!/usr/bin/env node
/* 構成表(plan.json)から動画を書き出す。
 *
 *   横長の MV:   node render.js --plan plan.json --fmt wide --audio song.mp3 --out mv.mp4
 *   縦の Short:  node render.js --plan plan.json --fmt tall --short --audio song.mp3 --out short.mp4
 *   一部だけ:    node render.js --plan plan.json --fmt wide --from 40 --to 55 --out part.mp4
 *   アニメ調:    node render.js --stage anime/stage.html --plan plan_anime.json --fmt wide --audio song.wav --out mv.mp4
 *
 * コマは Chromium で 1 枚ずつ描き、ffmpeg で H.264 にする。--workers で並列数（既定 4）。
 * --clean を付けると歌詞と題字を消す（Kling の開始フレーム用）。
 * --tags を付けると、アニメ調の画面に作業用の札（右上の「ラフ」、仮の絵の下の枠の名前）を出す。既定は出さない。
 */
const { chromium } = require('playwright');
const { spawn, execFileSync } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

function args() {
  const a = process.argv.slice(2), o = {};
  for (let i = 0; i < a.length; i++) if (a[i].startsWith('--')) { const k = a[i].slice(2); o[k] = a[i + 1] && !a[i + 1].startsWith('--') ? a[++i] : true; }
  return o;
}
const FF = ['-hide_banner', '-loglevel', 'error', '-y'];

/** Short 用: サビの範囲だけにして、最後にエンドカードを足す。 */
function shortPlan(plan, endcard) {
  const a = plan.hook.start, b = plan.hook.end;
  const p = JSON.parse(JSON.stringify(plan));
  // 場面の時刻は切りつめない（切りつめると場面の中の動きが頭からやり直しになり、MV と絵が変わる）。
  // 頭に 0.2 秒より短くかかるだけの場面は外して、次の場面を頭まで延ばす（1〜2 コマだけ前の場面が映らないように）
  p.shots = p.shots.filter((s) => s.end > a + 0.2 && s.start < b - 0.05);
  if (p.shots.length && p.shots[0].start > a) p.shots[0].start = a;
  p.shots.push({ scene: 'end', start: b, end: b + endcard, variant: 0, params: { short: true }, slot: null });
  p.lines = p.lines.filter((l) => l.start >= a - 0.2 && l.start < b - 0.3).map((l) => Object.assign(l, { end: Math.min(l.end, b - 0.05), cut: Math.min(l.cut || Infinity, b) }));
  p.clipSources = (p.clipSources || []).filter((c) => c.shotEnd > a && c.shotStart < b).map((c) => Object.assign(c, { shotStart: Math.max(c.shotStart, a), shotEnd: Math.min(c.shotEnd, b) }));
  p.titleCard = null;
  p.range = { from: a, to: b + endcard };
  return p;
}

/** Kling の動画をコマにばらして、窓として入れる時間を決める。 */
function prepareClips(plan, fmt, tmp) {
  plan.clips = [];
  for (const c of plan.clipSources || []) {
    const src = c.files[fmt] || c.files.wide || c.files.tall;
    if (!src) continue;
    const dir = path.join(tmp, `clip_${c.slot}_${fmt}`);
    fs.mkdirSync(dir, { recursive: true });
    const maxW = 1600;
    execFileSync('ffmpeg', [...FF, '-i', src.file, '-vf', `fps=${plan.fps},scale='min(${maxW},iw)':-2`, '-q:v', '3', path.join(dir, '%05d.jpg')]);
    const n = fs.readdirSync(dir).filter((f) => f.endsWith('.jpg')).length;
    if (!n) continue;
    const start = c.shotStart + 0.0;
    const end = Math.min(c.shotEnd, start + n / plan.fps);
    plan.clips.push({ slot: c.slot, start, end, dir: 'file://' + dir, n, rate: 1, w: src.w, h: src.h, rot: (c.slot.length % 2 ? -1.2 : 1.1) });
  }
  return plan;
}

async function worker(o) {
  const plan = JSON.parse(fs.readFileSync(o.planfile, 'utf8'));
  const fmt = o.fmt;
  const W = fmt === 'wide' ? 1920 : 1080, H = fmt === 'wide' ? 1080 : 1920;
  const a = Number(o.a), b = Number(o.b), fps = plan.fps, t0 = Number(o.t0);
  const browser = await chromium.launch({ args: ['--disable-gpu-vsync', '--font-render-hinting=none'] });
  const page = await browser.newPage({ viewport: { width: W, height: H } });
  const errs = [];
  page.on('pageerror', (e) => errs.push(String(e)));
  await page.goto('file://' + path.resolve(__dirname, o.stage || 'stage.html'));   // --stage anime/stage.html でアニメ調の画面を使う
  await page.evaluate(async (cfg) => { await MV.init(cfg); }, { fmt, plan, spriteDir: 'assets/rei', clean: !!o.clean, tags: !!o.tags });
  const ff = spawn('ffmpeg', [...FF, '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-preset', o.preset || 'medium', '-crf', String(o.crf || 17), '-pix_fmt', 'yuv420p',
    '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-r', String(fps), o.seg], { stdio: ['pipe', 'inherit', 'inherit'] });
  const done = new Promise((res, rej) => { ff.on('close', (c) => (c === 0 ? res() : rej(new Error('ffmpeg ' + c)))); ff.on('error', rej); });
  for (let i = a; i < b; i++) {
    const t = t0 + i / fps;
    await page.evaluate(async (t) => { await MV.render(t); }, t);
    const buf = await page.screenshot({ type: 'jpeg', quality: 94 });
    if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
    if ((i - a) % 150 === 0) process.stdout.write(`[${o.k}] ${i - a}/${b - a}\n`);
    if (errs.length) throw new Error('ページのエラー: ' + errs.join(' / '));
  }
  ff.stdin.end();
  await done;
  await browser.close();
}

async function main() {
  const o = args();
  if (o.worker) return worker(o);
  if (!o.plan || !o.out) { console.error('使い方: node render.js --plan plan.json --fmt wide|tall [--short] [--audio song] [--from s --to s] --out out.mp4'); process.exit(2); }
  const fmt = o.fmt || 'wide';
  let plan = JSON.parse(fs.readFileSync(o.plan, 'utf8'));
  const endcard = Number(o.endcard || 2.4);
  if (o.short) plan = shortPlan(plan, endcard);
  const from = o.from !== undefined ? Number(o.from) : (plan.range ? plan.range.from : 0);
  const to = o.to !== undefined ? Number(o.to) : (plan.range ? plan.range.to : plan.duration);
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'am0mv_'));
  prepareClips(plan, fmt, tmp);
  const planfile = path.join(tmp, 'plan.json');
  fs.writeFileSync(planfile, JSON.stringify(plan));
  const fps = plan.fps;
  const total = Math.round((to - from) * fps);
  const N = Math.max(1, Math.min(Number(o.workers || 4), Math.ceil(total / 60)));
  const t1 = Date.now();
  console.log(`書き出し: ${fmt} ${from.toFixed(2)}〜${to.toFixed(2)} 秒, ${total} コマ, 並列 ${N}`);
  const segs = [];
  const jobs = [];
  for (let k = 0; k < N; k++) {
    const a = Math.floor((total * k) / N), b = Math.floor((total * (k + 1)) / N);
    const seg = path.join(tmp, `seg_${String(k).padStart(2, '0')}.mp4`);
    segs.push(seg);
    const argv = [__filename, '--worker', '--planfile', planfile, '--fmt', fmt, '--a', a, '--b', b, '--t0', from, '--seg', seg, '--k', k, '--crf', o.crf || 17, '--preset', o.preset || 'medium'];
    if (o.stage) argv.push('--stage', o.stage);
    if (o.clean) argv.push('--clean');
    if (o.tags) argv.push('--tags');
    jobs.push(new Promise((res, rej) => { const c = spawn(process.execPath, argv.map(String), { stdio: 'inherit' }); c.on('close', (code) => (code === 0 ? res() : rej(new Error(`worker ${k} が失敗 (${code})`)))); }));
  }
  await Promise.all(jobs);
  const list = path.join(tmp, 'list.txt');
  fs.writeFileSync(list, segs.map((s) => `file '${s}'`).join('\n'));
  const video = path.join(tmp, 'video.mp4');
  execFileSync('ffmpeg', [...FF, '-f', 'concat', '-safe', '0', '-i', list, '-c', 'copy', video]);
  const dur = total / fps;
  if (o.audio) {
    const af = [];
    af.push('afade=t=in:st=0:d=0.06');
    if (o.short) af.push(`afade=t=out:st=${Math.max(0, dur - endcard).toFixed(3)}:d=${endcard.toFixed(3)}`, 'loudnorm=I=-14:TP=-1.5:LRA=11');
    else if (to < plan.duration - 0.5) af.push(`afade=t=out:st=${Math.max(0, dur - 0.5).toFixed(3)}:d=0.5`);
    execFileSync('ffmpeg', [...FF, '-i', video, '-ss', from.toFixed(3), '-t', dur.toFixed(3), '-i', o.audio, '-map', '0:v:0', '-map', '1:a:0',
      '-c:v', 'copy', '-af', af.join(','), '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-t', dur.toFixed(3), '-movflags', '+faststart', o.out]);
  } else {
    execFileSync('ffmpeg', [...FF, '-i', video, '-c', 'copy', '-movflags', '+faststart', o.out]);
  }
  fs.rmSync(tmp, { recursive: true, force: true });
  const info = JSON.parse(execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration,size:stream=codec_name,width,height,r_frame_rate', '-of', 'json', o.out]).toString());
  const v = info.streams.find((s) => s.codec_name === 'h264') || {};
  const au = info.streams.find((s) => s.codec_name === 'aac');
  console.log(`できました: ${o.out}  ${v.width}x${v.height} ${v.r_frame_rate} ${Number(info.format.duration).toFixed(2)} 秒 ${(info.format.size / 1e6).toFixed(1)} MB 音声:${au ? 'あり' : 'なし'}  所要 ${((Date.now() - t1) / 1000).toFixed(0)} 秒`);
}
main().catch((e) => { console.error(e.message || e); process.exit(1); });
