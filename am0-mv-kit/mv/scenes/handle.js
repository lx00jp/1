/* 場面: handle（プレコーラス 1）— 傘の持ち手の大写し。
 * 白い J の字の持ち手に、れいのシールが貼ってある。背景は、ぼけた保管室の明かり。
 *   cue0 「特徴は えっと」        明かりの輪が、さがすように動く
 *   cue1 「持ち手に シールが 一枚」 輪がれいに止まり、きらめきが囲む
 *   cue2 「ねむそうな顔の 女の子」  大きなあくび
 *   cue3 「きみが 勝手に 貼ったやつ」ぺたっと押される → 星のシール → 上の縁がはがれはじめる
 * 持ち手は -8 度かたむけてあり、れいも同じだけ回す。縦長では全体を K 倍にする。
 */
MV.scene('handle', {
  build(root, env) {
    const { svg, el, PAL, P } = MV;
    const ST = P.ST, R = env.R, wide = env.wide;
    const K = wide ? 1 : 1.154, PX = wide ? 1000 : 1010, PY = wide ? 545 : 583, ROT = -8;
    const co = Math.cos((ROT * Math.PI) / 180), si = Math.sin((ROT * Math.PI) / 180);
    const W = (x, y) => [PX + K * (x * co - y * si), PY + K * (x * si + y * co)];   // 持ち手の座標 → 世界の座標
    const s = MV.canvas(root);
    const d = svg('defs', {}, s);
    const grad = (id, stops, lin) => {
      const gr = svg(lin ? 'linearGradient' : 'radialGradient', Object.assign({ id: id + '_handle' }, lin ? { x1: 0, y1: 0, x2: 0, y2: 1 } : {}), d);
      stops.forEach(([f, c]) => svg('stop', { offset: f, 'stop-color': c }, gr));
      return `url(#${id}_handle)`;
    };

    // 背景: 暗い保管室。大きな丸いぼけ（ぼかしは使わず、グラデーションで）
    svg('rect', { x: 0, y: 0, width: 1920, height: 1920, fill: grad('bg', [[0, '#12142F'], [0.6, '#1C2052'], [1, '#12142F']], true) }, s);
    const cols = ['143,134,230', '189,184,255', '90,98,190', '127,232,210', '255,217,138', '255,156,203'];
    const fills = cols.map((c, i) => grad('bk' + i, [[0, `rgba(${c},${i > 2 ? 0.4 : 0.32})`], [0.74, `rgba(${c},${i > 2 ? 0.34 : 0.26})`], [0.87, `rgba(${c},${i > 2 ? 0.46 : 0.36})`], [1, `rgba(${c},0)`]]));
    const warm = [[1580, 560, 120], [1730, 1010, 90], [330, 1000, 105], [1240, 250, 130], [760, 1560, 110]];   // あたたかい色は場所を決めて置く
    const bokeh = [];
    for (let i = 0; i < 21; i++) {
      const w = warm[i - 16], ci = w ? 4 : i % 7 === 3 ? (i % 2 ? 3 : 5) : i % 3;
      const x = w ? w[0] : (i * 331 + R() * 260) % 1920, y = w ? w[1] : 80 + R() * 1280, r = w ? w[2] : 80 + R() * 180;
      bokeh.push({ e: svg('circle', { cx: 0, cy: 0, r, fill: fills[ci] }, s), x, y, ph: R() * 6.28, sp: 0.2 + R() * 0.3 });
    }

    // 傘（線は持ち手の座標で描く: 軸が y、曲がりはじめが原点）
    const hg = svg('g', { transform: `translate(${PX} ${PY}) rotate(${ROT}) scale(${K})` }, s);
    const h = 138, RR = 235, E = 60, LB = 585;
    svg('path', Object.assign({ d: `M ${-h - 34} ${LB - 40} C ${-h - 70} ${LB + 500} ${-h - 40} ${LB + 1100} 0 ${LB + 1500} C ${h + 40} ${LB + 1100} ${h + 70} ${LB + 500} ${h + 34} ${LB - 40} Z`, fill: 'rgba(230,240,255,.42)' }, ST), hg);
    svg('path', { d: `M -62 ${LB + 60} C -80 ${LB + 400} -70 ${LB + 800} -40 ${LB + 1100}`, fill: 'none', stroke: 'rgba(255,255,255,.7)', 'stroke-width': 18, 'stroke-linecap': 'round' }, hg);
    svg('path', { d: `M 70 ${LB + 80} C 96 ${LB + 400} 90 ${LB + 700} 70 ${LB + 900}`, fill: 'none', stroke: PAL.ink, 'stroke-width': 6, 'stroke-linecap': 'round', opacity: 0.35 }, hg);
    const body = `M ${h} ${LB} L ${h} 0 A ${RR + h} ${RR + h} 0 0 0 ${-2 * RR - h} 0 L ${-2 * RR - h} ${E} A ${h} ${h} 0 0 0 ${-2 * RR + h} ${E} L ${-2 * RR + h} 0 A ${RR - h} ${RR - h} 0 0 1 ${-h} 0 L ${-h} ${LB} Q 0 ${LB + 46} ${h} ${LB} Z`;
    svg('path', Object.assign({ d: body, fill: '#FFFFFF' }, ST), hg);
    const sh = h - 30;   // 外がわの影の帯
    svg('path', { d: `M ${sh} ${LB - 14} L ${sh} 0 A ${RR + sh} ${RR + sh} 0 0 0 ${-2 * RR - sh} 0 L ${-2 * RR - sh} ${E + 10}`, fill: 'none', stroke: '#DDE0FF', 'stroke-width': 24, 'stroke-linecap': 'round' }, hg);

    // 星のシール（cue3 で貼られる）
    const stars = [[92, 452, 27, PAL.yellow, -12], [-90, 486, 23, PAL.mint, 14], [-76, -34, 25, PAL.pink, 20]].map(([x, y, r, c, a]) => ({ g: P.star(hg, x, y, r, c, a), x, y }));

    // 明かりの輪（れいの下に敷く）と、下の歌詞の帯を静かにするための暗がり
    const spot = svg('circle', { cx: 0, cy: 0, r: 400 * K, fill: grad('spot', [[0, 'rgba(255,244,214,.42)'], [0.55, 'rgba(255,244,214,.2)'], [1, 'rgba(255,244,214,0)']]) }, s);
    svg('rect', { x: 0, y: 1130, width: 1920, height: 790, fill: grad('fade', [[0, 'rgba(14,16,44,0)'], [0.17, 'rgba(14,16,44,.7)'], [1, 'rgba(14,16,44,.92)']], true) }, s);

    const feet = W(0, 532), mid = W(0, 272);
    const rei = MV.rei(root, { x: feet[0], y: feet[1], h: 520 * K, rot: ROT, lift: 0 });

    // れいより手前: まわりを暗くする幕（輪のところだけ穴）、きらめき、「ぺた」の線
    const dark = el('div', { style: 'position:absolute;left:0;top:0;width:4400px;height:4400px;background:radial-gradient(circle,rgba(6,8,32,0) 0,rgba(6,8,32,0) 250px,rgba(6,8,32,.52) 460px,rgba(6,8,32,.52) 100%)' }, root);
    const top = MV.canvas(root);
    const ring = [];
    for (let i = 0; i < 8; i++) { const a = ((i < 4 ? 0 : 180) - 50 + (i % 4) * 33.3) * Math.PI / 180; ring.push({ g: P.spark(top, 0, 0, i % 2 ? 26 : 38, i % 3 === 0 ? '#FFE9A8' : '#FFFFFF'), cx: Math.cos(a), cy: Math.sin(a) }); }
    const peta = svg('g', { 'stroke-linecap': 'round', fill: 'none' }, top);
    let pd = '';
    for (let i = 0; i < 10; i++) { const a = (i / 10) * 6.283 + 0.2, x = Math.cos(a) * 176, y = Math.sin(a) * 310; pd += `M ${x.toFixed(1)} ${y.toFixed(1)} l ${(Math.cos(a) * 54).toFixed(1)} ${(Math.sin(a) * 54).toFixed(1)} `; }
    svg('path', { d: pd, stroke: PAL.ink, 'stroke-width': 20 }, peta);
    svg('path', { d: pd, stroke: PAL.yellow, 'stroke-width': 9 }, peta);
    return { bokeh, stars, spot, dark, ring, peta, rei, feet, mid, K, ROT, co, si };
  },

  update(st, lt, env) {
    const { P, prog, ease, lerp } = MV;
    const K = st.K, wide = env.wide, c = [0, 1, 2, 3].map((i) => env.cue(i));
    for (const b of st.bokeh) {
      b.e.setAttribute('transform', `translate(${(b.x + 26 * Math.sin(lt * b.sp + b.ph)).toFixed(2)} ${(b.y + 16 * Math.cos(lt * b.sp * 0.8 + b.ph)).toFixed(2)})`);
      b.e.setAttribute('opacity', (0.7 + 0.3 * Math.sin(lt * b.sp * 2 + b.ph * 2)).toFixed(3));
    }

    // 明かりの輪: さがす → れいで止まる
    const pts = wide ? [[500, 700], [640, 1050], [1500, 1000], [1460, 600]] : [[560, 640], [640, 1150], [700, 250], [1310, 330]];
    const u = prog(lt, 0, c[1]) * 3, i = Math.min(2, Math.floor(u)), f = ease.io(prog(u - i, 0.12, 0.88));
    const sn = ease.back(prog(lt, c[1], c[1] + 0.28));
    const wx = lerp(pts[i][0], pts[i + 1][0], f) + 14 * Math.sin(lt * 2.3), wy = lerp(pts[i][1], pts[i + 1][1], f) + 10 * Math.sin(lt * 3.1);
    const sx = lerp(wx, st.mid[0], sn), sy = lerp(wy, st.mid[1], sn);
    const open = prog(lt, c[1] + 0.3, c[1] + 1.4), end = prog(lt, c[3] + 1.2, c[3] + 3);
    st.spot.setAttribute('transform', `translate(${sx.toFixed(2)} ${sy.toFixed(2)}) scale(${(1 + 0.03 * Math.sin(lt * 1.7)).toFixed(4)})`);
    st.dark.style.transform = `translate(${(sx - 2200).toFixed(2)}px, ${(sy - 2200).toFixed(2)}px) scale(${(K * (1 + 0.28 * open)).toFixed(4)})`;
    st.dark.style.opacity = (lerp(1, 0.62, open) * (1 - 0.5 * end)).toFixed(3);

    // cue1: きらめきの輪
    st.ring.forEach((r, k) => {
      const x = lt - c[1] - 0.12 - k * 0.035, pop = x < 0 ? 0 : ease.back(prog(x, 0, 0.25)) * (1 - ease.in(prog(x, 0.45, 1.1)));
      const g = 1 + 0.16 * prog(x, 0, 1.1);
      const tw = 0.42 * prog(x, 0.9, 1.5) * Math.pow(0.5 + 0.5 * Math.sin(lt * 1.8 + k * 1.9), 2);   // そのあとは静かにまたたく
      P.move(r.g, st.mid[0] + r.cx * 270 * K * g, st.mid[1] + r.cy * 330 * K * g, Math.min(x, 1.1) * 40, Math.max(0, pop, tw) * K);
    });

    // れい: あくび（cue2）、ぺたっ（cue3）、はがれはじめる
    const yawn = lt > c[2] + 0.15 && lt < c[2] + 1.05;
    const x3 = lt - c[3] - 0.1;
    const q = prog(x3, 0, 0.07) * (1 - ease.out(prog(x3, 0.07, 0.6)));
    const pl = ease.io(prog(lt, c[3] + 1.2, c[3] + 2.6));
    const ry = (1 - 0.12 * q) * (1 + 0.06 * Math.sin(Math.PI * prog(lt, c[2] + 0.1, c[2] + 1.15)));
    const sink = (1 - ry) * 260 * K;   // のび縮みは足もとでなく真ん中を軸にする
    const dazzle = lt > c[1] + 0.1 && lt < c[1] + 0.4;
    st.rei.set({
      pose: yawn ? 'front_yawn' : dazzle ? 'front_blink' : MV.autoPose('front', env.t, { beat: env.beat, vocal: false }),
      x: st.feet[0] + sink * st.si, y: st.feet[1] - sink * st.co, h: 520 * K, rot: st.ROT + 1.2 * pl * Math.sin(lt * 2.6),
      sx: 1 + 0.08 * q, sy: ry, lift: 0.5 * pl + 0.05 * pl * Math.sin(lt * 3.1), tilt: -10 * pl - 1.5 * pl * Math.sin(lt * 2.2), o: 1,
    });
    st.peta.setAttribute('transform', `translate(${st.mid[0].toFixed(1)} ${st.mid[1].toFixed(1)}) rotate(${st.ROT}) scale(${(K * (0.94 + 0.14 * prog(x3, 0, 0.5))).toFixed(4)})`);
    st.peta.setAttribute('opacity', (x3 < 0 ? 0 : 1 - ease.in(prog(x3, 0.18, 0.55))).toFixed(3));
    st.stars.forEach((sg, k) => {
      const x = lt - c[3] - 0.55 - k * 0.2;
      P.move(sg.g, sg.x, sg.y, (1 - ease.out(prog(x, 0, 0.3))) * 40, x < 0 ? 0 : ease.back(prog(x, 0, 0.24)));
    });
  },
});
