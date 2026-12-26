/* 場面: city（サビ）— 夜の街を、れいが左へ歩いていく。
 * variant 0 = 1 回目のサビ（紺）、1 = 2 回目（雨）、2 = 夜明け前。
 *
 * この場面がほかの場面の手本。構図のきまり:
 *   - 主役は x 470..1450, y 470..1215 に置く（横長でも縦長でも切れない）。
 *   - y 1230..1420 は歌詞が乗る帯。地面や机など、静かな面だけにする。
 *   - 世界の上下左右の残りは、背景をそのまま延ばして埋める。
 */
MV.scene('city', {
  build(root, env) {
    const { svg, PAL, P } = MV;
    const v = env.variant;
    const R = env.R;
    // 寄りの構図(part 1)のために、地面の線を軸にして全体を拡大できる入れ物を 1 つ挟む
    const wrap = MV.el('div', { style: 'position:absolute;left:0;top:0;width:1920px;height:1920px;transform-origin:930px 1215px' }, root);
    const s = MV.canvas(wrap);
    const D = P.defs(s, 'city' + v);
    const skyTop = ['#12142F', '#0F1A33', '#1B1840'][v], skyBot = ['#353B8A', '#2A4A7A', '#7A5AA8'][v];
    const d = svg('defs', {}, s);
    const sky = svg('linearGradient', { id: 'sky_city' + v, x1: 0, y1: 0, x2: 0, y2: 1 }, d);
    svg('stop', { offset: 0, 'stop-color': skyTop }, sky);
    svg('stop', { offset: 0.72, 'stop-color': skyBot }, sky);
    svg('stop', { offset: 1, 'stop-color': v === 2 ? '#FFB3A0' : skyBot }, sky);
    svg('rect', { x: 0, y: 0, width: 1920, height: 1300, fill: `url(#sky_city${v})` }, s);

    // 「0」の月
    const moon = P.g(s, 1300, 600);
    svg('circle', { cx: 0, cy: 0, r: 330, fill: D.glowc }, moon);
    svg('ellipse', { cx: 0, cy: 0, rx: 112, ry: 142, fill: 'none', stroke: D.holo, 'stroke-width': 46 }, moon);

    // 星
    const stars = [];
    for (let i = 0; i < 46; i++) {
      const x = R() * 1920, y = R() * 980, r = 2 + R() * 3.5;
      stars.push({ e: svg('circle', { cx: x, cy: y, r, fill: '#FFFFFF' }, s), ph: R() * 6.28, sp: 0.6 + R() * 1.6 });
    }
    const sparks = [];
    for (let i = 0; i < 7; i++) sparks.push({ g: P.spark(s, 200 + R() * 1500, 120 + R() * 700, 14 + R() * 16), ph: R() * 6.28, x: 0, y: 0 });

    // ビル（奥・手前）。同じ並びを 2 回つなげて、切れ目なく流す
    const TW = 2880;
    const mkRow = (baseY, body, hMin, hMax, lit) => {
      const g = svg('g', {}, s);
      const RR = MV.rng(Math.floor(baseY * 7 + hMax));
      const specs = [];
      let x = 0;
      while (x < TW) { const w = 130 + RR() * 150; specs.push([x, w, hMin + RR() * (hMax - hMin), Math.floor(RR() * 1e9)]); x += w + 6 + RR() * 30; }
      for (const off of [0, TW]) for (const [bx, w, h, sd] of specs) P.building(g, bx + off, baseY, Math.min(w, TW - bx), h, body, MV.rng(sd), lit);
      return g;
    };
    const far = mkRow(1215, ['#232869', '#1F3566', '#4A3F8F'][v], 260, 560, 0.2);
    const mid = mkRow(1215, ['#191C4B', '#16284E', '#2F2A6B'][v], 150, 380, 0.34);

    // 高架と電車
    svg('rect', { x: 0, y: 1034, width: 1920, height: 26, fill: '#0E1030' }, s);
    for (let x = 80; x < 1920; x += 380) svg('rect', { x, y: 1060, width: 30, height: 160, fill: '#0E1030' }, s);
    const train = svg('g', {}, s);
    for (let c = 0; c < 4; c++) {
      const cg = P.g(train, c * 452, 0);
      svg('rect', Object.assign({ x: 0, y: -128, width: 440, height: 126, rx: 26, fill: PAL.cream }, P.ST), cg);
      svg('rect', { x: 4, y: -44, width: 432, height: 16, fill: PAL.mint }, cg);
      for (let w = 0; w < 4; w++) svg('rect', Object.assign({ x: 34 + w * 98, y: -106, width: 76, height: 50, rx: 10, fill: '#FFD98A' }, P.ST, { 'stroke-width': 5 }), cg);
    }

    // 地面（ここから下は歌詞の帯）
    svg('rect', { x: 0, y: 1215, width: 1920, height: 705, fill: ['#15183E', '#12203E', '#231F52'][v] }, s);
    svg('rect', { x: 0, y: 1215, width: 1920, height: 12, fill: ['#4A50A8', '#3E6C9C', '#8A6CC0'][v] }, s);
    const dashes = svg('g', {}, s);
    for (let i = -1; i < 9; i++) svg('rect', { x: i * 300, y: 1500, width: 150, height: 14, rx: 7, fill: 'rgba(255,255,255,.16)' }, dashes);

    // 街灯（手前）
    const lamps = svg('g', {}, s);
    const lampEls = [0, 1, 2].map(() => P.lamp(lamps, 0, 1215, D));

    // 雨（variant 1）
    const rain = [];
    if (v === 1) {
      const rg = svg('g', { stroke: 'rgba(200,225,255,.42)', 'stroke-width': 4, 'stroke-linecap': 'round' }, s);
      for (let i = 0; i < 70; i++) rain.push({ e: svg('line', { x1: 0, y1: 0, x2: -14, y2: 46 }, rg), x: R() * 2100, y: R() * 1300, sp: 900 + R() * 500 });
    }

    // あとに残る星のシール
    const trailG = svg('g', {}, s);
    const trail = [];
    for (let i = 0; i < 6; i++) trail.push(P.star(trailG, 0, 0, 26, [PAL.yellow, PAL.mint, PAL.pink][i % 3], i * 20));

    const rei = MV.rei(wrap, { x: 930, y: 1213, h: 560 });
    return { stars, sparks, far, mid, train, dashes, lampEls, rain, trail, rei, TW, moon, wrap };
  },

  update(st, lt, env) {
    const { P } = MV;
    const t = env.t;
    for (const s of st.stars) s.e.setAttribute('opacity', (0.45 + 0.55 * Math.abs(Math.sin(t * s.sp + s.ph))).toFixed(3));
    for (const s of st.sparks) { const k = 0.5 + 0.5 * Math.sin(t * 2.2 + s.ph); s.g.setAttribute('opacity', (k * k).toFixed(3)); }
    // れいは左へ歩くので、景色は右へ流れる
    const sc = (speed) => ((lt * speed) % st.TW) - st.TW;
    st.far.setAttribute('transform', `translate(${sc(26).toFixed(2)} 0)`);
    st.mid.setAttribute('transform', `translate(${sc(74).toFixed(2)} 0)`);
    st.dashes.setAttribute('transform', `translate(${((lt * 430) % 300).toFixed(2)} 0)`);
    st.lampEls.forEach((g, i) => { const x = ((lt * 430 + i * 980) % 2940) - 520; P.move(g, x, 1215); });
    const tx = 2300 - ((lt * 560 + 600) % 5600);
    st.train.setAttribute('transform', `translate(${tx.toFixed(2)} 1034)`);
    for (const r of st.rain) { const y = (r.y + lt * r.sp) % 1300, x = (r.x - lt * r.sp * 0.3) % 2100; r.e.setAttribute('transform', `translate(${(x < 0 ? x + 2100 : x).toFixed(1)} ${y.toFixed(1)})`); }
    st.moon.setAttribute('transform', `translate(${(1300 + lt * 3).toFixed(2)} 600)`);

    // サビの後半(part 1)は寄りの絵にする
    const close = env.params.part === 1;
    const z = close ? MV.lerp(1.22, 1.3, MV.ease.out(MV.prog(lt, 0, 1.2))) : 1;
    st.wrap.style.transform = `scale(${z.toFixed(4)})`;

    // れい: 2 小節ごとに「歩く」と「こっちを向いて歌う」を入れ替える（寄りでは歌うほうを多く）
    const b = env.beat;
    const barPair = Math.floor(b.i / 8) % 2;
    const hop = Math.abs(Math.sin(b.ph * Math.PI));
    const walking = (close ? Math.floor(b.i / 4) % 4 === 3 : barPair === 0) || !env.vocal;
    const land = Math.exp(-b.ph * 9);
    st.rei.set({
      pose: walking ? MV.autoPose('walk', t, env) : MV.autoPose('front', t, env),
      x: 930 + Math.sin(lt * 0.5) * 24,
      y: 1213 - hop * (walking ? 30 : 12),
      h: env.wide ? 560 : 660,
      rot: walking ? -3 + 2 * Math.sin(b.ph * Math.PI * 2) : 0,
      sy: 1 - 0.05 * land, sx: 1 + 0.035 * land,
      lift: 0.5 + 0.5 * hop,
    });
    // 拍ごとに 1 枚、星のシールを置いていく
    st.trail.forEach((g, k) => {
      const n = b.i - k;                       // k 拍前に置いた星
      const age = k + b.ph;
      const x = 1100 + age * (430 * b.per) + ((n * 37) % 60);
      const y = 1010 - ((n * 53) % 5) * 46;
      const pop = MV.ease.back(MV.clamp(age * 3));
      P.move(g, x, y, (n * 31) % 40 - 20, pop * (1 - 0.12 * k));
      g.setAttribute('opacity', MV.clamp(1.25 - age * 0.22).toFixed(3));
    });
  },
});
