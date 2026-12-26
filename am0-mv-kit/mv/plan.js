#!/usr/bin/env node
/* 構成表を作る。歌詞の時刻(timing.json)と拍(analysis.json)から、どの場面をいつ映すかを決める。
 *
 * 使い方:
 *   node plan.js --timing timing.json --analysis analysis.json --title 曲名 --out plan.json [--clips DIR]
 *
 * --clips の中に 「枠の名前.mp4」 (pre1 / cho1a / cho1b / verse2 / pre2 / cho2a / cho2b / bridge / finala / finalb / outro)
 * を置くと、その時間に Kling の動画が窓として入る。縦長用に別の動画を使うときは 「枠の名前_tall.mp4」。
 */
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

function args() {
  const a = process.argv.slice(2), o = {};
  for (let i = 0; i < a.length; i++) if (a[i].startsWith('--')) { const k = a[i].slice(2); o[k] = a[i + 1] && !a[i + 1].startsWith('--') ? a[++i] : true; }
  return o;
}
const kindOf = (name) => {
  const n = (name || '').toLowerCase();
  if (n.includes('intro')) return 'intro';
  if (n.includes('outro') || n.includes('end')) return 'outro';
  if (n.includes('pre')) return 'pre';
  if (n.includes('final') || n.includes('last')) return 'final';
  if (n.includes('chorus') || n.includes('hook') || n.includes('サビ')) return 'chorus';
  if (n.includes('bridge')) return 'bridge';
  return 'verse';
};

