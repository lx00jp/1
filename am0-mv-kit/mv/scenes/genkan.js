/* 場面: genkan（2 番の A メロ）— 何週間かあと、家の玄関。夜。
 * 傘立てにビニール傘が 1 本ずつ増えて、財布から受付票が出てくる。カレンダーは 2 拍ごとに 1 枚めくれる。
 * れいはドアの小窓の「外側」に貼りついて、中をのぞいている（ガラス越し）。
 * 重ねる順: 下の SVG（壁・ドア・傘立て）→ れい → 上の SVG（ガラスの色・窓わく・財布）。 */
MV.scene('genkan', {
  build(root, env) {
    const { svg, PAL, P } = MV;
    const W = env.wide, v = env.variant, FY = 1215;
    const O = (a, b) => Object.assign(a, P.ST, b);            // 主線つき
    // 縦長はドアを高く、れいを少し大きく。右端は Shorts の UI がかぶるので傘立てを左へ寄せる
    // dx,dw,dTop = ドア、ww,wh,wy = 小窓、rh = れい、sx,us = 傘立てと傘の大きさ、wx,ws = 財布、calY = カレンダーの上端、fall = 傘が落ちてくる高さ
    const L = W ? { dx: 670, dw: 350, dTop: 482, ww: 172, wh: 300, wy: 530, rh: 250, sx: 1270, us: 0.72, wx: 940, ws: 0.9, calY: 470, fall: 840 }
      : { dx: 665, dw: 390, dTop: 396, ww: 192, wh: 340, wy: 450, rh: 290, sx: 1160, us: 0.78, wx: 850, ws: 0.85, calY: 436, fall: 1260 };
    const s = MV.canvas(root);
    const D = P.defs(s, 'genkan' + v);
    const wall = svg('linearGradient', { id: 'wall_genkan' + v, x1: 0, y1: 0, x2: 0, y2: 1 }, D.el);
    [[0, '#40306E'], [0.5, '#2D2A6C'], [1, '#242561']].forEach(([o, c]) => svg('stop', { offset: o, 'stop-color': c }, wall));
    svg('rect', { x: 0, y: 0, width: 1920, height: FY, fill: `url(#wall_genkan${v})` }, s);
    for (let x = 40; x < 1920; x += 160) svg('rect', { x, y: 0, width: 80, height: FY, fill: 'rgba(255,255,255,.02)' }, s);

    // 天井の明かり（横長では画面のすぐ上にあって、光だけが届く）
    svg('circle', { cx: 960, cy: 310, r: 660, fill: D.glow }, s);
    svg('rect', { x: 956, y: 0, width: 8, height: 200, fill: '#15173A' }, s);
    svg('path', O({ d: 'M 878 300 Q 960 150 1042 300 Z', fill: '#FFE9A8' }), s);

    // 奥の家具（線なし）: 左にくつ箱と鉢植え、右に「0」の額
    svg('rect', { x: 70, y: 905, width: 330, height: 310, fill: '#211F58' }, s);
    svg('rect', { x: 56, y: 889, width: 358, height: 20, rx: 6, fill: '#34317C' }, s);
    svg('rect', { x: 233, y: 925, width: 4, height: 270, fill: '#191848' }, s);
    for (const cx of [213, 257]) svg('circle', { cx, cy: 1050, r: 8, fill: '#4A47A0' }, s);
    for (const [rot, len] of [[-34, 86], [0, 108], [34, 86]]) svg('ellipse', { cx: 0, cy: -len / 2, rx: 20, ry: len / 2, transform: `translate(160 836) rotate(${rot})`, fill: '#2C5E78' }, s);
    svg('path', { d: 'M 122 889 L 130 826 L 190 826 L 198 889 Z', fill: '#34317C' }, s);
    svg('rect', { x: 1570, y: 560, width: 230, height: 290, rx: 8, fill: '#3A3782' }, s);
    svg('rect', { x: 1590, y: 580, width: 190, height: 250, fill: '#242260' }, s);
    svg('ellipse', { cx: 1685, cy: 705, rx: 48, ry: 62, fill: 'none', stroke: '#5A55B4', 'stroke-width': 20 }, s);
    svg('rect', { x: 0, y: FY - 30, width: 1920, height: 30, fill: '#1C1B4E' }, s);

    // ドア（わく → 板 → 小窓のガラス → 郵便受け → ノブ）
    const PANE = '#4854A8';
    const x0 = L.dx - L.dw / 2, wx0 = L.dx - L.ww / 2, my = L.wy + L.wh + 58;
    svg('rect', O({ x: x0 - 24, y: L.dTop - 24, width: L.dw + 48, height: FY - L.dTop + 90, rx: 44, fill: '#3B3688' }), s);
    svg('rect', O({ x: x0, y: L.dTop, width: L.dw, height: FY - L.dTop + 60, rx: 30, fill: '#7C76D2' }), s);
    svg('rect', { x: x0 + 40, y: 985, width: L.dw - 80, height: 180, rx: 20, fill: '#6A64C2' }, s);
    svg('rect', { x: wx0, y: L.wy, width: L.ww, height: L.wh, rx: 22, fill: PANE }, s);
    svg('rect', O({ x: L.dx - 80, y: my, width: 160, height: 40, rx: 12, fill: '#DCD8FF' }), s);
    svg('rect', { x: L.dx - 56, y: my + 16, width: 112, height: 8, rx: 4, fill: PAL.ink }, s);
    svg('circle', O({ cx: x0 + L.dw - 52, cy: 918, r: 25, fill: PAL.yellow }), s);
    svg('circle', { cx: x0 + L.dw - 60, cy: 910, r: 7, fill: '#FFF3C4' }, s);

    // 床（ここから下は歌詞の帯）
    svg('rect', { x: 0, y: FY, width: 1920, height: 705, fill: '#1B1840' }, s);
    svg('rect', { x: 0, y: FY, width: 1920, height: 12, fill: '#5B50AC' }, s);

    // スニーカー 1 足（ドアの前）
    for (const x of [x0 + 12, x0 + 104]) {
      const g = P.g(s, x, FY - 2);
      svg('path', O({ d: 'M 6 -16 C 4 -40 30 -46 52 -50 L 78 -70 Q 96 -80 112 -72 L 122 -64 Q 132 -40 126 -16 Z', fill: '#FFFFFF' }), g);
      svg('path', O({ d: 'M 6 -16 C 5 -36 22 -42 40 -45 Q 48 -30 42 -16 Z', fill: PAL.mint }, { 'stroke-width': 5 }), g);
      svg('path', { d: 'M 58 -52 L 70 -40 M 68 -60 L 80 -48 M 78 -68 L 90 -56', fill: 'none', stroke: PAL.ink, 'stroke-width': 5, 'stroke-linecap': 'round' }, g);
      svg('path', { d: 'M 86 -24 Q 102 -34 118 -52', fill: 'none', stroke: PAL.pink, 'stroke-width': 9, 'stroke-linecap': 'round' }, g);
      svg('rect', O({ x: 0, y: -18, width: 132, height: 18, rx: 9, fill: PAL.yellow }), g);
    }

    // 日めくりカレンダー（傘立ての上）
    const cx = L.sx - 95, cal = P.g(s, cx, L.calY);
    const numAt = { x: 0, y: 142, 'text-anchor': 'middle', 'font-family': 'DotGothic16, monospace', 'font-size': 92, fill: PAL.ink };
    svg('rect', O({ x: -72, y: 0, width: 144, height: 176, rx: 14, fill: '#FFFFFF' }), cal);
    svg('path', O({ d: 'M -72 42 L -72 14 Q -72 0 -58 0 L 58 0 Q 72 0 72 14 L 72 42 Z', fill: PAL.red }), cal);
    for (const hx of [-34, 34]) svg('circle', { cx: hx, cy: 20, r: 7, fill: '#FFFFFF' }, cal);
    const num = svg('text', numAt, cal);

    // 傘立て（奥の輪 → 傘 → 手前の輪・脚・受け皿）
    const tube = (g, d) => { for (const [c, w] of [[PAL.ink, 20], ['#C9C4FF', 8]]) svg('path', { d, fill: 'none', stroke: c, 'stroke-width': w, 'stroke-linecap': 'round' }, g); };
    const back = P.g(s, L.sx, FY), umG = svg('g', {}, s), front = P.g(s, L.sx, FY);
    tube(back, 'M -112 -250 A 112 24 0 0 1 112 -250'); tube(back, 'M -112 -128 A 112 20 0 0 1 112 -128');
    const HAND = ['#FFFFFF', PAL.mint, PAL.pink];
    const ums = [[-52, -8, 1], [4, 2, 1], [50, 6, -1]].map(([tx, rot, flip], i) => ({ g: P.umbrella(umG, 0, 0, 0, 1, { handle: HAND[i] }), tx: L.sx + tx, rot, flip }));
    tube(front, 'M -112 -250 L -112 -24'); tube(front, 'M 112 -250 L 112 -24');
    tube(front, 'M -112 -250 A 112 24 0 0 0 112 -250'); tube(front, 'M -112 -128 A 112 20 0 0 0 112 -128');
    svg('rect', O({ x: -130, y: -36, width: 260, height: 36, rx: 14, fill: '#8C93C9' }), front);

    // めくれて落ちるカレンダーの 1 枚、「3」のバッジ
    const page = P.g(s, cx, L.calY);
    svg('rect', O({ x: -68, y: 42, width: 136, height: 130, rx: 8, fill: '#FFFFFF' }, { 'stroke-width': 5 }), page);
    const pnum = svg('text', numAt, page);
    const badge = P.g(s, 0, 0);
    svg('circle', { cx: 0, cy: 0, r: 67, fill: '#FFFFFF' }, badge);
    svg('circle', O({ cx: 0, cy: 0, r: 56, fill: PAL.yellow }), badge);
    svg('text', { x: 0, y: 31, 'text-anchor': 'middle', 'font-family': 'DotGothic16, monospace', 'font-size': 90, fill: PAL.ink }, badge).textContent = '3';

    // れいは小窓の形で切り抜く（場面の頭で、窓の下からひょこっと出てくる）
    const win = MV.el('div', { style: `position:absolute;left:${wx0}px;top:${L.wy}px;width:${L.ww}px;height:${L.wh}px;overflow:hidden;border-radius:22px` }, root);
    const rei = MV.rei(win, { x: L.ww / 2, y: L.wh - 14, h: L.rh, o: 0.9, lift: 0 });

    // ---- ここから、れいより手前 ----
    const s2 = MV.canvas(root);
    svg('rect', { x: wx0, y: L.wy, width: L.ww, height: L.wh, rx: 22, fill: PANE, opacity: 0.26 }, s2);
    svg('path', { d: `M ${wx0 + 30} ${L.wy + 94} L ${wx0 + 80} ${L.wy + 34} M ${wx0 + 32} ${L.wy + 136} L ${wx0 + 58} ${L.wy + 104} M ${wx0 + L.ww - 58} ${L.wy + L.wh - 30} L ${wx0 + L.ww - 30} ${L.wy + L.wh - 64}`, fill: 'none', stroke: '#FFFFFF', 'stroke-width': 11, 'stroke-linecap': 'round', opacity: 0.22 }, s2);
    for (const [c, w] of [[PAL.ink, 24], ['#DCD8FF', 10]]) svg('rect', { x: wx0, y: L.wy, width: L.ww, height: L.wh, rx: 22, fill: 'none', stroke: c, 'stroke-width': w }, s2);

    // 財布。原点は底の真ん中（床の線の上に立つ）。紙は財布の中から上へ出てくる
    const clip = svg('clipPath', { id: 'clip_genkan' + v }, svg('defs', {}, s2));
    svg('rect', { x: -400, y: -700, width: 800, height: 692 }, clip);
    const wal = P.g(s2, L.wx, FY);
    const wBack = svg('rect', O({ x: -215, y: -246, width: 430, height: 246, rx: 30, fill: '#CFA25C' }), wal);
    const papers = svg('g', { 'clip-path': `url(#clip_genkan${v})` }, wal);
    const receipt = (bars) => {
      const g = P.g(papers, 0, 0);
      svg('rect', O({ x: -70, y: -280, width: 140, height: 280, rx: 6, fill: '#FFFFFF' }, { 'stroke-width': 5 }), g);
      bars.forEach((w, i) => svg('rect', { x: -52, y: -256 + i * 24, width: w, height: i === 4 ? 12 : 8, rx: 4, fill: i === 4 ? PAL.ink : '#C4C6DE' }, g));
      return g;
    };
    const rcL = receipt([70, 100, 84, 100, 60]), rcR = receipt([96, 60, 100, 76, 104]);
    const YF = -236;                                          // 折り目の高さ
    const slipG = P.g(papers, 0, 0);
    const slip = svg('path', O({ d: '', fill: '#FFF0C2' }, { 'stroke-width': 5 }), slipG);
    const text = (t, y, size, fam, wt) => { svg('text', { x: 0, y, 'text-anchor': 'middle', 'font-family': fam, 'font-weight': wt, 'font-size': size, fill: PAL.ink }, slipG).textContent = t; };
    text('受付票', -264, 52, '"Zen Maru Gothic", sans-serif', 900);
    text('No.47', -182, 44, 'DotGothic16, monospace', 400);
    for (const y of [-134, -110]) svg('rect', { x: -70, y, width: 74, height: 8, rx: 4, fill: '#D8C48E' }, slipG);
    svg('circle', { cx: 52, cy: -118, r: 22, fill: 'none', stroke: PAL.red, 'stroke-width': 5, opacity: 0.75 }, slipG);
    const fold = svg('path', { d: '', fill: 'none', stroke: PAL.ink, 'stroke-width': 4, 'stroke-dasharray': '9 9', 'stroke-linecap': 'round', opacity: 0.6 }, slipG);
    const wFront = svg('rect', O({ x: -215, y: -205, width: 430, height: 205, rx: 30, fill: PAL.tag }), wal);
    const stitch = svg('rect', { x: -199, y: -189, width: 398, height: 173, rx: 18, fill: 'none', stroke: '#B58A48', 'stroke-width': 4, 'stroke-dasharray': '12 10', 'stroke-linecap': 'round' }, wal);
    const spine = svg('path', { d: 'M 0 -198 L 0 -8 M -186 -112 H -26 M 26 -112 H 186', fill: 'none', stroke: '#8E6A34', 'stroke-width': 5, 'stroke-linecap': 'round' }, wal);

    return { L, num, pnum, page, cx, back, front, ums, badge, rei, wal, wBack, wFront, stitch, spine, rcL, rcR, slipG, slip, fold, YF };
  },

  update(st, lt, env) {
    const { P, prog, ease, lerp, clamp } = MV;
    const L = st.L, b = env.beat, FY = 1215;
    const c0 = env.cue(0), c1 = env.cue(1), c2 = env.cue(2), c3 = env.cue(3);

    // カレンダー: 2 拍ごとに 1 枚、めくれて落ちて消える
    const n = Math.floor(b.i / 2), f = prog((b.i - n * 2 + b.ph) / 2, 0, 0.7), dir = n % 2 ? 1 : -1;
    const day = (m) => String(((m % 31) + 31) % 31 + 1);
    st.num.textContent = day(n);
    st.pnum.textContent = day(n - 1);
    P.move(st.page, st.cx + dir * 46 * f, L.calY + ease.in(f) * 220, dir * 32 * f);
    st.page.setAttribute('opacity', (1 - prog(f, 0.35, 1)).toFixed(3));

    // 傘: 1 本目は cue(0)、2 本目はその約 1.1 秒あと、3 本目は cue(1)。上から落ちて、はねる
    const T = [c0, Math.max(c0 + 0.3, Math.min(c0 + 1.1, c1 - 0.45)), c1];
    const FALL = 0.32, len = 610 * L.us;
    const land = T.map((t0) => lt - t0 - FALL);               // 着地してからの秒
    let squash = 0;
    st.ums.forEach((u, i) => {
      const a = lt - T[i], q = land[i], big = i === 2 ? 2.4 : 1;
      let y = 0, rot = u.rot;
      if (q < 0) y = -L.fall * (1 - Math.pow(Math.max(a, 0) / FALL, 2));
      else {
        y = -42 * big * Math.abs(Math.sin((q * Math.PI) / 0.24)) * Math.exp(-q * 6);
        rot += 3.4 * big * Math.sin(q * 15) * Math.exp(-q * 4.5);
        squash += big * Math.exp(-q * 10);
      }
      // あとから来た傘に押されて、先にいた傘もゆれる
      for (let j = i + 1; j < 3; j++) if (land[j] > 0) rot += (j === 2 ? 3 : 1.6) * Math.sin(land[j] * 17 + i * 2) * Math.exp(-land[j] * 5);
      const r = (rot * Math.PI) / 180;
      P.move(u.g, u.tx + len * Math.sin(r), FY - 22 + y - len * Math.cos(r), rot, L.us * u.flip, L.us);
      u.g.setAttribute('display', a < 0 ? 'none' : 'inline');
    });
    const sq = Math.min(1, squash);
    for (const g of [st.back, st.front]) P.move(g, L.sx, FY, 0, 1 + 0.03 * sq, 1 - 0.045 * sq);

    // 3 本目で「3」のバッジ。れいは 1.2 秒だけ笑う
    const t3 = T[2] + FALL, bk = ease.back(prog(lt, t3, t3 + 0.3));
    P.move(st.badge, L.sx + 90, L.calY + 112, -8, Math.max(0, bk) * (1 + 0.05 * b.pulse));
    st.badge.setAttribute('display', bk <= 0.001 ? 'none' : 'inline');
    const smile = lt >= t3 && lt < t3 + 1.2;
    const hop = smile ? Math.abs(Math.sin(((lt - t3) * Math.PI) / 0.3)) * Math.exp(-(lt - t3) * 4) : 0;
    const peek = 1 - ease.back(prog(lt, 0.15, 0.65));           // 1 = まだ窓の下にかくれている
    st.rei.set({
      pose: smile ? 'front_smile' : MV.autoPose('front', env.t, env),
      x: L.ww / 2 + Math.sin(lt * 0.8) * 3, y: L.wh - 14 - hop * 8 + peek * (L.rh + 40), h: L.rh,
      rot: Math.sin(lt * 0.8) * 1.2, sy: MV.bop(env, 0.03), o: 0.9, lift: 0,
    });

    // 財布: 下からすべり上がって開き、レシート 2 枚と受付票が出てくる
    const up = prog(lt, c2, c2 + 0.45), open = ease.back(prog(lt, c2 + 0.32, c2 + 0.66));
    st.wal.setAttribute('display', up <= 0 ? 'none' : 'inline');
    st.wal.setAttribute('opacity', prog(up, 0, 0.25).toFixed(3));
    P.move(st.wal, L.wx, FY + (1 - ease.back(up)) * 320, (1 - ease.out(up)) * -6, L.ws);
    const ww = lerp(236, 430, open);
    for (const e of [st.wBack, st.wFront]) { e.setAttribute('x', (-ww / 2).toFixed(1)); e.setAttribute('width', ww.toFixed(1)); }
    st.stitch.setAttribute('x', (-ww / 2 + 16).toFixed(1));
    st.stitch.setAttribute('width', (ww - 32).toFixed(1));
    st.spine.setAttribute('opacity', (0.55 * clamp(open)).toFixed(3));
    const down = (t0) => (1 - ease.back(prog(lt, t0, t0 + 0.4))) * 290;   // 財布の中に沈んでいる深さ
    P.move(st.rcL, -92 * open, -120 + down(c2 + 0.5), -5 * open);
    P.move(st.rcR, 96 * open, -105 + down(c2 + 0.6), 5 * open);

    // 受付票: cue(3) で折り目が出て、そこから小さく裂ける。紙はこまかくふるえる
    const YF = st.YF;
    const tr = prog(lt, c3 + 0.15, c3 + 0.55) * (0.55 + 0.45 * b.pulse);
    const wob = tr * (0.75 * Math.sin(lt * 34) + 0.35 * Math.sin(lt * 53 + 1));
    P.move(st.slipG, wob * 1.5, -140 + down(c2 + 0.72), wob);
    const fk = ease.out(prog(lt, c3, c3 + 0.45)), nk = ease.out(prog(lt, c3 + 0.4, c3 + 1.0));
    st.fold.setAttribute('d', `M -86 ${YF} L ${(-86 + 172 * fk).toFixed(1)} ${YF}`);
    st.fold.setAttribute('display', fk <= 0 ? 'none' : 'inline');
    const dd = nk * (38 + 5 * tr * Math.sin(lt * 34)), kk = nk * 13;
    st.slip.setAttribute('d', `M -95 -330 L 95 -330 L 95 ${(YF - kk).toFixed(1)} L ${(95 - dd).toFixed(1)} ${YF} L 95 ${(YF + kk).toFixed(1)} L 95 0 L -95 0 Z`);
  },
});
