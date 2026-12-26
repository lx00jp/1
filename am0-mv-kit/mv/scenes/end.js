/* 場面: end（エンドカード）— 歌詞なし。紺の地に、手を振るれいと曲名のラベル。
 * 横長: れいが左、文字が右。縦長: 曲名が上、れいが真ん中、残りの文字が下。
 * params.short のときは、登録のおねがいを「本編はチャンネルで」に替えて、小さく曲名を添える。 */
MV.scene('end', {
  build(root, env) {
    const { svg, el, PAL, P } = MV;
    const W = env.wide, v = env.variant;
    // rx,ry,rh = れい。tx = 文字の中心 x。ty/fs = 曲名・am0.・ピル・小さな 1 行 の中心 y と字の大きさ。ring = 輪の cx,cy,rx,ry
    const L = W ? { rx: 640, ry: 1192, rh: 620, tx: 1148, ty: [712, 862, 1002, 1082], fs: [60, 108, 36, 30], ring: [960, 960, 400, 480] }
      : { rx: 960, ry: 1262, rh: 630, tx: 960, ty: [556, 1312, 1400, 1478], fs: [74, 60, 42, 30], ring: [960, 940, 380, 480] };
    const s = MV.canvas(root);
    const D = P.defs(s, 'end' + v);
    const bg = svg('linearGradient', { id: 'bg_end' + v, x1: 0, y1: 0, x2: 0, y2: 1 }, D.el);
    svg('stop', { offset: 0, 'stop-color': PAL.night1 }, bg);
    svg('stop', { offset: 1, 'stop-color': PAL.night3 }, bg);
    const pat = svg('pattern', { id: 'dots_end' + v, width: 48, height: 48, patternUnits: 'userSpaceOnUse' }, D.el);
    svg('circle', { cx: 24, cy: 24, r: 3.4, fill: '#FFFFFF', opacity: 0.08 }, pat);
    for (const f of ['bg_end', 'dots_end']) svg('rect', { x: 0, y: 0, width: 1920, height: 1920, fill: `url(#${f}${v})` }, s);

    // うしろの大きな「0」の輪（うすい黄色、線だけ）
    const ring = svg('ellipse', { cx: L.ring[0], cy: L.ring[1], rx: L.ring[2], ry: L.ring[3], fill: 'none', stroke: PAL.yellow, 'stroke-width': 92, opacity: 0.16 }, s);

    // まわりのシール: 星・荷札・ホログラムの「0」・星
    const at = W ? [[1392, 604, 12], [900, 1128, -8], [1385, 1126, 10], [506, 556, -14]] : [[548, 730, 12], [1196, 772, 8], [588, 1130, -10], [1288, 1150, -14]];
    const stickers = [P.star(s, 0, 0, 38), P.tag(s, 0, 0, 0, ['No.000']), P.zero(s, 0, 0, 36, 46, D.holo), P.star(s, 0, 0, 26, PAL.pink)]
      .map((g, i) => ({ g, x: at[i][0], y: at[i][1], rot: at[i][2], sc: i === 1 ? 0.8 : 1 }));

    const rei = MV.rei(root, { x: L.rx, y: L.ry, h: L.rh, lift: 0.4 });

    // 文字（HTML。歌詞と同じラベルシールの見た目）
    const txt = (cls, text, i, style) => el('div', { class: cls, text, style: `position:absolute;white-space:nowrap;left:${L.tx}px;top:${L.ty[i]}px;font-size:${L.fs[i]}px;${style}` }, root);
    const ZEN = 'font-family:"Zen Maru Gothic",sans-serif;font-weight:900;';
    const PILL = `${ZEN}color:${PAL.ink};background:${PAL.yellow};border:6px solid ${PAL.ink};border-radius:99em;padding:.26em .95em .32em;line-height:1.25;box-shadow:0 .16em 0 rgba(8,10,44,.6),0 .3em .6em rgba(8,10,44,.35)`;
    const title = txt('lab', 'わすれものセンター', 0, '');
    const am0 = txt('', 'am0.', 1, `font-family:"DotGothic16",monospace;color:${PAL.mint};letter-spacing:.08em;line-height:1;text-shadow:0 .07em 0 rgba(8,10,44,.65)`);
    const pill = txt('', 'チャンネル登録おねがいします', 2, PILL), pillS = txt('', '本編はチャンネルで', 2, PILL);
    const sub = txt('', 'am0. - わすれものセンター', 3, `${ZEN}color:#FFFFFF;line-height:1.2;opacity:.92`);
    return { L, ring, stickers, rei, title, am0, pill, pillS, sub };
  },

  update(st, lt, env) {
    const { P, prog, ease } = MV;
    const L = st.L, b = env.beat, short = !!env.params.short;
    const pop = (t0, d = 0.35) => Math.max(0, ease.back(prog(lt, t0, t0 + d)));
    const put = (e, k, rot = 0) => {
      e.style.display = k <= 0.001 ? 'none' : 'block';
      e.style.transform = `translate(-50%,-50%) rotate(${rot}deg) scale(${k.toFixed(4)})`;
    };
    // 0.15 秒: 曲名、0.45 秒: am0.、0.75 秒: ピル。そのあとピルは拍で小さくふくらむ
    put(st.title, pop(0.15), -2);
    put(st.am0, pop(0.45));
    const pk = pop(0.75) * (1 + 0.035 * b.pulse * prog(lt, 1.1, 1.3));
    put(st.pill, short ? 0 : pk, 1);
    put(st.pillS, short ? pk : 0, 1);
    put(st.sub, short ? pop(0.95) : 0);

    st.ring.setAttribute('stroke-width', (92 + 8 * b.pulse).toFixed(2));
    st.stickers.forEach((q, i) => {
      const k = pop(0.15 + i * 0.2, 0.3);
      P.move(q.g, q.x, q.y, q.rot + 4 * Math.sin(env.t * 1.3 + i * 2), q.sc * k);
      q.g.setAttribute('display', k <= 0.001 ? 'none' : 'inline');
    });

    // れい: 拍ごとに手を振る
    st.rei.set({ pose: b.i % 2 ? 'front_wave2' : 'front_wave', x: L.rx, y: L.ry, h: L.rh, sy: MV.bop(env), rot: Math.sin(env.t * 1.1) * 1.2, lift: 0.4 });
  },
});