function build(timing, analysis, opt = {}) {
  const fps = 30;
  const duration = Math.max(timing.duration || 0, analysis.duration || 0);
  const down = analysis.downbeats && analysis.downbeats.length ? analysis.downbeats : (analysis.beats || []).filter((_, i) => i % 4 === 0);
  const barLen = down.length > 1 ? (down[down.length - 1] - down[0]) / (down.length - 1) : 2.4;
  // 場面の切り替えは、歌い出しの直前の小節の頭に合わせる
  const snap = (t) => {
    let best = null;
    for (const d of down) { if (d <= t - 0.08) best = d; else break; }
    if (best === null || t - best > barLen * 1.05) return Math.max(0, t - 0.3);
    return best;
  };

  // --- 歌詞の行 ---
  const secs = (timing.sections || []).map((s) => ({ ...s, kind: kindOf(s.name) }));
  const count = {};
  for (const s of secs) { count[s.kind] = (count[s.kind] || 0) + 1; s.nth = count[s.kind]; }
  // 最後のサビを final として扱う（タグが Chorus のままでも）
  const hasFinal = secs.some((s) => s.kind === 'final');
  const chor = secs.filter((s) => s.kind === 'chorus');
  if (!hasFinal && chor.length >= 3) { const last = chor[chor.length - 1]; last.kind = 'final'; last.nth = 1; }
  const secByIndex = new Map(secs.map((s) => [s.index, s]));
  const raw = (timing.lines || []).slice().sort((a, b) => a.start - b.start);
  const lines = raw.map((l, i) => {
    const s = secByIndex.get(l.section_index) || { kind: kindOf(l.section), nth: 1 };
    const next = raw[i + 1];
    let end = Math.max(l.end, l.start + 0.8);
    if (next) end = Math.min(end, next.start - 0.05);
    return { text: l.text.trim(), start: +l.start.toFixed(3), end: +Math.max(end, l.start + 0.3).toFixed(3), kind: s.kind, nth: s.nth, sec: l.section_index, conf: l.conf, hook: false };
  });
  for (const s of secs) {
    if (s.kind !== 'chorus' && s.kind !== 'final') continue;
    const ls = lines.filter((l) => l.sec === s.index);
    if (ls[0]) ls[0].hook = true;
    if (ls.length >= 6) ls[Math.floor(ls.length / 2)].hook = true;
  }

  // --- 場面 ---
  const shots = [];
  const push = (scene, start, end, variant = 0, params = {}, slot = null) => { if (end - start > 0.25) shots.push({ scene, start: +start.toFixed(3), end: +end.toFixed(3), variant, params, slot }); };
  const withLines = secs.filter((s) => lines.some((l) => l.sec === s.index));
  const bounds = withLines.map((s) => snap(lines.find((l) => l.sec === s.index).start));
  if (!withLines.length) {
    // 歌詞の時刻が無いとき: 音の大きさで場面を割る
    const as = analysis.sections || [];
    if (!as.length) push('city', 0, duration);
    as.forEach((s, i) => push(s.level === 'high' ? 'city' : ['shelf', 'counter', 'genkan', 'handle'][i % 4], s.start, s.end, s.level === 'high' ? i % 2 : 0));
  } else {
    if (bounds[0] > 0.3) push('shelf', 0, bounds[0], 0, { part: 'intro' }, 'intro');
    else bounds[0] = 0;
    withLines.forEach((s, i) => {
      const a = bounds[i];
      const ls = lines.filter((l) => l.sec === s.index);
      const lastEnd = ls[ls.length - 1].end;
      let b = i + 1 < withLines.length ? bounds[i + 1] : duration;
      // 歌い終わってから次まで長く空くとき（間奏）は、場面を少し延ばしてから街へ
      const halfAt = ls.length >= 6 ? snap(ls[Math.floor(ls.length / 2)].start) : null;
      const two = (sceneA, vA, pA, slotA, sceneB, vB, pB, slotB) => {
        if (halfAt && halfAt - a > 2 && b - halfAt > 2) { push(sceneA, a, halfAt, vA, pA, slotA); push(sceneB, halfAt, b, vB, pB, slotB); }
        else push(sceneA, a, b, vA, pA, slotA);
      };
      if (s.kind === 'intro') push('shelf', a, b, 0, { part: 'intro' }, 'intro');
      else if (s.kind === 'verse') push(s.nth === 2 ? 'genkan' : 'counter', a, b, 0, {}, 'verse' + s.nth);
      else if (s.kind === 'pre') push(s.nth === 2 ? 'phone' : 'handle', a, b, 0, {}, 'pre' + s.nth);
      else if (s.kind === 'chorus') { const v = (s.nth - 1) % 2; two('city', v, { part: 0 }, `cho${s.nth}a`, 'city', v, { part: 1 }, `cho${s.nth}b`); }
      else if (s.kind === 'bridge') push('shelf', a, b, 1, { part: 'bridge' }, 'bridge');
      else if (s.kind === 'final') two('counter', 1, { pickup: true }, 'finala', 'day', 0, {}, 'finalb');
      else if (s.kind === 'outro') {
        // アウトロの歌が終わるまでは前の場面の続き、そのあとエンドカード
        const cardAt = Math.min(Math.max(lastEnd + 0.6, a + 1.5), Math.max(a + 0.5, duration - 3.5));
        push('day', a, cardAt, 0, { outro: true }, 'outro');
        push('end', cardAt, duration, 0, {}, null);
        b = duration;
      }
    });
    const last = shots[shots.length - 1];
    if (last && last.scene !== 'end') {
      // アウトロの段が無い曲: 最後の 4 秒をエンドカードにする
      const cardAt = Math.max(last.start + 2, duration - 4);
      if (duration - cardAt > 1.5) { last.end = +cardAt.toFixed(3); push('end', cardAt, duration); }
    }
  }
  shots.sort((x, y) => x.start - y.start);
  for (let i = 0; i < shots.length - 1; i++) shots[i].end = shots[i + 1].start;
  if (shots.length) { shots[0].start = 0; shots[shots.length - 1].end = +duration.toFixed(3); }

  // エンドカードが始まったら歌詞のラベルは消す
  const endShot = shots.find((s) => s.scene === 'end');
  if (endShot) for (const l of lines) if (l.start < endShot.start && l.end + 1.6 > endShot.start) l.cut = endShot.start;

  // --- 題字 ---
  let titleCard = null;
  const firstLine = lines[0] ? lines[0].start : duration;
  const t0 = Math.max(0.5, (analysis.first_sound || 0) + 0.3);
  if (firstLine - t0 > 2.4) titleCard = { start: +t0.toFixed(2), end: +Math.min(firstLine - 0.4, t0 + 4.6).toFixed(2) };

  // --- Shorts に使う範囲（1 回目のサビの前半）---
  let hook = null;
  const c1 = secs.find((s) => s.kind === 'chorus' && s.nth === 1);
  if (c1) {
    const ls = lines.filter((l) => l.sec === c1.index);
    if (ls.length) {
      const a = Math.max(0, snap(ls[0].start));
      const cut = ls.length > 4 ? ls[4].start - 0.12 : ls[ls.length - 1].end + 0.8;
      let b = cut;
      if (b - a < 12 && ls.length > 4) b = ls[ls.length - 1].end + 0.8;
      if (b - a > 32) b = a + 32;
      hook = { start: +a.toFixed(3), end: +b.toFixed(3), from: 'lyrics' };
    }
  }
  if (!hook && analysis.hook) hook = { start: analysis.hook.start, end: analysis.hook.end, from: 'energy' };
  if (!hook) hook = { start: Math.max(0, duration * 0.3), end: Math.min(duration, duration * 0.3 + 24), from: 'guess' };

  return {
    title: opt.title || '', fps, duration: +duration.toFixed(3), bpm: analysis.bpm || null,
    beats: analysis.beats || [], downbeats: down, lines, shots, titleCard, hook, clips: [],
    quality: Object.assign({}, timing.quality || {}, { tempo_confident: analysis.confident !== false }),
  };
}

