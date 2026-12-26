/* 場面: shelf — わすれもの保管室の棚（正面から）。
 * variant 0 = イントロ。23:59 → 0:00 で、れいが持ち手からはがれて棚に降りる。
 *             params.part が 'post' のときは、れいはもう棚の上にいて、1 行を 4 つの句に分けた振り付けをする
 *             （札つけて → 棚あげて → くるっと回って → はい、しまった！）。
 * variant 1 = ブリッジ。消灯、シャッターごしの月明かり。荷札がゆれて、れいがふり向く。
 *
 * 棚板の上の縁 (y 1215) が地面の線。そこから下は歌詞の帯なので無地。
 * 縦長では壁のもの（レール・傘・時計）を DY だけ下げて、題字の裏に入らないようにする。
 */
MV.scene('shelf', {
  build(root, env) {
    const { svg, PAL, P } = MV;
    const ST = P.ST, v = env.variant, R = env.R;
    const o = (tag, a, parent) => svg(tag, Object.assign(a, ST), parent);   // 主線つきの形
    const s = MV.canvas(root);
    const D = P.defs(s, 'shelf' + v);
    const DY = env.wide ? 0 : 170;

    // 壁
    const d = svg('defs', {}, s);
    const wg = svg('linearGradient', { id: 'wall_shelf' + v, x1: 0, y1: 0, x2: 0, y2: 1 }, d);
    svg('stop', { offset: 0, 'stop-color': ['#171A48', '#0C0E2A'][v] }, wg);
    svg('stop', { offset: 1, 'stop-color': ['#2B3170', '#1B1F50'][v] }, wg);
    svg('rect', { x: 0, y: 0, width: 1920, height: 1300, fill: `url(#wall_shelf${v})` }, s);
    svg('rect', { x: 0, y: 0, width: 1920, height: 96, fill: ['#12143A', '#090A22'][v] }, s);                       // 天井
    svg('rect', { x: 640, y: 150, width: 640, height: 30, rx: 15, fill: ['#3A3F86', '#1D2157'][v] }, s);           // 消えている蛍光灯
    svg('rect', { x: 0, y: 900, width: 1920, height: 320, fill: 'rgba(12,14,44,.22)' }, s);                        // 腰壁
    svg('rect', { x: 0, y: 892, width: 1920, height: 10, fill: ['#343A80', '#20245A'][v] }, s);
    const bk = P.g(s, 0, DY);

    // シャッター（壁の左がわ、線なし）
    svg('rect', { x: 122, y: 100, width: 616, height: 1250, fill: ['#1D2158', '#0F1132'][v] }, bk);
    svg('rect', { x: 142, y: 100, width: 576, height: 1250, fill: ['#292E6C', '#181B48'][v] }, bk);
    let sl = '';
    for (let y = 123; y < 1300; y += 46) sl += `M 142 ${y} H 718 `;
    svg('path', { d: sl, stroke: ['#22265F', '#13163C'][v], 'stroke-width': 6 }, bk);
    const slits = svg('g', { stroke: v ? '#CFE0FF' : '#1B1F55', 'stroke-width': 5, 'stroke-linecap': 'round', 'stroke-dasharray': '40 16' }, bk);
    for (let y = 146; y < 1300; y += 46) svg('line', { x1: 166, y1: y, x2: 700, y2: y }, slits);
    if (v) svg('ellipse', { cx: 430, cy: 760, rx: 600, ry: 600, fill: D.glowc, opacity: 0.4 }, bk);

    // 上の段（縦長でだけ見える）: 箱が並ぶ
    for (let x = 30; x < 1880;) {
      const w = 150 + R() * 170, h = 100 + R() * 130;
      svg('rect', { x, y: 368 - h, width: w, height: h, rx: 6, fill: (v ? ['#1E2256', '#1A1E4E', '#221F58'] : ['#353A7C', '#2F3474', '#3C3580'])[(R() * 3) | 0] }, bk);
      svg('rect', { x: x + w * 0.4, y: 368 - h, width: w * 0.2, height: h * 0.34, fill: ['#4A50A8', '#2B3170'][v] }, bk);
      x += w + 16 + R() * 70;
    }
    svg('rect', { x: 0, y: 366, width: 1920, height: 26, fill: ['#3A3F86', '#23275F'][v] }, bk);

    // レール（時計のところで切れている）と傘。主役の傘だけ持ち手が白
    for (const [x, w] of [[-40, 1108], [1432, 540]]) o('rect', { x, y: 515, width: w, height: 22, rx: 11, fill: '#8C93C9' }, bk);
    for (const x of [1068, 1432]) o('circle', { cx: x, cy: 526, r: 17, fill: PAL.lav }, bk);
    const umb = [[250, 1.36, PAL.mint], [575, 1.44, PAL.pink], [815, 1.55, '#FFFFFF'], [1635, 1.38, PAL.yellow], [1815, 1.3, PAL.lav2]]
      .map(([x, sc, col], i) => ({ x, y: 515 + 19 * sc, sc, ph: i * 1.7, g: P.umbrella(bk, x, 515 + 19 * sc, 0, sc, { handle: col }) }));

    // 棚板（ここから下は歌詞の帯）
    svg('rect', { x: 0, y: 1215, width: 1920, height: 705, fill: ['#171A45', '#0D0F2E'][v] }, s);
    svg('rect', { x: 0, y: 1215, width: 1920, height: 14, fill: ['#4A50A8', '#2F3580'][v] }, s);

    // わすれもの。どれにも小さな荷札
    const tags = [];
    const tag = (ax, ay, hx, hy, r, text) => {
      svg('path', { d: `M ${ax} ${ay} Q ${ax + 6} ${hy} ${hx} ${hy}`, fill: 'none', stroke: PAL.red, 'stroke-width': 4, 'stroke-linecap': 'round' }, s);
      tags.push({ g: P.tag(s, hx, hy, r, [text], 0.68), x: hx, y: hy, r });
    };
    const rib = (g, xs, y1, y2) => svg('path', { d: xs.map((x) => `M ${x} ${y1} V ${y2}`).join(' '), stroke: PAL.ink, 'stroke-width': 4, 'stroke-linecap': 'round', opacity: 0.3 }, g);
    const TAN = '#EBC48C';
    // ニット帽
    let g = P.g(s, 250, 1218);
    o('path', { d: 'M -134 -60 C -138 -262 138 -262 134 -60 Z', fill: PAL.mint }, g);
    svg('path', { d: 'M -112 -132 Q 0 -160 112 -132', fill: 'none', stroke: '#FFFFFF', 'stroke-width': 16 }, g);
    o('rect', { x: -150, y: -74, width: 300, height: 74, rx: 26, fill: PAL.cream }, g);
    rib(g, [-100, -50, 0, 50, 100], -56, -18);
    o('circle', { cx: 0, cy: -236, r: 40, fill: PAL.pink }, g);
    tag(270, 1004, 304, 1078, 10, 'No.012');
    // くまのぬいぐるみ
    g = P.g(s, 575, 1218);
    for (const k of [-1, 1]) { o('circle', { cx: 60 * k, cy: -238, r: 30, fill: TAN }, g); svg('circle', { cx: 60 * k, cy: -238, r: 13, fill: PAL.pink }, g); }
    for (const k of [-1, 1]) o('ellipse', { cx: 92 * k, cy: -104, rx: 26, ry: 46, fill: TAN, transform: `rotate(${-22 * k} ${92 * k} -104)` }, g);
    o('ellipse', { cx: 0, cy: -88, rx: 90, ry: 88, fill: TAN }, g);
    for (const k of [-1, 1]) { o('ellipse', { cx: 66 * k, cy: -30, rx: 42, ry: 30, fill: TAN }, g); svg('circle', { cx: 70 * k, cy: -30, r: 13, fill: PAL.cream }, g); }
    o('circle', { cx: 0, cy: -184, r: 80, fill: TAN }, g);
    svg('ellipse', { cx: 0, cy: -160, rx: 32, ry: 24, fill: PAL.cream }, g);
    svg('path', { d: 'M -9 -170 H 9 L 0 -160 Z M 0 -160 V -150', fill: PAL.ink, stroke: PAL.ink, 'stroke-width': 4, 'stroke-linejoin': 'round', 'stroke-linecap': 'round' }, g);
    for (const k of [-1, 1]) svg('circle', { cx: 30 * k, cy: -196, r: 7, fill: PAL.ink }, g);
    tag(652, 992, 664, 1044, 14, 'No.031');
    // イヤホンのケース
    g = P.g(s, 742, 1218);
    o('rect', { x: -54, y: -86, width: 108, height: 86, rx: 30, fill: '#FFFFFF' }, g);
    svg('path', { d: 'M -54 -52 H 54', stroke: PAL.ink, 'stroke-width': 5 }, g);
    svg('circle', { cx: 0, cy: -28, r: 6, fill: PAL.mint }, g);
    tag(760, 1134, 792, 1160, -6, 'No.008');
    // 手ぶくろ（片方）
    g = P.g(s, 1320, 1218, -5);
    o('ellipse', { cx: -84, cy: -150, rx: 30, ry: 54, fill: PAL.pink, transform: 'rotate(-24 -84 -150)' }, g);
    o('path', { d: 'M -72 -80 V -236 C -72 -340 72 -340 72 -236 V -80 Z', fill: PAL.pink }, g);
    svg('path', { d: 'M -58 -206 H 58 M -58 -176 H 58', stroke: '#FFFFFF', 'stroke-width': 12, 'stroke-linecap': 'round' }, g);
    o('rect', { x: -84, y: -96, width: 168, height: 96, rx: 20, fill: PAL.cream }, g);
    rib(g, [-48, -16, 16, 48], -72, -24);
    tag(1306, 1004, 1312, 1066, 10, 'No.027');
    // 文庫本
    g = P.g(s, 1560, 1220, -5);
    o('rect', { x: -78, y: -218, width: 156, height: 218, rx: 8, fill: PAL.lav }, g);
    svg('rect', { x: -74.5, y: -214.5, width: 18, height: 211, fill: PAL.lav2 }, g);
    svg('rect', { x: -36, y: -178, width: 92, height: 62, rx: 6, fill: PAL.cream }, g);
    svg('path', { d: 'M -22 -158 H 42 M -22 -138 H 20', stroke: PAL.ink, 'stroke-width': 5, 'stroke-linecap': 'round', opacity: 0.5 }, g);
    tag(1500, 1108, 1536, 1150, -4, 'No.019');
    // 鍵とキーホルダー
    g = P.g(s, 1752, 1218);
    o('rect', { x: -40, y: -59, width: 124, height: 26, rx: 8, fill: PAL.yellow }, g);
    o('path', { d: 'M 46 -36 V -3 H 64 V -36 M 18 -36 V -14 H 34 V -36', fill: PAL.yellow }, g);
    o('circle', { cx: -46, cy: -46, r: 46, fill: PAL.yellow }, g);
    o('circle', { cx: -56, cy: -46, r: 14, fill: ['#2B3170', '#1B1F50'][v] }, g);
    svg('circle', { cx: -62, cy: -84, r: 38, fill: 'none', stroke: PAL.ink, 'stroke-width': 15 }, g);
    svg('circle', { cx: -62, cy: -84, r: 38, fill: 'none', stroke: '#C9CEF5', 'stroke-width': 5 }, g);
    tag(1704, 1098, 1740, 1078, -4, 'No.044');

    // 棚の柱（横長の両はし）
    for (const x of [-8, 1868]) {
      o('rect', { x, y: -10, width: 60, height: 1940, fill: ['#3A3F86', '#23275F'][v] }, s);
      svg('line', { x1: x + 30, y1: 0, x2: x + 30, y2: 1920, stroke: PAL.ink, 'stroke-width': 10, 'stroke-dasharray': '22 34', 'stroke-linecap': 'round', opacity: 0.5 }, s);
    }

    // 消灯（variant 1）: 全体を暗くして、月明かりのしまを重ねる
    let beams = null, own = null;
    if (v) {
      svg('rect', { x: 0, y: 0, width: 1920, height: 1920, fill: 'rgba(10,12,44,.4)' }, s);
      const lg = svg('linearGradient', { id: 'beam_shelf' }, d);
      [[0, 0], [0.1, 0.2], [0.65, 0.1], [1, 0]].forEach(([f, a]) => svg('stop', { offset: f, 'stop-color': `rgba(196,216,255,${a})` }, lg));
      svg('rect', { x: 0, y: 0, width: 1920, height: 1215 }, svg('clipPath', { id: 'clip_shelf' }, d));
      beams = svg('g', { fill: 'url(#beam_shelf)' }, svg('g', { 'clip-path': 'url(#clip_shelf)' }, s));
      for (let i = 0; i < 7; i++) svg('rect', { x: 0, y: i * 64, width: 1080, height: 30 }, beams);
    }

    // デジタル時計
    const ck = P.g(s, 1250, 541 + DY);
    const glow = svg('ellipse', { cx: 0, cy: 0, rx: 330, ry: 230, fill: D.glow }, ck);
    o('rect', { x: -116, y: -56, width: 232, height: 112, rx: 24, fill: '#3A3F86' }, ck);
    svg('rect', { x: -98, y: -40, width: 196, height: 80, rx: 12, fill: '#0B0C24' }, ck);
    const dg = svg('g', { 'font-family': 'DotGothic16, monospace', 'font-size': 70, fill: '#FFD98A', stroke: '#FFD98A', 'stroke-opacity': 0.25, 'stroke-width': 8, 'paint-order': 'stroke' }, ck);
    const tx = (x, anchor, text) => { const e = svg('text', { x, y: 25, 'text-anchor': anchor }, dg); e.textContent = text; return e; };
    const hh = tx(-17, 'end', '23'), colon = tx(0, 'middle', ':'), mm = tx(17, 'start', '59');
    const sparks = [];
    for (let i = 0; i < 6; i++) sparks.push({ g: P.spark(s, 0, 0, 16 + R() * 14, i % 2 ? '#FFE9A8' : '#FFFFFF'), a: i * 1.05 + R() * 0.5, d: 150 + R() * 70, x: 520 + i * 160 + R() * 60, y: R() * 360 });

    // れいの荷札（variant 1）。上の段からひもで降りてくる
    if (v) {
      const tg = P.g(s, 1118, 392 + DY);
      own = { g: tg, line: svg('line', { x1: 0, y1: 0, x2: 0, y2: 0, stroke: PAL.red, 'stroke-width': 5, 'stroke-linecap': 'round' }, tg), tag: P.tag(tg, 0, 0, 90, ['No.000'], 1.35) };
    }

    const rei = MV.rei(root, { x: 985, y: 1213, h: 330 });
    return { umb, tags, slits, beams, own, glow, dg, hh, colon, mm, sparks, rei, DY, cy: 541 + DY };
  },

  update(st, lt, env) {
    const { P, prog, ease, lerp, clamp } = MV;
    const t = env.t, b = env.beat, v = env.variant, wide = env.wide;
    const wob = (x) => (x < 0 ? 0 : 15 * Math.exp(-x * 2.4) * Math.sin(x * 11));
    const hero = st.umb[2];
    let heroRot = 0, zero = true, flip = 1, glow = 0.5, tagW = () => 0, umbUp = 0;
    let r;

    if (v === 0) {
      // ---- イントロ: 場面の半分で 0:00 になる。q = 0:00 からの秒（短い場面では早回し）
      const post = env.params.part === 'post';
      const F = Math.max(1.2, env.dur * 0.5), q = post ? 9 : (lt - F) / clamp((env.dur - F) / 3.2, 0.5, 1);
      const fu = prog(q, 0, 0.26);
      zero = fu >= 0.5;
      flip = fu < 0.5 ? 1 - 2 * fu : ease.back((fu - 0.5) * 2);
      glow = q < 0 ? 0.4 + 0.05 * Math.sin(lt * 1.6) : 0.45 + 0.55 * Math.exp(-q * 1.6);
      st.sparks.forEach((sp, i) => {
        const x = q - i * 0.05, pop = x < 0 ? 0 : ease.back(prog(x, 0, 0.22)) * (1 - ease.in(prog(x, 0.3, 0.85)));
        const dd = sp.d + 30 * prog(x, 0, 0.85);
        P.move(sp.g, 1250 + Math.cos(sp.a) * dd * 1.25, st.cy + Math.sin(sp.a) * dd * 0.8, x * 50, Math.max(0, pop));
      });
      // れい: ねむる → 目をあける → はがれる → とぶ → 着地 → きょろきょろ
      const hx = hero.x, hy = hero.y + st.DY + 139;
      const pe = ease.io(prog(q, 0.45, 1.0)), hu = prog(q, 1.0, 1.7), la = q - 1.7;
      const H = wide ? 330 : 360;
      const e = la < 0 ? 0 : Math.exp(-la * 9) * Math.cos(la * 16);
      const look = la > 0.15 && la < 0.85 ? Math.sin(((la - 0.15) / 0.7) * Math.PI * 2) : 0;
      heroRot = q > 1 ? 4.5 * Math.exp(-(q - 1) * 1.6) * Math.sin((q - 1) * 7) : 0;
      r = {
        pose: q < 0.3 ? 'front_blink' : q < 1.0 ? 'front_idle' : q < 1.7 ? 'front_yay' : q < 2.6 ? 'front_wide' : MV.autoPose('front', t, env),
        x: lerp(hx, 985, hu) + 14 * look,
        y: lerp(hy, 1213, hu) - 800 * hu * (1 - hu),
        h: lerp(150 * (1 + 0.1 * pe), H, ease.io(hu)),
        rot: 5 * Math.sin(q * 20) * pe * (1 - hu) - 12 * Math.sin(Math.PI * hu) + 6 * look,
        tilt: -16 * Math.sin(Math.PI * prog(q, 0.45, 1.3)),
        lift: la < 0 ? pe : lerp(1, 0.3, prog(la, 0, 0.3)),
        sy: (1 - 0.24 * e) * (1 - 0.12 * Math.sin(Math.PI * prog(q, 0.8, 1.0))) * (q < 0.3 ? 1 + 0.02 * Math.sin(lt * 2.4) : la > 0.9 ? MV.bop(env) : 1), sx: 1 + 0.16 * e, o: 1,
      };
      tagW = (g) => 0.5 * wob(la - Math.abs(g.x - 985) / 900);
      if (post) {
        // ---- ポストコーラス。句の歌い出し（行に phrases が無ければ 1 小節ごと）に合わせる
        const bar = b.per * 4;
        const P4 = env.lines.map((ln) => (Array.isArray(ln.phrases) && ln.phrases.length === 4 ? ln.phrases : [0, 1, 2, 3].map((j) => ln.start + j * bar)).map((x) => x - env.shot.start));
        let lean = 0, up = 0, spin = 0, hai = false, yay = -1;
        for (const p of P4) {
          lean += Math.sin(Math.PI * prog(lt, p[0], p[0] + 0.55));                       // 札つけて: 荷札のほうへかがむ
          up += Math.sin(Math.PI * prog(lt, p[1] + 0.1, p[1] + 0.62));                   // 棚あげて: とびあがる
          const s2 = prog(lt, p[2] + 0.1, p[2] + 0.85);
          if (s2 > 0 && s2 < 1) spin = s2;                                               // くるっと回って: 1 回転
          if (lt >= p[3] && lt < p[3] + 0.6) hai = true;                                 // はい、
          if (lt >= p[3] + 0.6 && lt < p[3] + 1.5) yay = lt - p[3] - 0.6;                // しまった！
        }
        const cs = Math.cos(2 * Math.PI * ease.io(spin));
        const pop = yay >= 0 ? Math.exp(-yay * 9) * Math.cos(yay * 16) : 0;
        glow = 0.5 + 0.3 * b.pulse;
        umbUp = 16 * up;
        r.pose = yay >= 0 ? 'front_yay' : spin > 0 && cs < 0 ? 'back_idle' : hai ? 'front_wide' : up > 0.05 ? 'front_smile' : r.pose;
        r.x -= 26 * lean;
        r.rot = -7 * lean;
        r.y -= 64 * up;
        r.lift = 0.3 + 0.5 * up;
        r.sx = (spin > 0 ? Math.max(0.05, Math.abs(cs)) : 1) * (1 + 0.14 * pop);
        r.sy *= 1 - 0.2 * pop;
        tagW = (g) => P4.reduce((a, p) => a + 0.8 * wob(lt - p[0] - 0.08 - Math.abs(g.x - 985) / 2600) + 0.35 * wob(lt - p[3] - 0.6), 0);
        st.sparks.forEach((sp, i) => {   // 「しまった！」で、れいのまわりにきらめき
          let pp = 0, xx = 0;
          for (const p of P4) { const x = lt - p[3] - 0.6 - i * 0.04; if (x >= 0 && x < 0.9) { xx = x; pp = ease.back(prog(x, 0, 0.22)) * (1 - ease.in(prog(x, 0.3, 0.85))); } }
          const dd = sp.d * 0.9 + 60 * prog(xx, 0, 0.85);
          P.move(sp.g, 985 + Math.cos(sp.a) * dd * 1.2, 1213 - H * 0.62 + Math.sin(sp.a) * dd * 0.6, xx * 50, Math.max(0, pp));
        });
      }
    } else {
      // ---- ブリッジ
      const c = [0, 1, 2, 3].map((i) => env.cue(i));
      glow = 0.5 + 0.5 * b.pulse * (lt < c[1] ? 1 : 0.4);
      st.beams.setAttribute('transform', `translate(${(420 + lerp(-90, 90, env.p)).toFixed(2)} ${(500 + st.DY * 0.6).toFixed(2)}) skewY(16)`);
      st.beams.setAttribute('opacity', (0.8 + 0.2 * Math.sin(lt * 0.7)).toFixed(3));
      st.slits.setAttribute('opacity', (0.72 + 0.28 * Math.sin(lt * 0.7)).toFixed(3));
      st.sparks.forEach((sp, i) => {   // 月明かりの中のほこり
        const k = 0.5 + 0.5 * Math.sin(t * 1.3 + i * 2.1);
        P.move(sp.g, sp.x + 20 * Math.sin(lt * 0.4 + i), 560 + st.DY * 0.6 + (sp.x - 420) * 0.29 + sp.y, 0, 0.55 * k * k);
      });
      tagW = (g, i) => wob(lt - c[1] - 0.1 - i * 0.22) + wob(lt - c[1] - 1.9 - i * 0.22);
      // れい: 後ろ姿でゆれる → ふり向く
      const H = wide ? 330 : 360;
      const am = ease.io(prog(lt, c[2], c[2] + 0.8)) * (1 - prog(lt, c[3] - 0.25, c[3] + 0.05));
      const sw = Math.sin(((lt - c[2]) / 2.6) * Math.PI * 2);
      const tu = prog(lt, c[3] + 0.05, c[3] + 0.5);
      const lean = Math.sin(Math.PI * prog(lt, c[0] + 0.3, c[1]));   // はじめはシャッターのほうへ少しかたむく
      r = {
        pose: tu < 0.5 ? 'back_idle' : lt < c[3] + 1.6 ? 'front_sad' : MV.autoPose('front', t, env),
        x: 975 + 18 * am * sw - 8 * lean, y: 1213, h: H, rot: 4 * am * sw - 2.5 * lean, tilt: 0, lift: 0.3,
        sx: Math.max(0.04, Math.abs(Math.cos(Math.PI * tu))), sy: 1 + 0.012 * Math.sin(lt * 2.1), o: 1,
      };
      // 「No.000」の荷札が降りてくる
      const x = lt - c[3] - 0.6, L = (1213 - H * 0.95 - (392 + st.DY)) * ease.back(prog(x, 0, 0.6));
      const th = x < 0 ? 0 : -6.5 * Math.exp(-x * 1.2) * Math.sin(x * 5 + 0.5);
      st.own.g.setAttribute('transform', `translate(1118 ${392 + st.DY}) rotate(${th.toFixed(3)})`);
      st.own.g.setAttribute('opacity', x < 0 ? 0 : 1);
      st.own.line.setAttribute('y2', L.toFixed(2));
      P.move(st.own.tag, 0, L, 90 - 1.6 * th + (x < 0 ? 0 : 9 * Math.exp(-x * 1.5) * Math.sin(x * 7)), 1.35);
    }

    // 時計
    const hhT = zero ? '0' : '23', mmT = zero ? '00' : '59';
    if (st.hh.textContent !== hhT) st.hh.textContent = hhT;
    if (st.mm.textContent !== mmT) st.mm.textContent = mmT;
    st.colon.setAttribute('opacity', v ? (b.ph < 0.5 ? 1 : 0.25) : (lt % 1 < 0.5 ? 1 : 0.25));
    st.dg.setAttribute('transform', `scale(1 ${Math.max(0.02, flip).toFixed(4)})`);
    st.glow.setAttribute('opacity', clamp(glow).toFixed(3));
    // 傘はごくゆっくりゆれる。主役の傘は、れいがとんだ反動でゆれる
    st.umb.forEach((u, i) => P.move(u.g, u.x, u.y - umbUp, u === hero && v === 0 ? heroRot : 0.8 * Math.sin(lt * 0.9 + u.ph), u.sc));
    st.tags.forEach((g, i) => P.move(g.g, g.x, g.y, g.r + 1.5 * Math.sin(lt * 1.1 + i * 2) + tagW(g, i), 0.68));
    st.rei.set(r);
  },
});
