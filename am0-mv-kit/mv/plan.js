#!/usr/bin/env node
/* 構成表を作る。歌詞の時刻(timing.json)と拍(analysis.json)から、どの場面をいつ映すかを決める。
 *
 * 使い方:
 *   node plan.js --timing timing.json --analysis analysis.json --title 曲名 --out plan.json [--clips DIR] [--song 曲の設定.json]
 *
 * --clips の中に 「枠の名前.mp4」 (pre1 / cho1a / cho1b / verse2 / pre2 / cho2a / cho2b / post1 / bridge / finala / finalb / outro)
 * を置くと、その時間に Kling の動画が窓として入る。縦長用に別の動画を使うときは 「枠の名前_tall.mp4」。
 *
 * 曲の形に合わせて決めること:
 *   - 歌のあるイントロは、頭から 1 つの場面にする。
 *   - 速い曲（132 bpm 以上）は、4 行のサビも引きと寄りに分ける。
 *   - 歌のあと 2 小節以上の間奏があれば、場面を替える。6 小節以上なら、使っていない物語の場面（玄関・電話）を入れる。
 *   - Post-Chorus は棚の上の振り付け。最後のサビのあとに間があれば、朝の場面をアウトロまで続ける。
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
  if (n.includes('post')) return 'post';
  if (n.includes('pre')) return 'pre';
  if (n.includes('final') || n.includes('last')) return 'final';
  if (n.includes('chorus') || n.includes('hook') || n.includes('サビ')) return 'chorus';
  if (n.includes('bridge')) return 'bridge';
  return 'verse';
};

function build(timing, analysis, opt = {}) {
  const fps = 30;
  const mv = opt.mv || {};
  const duration = Math.max(timing.duration || 0, analysis.duration || 0);
  const down = analysis.downbeats && analysis.downbeats.length ? analysis.downbeats : (analysis.beats || []).filter((_, i) => i % 4 === 0);
  const barLen = down.length > 1 ? (down[down.length - 1] - down[0]) / (down.length - 1) : 2.4;
  const fast = (analysis.bpm || 0) >= 132;   // 速い曲は、場面を細かく刻む
  // 場面の切り替えは、歌い出しの小節の頭に合わせる（歌い出しが小節の頭より 0.2 秒まで早いときも、その小節の頭）
  const snap = (t) => {
    let best = null;
    for (const d of down) { if (d <= t + 0.2) best = d; else break; }
    if (best === null || t - best > barLen * 1.05) return Math.max(0, t - 0.3);
    return best;
  };
  const downAfter = (t) => { for (const d of down) if (d >= t) return d; return null; };   // t 以降で最初の小節の頭
  const downNear = (t) => { let best = t; let bd = 1e9; for (const d of down) if (Math.abs(d - t) < bd) { bd = Math.abs(d - t); best = d; } return best; };
  const r3 = (x) => +x.toFixed(3);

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
    // Post-Chorus の歌詞は、サビと同じ大きなラベルにする
    const o = { text: l.text.trim(), start: +l.start.toFixed(3), end: +Math.max(end, l.start + 0.3).toFixed(3), kind: s.kind === 'post' ? 'chorus' : s.kind, nth: s.nth, sec: l.section_index, conf: l.conf, hook: false };
    if (Array.isArray(l.phrases) && l.phrases.length) o.phrases = l.phrases.map(r3);   // 句ごとの歌い出し（あれば）
    return o;
  });
  for (const s of secs) {
    if (s.kind !== 'chorus' && s.kind !== 'final' && s.kind !== 'post') continue;
    const ls = lines.filter((l) => l.sec === s.index);
    if (ls[0]) ls[0].hook = true;
    if (ls.length >= 6) ls[Math.floor(ls.length / 2)].hook = true;
  }

  // --- 場面 ---
  const shots = [];
  const push = (scene, start, end, variant = 0, params = {}, slot = null, extra = null) => {
    if (end - start <= 0.25) return null;
    const sh = Object.assign({ scene, start: +start.toFixed(3), end: +end.toFixed(3), variant, params, slot }, extra || {});
    shots.push(sh);
    return sh;
  };
  const sungIn = (s) => lines.some((l) => l.sec === s.index);
  const withLines = secs.filter((s) => lines.some((l) => l.sec === s.index));
  const bounds = withLines.map((s) => snap(lines.find((l) => l.sec === s.index).start));
  if (!withLines.length) {
    // 歌詞の時刻が無いとき: 音の大きさで場面を割る
    const as = analysis.sections || [];
    if (!as.length) push('city', 0, duration);
    as.forEach((s, i) => push(s.level === 'high' ? 'city' : ['shelf', 'counter', 'genkan', 'handle'][i % 4], s.start, s.end, s.level === 'high' ? i % 2 : 0));
  } else {
    if (withLines[0].kind === 'intro') bounds[0] = 0;   // 歌のあるイントロ: 頭から 1 つの場面にする
    else if (bounds[0] > 0.3) push('shelf', 0, bounds[0], 0, { part: 'intro' }, 'intro');
    else bounds[0] = 0;
    // 物語の差しこみ。2 番の A メロ（玄関）や 2 回目の B メロ（電話）が無い曲では、長い間奏に入れる
    const inserts = [];
    if (!secs.some((s) => s.kind === 'verse' && s.nth >= 2 && sungIn(s))) inserts.push('genkan');
    if (!secs.some((s) => s.kind === 'pre' && s.nth >= 2 && sungIn(s))) inserts.push('phone');
    const story = (from, to) => {
      const use = inserts.splice(0, inserts.length);
      if (!use.length) { push('city', from, to, 2, { part: 0 }); return; }
      let t0 = from;
      use.forEach((sc, k) => {
        const t1 = k + 1 < use.length ? downNear(from + ((to - from) * (k + 1)) / use.length) : to;
        push(sc, t0, t1);
        t0 = t1;
      });
    };
    let dayOpen = null;   // 最後のサビのあとから続いている朝の場面
    withLines.forEach((s, i) => {
      const a = bounds[i];
      const ls = lines.filter((l) => l.sec === s.index);
      const lastEnd = ls[ls.length - 1].end;
      let b = i + 1 < withLines.length ? bounds[i + 1] : duration;
      // 間奏: 歌い終わりに近い小節の頭 rest から次の段まで、何小節あるか
      const rest = downAfter(lastEnd - 0.35);
      const gap = i + 1 < withLines.length && rest !== null && rest - a > 2 ? (b - rest) / barLen : 0;
      const anyGap = gap >= 1.9, longGap = gap >= 5.9;
      const half = (n) => (ls.length >= n ? snap(ls[Math.floor(ls.length / 2)].start) : null);
      const two = (end, h, sceneA, vA, pA, slotA, sceneB, vB, pB, slotB) => {
        if (h && h - a > 2 && end - h > 2) { push(sceneA, a, h, vA, pA, slotA); push(sceneB, h, end, vB, pB, slotB); return true; }
        push(sceneA, a, end, vA, pA, slotA);
        return false;
      };
      if (s.kind === 'intro') push('shelf', a, b, 0, { part: 'intro' }, 'intro');
      else if (s.kind === 'verse' || s.kind === 'pre') {
        const scene = s.kind === 'verse' ? (s.nth === 2 ? 'genkan' : 'counter') : (s.nth === 2 ? 'phone' : 'handle');
        push(scene, a, longGap ? rest : b, 0, {}, s.kind + s.nth);
        if (longGap) story(rest, b);
      } else if (s.kind === 'chorus') {
        const v = (s.nth - 1) % 2;
        const split = two(anyGap ? rest : b, half(fast ? 4 : 6), 'city', v, { part: 0 }, `cho${s.nth}a`, 'city', v, { part: 1 }, `cho${s.nth}b`);
        if (longGap) story(rest, b);
        else if (anyGap) push('city', rest, b, v, { part: split ? 0 : 1 });   // 短い間奏: 同じ街を、ちがう寄りで
      } else if (s.kind === 'post') {
        // 棚の上で、句ごとの振り付け（札つけて → 棚あげて → くるっと回って → はい、しまった！）
        push('shelf', a, anyGap ? rest : b, 0, { part: 'post' }, 'post' + s.nth);
        if (longGap) story(rest, b);
        else if (anyGap) push('city', rest, b, 2, { part: 0 });
      } else if (s.kind === 'bridge') {
        // 3 行までのブリッジで、最後の行に句の時刻があれば、最後の句で「ふり向く → 荷札が降りる」
        const lastL = ls[ls.length - 1];
        const cues = ls.length <= 3 && lastL.phrases && lastL.phrases.length >= 2 ? { cues: [0, 1, 2].map((k) => (ls[k] ? ls[k].start : null)).concat(lastL.phrases[lastL.phrases.length - 1]) } : null;
        push('shelf', a, longGap ? rest : b, 1, { part: 'bridge' }, 'bridge', cues);
        if (longGap) story(rest, b);
      } else if (s.kind === 'final') {
        const h = half(6);
        if (h && h - a > 2 && b - h > 2) two(b, h, 'counter', 1, { pickup: true }, 'finala', 'day', 0, {}, 'finalb');
        else {
          push('counter', a, anyGap ? rest : b, 1, { pickup: true }, 'finala');
          if (anyGap) dayOpen = push('day', rest, b, 0, { call: true }, 'finalb');   // 受け取ったあと、朝の道へ
        }
      } else if (s.kind === 'outro') {
        // アウトロの歌が終わるまでは前の場面の続き、そのあとエンドカード
        let cardAt = Math.min(Math.max(lastEnd + 0.6, a + 1.5), Math.max(a + 0.5, duration - 3.5));
        // 歌のあとに後奏が長く続く曲: エンドカードは最後の 4 小節ほどにして、それまでは朝の場面を続ける
        const want = Math.min(8, Math.max(4.5, barLen * 4));
        if (duration - cardAt > want + 2) cardAt = Math.max(cardAt, downNear(duration - want));
        if (dayOpen) {
          // 朝の場面を切らずに続ける。呼びかけの行でれいに寄り、歌い終わったら引いて歩きにもどる
          const t0 = dayOpen.start, call = ls[0].start;
          dayOpen.cues = [t0, t0 + barLen, call - 0.35, call, downAfter(lastEnd - 0.1) || lastEnd + 0.3].map(r3);
          dayOpen.end = r3(cardAt);
        } else {
          const p = { outro: true };
          if (mv.outro_say !== undefined) p.say = mv.outro_say;   // ふきだしの言葉（'' なら出さない）。曲の設定から
          push('day', a, cardAt, 0, p, 'outro');
        }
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

  // 歌い終わった行のラベルは、次の場面に持ちこさない（場面が替わるところで消す）
  for (const l of lines) {
    const cutAt = shots.map((sh) => sh.start).find((x) => x > l.end - 0.36);
    if (cutAt !== undefined && cutAt < l.end + 1.6) l.cut = cutAt;
  }
  // エンドカードが始まったら歌詞のラベルは消す
  const endShot = shots.find((s) => s.scene === 'end');
  if (endShot) for (const l of lines) if (l.start < endShot.start && l.end + 1.6 > endShot.start) l.cut = Math.min(l.cut || Infinity, endShot.start);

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
      let a = Math.max(0, snap(ls[0].start));
      // サビのすぐ前（1 小節ほど）に呼びかけの行があれば、そこから始める
      const pl = lines[lines.indexOf(ls[0]) - 1];
      if (pl && pl.sec !== c1.index && ls[0].start - pl.start < barLen * 1.3) a = Math.max(0, snap(pl.start));
      a = Math.max(0, a - 0.07);   // 頭の音が欠けないように、小節の頭のわずか手前から
      const lastEnd = ls[ls.length - 1].end;
      const cut = ls.length > 4 ? ls[4].start - 0.12 : lastEnd + 0.8;
      let b = cut;
      if (b - a < 12 && ls.length > 4) b = lastEnd + 0.8;
      // サビを最後まで使うとき、歌い終わりのすぐ近くに場面の切り替わりがあれば、そこで終える
      const near = shots.find((sh) => sh.start > lastEnd - 0.36 && sh.start < lastEnd + 1.2);
      if (near && b === lastEnd + 0.8) b = near.start;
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
  if (!o.timing || !o.analysis || !o.out) { console.error('使い方: node plan.js --timing timing.json --analysis analysis.json --title 曲名 --out plan.json [--clips DIR] [--song 曲の設定.json]'); process.exit(2); }
  const timing = JSON.parse(fs.readFileSync(o.timing, 'utf8'));
  const analysis = JSON.parse(fs.readFileSync(o.analysis, 'utf8'));
  const song = o.song && o.song !== true ? JSON.parse(fs.readFileSync(o.song, 'utf8')) : {};
  const plan = attachClips(build(timing, analysis, { title: o.title || song.title, mv: song.mv }), o.clips);
  fs.writeFileSync(o.out, JSON.stringify(plan, null, 1));
  console.log(`構成表: ${plan.shots.length} 場面, 歌詞 ${plan.lines.length} 行, ${plan.duration.toFixed(1)} 秒, Shorts ${plan.hook.start.toFixed(1)}〜${plan.hook.end.toFixed(1)} 秒 (${plan.hook.from})`);
  for (const s of plan.shots) console.log(`  ${s.start.toFixed(2).padStart(7)} - ${s.end.toFixed(2).padStart(7)}  ${(s.scene + (s.variant ? ':' + s.variant : '')).padEnd(10)} ${(s.slot || '').padEnd(7)} ${Object.keys(s.params || {}).length ? JSON.stringify(s.params) : ''}${s.cues ? ' cues ' + JSON.stringify(s.cues) : ''}`);
  if (plan.clipSources && plan.clipSources.length) console.log('Kling の動画:', plan.clipSources.map((c) => c.slot).join(', '));
}
module.exports = { build, attachClips, kindOf };