/** Kling の動画を探して、どの時間に入れるかを決める（コマの書き出しは render.js が行う）。 */
function attachClips(plan, dir) {
  if (!dir || !fs.existsSync(dir)) return plan;
  const probe = (f) => {
    const o = JSON.parse(execFileSync('ffprobe', ['-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,duration:format=duration', '-of', 'json', f]).toString());
    const st = o.streams[0] || {};
    return { w: st.width, h: st.height, dur: parseFloat(st.duration || o.format.duration) };
  };
  const found = [];
  for (const sh of plan.shots) {
    if (!sh.slot) continue;
    const wide = path.join(dir, sh.slot + '.mp4'), tall = path.join(dir, sh.slot + '_tall.mp4');
    if (!fs.existsSync(wide) && !fs.existsSync(tall)) continue;
    const item = { slot: sh.slot, shotStart: sh.start, shotEnd: sh.end, files: {} };
    if (fs.existsSync(wide)) item.files.wide = Object.assign({ file: path.resolve(wide) }, probe(wide));
    if (fs.existsSync(tall)) item.files.tall = Object.assign({ file: path.resolve(tall) }, probe(tall));
    found.push(item);
  }
  plan.clipSources = found;
  return plan;
}

if (require.main === module) {
  const o = args();
  if (!o.timing || !o.analysis || !o.out) { console.error('使い方: node plan.js --timing timing.json --analysis analysis.json --title 曲名 --out plan.json [--clips DIR]'); process.exit(2); }
  const timing = JSON.parse(fs.readFileSync(o.timing, 'utf8'));
  const analysis = JSON.parse(fs.readFileSync(o.analysis, 'utf8'));
  const plan = attachClips(build(timing, analysis, { title: o.title }), o.clips);
  fs.writeFileSync(o.out, JSON.stringify(plan, null, 1));
  console.log(`構成表: ${plan.shots.length} 場面, 歌詞 ${plan.lines.length} 行, ${plan.duration.toFixed(1)} 秒, Shorts ${plan.hook.start.toFixed(1)}〜${plan.hook.end.toFixed(1)} 秒 (${plan.hook.from})`);
  for (const s of plan.shots) console.log(`  ${s.start.toFixed(1).padStart(6)} - ${s.end.toFixed(1).padStart(6)}  ${s.scene}${s.variant ? ':' + s.variant : ''}  ${s.slot || ''}`);
  if (plan.clipSources && plan.clipSources.length) console.log('Kling の動画:', plan.clipSources.map((c) => c.slot).join(', '));
}
module.exports = { build, attachClips, kindOf };
