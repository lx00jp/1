/* am0. MV エンジン
 *
 * 1920x1920 の「世界」に場面を描き、横長(1920x1080)と縦長(1080x1920)は
 * その中央を切り出して見せる。大事なものは中央の 1080x1080 (x,y = 420..1500) に置く。
 * 時刻 t を渡すと、その瞬間の絵が必ず同じになる（乱数は種つき、時計は使わない）。
 */
(() => {
  const MV = (window.MV = { defs: {}, inst: {}, pending: [] });

  MV.PAL = {
    ink: '#20224A', night0: '#12142F', night1: '#1C2052', night2: '#2B3170', night3: '#3A3F86',
    lav: '#BDB8FF', lav2: '#8F86E6', mint: '#7FE8D2', pink: '#FF9CCB', yellow: '#FFD666',
    cream: '#FFF6E6', white: '#FFFFFF', red: '#E5484D', skin: '#FFE9DC', tag: '#F2D7A0',
  };
  MV.POSES = ['front_idle', 'front_blink', 'front_smile', 'front_wide', 'front_sing_a', 'front_sing_b', 'front_sing_c',
    'front_yawn', 'front_sad', 'front_wave', 'front_wave2', 'front_yay', 'side_idle', 'side_blink', 'side_step_a',
    'side_step_b', 'side_sing', 'back_idle'];

  // ---------- 小道具 ----------
  const clamp = (MV.clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)));
  MV.lerp = (a, b, t) => a + (b - a) * t;
  MV.prog = (t, a, b) => (b <= a ? (t >= b ? 1 : 0) : clamp((t - a) / (b - a)));
  MV.ease = {
    lin: (t) => t,
    out: (t) => 1 - Math.pow(1 - t, 3),
    in: (t) => t * t * t,
    io: (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2),
    back: (t) => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); },
    bounce: (t) => { const n = 7.5625, d = 2.75; if (t < 1 / d) return n * t * t; if (t < 2 / d) return n * (t -= 1.5 / d) * t + 0.75; if (t < 2.5 / d) return n * (t -= 2.25 / d) * t + 0.9375; return n * (t -= 2.625 / d) * t + 0.984375; },
  };
  MV.rng = (seed) => { let a = (seed >>> 0) || 1; return () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };
  const NS = 'http://www.w3.org/2000/svg';
  MV.svg = (tag, attrs = {}, parent) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (parent) parent.appendChild(e); return e; };
  MV.el = (tag, attrs = {}, parent) => { const e = document.createElement(tag); for (const k in attrs) { if (k === 'style') e.style.cssText = attrs[k]; else if (k === 'text') e.textContent = attrs[k]; else if (k === 'html') e.innerHTML = attrs[k]; else e.setAttribute(k, attrs[k]); } if (parent) parent.appendChild(e); return e; };
  /** 場面の土台になる 1920x1920 の SVG を作る */
  MV.canvas = (root) => MV.svg('svg', { viewBox: '0 0 1920 1920', width: 1920, height: 1920, style: 'position:absolute;left:0;top:0' }, root);

  // ---------- 拍 ----------
  function beatAt(t) {
    const b = MV.plan.beats || [];
    if (b.length < 2) { const per = 0.6; const i = Math.floor(t / per); const ph = t / per - i; return { i, ph, pulse: Math.exp(-ph * 5), per }; }
    let lo = 0, hi = b.length - 1;
    if (t < b[0]) { const per = b[1] - b[0]; const k = Math.floor((t - b[0]) / per); const ph = (t - b[0]) / per - k; return { i: k, ph, pulse: Math.exp(-ph * 5), per }; }
    while (lo < hi) { const m = (lo + hi + 1) >> 1; if (b[m] <= t) lo = m; else hi = m - 1; }
    const per = lo + 1 < b.length ? b[lo + 1] - b[lo] : b[lo] - b[lo - 1];
    const ph = clamp((t - b[lo]) / per, 0, 0.9999);
    return { i: lo, ph, pulse: Math.exp(-ph * 5), per };
  }
  MV.beatAt = beatAt;
  function vocalAt(t) {
    for (const l of MV.plan.lines) { if (t >= l.start - 0.03 && t <= l.end + 0.05) return true; if (l.start > t) break; }
    return false;
  }
  MV.vocalAt = vocalAt;

  // ---------- 午前れい ----------
  const SPR = { w: 810, h: 1050, ax: 405, ay: 969, body: 909 };
  /** れいを 1 人置く。set({x,y,h,...}) の x,y は足もとの位置、h は身長(px)。 */
  MV.rei = (parent, opt = {}) => {
    const d = MV.el('div', { class: 'rei' }, parent);
    const imgs = {};
    const poses = opt.poses || MV.POSES;
    for (const name of poses) {
      const im = new Image();
      im.src = MV.cfg.spriteDir + '/' + name + '.png';
      im.style.visibility = 'hidden';
      d.appendChild(im);
      imgs[name] = im;
      MV.pending.push(im.decode().catch(() => {}));
    }
    let cur = null;
    const st = { x: 960, y: 1300, h: 600, rot: 0, sx: 1, sy: 1, flip: false, o: 1, lift: 0.35, tilt: 0, pose: poses[0] };
    const api = {
      el: d,
      state: st,
      set(o) {
        Object.assign(st, o);
        const s = st.h / SPR.body;
        const pose = imgs[st.pose] ? st.pose : poses[0];
        if (pose !== cur) { if (cur) imgs[cur].style.visibility = 'hidden'; imgs[pose].style.visibility = 'visible'; cur = pose; }
        const fx = st.flip ? -1 : 1;
        const tilt = st.tilt ? ` perspective(1400px) rotateX(${st.tilt}deg)` : '';
        d.style.transform = `translate(${st.x - SPR.ax}px, ${st.y - SPR.ay}px)${tilt} rotate(${st.rot}deg) scale(${s * st.sx * fx}, ${s * st.sy})`;
        d.style.opacity = st.o;
        const L = st.lift; // 0 = 貼りついている、1 = 浮いている
        d.style.filter = L <= 0.01 ? 'none' : `drop-shadow(${(6 * L).toFixed(1)}px ${(26 * L).toFixed(1)}px ${(16 * L).toFixed(1)}px rgba(6,8,36,${(0.5 - 0.12 * L).toFixed(2)}))`;
        d.style.display = st.o <= 0.001 ? 'none' : 'block';
        return api;
      },
    };
    return api.set(opt);
  };
  /** 時刻から自動で表情を決める。kind: 'front' | 'side' | 'walk' */
  MV.autoPose = (kind, t, env) => {
    const blink = ((t * 1000 + 700) % 3400) < 130 || (((t * 1000 + 2100) % 7900) < 120);
    const b = env.beat;
    const half = b.ph < 0.5 ? 0 : 1;
    if (kind === 'walk') return (b.i % 2 === 0) ? 'side_step_a' : 'side_step_b';
    if (kind === 'side') return env.vocal ? (half ? 'side_sing' : 'side_idle') : (blink ? 'side_blink' : 'side_idle');
    if (env.vocal) return ['front_sing_b', 'front_sing_c', 'front_sing_a', 'front_sing_c'][((b.i % 2) * 2 + half) % 4];
    return blink ? 'front_blink' : 'front_idle';
  };
  /** 拍に合わせた「ぴょこ」。sy を返す（1 が通常）。 */
  MV.bop = (env, amt = 0.045) => 1 - amt * env.beat.pulse;

  // ---------- 場面の登録 ----------
  MV.scene = (name, def) => { MV.defs[name] = def; };

  // ---------- 歌詞（ラベルシール） ----------
  const Lyr = { items: [] };
  function splitRows(text, maxChars) {
    const ph = text.split(/[ 　]+/).filter(Boolean);
    const rows = [];
    let cur = '';
    for (const p of ph) {
      if (!cur) cur = p;
      else if ((cur + p).length + 1 <= maxChars) cur += ' ' + p;
      else { rows.push(cur); cur = p; }
    }
    if (cur) rows.push(cur);
    // 2 行のとき、極端に短い行ができたら均す
    if (rows.length === 2 && ph.length > 2) {
      let best = null;
      for (let k = 1; k < ph.length; k++) {
        const a = ph.slice(0, k).join(' '), b = ph.slice(k).join(' ');
        if (a.length > maxChars || b.length > maxChars) continue;
        const d = Math.abs(a.length - b.length);
        if (!best || d < best.d) best = { d, a, b };
      }
      if (best) return [best.a, best.b];
    }
    return rows;
  }
  function buildLyrics() {
    const host = document.getElementById('lyrics');
    host.innerHTML = '';
    Lyr.items = [];
    const wide = MV.cfg.fmt === 'wide';
    const lines = MV.plan.lines;
    lines.forEach((l, i) => {
      const next = lines[i + 1];
      const big = l.kind === 'chorus' || l.kind === 'final';
      const maxChars = wide ? (big ? 16 : 20) : (big ? 9 : 11);
      const rows = splitRows(l.text, maxChars);
      const fs = wide ? (big ? 86 : 68) : (big ? 76 : 64);
      const maxW = wide ? 1640 : 850;
      const box = MV.el('div', { class: 'lyr' }, host);
      const seed = MV.rng(1000 + i * 7);
      const labs = [];
      let n = 0;
      rows.forEach((r, ri) => {
        const cls = 'lab' + (l.kind === 'bridge' ? ' dark' : '') + (l.hook ? ' hook' : '') + (l.kind === 'outro' ? ' soft' : '');
        const lab = MV.el('div', { class: cls, style: `font-size:${fs}px` }, box);
        const chars = [];
        for (const ch of r) {
          const sp = MV.el('span', { class: 'ch', text: ch === ' ' ? '\u2002' : ch }, lab);
          chars.push(sp);
          if (ch !== ' ') n++;
        }
        labs.push({ lab, chars, rot: (seed() - 0.5) * (wide ? 3.2 : 4.4), dx: (seed() - 0.5) * (wide ? 60 : 50), ri });
      });
      let out = Math.max(Math.min(next ? next.start - 0.04 : l.end + 1.6, l.end + 1.6), l.start + 0.6);
      if (l.cut) out = Math.min(out, l.cut);   // エンドカードには歌詞を残さない
      // 行に phrases（空白で区切った句ごとの歌い出し）があれば、字が光る時刻を句ごとに合わせる
      const ph = l.text.split(/[ 　]+/).filter(Boolean);
      let times = null;
      if (Array.isArray(l.phrases) && l.phrases.length === ph.length) {
        times = [];
        ph.forEach((p, j) => {
          const a = l.phrases[j], b = j + 1 < ph.length ? l.phrases[j + 1] : l.end;
          const span = Math.max(0.2, Math.min(b - a, 0.3 * p.length) * 0.92);
          for (let q = 0; q < p.length; q++) times.push(a + (q / p.length) * span);
        });
      }
      Lyr.items.push({ l, box, labs, n, out, fs, maxW, times, fitted: false });
    });
  }
  function layoutLyric(it) {
    // 幅に入らない行は字を小さくし、行を縦に積む
    const wide = MV.cfg.fmt === 'wide';
    let fs = it.fs;
    for (let k = 0; k < 8; k++) {
      let over = false;
      for (const o of it.labs) { o.lab.style.fontSize = fs + 'px'; if (o.lab.offsetWidth > it.maxW) over = true; }
      if (!over) break;
      fs = Math.round(fs * 0.93);
    }
    const lh = fs * 1.42;
    const cx = wide ? 960 : 478;
    // 歌詞の帯は上端をそろえて、行が増えたら下へ伸ばす（主役の足もとにかぶせない）
    const top = wide ? (it.labs.length > 1 ? 826 : 850) : 1246;
    it.labs.forEach((o, i) => {
      const w = o.lab.offsetWidth, h = o.lab.offsetHeight;
      o.x = cx - w / 2 + (it.labs.length > 1 ? o.dx : 0);
      o.y = top + i * lh + (lh - h) / 2;
      o.lab.style.left = o.x + 'px';
      o.lab.style.top = o.y + 'px';
    });
    it.fitted = true;
  }
  function updateLyrics(t) {
    for (const it of Lyr.items) {
      const l = it.l;
      const tin = l.start - 0.08;
      if (t < tin || t >= it.out) { if (it.box.style.display !== 'none') it.box.style.display = 'none'; continue; }
      it.box.style.display = 'block';
      if (!it.fitted) layoutLyric(it);
      const dur = Math.max(0.5, Math.min(l.end - l.start, 7) * 0.92);
      let k = 0;
      const fade = MV.prog(t, it.out - 0.14, it.out);
      for (const o of it.labs) {
        const a = MV.prog(t, tin + o.ri * 0.09, tin + o.ri * 0.09 + 0.24);
        const sc = a <= 0 ? 0 : MV.lerp(0.55, 1, MV.ease.back(a)) * (1 - 0.25 * fade);
        o.lab.style.transform = `rotate(${o.rot * (0.4 + 0.6 * a)}deg) scale(${sc.toFixed(4)})`;
        o.lab.style.opacity = (a <= 0 ? 0 : 1 - fade).toFixed(3);
        for (const sp of o.chars) {
          if (sp.textContent === '\u2002') continue;
          const on = t >= (it.times && it.times[k] !== undefined ? it.times[k] : l.start + (k / Math.max(1, it.n)) * dur) - 0.02;
          k++;
          sp.style.opacity = on ? 1 : 0.3;
        }
      }
    }
  }

  // ---------- Kling の動画を貼る窓 ----------
  const Clip = { img: null, frame: null, cur: '' };
  function buildClip() {
    const host = document.getElementById('clip');
    host.innerHTML = '';
    Clip.frame = MV.el('div', { class: 'clipframe' }, host);
    Clip.img = MV.el('img', {}, Clip.frame);
    Clip.frame.style.display = 'none';
  }
  async function updateClip(t) {
    const clips = MV.plan.clips || [];
    const c = clips.find((c) => t >= c.start && t < c.end);
    if (!c) { Clip.frame.style.display = 'none'; return; }
    const wide = MV.cfg.fmt === 'wide';
    const boxW = wide ? 1500 : 940, boxH = wide ? 844 : 1240;
    const cx = wide ? 960 : 540, cy = wide ? 452 : 700;
    const ar = c.w / c.h;
    let w = boxW, h = w / ar;
    if (h > boxH) { h = boxH; w = h * ar; }
    const lt = t - c.start, dur = c.end - c.start;
    const a = MV.ease.back(MV.prog(lt, 0, 0.3)), z = MV.prog(lt, dur - 0.22, dur);
    Clip.frame.style.display = 'block';
    Clip.frame.style.width = w + 'px';
    Clip.frame.style.height = h + 'px';
    Clip.frame.style.left = cx - w / 2 + 'px';
    Clip.frame.style.top = cy - h / 2 + 'px';
    Clip.frame.style.transform = `rotate(${(c.rot || -1.2) * (1 + z * 6)}deg) scale(${(MV.lerp(0.5, 1, a) * (1 - 0.3 * z)).toFixed(4)}) translateY(${(-z * 300).toFixed(1)}px)`;
    Clip.frame.style.opacity = (1 - z).toFixed(3);
    const idx = Math.min(c.n - 1, Math.max(0, Math.floor(lt * c.rate * MV.plan.fps)));
    const src = `${c.dir}/${String(idx + 1).padStart(5, '0')}.jpg`;
    if (src !== Clip.cur) { Clip.cur = src; Clip.img.src = src; try { await Clip.img.decode(); } catch (e) { /* 欠けたコマは前の絵のまま */ } }
  }

  // ---------- 題字 ----------
  function buildOverlay() {
    const host = document.getElementById('overlay');
    host.innerHTML = '';
    MV.bug = MV.el('div', { class: 'bug', text: 'am0.' }, host);
    MV.titleCard = MV.el('div', { class: 'titlecard' }, host);
    MV.el('div', { class: 't1', text: MV.plan.title || '' }, MV.titleCard);
    MV.el('div', { class: 't2', text: 'am0.' }, MV.titleCard);
  }
  function updateOverlay(t) {
    const tc = MV.plan.titleCard;
    if (!tc || t < tc.start || t >= tc.end) { MV.titleCard.style.display = 'none'; return; }
    const a = MV.ease.back(MV.prog(t, tc.start, tc.start + 0.35)), z = MV.prog(t, tc.end - 0.25, tc.end);
    MV.titleCard.style.display = 'block';
    MV.titleCard.style.opacity = (1 - z).toFixed(3);
    MV.titleCard.style.transform = `translate(-50%,-50%) rotate(${-2 + 2 * a}deg) scale(${MV.lerp(0.6, 1, a).toFixed(4)})`;
  }

  // ---------- 初期化と 1 コマの描画 ----------
  MV.init = async (cfg) => {
    MV.cfg = cfg;
    MV.plan = cfg.plan;
    const wide = cfg.fmt === 'wide';
    const W = wide ? 1920 : 1080, H = wide ? 1080 : 1920;
    document.body.className = cfg.fmt;
    const view = document.getElementById('view');
    view.style.width = W + 'px';
    view.style.height = H + 'px';
    const world = document.getElementById('world');
    world.style.left = (W - 1920) / 2 + 'px';
    world.style.top = (H - 1920) / 2 + 'px';
    world.innerHTML = '';
    MV.inst = {};
    for (const sh of MV.plan.shots) {
      // まだ無い場面は街で代用する。代用どうしは同じ 1 つを使い回す（SVG の id が重ならないように）
      const name = MV.defs[sh.scene] ? sh.scene : 'city';
      if (name !== sh.scene) console.warn('場面がまだありません（街で代用）: ' + sh.scene);
      const key = name + ':' + (sh.variant || 0);
      sh.key = key;
      if (MV.inst[key]) continue;
      const def = MV.defs[name];
      const root = MV.el('div', { class: 'scene', 'data-key': key }, world);
      const env0 = { fmt: cfg.fmt, wide, variant: sh.variant || 0, R: MV.rng(77 + key.length * 13 + (sh.variant || 0)) };
      MV.inst[key] = { root, def, state: def.build(root, env0) || {} };
      root.style.display = 'none';
    }
    buildLyrics();
    buildClip();
    buildOverlay();
    if (cfg.clean) for (const id of ['lyrics', 'overlay', 'clip']) document.getElementById(id).style.display = 'none';
    await document.fonts.ready;
    await Promise.all(MV.pending);
    MV.pending = [];
    return { W, H, duration: MV.plan.duration };
  };

  MV.render = async (t) => {
    const shots = MV.plan.shots;
    let sh = shots[0];
    for (const s of shots) { if (t >= s.start) sh = s; else break; }
    for (const k in MV.inst) MV.inst[k].root.style.display = k === sh.key ? 'block' : 'none';
    const it = MV.inst[sh.key];
    const lt = t - sh.start, dur = sh.end - sh.start;
    const lines = MV.plan.lines.filter((l) => l.start >= sh.start - 0.5 && l.start < sh.end - 0.01);
    const env = {
      t, lt, dur, p: clamp(lt / dur), fmt: MV.cfg.fmt, wide: MV.cfg.fmt === 'wide', variant: sh.variant || 0,
      beat: beatAt(t), vocal: vocalAt(t), lines, shot: sh, params: sh.params || {},
      /** この場面で i 番目に歌われる行の開始（場面の頭からの秒）。無ければ均等割り。
       *  構成表の場面に cues（曲の時刻の並び）があれば、そちらを優先する。 */
      cue: (i, n = 4) => (sh.cues && sh.cues[i] != null ? Math.max(0, sh.cues[i] - sh.start)
        : lines[i] ? Math.max(0, lines[i].start - sh.start) : (dur * (i + 0.15)) / Math.max(n, lines.length || n)),
    };
    // 場面の頭で、ごく軽く寄る（画面は揺らさない）
    const punch = 1 + 0.025 * (1 - MV.ease.out(MV.prog(lt, 0, 0.35)));
    // 場面のあいだ、ゆっくり寄るか引く（1 場面おきに向きを替える）。止まった絵に見せないため
    const k = shots.indexOf(sh);
    const drift = k % 2 === 0 ? 1 + 0.032 * env.p : 1.032 - 0.032 * env.p;
    it.root.style.transform = `scale(${(punch * drift).toFixed(5)})`;
    it.def.update(it.state, lt, env);
    if (MV.cfg.clean) return;   // Kling の開始フレーム用: 歌詞・題字・窓を出さない
    updateLyrics(t);
    updateOverlay(t);
    await updateClip(t);
  };
})();
