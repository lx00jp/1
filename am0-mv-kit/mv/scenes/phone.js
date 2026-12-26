/* 場面: phone（2 回目のサビ前）— 夕方の家。机の上のスマホに、わすれものセンターから電話がくる。
 * 鳴る → 「お探しの傘かも」 → 「どんな絵ですか？」 → うまく言えない（ぼんやりした絵）と、本物のれい。
 * 重なりの順: 背景の SVG → れい → スマホとふきだしの SVG。れいはスマホの上のふちから顔を出す。
 */
MV.scene('phone', {
  build(root, env) {
    const { svg, PAL, P } = MV, W = env.wide, INK = PAL.ink, ST = P.ST, R = env.R;
    for (const f of ['700 40px "Zen Maru Gothic"', '900 40px "Zen Maru Gothic"']) MV.pending.push(document.fonts.load(f, '字').catch(() => {}));
    const text = (p, str, x, y, size, o) => {
      const e = svg('text', Object.assign({ x, y, 'font-size': size, 'font-family': '"Zen Maru Gothic", sans-serif', 'font-weight': 900, 'text-anchor': 'middle', fill: INK }, o), p);
      e.textContent = str;
      return e;
    };
    // 置き場所（横長 / 縦長）。b1, b2 = [しっぽの先 x, y, ふきだしの中心 x, y]
    const L = W
      ? { yT: 560, ph: [960, 893, 1], win: 1290, lamp: 240, b1: [806, 668, 586, 630], b2: [786, 884, 556, 864], th: [1362, 722], tr: [[1326, 896, 20], [1376, 950, 14], [1422, 990, 9]], wal: [520, 1094, 1], rh: 280 }
      : { yT: 400, ph: [900, 834, 1.18], win: 1140, lamp: 300, b1: [800, 462, 716, 238], b2: [836, 474, 684, 398], th: [1292, 712], tr: [[1272, 874, 18], [1252, 926, 13], [1240, 968, 8]], wal: [572, 1092, 0.8], rh: 320 };
    const [PX, PY, PS] = L.ph, yT = L.yT;

    const s = MV.canvas(root), D = P.defs(s, 'phone' + env.variant);
    const grad = (id, stops) => { const g = svg('linearGradient', { id, x1: 0, y1: 0, x2: 0, y2: 1 }, D.el); stops.forEach(([o, c]) => svg('stop', { offset: o, 'stop-color': c }, g)); return `url(#${id})`; };
    // 壁と窓（線なし）。窓の外は夕ぐれ
    svg('rect', { x: 0, y: 0, width: 1920, height: yT, fill: '#1C2052' }, s);
    const wy = yT - 30, wh = W ? 400 : 300;
    svg('rect', { x: L.win - 16, y: wy - wh - 16, width: 352, height: wh + 16, rx: 8, fill: '#0E1030' }, s);
    svg('rect', { x: L.win, y: wy - wh, width: 320, height: wh, fill: grad('dusk_phone' + env.variant, [[0, '#2A2F78'], [0.5, '#7A5AA8'], [0.86, '#FF9CCB'], [1, '#FFC9A0']]) }, s);
    for (let x = L.win; x < L.win + 310;) { const w = 34 + R() * 40, h = 16 + R() * 44; svg('rect', { x, y: wy - h, width: Math.min(w, L.win + 320 - x), height: h, fill: '#2B2468' }, s); x += w + 2; }
    svg('rect', { x: L.win + 153, y: wy - wh, width: 14, height: wh, fill: '#0E1030' }, s);
    svg('rect', { x: L.win - 34, y: wy, width: 388, height: 16, rx: 6, fill: '#4A50A8' }, s);
    // 机（下のほうは歌詞の帯）と、スタンドの明かり
    svg('rect', { x: 0, y: yT, width: 1920, height: 1920 - yT, fill: '#33295F' }, s);
    svg('rect', { x: 0, y: yT, width: 1920, height: 12, fill: '#6A58A8' }, s);
    svg('rect', { x: 0, y: 1640, width: 1920, height: 280, fill: 'rgba(8,10,44,.3)' }, s);
    const lampGlow = svg('ellipse', { cx: L.lamp, cy: yT + 110, rx: 640, ry: 560, fill: D.glow }, s);
    const lamp = P.g(s, L.lamp, yT + 190);
    svg('path', { d: 'M 0 0 V -150', fill: 'none', stroke: INK, 'stroke-width': 16, 'stroke-linecap': 'round' }, lamp);
    svg('ellipse', Object.assign({ cx: 0, cy: 0, rx: 62, ry: 20, fill: PAL.lav2 }, ST), lamp);
    svg('path', Object.assign({ d: 'M -56 -236 H 56 L 92 -120 H -92 Z', fill: '#FFE9A8' }, ST), lamp);
    // 財布と「受付票」
    const wal = P.g(s, L.wal[0], L.wal[1], -9, L.wal[2]);
    const slip = P.g(wal, 6, -84, 5);
    svg('rect', Object.assign({ x: -78, y: -52, width: 156, height: 130, rx: 8, fill: PAL.cream }, ST), slip);
    text(slip, '受付票', 0, -6, 36, { 'font-weight': 700 });
    svg('rect', Object.assign({ x: -118, y: -64, width: 236, height: 148, rx: 24, fill: PAL.pink }, ST), wal);
    svg('path', { d: 'M -104 -30 H 104', fill: 'none', stroke: INK, 'stroke-width': 4, 'stroke-dasharray': '10 10', 'stroke-linecap': 'round', opacity: 0.5 }, wal);
    svg('path', Object.assign({ d: 'M 118 -6 H 78 Q 62 -6 62 10 Q 62 26 78 26 H 118 Z', fill: '#FFC2DE' }, ST), wal);
    svg('circle', { cx: 86, cy: 10, r: 7, fill: PAL.yellow, stroke: INK, 'stroke-width': 4 }, wal);
    // 画面の明かりと、スマホの影
    const scrGlow = svg('ellipse', { cx: PX, cy: PY, rx: 330 * PS, ry: 430 * PS, fill: D.glowc }, s);
    const shadow = svg('rect', { x: -165, y: -295, width: 330, height: 590, rx: 46, fill: 'rgba(8,10,44,.42)' }, s);

    const rei = MV.rei(root, { x: PX, y: PY, h: L.rh, o: 0 });
    const s2 = MV.canvas(root);

    // スマホ（原点はまん中。330 x 590）
    const ph = P.g(s2, PX, PY, 6, PS);
    svg('rect', Object.assign({ x: -165, y: -295, width: 330, height: 590, rx: 46, fill: '#2B3170' }, ST), ph);
    svg('rect', { x: -151, y: -281, width: 302, height: 562, rx: 34, fill: grad('scr_phone' + env.variant, [[0, '#DCD7FF'], [1, '#BDF3E6']]) }, ph);
    text(ph, '着信', 4, -184, 34, { 'font-weight': 700, 'letter-spacing': 8, opacity: 0.75 });
    text(ph, 'わすれもの', 0, -94, 56);
    text(ph, 'センター', 0, -26, 56);
    const dots = [-30, 0, 30].map((x) => svg('circle', { cx: x, cy: 36, r: 8, fill: INK }, ph));
    const halo = svg('circle', { cx: 76, cy: 184, r: 48, fill: 'none', stroke: '#3CCB7F', 'stroke-width': 6 }, ph);
    const btn = [['#E5484D', -76, 0], ['#3CCB7F', 76, -135]].map(([c, x, r]) => {
      const g = P.g(ph, x, 184);
      svg('circle', Object.assign({ r: 48, fill: c }, ST, { 'stroke-width': 6 }), g);
      svg('path', { d: 'M -19 8 Q 0 -14 19 8', fill: 'none', stroke: '#FFFFFF', 'stroke-width': 12, 'stroke-linecap': 'round', transform: `rotate(${r})` }, g);
      return g;
    });
    const sleep = svg('g', {}, ph);   // 鳴る前は、画面が暗い
    svg('rect', { x: -151, y: -281, width: 302, height: 562, rx: 34, fill: '#171A45' }, sleep);
    svg('path', { d: 'M -151 -110 L 151 -236 V -150 L -151 6 Z', fill: 'rgba(255,255,255,.06)' }, sleep);
    svg('circle', { cx: 0, cy: -258, r: 9, fill: INK }, ph);
    // 鳴っているしるし（上の角から広がる弧）
    const arcs = [0, 1, 2, 3, 4, 5].map(() => svg('path', { fill: 'none', stroke: PAL.yellow, 'stroke-width': 9, 'stroke-linecap': 'round' }, s2));

    // ふきだし。原点はしっぽの先なので、そこからふくらむ
    const bubble = ([tx, ty, cx, cy], w, h) => {
      const g = P.g(s2, tx, ty), x = cx - tx, y = cy - ty, n = Math.hypot(x, y), ux = (-y / n) * 26, uy = (x / n) * 26;
      const tail = `M 0 0 L ${x + ux} ${y + uy} L ${x - ux} ${y - uy} Z`;
      svg('path', Object.assign({ d: tail, fill: '#FFFFFF' }, ST), g);
      svg('rect', Object.assign({ x: x - w / 2, y: y - h / 2, width: w, height: h, rx: Math.min(46, h / 2), fill: '#FFFFFF' }, ST), g);
      svg('path', { d: tail, fill: '#FFFFFF', transform: `translate(${x * 0.2} ${y * 0.2}) scale(0.8)` }, g);
      return { g, c: P.g(g, x, y), tx, ty };
    };
    const b1 = bubble(L.b1, 296, 190), b2 = bubble(L.b2, 412, 112);
    // 1 つめ: たたんだ傘の絵と「？」
    const ic = P.g(b1.c, -62, 4, 24);
    svg('path', Object.assign({ d: 'M -15 -34 Q -24 30 0 62 Q 24 30 15 -34 Z', fill: '#DCE8FF' }, ST, { 'stroke-width': 6 }), ic);
    svg('path', { d: 'M 0 62 V 76 M 0 -34 V -58 q 0 -18 -16 -18 q -16 0 -16 16', fill: 'none', stroke: INK, 'stroke-width': 13, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }, ic);
    svg('path', { d: 'M 0 -36 V -58 q 0 -18 -16 -18 q -16 0 -16 16', fill: 'none', stroke: '#FFFFFF', 'stroke-width': 5, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }, ic);
    text(b1.c, '？', 62, 38, 104, { fill: '#E86AA6' });
    text(b2.c, 'どんな絵ですか？', 0, 15, 42);

    // 考えごとのふきだし（雲）と、ぼんやりした絵。点線の絵は 3 枚を入れ替えてゆらす
    const trail = L.tr.map(([x, y, r]) => { const g = P.g(s2, x, y); svg('circle', Object.assign({ r, fill: '#FFFFFF' }, ST), g); return g; });
    const cloud = P.g(s2, L.th[0], L.th[1]);
    const puffs = [[-96, 18, 62], [-52, -56, 70], [34, -72, 76], [106, -18, 66], [84, 58, 60], [4, 78, 66], [-70, 66, 56], [0, 0, 96]];
    for (const pad of [7, 0]) for (const [x, y, r] of puffs) svg('circle', { cx: x, cy: y, r: r + pad, fill: pad ? INK : '#FFFFFF' }, cloud);
    const doodle = [0, 1, 2].map(() => {
      const g = svg('g', { fill: 'none', stroke: '#8085C6', 'stroke-width': 7, 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'stroke-dasharray': '16 13' }, cloud);
      const p = (d) => svg('path', { d: d.replace(/-?\d+/g, (n) => (+n + (R() - 0.5) * 12).toFixed(1)) }, g);   // 数字をすこしずつずらす
      p('M -44 70 L -72 66 C -104 -18 -76 -92 0 -92 C 76 -92 104 -18 72 66 L 44 70');   // おかっぱ
      p('M -42 -2 Q -44 62 0 66 Q 44 62 42 -2 Q 0 -16 -42 -2');                          // 顔と前髪
      p('M 6 -94 Q 0 -132 30 -128 Q 50 -120 36 -104');                                    // くるん
      return g;
    });
    return { L, PX, PY, PS, lampGlow, scrGlow, shadow, rei, ph, dots, halo, btn, sleep, arcs, b1, b2, trail, cloud, doodle };
  },

  update(st, lt, env) {
    const { P, prog, lerp, ease, clamp } = MV, { L, PX, PY, PS } = st, b = env.beat;
    const c0 = env.cue(0), c1 = env.cue(1), c2 = env.cue(2), c3 = env.cue(3);
    const show = (e, on) => { e.style.display = on ? '' : 'none'; };
    const K = Math.cos(Math.PI / 30), S = Math.sin(Math.PI / 30);
    const toW = (x, y) => [PX + (x * K - y * S) * PS, PY + (x * S + y * K) * PS];   // スマホの上の位置 → 世界の位置

    // 鳴っているあいだ、拍ごとにぶるっとふるえる
    const ring = lt >= c0 && lt < c1, awake = prog(lt, c0 - 0.14, c0), talk = prog(lt, c1, c1 + 0.3);
    const vib = ring ? b.pulse : 0;
    const vx = 6 * vib * Math.sin(lt * 88), vr = 6 + 1.5 * vib * Math.sin(lt * 71 + 1);
    P.move(st.ph, PX + vx, PY, vr, PS);
    st.shadow.setAttribute('transform', `translate(${(PX + vx + 14).toFixed(2)} ${PY + 20}) rotate(${vr.toFixed(3)}) scale(${PS})`);
    st.sleep.setAttribute('opacity', (1 - awake).toFixed(3));
    st.scrGlow.setAttribute('opacity', (awake * (0.7 + 0.3 * vib)).toFixed(3));
    st.lampGlow.setAttribute('opacity', (0.85 + 0.05 * Math.sin(lt * 1.7)).toFixed(3));
    st.dots.forEach((e, i) => e.setAttribute('opacity', ring ? (Math.floor(b.ph * 3) === i ? 0.9 : 0.25) : 0.25));
    // 出ると、緑のボタンは消えて、赤がまん中に寄る
    P.move(st.btn[0], lerp(-76, 0, ease.io(talk)), 184, 0, 1);
    P.move(st.btn[1], 76, 184, 0, (1 - talk) * (1 + 0.1 * vib));
    st.halo.setAttribute('r', (48 + 30 * b.ph).toFixed(1));
    st.halo.setAttribute('opacity', ring ? (0.8 * (1 - b.ph)).toFixed(3) : 0);
    st.arcs.forEach((e, i) => {
      const side = i < 3 ? -1 : 1, n = i % 3, r = 30 + n * 30 + 46 * ease.out(b.ph);
      const [cx, cy] = toW(side * 150, -282), a0 = (side < 0 ? 225 : 315) + 6, a1 = (a0 - 34) * Math.PI / 180, a2 = (a0 + 34) * Math.PI / 180;
      show(e, ring);
      e.setAttribute('d', `M ${(cx + r * Math.cos(a1)).toFixed(1)} ${(cy + r * Math.sin(a1)).toFixed(1)} A ${r.toFixed(1)} ${r.toFixed(1)} 0 0 1 ${(cx + r * Math.cos(a2)).toFixed(1)} ${(cy + r * Math.sin(a2)).toFixed(1)}`);
      e.setAttribute('opacity', (clamp(1.2 - b.ph * 1.2 - n * 0.22) * clamp(b.ph * 8)).toFixed(3));
    });

    // ふきだし 2 つ（しっぽの先からふくらむ）
    [[st.b1, c1], [st.b2, c2]].forEach(([o, c], i) => {
      const a = prog(lt, c, c + 0.32);
      show(o.g, a > 0);
      P.move(o.g, o.tx, o.ty + 3 * Math.sin(lt * 1.8 + i * 2), (1 - ease.out(a)) * (i ? 10 : -10) + 1.2 * Math.sin(lt * 1.3 + i), ease.back(a));
    });

    // うまく言えない: 雲のふきだしと、ぼんやりした点線の絵
    const q = lt - c3;
    st.trail.forEach((g, i) => { const a = prog(q, i * 0.09, i * 0.09 + 0.2); show(g, a > 0); P.move(g, L.tr[i][0], L.tr[i][1] + 3 * Math.sin(lt * 2.2 + i), 0, ease.back(a)); });
    const ca = prog(q, 0.26, 0.62);
    show(st.cloud, ca > 0);
    P.move(st.cloud, L.th[0], L.th[1] + 5 * Math.sin(lt * 1.5), 2 * Math.sin(lt * 1.1), ease.back(ca) * (env.wide ? 1 : 0.9));
    st.doodle.forEach((g, i) => {
      show(g, Math.floor(lt * 5) % 3 === i);
      g.setAttribute('transform', `translate(${(4 * Math.sin(lt * 3.1)).toFixed(2)} ${(3 * Math.sin(lt * 4.3)).toFixed(2)}) rotate(${(5 * Math.sin(lt * 2.6)).toFixed(2)}) scale(${(1 + 0.04 * Math.sin(lt * 3.7)).toFixed(4)})`);
    });

    // れい: スマホのうしろから、しょんぼり顔を出す。次の拍で、まばたき
    const up = ease.back(prog(q, 0.3, 0.8)), h = L.rh;
    const [rx, ry] = toW(72, -295 + (0.53 + 0.56 * (1 - up)) * h / PS);
    const b0 = MV.beatAt(env.t - lt + c3 + 0.85).i, blink = b.i > b0 && (b.i - b0) % 4 === 1 && b.ph * b.per < 0.17;
    st.rei.set({ x: rx, y: ry, h, rot: 6, lift: 0, o: q > 0.28 ? 1 : 0, sx: 1, sy: MV.bop(env, 0.03), pose: blink ? 'front_blink' : 'front_sad' });
  },
});
