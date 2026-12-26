/* 場面: day（最後のサビの後半と、アウトロ）— 晴れた朝の帰り道。全編でここだけが明るい。
 * 開いたビニール傘だけが歩いていく（人は描かない）。れいは持ち手に貼りついたまま。
 * 寄るときは、svg とれいを入れた wrap ごと拡大する。原点は「れいの x・地面の y」
 * （れいの真ん中を原点にすると、地面の線が歌詞の帯まで下がってしまうため）。
 * params.outro のときは、寄ったまま「…」のふきだしで始まり、cue(0) で「あのね」に変わる。
 *   params.say でふきだしの言葉を替える。'' にすると、ふきだしを出さず、歌に合わせて口を動かす。
 * params.call のときは、ふきだしを出さない。cue(2) で寄り、cue(3) の呼びかけの行で口を動かし、cue(4) で引いて歩きにもどる。 */
MV.scene('day', {
  build(root, env) {
    const { svg, PAL, P } = MV;
    const W = env.wide, v = env.variant;
    const O = (a, b) => Object.assign(a, P.ST, b);            // 主線つき
    const UX = 900, GY = 1215, RW = 310, RH = 196;            // 傘の軸の x、地面、傘の半径と高さ
    // uy = 傘のふちの高さ、hy = ふちから持ち手の上端まで。縦長は傘を上げて、れいを大きくする
    const L = W ? { uy: 728, hy: 150, rh: 300, sx: 1330, sy: 590 } : { uy: 650, hy: 228, rh: 340, sx: 1170, sy: 350 };
    const wrap = MV.el('div', { style: `position:absolute;left:0;top:0;width:1920px;height:1920px;transform-origin:${UX}px ${GY}px` }, root);
    const s = MV.canvas(wrap);
    const D = P.defs(s, 'day' + v);
    const grad = (tag, id, at, stops) => {
      const g = svg(tag, Object.assign({ id: `${id}_day${v}` }, at), D.el);
      stops.forEach(([o, c, a = 1]) => svg('stop', { offset: o, 'stop-color': c, 'stop-opacity': a }, g));
      return `url(#${id}_day${v})`;
    };
    const GLOW = '#FFF5C8';
    svg('rect', { x: 0, y: 0, width: 1920, height: 1300, fill: grad('linearGradient', 'sky', { x1: 0, y1: 0, x2: 0, y2: 1 }, [[0, '#84C6EF'], [0.36, '#A9DBF5'], [0.72, '#E3F1F2'], [0.935, '#FFF0CE']]) }, s);

    // 太陽 = 黄色い「0」。うしろに光の円、まわりに光の線（cue(1) でひらく）
    svg('circle', { cx: L.sx, cy: L.sy, r: 340, fill: grad('radialGradient', 'sun', {}, [[0, GLOW], [0.4, GLOW], [1, GLOW, 0]]) }, s);

    // 雲（線なし）。太陽の輪より奥、光の円より手前
    const clouds = [[420, 600, 1, 13], [1560, 480, 0.7, 9], [700, 270, 0.85, 11]].map(([x, y, sc, sp]) => {
      const g = P.g(s, x, y, 0, sc);
      for (const [cx, cy, rx, ry] of [[0, -4, 92, 40], [-70, 10, 58, 30], [72, 12, 64, 30], [-14, -34, 52, 36], [42, -22, 46, 32]]) svg('ellipse', { cx, cy, rx, ry, fill: '#FFFFFF' }, g);
      svg('rect', { x: -124, y: 8, width: 258, height: 34, rx: 17, fill: '#FFFFFF' }, g);
      return { g, x, y, sc, sp };
    });

    const rays = P.g(s, L.sx, L.sy);
    for (let i = 0; i < 12; i++) {
      const n = i % 2 ? 40 : 66;
      svg('path', { d: `M -8 -152 L 8 -152 L 3 ${-152 - n} L -3 ${-152 - n} Z`, transform: `rotate(${i * 30})`, fill: '#FFCB45', stroke: '#FFCB45', 'stroke-width': 8, 'stroke-linejoin': 'round' }, rays);
    }
    P.zero(s, L.sx, L.sy, 100, 122, PAL.yellow, 0.42, GLOW);

    // パステルの建物（奥・手前）。同じ並びを 2 回つなげて、切れ目なく流す
    const TW = 2880;
    const mkRow = (cols, hMin, hMax, lit, seed) => {
      const g = svg('g', {}, s), RR = MV.rng(seed), specs = [];
      let x = 0;
      while (x < TW) { const w = 140 + RR() * 150; specs.push([x, w, hMin + RR() * (hMax - hMin), cols[Math.floor(RR() * 3)], Math.floor(RR() * 1e9)]); x += w + RR() * 26; }
      for (const off of [0, TW]) for (const [bx, w, h, col, sd] of specs) {
        const b = P.building(g, bx + off, GY, Math.min(w, TW - bx), h, col, MV.rng(sd), lit);
        for (const e of b._wins) { e.setAttribute('fill', '#FFFFFF'); e.setAttribute('opacity', 0.7); }
      }
      return g;
    };
    const far = mkRow(['#DAD4F8', '#D2E9E6', '#FBE2D8'], 240, 450, 0.14, 31);
    const mid = mkRow(['#BCB3F0', '#ACD3CE', '#FFC7AE'], 120, 310, 0.24, 57);

    // 道（ここから下は歌詞の帯）と、傘の影
    svg('rect', { x: 0, y: GY, width: 1920, height: 705, fill: '#C9C6E6' }, s);
    svg('rect', { x: 0, y: GY, width: 1920, height: 12, fill: '#A9A5D8' }, s);
    const dashes = svg('g', {}, s);
    for (let i = -1; i < 9; i++) svg('rect', { x: i * 300, y: 1612, width: 150, height: 14, rx: 7, fill: 'rgba(255,255,255,.6)' }, dashes);
    const shadow = P.g(s, UX, GY + 12);
    svg('ellipse', { cx: 0, cy: 0, rx: 280, ry: 24, fill: grad('radialGradient', 'shad', {}, [[0, '#4B478F', 0.45], [1, '#4B478F', 0]]) }, shadow);

    // 開いたビニール傘。原点は「ふちの高さ・軸の位置」
    const um = P.g(s, UX, L.uy);
    const line = (d, w, col, o = 1) => svg('path', { d, fill: 'none', stroke: col, 'stroke-width': w, 'stroke-linecap': 'round', 'stroke-linejoin': 'round', opacity: o }, um);
    const shaft = `M 0 ${-RH + 8} L 0 ${L.hy}`;
    line(shaft, 14, PAL.ink); line(shaft, 5, '#EEF1FF');
    line('M 0 -64 L -150 -120 M 0 -64 L 150 -120', 4, PAL.ink, 0.4);
    const ends = [-RW, -RW * 0.68, -RW * 0.25, RW * 0.25, RW * 0.68, RW];   // 骨の先
    let rim = '';
    for (let i = 5; i > 0; i--) rim += ` Q ${(ends[i] + ends[i - 1]) / 2} ${-(ends[i] - ends[i - 1]) * 0.22} ${ends[i - 1]} 0`;
    svg('path', O({ d: `M ${-RW} 0 C ${-RW} ${-RH * 1.333} ${RW} ${-RH * 1.333} ${RW} 0${rim} Z`, fill: 'rgba(226,241,255,.55)' }), um);
    for (const x of ends.slice(1, 5)) line(`M 0 ${-RH} Q ${x * 0.96} ${-RH * 0.94} ${x} 0`, 5, PAL.ink, 0.5);
    line(`M ${-RW * 0.74} ${-RH * 0.36} Q ${-RW * 0.62} ${-RH * 0.84} ${-RW * 0.26} ${-RH * 0.9}`, 13, '#FFFFFF', 0.85);
    svg('rect', O({ x: -8, y: -RH - 38, width: 16, height: 46, rx: 8, fill: '#FFFFFF' }), um);
    const hd = `M 0 ${L.hy} L 0 ${L.hy + 138} C 0 ${L.hy + 200} 84 ${L.hy + 200} 84 ${L.hy + 138} L 84 ${L.hy + 114}`;
    line(hd, 46, PAL.ink); line(hd, 30, '#FFFFFF');
    // 傘の上のきらめき（cue(1) から）
    const sparks = [[-196, -78, 26], [-52, -150, 18], [96, -100, 30], [214, -46, 20], [-262, -22, 15]].map(([x, y, r], i) => {
      const g = P.spark(um, x, y, r);
      for (const [k, val] of [['stroke', PAL.ink], ['stroke-width', 5], ['stroke-linejoin', 'round']]) g.firstChild.setAttribute(k, val);
      return { g, x, y, ph: i * 1.7, sp: 2.2 + (i % 3) * 0.6 };
    });

    // ふきだし（れいの右上）。原点は真ん中
    const bub = P.g(s, 0, 0);
    const bpath = svg('path', O({ d: '', fill: '#FFFFFF' }), bub);
    const mkT = (t, size) => { const e = svg('text', { x: 0, y: size * 0.36, 'text-anchor': 'middle', 'font-family': '"Zen Maru Gothic", sans-serif', 'font-weight': 900, 'font-size': size, fill: PAL.ink }, bub); e.textContent = t; return e; };
    const tDots = mkT('…', 58), tAno = mkT('あのね', 46);
    const bd = (hw) => `M ${-hw + 30} -46 H ${hw - 30} Q ${hw} -46 ${hw} -16 V 16 Q ${hw} 46 ${hw - 30} 46 H ${-hw + 66} L ${-hw + 16} 82 L ${-hw + 34} 46 H ${-hw + 30} Q ${-hw} 46 ${-hw} 16 V -16 Q ${-hw} -46 ${-hw + 30} -46 Z`;

    const rei = MV.rei(wrap, { x: UX, y: L.uy + L.hy + 134, h: L.rh, lift: 0 });
    return { L, UX, TW, wrap, rays, clouds, far, mid, dashes, shadow, um, sparks, bub, bpath, tDots, tAno, bd, rei };
  },

  update(st, lt, env) {
    const { P, prog, ease, lerp } = MV;
    const L = st.L, b = env.beat, tt = env.t, out = !!env.params.outro, call = !!env.params.call, say = env.params.say;
    const c0 = env.cue(0), c1 = env.cue(1), c2 = env.cue(2), c3 = env.cue(3);
    const back = call ? ease.io(prog(lt, env.cue(4), env.cue(4) + 1.2)) : 0;   // 1 = 引いて、歩きにもどった

    // 左へ歩くので、景色は右へゆっくり流れる（アウトロへ続くように、曲の時刻で動かす）
    const sc = (sp) => ((tt * sp) % st.TW) - st.TW;
    st.far.setAttribute('transform', `translate(${sc(10).toFixed(2)} 0)`);
    st.mid.setAttribute('transform', `translate(${sc(26).toFixed(2)} 0)`);
    st.dashes.setAttribute('transform', `translate(${((tt * 220) % 300).toFixed(2)} 0)`);
    for (const c of st.clouds) P.move(c.g, ((c.x + tt * c.sp) % 2500) - 290, c.y, 0, c.sc);

    // 太陽の光の線は cue(1) でひらいて、ゆっくり回る
    const rk = out ? 1 : ease.back(prog(lt, c1, c1 + 0.5));
    P.move(st.rays, L.sx, L.sy, tt * 7, Math.max(0, rk) * (1 + 0.04 * b.pulse));
    st.rays.setAttribute('display', rk <= 0.001 ? 'none' : 'inline');

    // 傘: cue(0) で右から入り、1.2 秒で真ん中に落ち着く。歩く拍に合わせて小さく上下し、わずかに傾く
    const t0 = Math.min(c0, 1);
    const e = out ? 1 : ease.out(prog(lt, t0, t0 + 1.2));
    const step = (b.i + b.ph) * Math.PI;
    const ux = st.UX + (1 - e) * 1500, uy = L.uy + Math.sin(step * 2) * 5, tilt = Math.sin(step) * 1.2 - (1 - e) * 7;
    P.move(st.um, ux, uy, tilt);
    P.move(st.shadow, ux + 16, 1227, 0, 1 - Math.sin(step * 2) * 0.03, 1);
    const sk = out ? 1 : prog(lt, c1 + 0.1, c1 + 0.5);
    for (const q of st.sparks) {
      const k = 0.5 + 0.5 * Math.sin(tt * q.sp + q.ph);
      P.move(q.g, q.x, q.y, k * 24 - 12, sk * (0.25 + 0.75 * k * k));
      q.g.setAttribute('display', sk <= 0 ? 'none' : 'inline');
    }

    // 寄り: cue(2) から 1 秒で 1.45 倍
    const z = out ? 1.45 : lerp(1, 1.45, ease.io(prog(lt, c2, c2 + 1)) * (1 - back));
    st.wrap.style.transform = `scale(${z.toFixed(4)})`;

    // れい: 持ち手の上。はじめは進むほうを見ていて、cue(2) でこっちを向く（すぐ 1 回まばたき）。cue(3) で 6° かしげる
    const r = (tilt * Math.PI) / 180, hl = L.hy + 134;
    const rx = ux - hl * Math.sin(r), ry = uy + hl * Math.cos(r);
    const blink = ((tt * 1000 + 700) % 3400) < 130;
    const tf = c2 + 0.3;
    let pose, rot = tilt, hop = 0, pop = 0;
    if (out) {
      const k = prog(lt, c0, c0 + 0.32);
      pose = lt >= c0 ? (say === '' && env.vocal ? MV.autoPose('front', tt, env) : 'front_smile') : (blink ? 'front_blink' : 'front_idle');
      rot += 6; hop = Math.sin(k * Math.PI) * 16;
    } else if (lt < tf || back > 0.25) pose = blink ? 'side_blink' : 'side_idle';
    else {
      pose = (lt - tf > 0.42 && lt - tf < 0.56) || blink ? 'front_blink' : 'front_idle';
      if (call && lt >= c3) { pose = env.vocal ? MV.autoPose('front', tt, env) : 'front_smile'; hop = Math.sin(prog(lt, c3, c3 + 0.32) * Math.PI) * 16; }
      rot += 6 * ease.back(prog(lt, c3, c3 + 0.35)) * (1 - back);
      pop = Math.exp(-(lt - tf) * 9);
    }
    st.rei.set({ pose, x: rx, y: ry - hop, h: L.rh, rot, sx: 1 + 0.07 * pop, sy: 1 - 0.05 * pop, lift: 0 });

    // ふきだし: cue(3) で「…」。アウトロでは cue(0) で「あのね」に変わる
    const ano = out && lt >= c0;
    let bk = out ? (ano ? lerp(0.6, 1, ease.back(prog(lt, c0, c0 + 0.3))) : 1) : ease.back(prog(lt, c3 + 0.25, c3 + 0.55));
    if (call || say === '') bk = 0;
    if (say && st.tAno.textContent !== say) st.tAno.textContent = say;
    const hw = ano ? Math.max(100, 31 + 23 * st.tAno.textContent.length) : 64;
    st.bpath.setAttribute('d', st.bd(hw));
    st.tDots.setAttribute('display', ano ? 'none' : 'inline');
    st.tAno.setAttribute('display', ano ? 'inline' : 'none');
    P.move(st.bub, rx + L.rh * 0.22 + 40 + hw, ry - L.rh * 0.8 + Math.sin(tt * 2.4) * 3, -3, Math.max(0, bk));
    st.bub.setAttribute('display', bk <= 0.001 ? 'none' : 'inline');
  },
});
