/* 場面: counter — わすれものセンターの窓口。カウンターの上の「遺失物届」を、ほぼ真上から見る。
 * variant 0 = 1 番。番号札 → 切れかけの蛍光灯 → ひも付きのボールペン → 「色」の欄に「透明」と書く。
 * variant 1 = 最後のサビの前半（受け取り）。params.pickup が true のときも同じ絵にする。
 * 重なりの順: 背景の SVG → れい → 用紙と小物の SVG。れいは用紙の右上の角から、のぞいている。
 */
MV.scene('counter', {
  build(root, env) {
    const { svg, PAL, P } = MV, W = env.wide, INK = PAL.ink, ST = P.ST, RED = PAL.red;
    const FP = '#474C9C', PEN = '#23265C';
    // 場面は最初かくれているので、使う字体は先に読みこませておく
    for (const f of ['700 40px "Zen Maru Gothic"', '900 40px "Zen Maru Gothic"', '600 40px "Klee One"', '40px DotGothic16']) MV.pending.push(document.fonts.load(f, '字').catch(() => {}));
    const text = (p, str, x, y, size, o) => {
      const e = svg('text', Object.assign({ x, y, 'font-size': size, 'font-family': '"Zen Maru Gothic", sans-serif', 'font-weight': 700, 'text-anchor': 'middle', fill: INK }, o), p);
      e.textContent = str;
      return e;
    };
    // 置き場所（横長 / 縦長）
    // f = 用紙 [x, y, 大きさ]、peek = れい [足 x, y, 傾き, かくれる向き x, y, 身長]、rest = ペン [先 x, y, 傾き]、umb = 傘 [x, y, 傾き, 大きさ]
    const L = W
      ? { f: [960, 888, 1], yW: 520, tube: [930, 478], peek: [1268, 792, 28, -170, 120, 310], tk: [450, 800], base: [1700, 880], rest: [1420, 1040, -58], umb: [1020, 620, -50, 1], id: [440, 1000, -8, 1] }
      : { f: [985, 884, 0.94], yW: 390, tube: [960, 300], peek: [1164, 742, 8, -10, 200, 340], tk: [578, 800], base: [1440, 900], rest: [1290, 960, -30], umb: [915, 505, -50, 0.95], id: [588, 1040, -10, 0.8] };
    const [FX, FY, FS] = L.f, yW = L.yW, [tx, ty] = L.tube;

    const s = MV.canvas(root), D = P.defs(s, 'counter' + env.variant);
    // 奥の壁（線なし）。縦長では上まで見えるので、荷物の棚を置く
    const wall = svg('rect', { x: 0, y: 0, width: 1920, height: yW }, s);
    if (!W) {
      const R = env.R;
      svg('rect', { x: 0, y: 200, width: 1920, height: 14, fill: 'rgba(255,255,255,.08)' }, s);
      for (let x = 610; x < 1470;) {
        const w = 70 + R() * 90, h = 50 + R() * 90;
        svg('rect', { x, y: 200 - h, width: w, height: h, rx: 12, fill: 'rgba(255,255,255,.07)' }, s);
        svg('rect', { x: x + w / 2 - 13, y: 200 - h * 0.62, width: 26, height: 16, rx: 3, fill: [PAL.yellow, PAL.mint, PAL.pink][Math.floor(R() * 3)], opacity: 0.5 }, s);
        x += w + 18 + R() * 40;
      }
    }
    // 蛍光灯
    const glow = svg('ellipse', { cx: tx, cy: ty + 10, rx: 660, ry: 170 }, s);
    svg('rect', { x: tx - 360, y: ty - 19, width: 720, height: 38, rx: 19, fill: '#0E1030' }, s);
    svg('rect', { x: tx - 334, y: ty - 10, width: 668, height: 20, rx: 10, fill: '#565C9C' }, s);
    const tube = svg('rect', { x: tx - 334, y: ty - 10, width: 668, height: 20, rx: 10 }, s);
    // カウンターの天板（下のほうは歌詞の帯なので、何も置かない）
    const top = svg('rect', { x: 0, y: yW, width: 1920, height: 1920 - yW }, s);
    const edge = svg('rect', { x: 0, y: yW, width: 1920, height: 12 }, s);
    svg('ellipse', { cx: tx, cy: yW + 74, rx: 560, ry: 40, fill: 'rgba(255,255,255,.05)' }, s);
    const warm = svg('ellipse', { cx: 960, cy: 760, rx: 1150, ry: 760, fill: D.glow }, s);
    svg('rect', { x: 0, y: 1640, width: 1920, height: 280, fill: 'rgba(8,10,44,.32)' }, s);
    svg('rect', { x: -360, y: -300, width: 720, height: 600, rx: 12, fill: 'rgba(8,10,44,.42)', transform: `translate(${FX + 14} ${FY + 20}) rotate(-3) scale(${FS})` }, s);

    const rei = MV.rei(root, { x: L.peek[0], y: L.peek[1], h: L.peek[5] });
    const s2 = MV.canvas(root);
    s2.style.zIndex = 2;

    // 用紙「遺失物届」
    const pg = P.g(s2, FX, FY, -3, FS);
    svg('rect', Object.assign({ x: -360, y: -300, width: 720, height: 600, rx: 12, fill: PAL.cream }, ST), pg);
    text(pg, '遺失物届', -312, -208, 58, { 'text-anchor': 'start', 'letter-spacing': 14, fill: FP });   // 見出しは左寄せ（右上は傘とれいが乗る）
    svg('path', { d: 'M -316 -186 H -30', stroke: FP, 'stroke-width': 5, 'stroke-linecap': 'round' }, pg);
    svg('rect', { x: -316, y: -172, width: 632, height: 300, rx: 10, fill: '#FFFFFF' }, pg);
    svg('path', { d: 'M -316 -162 Q -316 -172 -306 -172 H -170 V 128 H -306 Q -316 128 -316 118 Z', fill: '#E4E1FF' }, pg);
    svg('path', { d: 'M -316 -72 H 316 M -316 28 H 316 M -170 -172 V 128', stroke: FP, 'stroke-width': 4 }, pg);
    svg('rect', { x: -316, y: -172, width: 632, height: 300, rx: 10, fill: 'none', stroke: FP, 'stroke-width': 5 }, pg);
    ['品名', '色', '特徴'].forEach((t, i) => text(pg, t, -243, -106 + i * 100, 44, { fill: FP }));
    // 手書きの字
    const hw = ['ビニール傘', '透明', 'シール1枚'].map((t, i) => text(pg, t, -150, -100 + i * 100, 62, { 'font-family': '"Klee One", serif', 'font-weight': 600, 'text-anchor': 'start', fill: PEN }));
    const clip = svg('rect', { x: -160, y: -80, width: 0, height: 116 }, svg('clipPath', { id: 'ctr_w' + env.variant }, D.el));
    hw[1].setAttribute('clip-path', `url(#ctr_w${env.variant})`);
    const under = svg('path', { d: 'M -146 106 H 292', stroke: '#FF7FBF', 'stroke-width': 8, 'stroke-linecap': 'round', 'stroke-dasharray': '26 18' }, pg);
    // 下の段: 印の場所と、署名の線
    svg('path', { d: 'M 24 240 H 316', stroke: FP, 'stroke-width': 4, 'stroke-linecap': 'round' }, pg);
    svg('circle', { cx: -200, cy: 214, r: 62, fill: 'none', stroke: FP, 'stroke-width': 3, 'stroke-dasharray': '5 10', opacity: 0.5 }, pg);
    const sign = svg('path', { d: 'M 44 226 c 14 -52 44 -58 40 -14 c -3 30 -26 22 -12 -8 c 16 -34 44 -30 46 2 c 2 20 14 8 22 -10 c 12 -26 30 -22 30 2 c 0 16 14 10 24 -6 c 10 -16 26 -18 28 0 q 2 14 22 -4 q 14 -12 44 -12', fill: 'none', stroke: PEN, 'stroke-width': 6, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }, pg);
    const signLen = sign.getTotalLength();
    sign.setAttribute('stroke-dasharray', `${signLen} ${signLen}`);
    // 「受取済」の印
    const splash = svg('g', { transform: 'translate(-200 214)' }, pg);
    const ring = svg('circle', { r: 80, fill: 'none', stroke: RED }, splash);
    const dots = [0, 1, 2, 3, 4, 5, 6].map((i) => svg('circle', { r: 4 + (i % 3) * 2, fill: RED }, splash));
    const stamp = P.g(pg, -200, 214, -12);
    svg('circle', { r: 76, fill: 'rgba(229,72,77,.08)', stroke: RED, 'stroke-width': 8 }, stamp);
    svg('circle', { r: 61, fill: 'none', stroke: RED, 'stroke-width': 3.5 }, stamp);
    text(stamp, '受取済', 0, 14, 38, { 'font-weight': 900, fill: RED });

    // 番号札（上のふちはミシン目）
    const ticket = P.g(s2, 0, 0);
    let td = 'M -86 -104';
    for (let i = 0; i < 8; i++) td += ' a 10.75 10.75 0 0 0 21.5 0';
    td += ' V 92 Q 86 112 66 112 H -66 Q -86 112 -86 92 Z';
    svg('path', { d: td, fill: 'rgba(8,10,44,.38)', transform: 'translate(9 12)' }, ticket);
    svg('path', Object.assign({ d: td, fill: PAL.yellow }, ST), ticket);
    text(ticket, '番号札', 0, -46, 28);
    svg('path', { d: 'M -62 -28 H 62', stroke: INK, 'stroke-width': 4, 'stroke-dasharray': '4 9', 'stroke-linecap': 'round', opacity: 0.55 }, ticket);
    text(ticket, '47', 0, 70, 112, { 'font-family': 'DotGothic16, monospace', 'font-weight': 400 });

    // 身分証（顔は描かない。灰色の枠だけ）
    const idc = P.g(s2, 0, 0);
    svg('rect', { x: -116, y: -68, width: 250, height: 160, rx: 20, fill: 'rgba(8,10,44,.38)' }, idc);
    svg('rect', Object.assign({ x: -125, y: -80, width: 250, height: 160, rx: 20, fill: '#FFFFFF' }, ST), idc);
    svg('rect', { x: -108, y: -63, width: 216, height: 22, rx: 8, fill: PAL.mint }, idc);
    svg('rect', Object.assign({ x: -106, y: -28, width: 76, height: 92, rx: 8, fill: '#C5C8DA' }, ST, { 'stroke-width': 4 }), idc);
    svg('path', { d: 'M -68 -14 a 15 15 0 1 0 0.1 0 Z M -98 60 Q -98 24 -68 24 Q -38 24 -38 60 Z', fill: '#9BA0BD' }, idc);
    [0, 1, 2].forEach((i) => svg('rect', { x: -12, y: -22 + i * 30, width: [112, 86, 100][i], height: 13, rx: 6.5, fill: i ? PAL.lav2 : INK, opacity: i ? 0.7 : 0.85 }, idc));

    const umb = P.umbrella(s2, 0, -900, 0, 1);
    umb.firstChild.setAttribute('fill', 'rgba(170,226,246,.5)');   // 紙の上でも見えるように、すこし色をつける
    // ひも付きのボールペン。ペンの原点はペン先で、+y の向きに軸がのびる
    const cord = [[INK, 10], [PAL.pink, 4.5]].map(([c, w]) => svg('path', { fill: 'none', stroke: c, 'stroke-width': w, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }, s2));
    svg('circle', Object.assign({ cx: L.base[0], cy: L.base[1], r: 25, fill: PAL.lav2 }, ST), s2);
    svg('circle', { cx: L.base[0], cy: L.base[1], r: 8, fill: INK }, s2);
    const pen = P.g(s2, 0, 0);
    svg('path', Object.assign({ d: 'M 0 0 L -10 30 H 10 Z', fill: '#FFFFFF' }, ST, { 'stroke-width': 5 }), pen);
    svg('rect', Object.assign({ x: -13, y: 30, width: 26, height: 160, rx: 6, fill: PAL.mint }, ST, { 'stroke-width': 6 }), pen);
    svg('rect', Object.assign({ x: -13, y: 30, width: 26, height: 44, rx: 6, fill: PAL.lav2 }, ST, { 'stroke-width': 6 }), pen);
    svg('rect', Object.assign({ x: -13, y: 176, width: 26, height: 26, rx: 8, fill: PAL.pink }, ST, { 'stroke-width': 6 }), pen);
    svg('path', { d: 'M 13 98 H 22 V 166', fill: 'none', stroke: INK, 'stroke-width': 6, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }, pen);

    const sparks = [[34, PAL.yellow], [22, '#FFFFFF'], [26, PAL.mint]].map(([r, c]) => {
      const g = P.spark(s2, 0, 0, r, c);
      for (const k of ['stroke', 'stroke-width', 'stroke-linejoin']) g.firstChild.setAttribute(k, { stroke: INK, 'stroke-width': 5, 'stroke-linejoin': 'round' }[k]);
      return g;
    });
    const dark = svg('rect', { x: 0, y: 0, width: 1920, height: 1920, fill: '#060822', opacity: 0 }, s2);
    return { L, wall, glow, tube, top, edge, warm, rei, hw, clip, under, sign, signLen, ring, dots, stamp, ticket, idc, umb, cord, pen, sparks, dark, glows: [D.glowc, D.glow] };
  },

  update(st, lt, env) {
    const { P, prog, lerp, ease, clamp } = MV, L = st.L, b = env.beat;
    const pick = env.variant === 1 || !!env.params.pickup;
    const c0 = env.cue(0), c1 = env.cue(1), c2 = env.cue(2), c3 = env.cue(3);
    const show = (e, on) => { e.style.display = on ? '' : 'none'; };
    const K = Math.cos(-3 * Math.PI / 180), S = Math.sin(-3 * Math.PI / 180);
    const toW = (x, y) => [L.f[0] + (x * K - y * S) * L.f[2], L.f[1] + (x * S + y * K) * L.f[2]];   // 用紙の上の位置 → 世界の位置

    // 明かり。1 番は、歌に合わせて蛍光灯がちらつく。受け取りの場面は、明るく暖かい
    let k = 0;
    if (!pick) for (const [a, d, z] of [[0.1, 0.13, 0.9], [0.4, 0.08, 0.6], [0.64, 0.3, 1], [1.42, 0.11, 0.75]]) {
      const u = (lt - c1 - a) / d;
      if (u > 0 && u < 1) k = Math.max(k, z * Math.sqrt(Math.sin(u * Math.PI)));
    }
    st.wall.setAttribute('fill', pick ? '#3B3373' : '#1C2052');
    st.top.setAttribute('fill', pick ? '#50468E' : '#2B3170');
    st.edge.setAttribute('fill', pick ? '#8A6CC0' : '#4A50A8');
    st.tube.setAttribute('fill', pick ? '#FFF1CF' : '#EEF2FF');
    st.tube.setAttribute('opacity', (1 - 0.9 * k).toFixed(3));
    st.glow.setAttribute('fill', st.glows[pick ? 1 : 0]);
    st.glow.setAttribute('opacity', (1 - k).toFixed(3));
    st.warm.setAttribute('opacity', pick ? 0.55 : 0);
    st.dark.setAttribute('opacity', (0.4 * k).toFixed(3));

    // 用紙の中身
    const wr = pick ? 1 : prog(lt, c3, c3 + 1.4);
    st.clip.setAttribute('width', (wr * 140).toFixed(1));
    show(st.hw[2], pick);
    st.under.setAttribute('opacity', pick ? 0 : (0.55 + 0.4 * Math.sin(lt * 3.2)).toFixed(3));

    // 番号札（1 番だけ）
    const tk = prog(lt, c0, c0 + 0.42);
    show(st.ticket, !pick && tk > 0);
    P.move(st.ticket, L.tk[0], L.tk[1] - 46 * (1 - ease.bounce(tk)), lerp(-18, 5, ease.out(tk)), lerp(0.3, 1, ease.back(tk)) * (1 + 0.025 * b.pulse));

    // 受け取り: 印 → 傘 → 身分証と署名
    const q0 = lt - c0, land = prog(q0, 0, 0.16), sq = q0 > 0.16 ? Math.exp(-(q0 - 0.16) * 13) * Math.cos((q0 - 0.16) * 26) : 0;
    show(st.stamp, pick && q0 > 0);
    P.move(st.stamp, -200, 214, -12, lerp(2.2, 1, land * land) * (1 + 0.16 * sq), lerp(2.2, 1, land * land) * (1 - 0.16 * sq));
    st.stamp.setAttribute('opacity', clamp(q0 / 0.06).toFixed(3));
    const sp = prog(q0, 0.16, 0.6), spo = pick && sp > 0 && sp < 1 ? 1 - sp : 0;
    st.ring.setAttribute('r', (80 + 56 * ease.out(sp)).toFixed(1));
    st.ring.setAttribute('stroke-width', (6 * (1 - sp)).toFixed(2));
    st.ring.setAttribute('opacity', spo.toFixed(3));
    st.dots.forEach((e, i) => {
      const a = i * 0.9 + 0.3, r = 84 + (44 + (i % 3) * 16) * ease.out(sp);
      e.setAttribute('cx', (Math.cos(a) * r).toFixed(1));
      e.setAttribute('cy', (Math.sin(a) * r).toFixed(1));
      e.setAttribute('opacity', spo.toFixed(3));
    });
    const [ux0, uy0, ur0, us] = L.umb;
    const ua = ease.out(prog(lt, c1, c1 + 0.55)), q1 = lt - c1 - 0.42;
    const ur = ur0 - 16 * (1 - ua) + (q1 > 0 ? 5 * Math.exp(-q1 * 5) * Math.sin(q1 * 15) : 0), uy = uy0 - 900 * (1 - ua);
    show(st.umb, pick && lt >= c1);
    P.move(st.umb, ux0 - 120 * (1 - ua), uy, ur, us);
    const ia = prog(lt, c2, c2 + 0.5);
    show(st.idc, pick && ia > 0);
    P.move(st.idc, L.id[0] - 700 * (1 - ease.back(ia) * 0.5 - ease.out(ia) * 0.5), L.id[1], L.id[2] - 24 * (1 - ease.out(ia)), L.id[3]);
    const sg = pick ? prog(lt, c2 + 0.65, c2 + 1.75) : 0;
    st.sign.setAttribute('stroke-dashoffset', (st.signLen * (1 - sg)).toFixed(1));
    show(st.sign, sg > 0);

    // ボールペン。置き場所 → 紙の上（go = 0..1）。ひもは毎回つなぎ直す
    let go, qx, qy, wig = 0, tilt = -38;
    if (!pick) {
      const m2 = ease.io(prog(lt, c3 + 1.55, c3 + 2.3)), writing = wr > 0 && wr < 1 ? 1 : 0;
      go = ease.io(prog(lt, c2 + 0.5, c2 + 1.4));
      // 「色」の欄で書いて、そのあと「特徴」の欄で手が止まる
      [qx, qy] = toW(lerp(-150 + 132 * wr + writing * 5 * Math.sin(wr * 43), -132 + 9 * Math.sin(lt * 2.1), m2), lerp(-22 + writing * 22 * Math.sin(wr * 29), 76 + 5 * Math.sin(lt * 4.7), m2) - (writing ? 0 : 10 + 4 * Math.sin(lt * 3.4)));
      wig = 9 * Math.sin(prog(lt, c2, c2 + 0.55) * Math.PI) * Math.sin((lt - c2) * 24) + writing * 4 * Math.sin(wr * 29) + m2 * 3 * Math.sin(lt * 2.1);
    } else {
      const pt = st.sign.getPointAtLength(st.signLen * sg);
      go = ease.io(prog(lt, c2 + 0.12, c2 + 0.65)) * (1 - ease.io(prog(lt, c2 + 1.85, c2 + 2.5)));
      [qx, qy] = toW(pt.x, pt.y);
      wig = sg > 0 && sg < 1 ? 4 * Math.sin(sg * 30) : 0;
      tilt = -74;   // 署名のときは寝かせる（歌詞の帯に入らないように）
    }
    const lift = pick ? 0 : Math.sin(prog(lt, c2, c2 + 0.55) * Math.PI);
    const px = lerp(L.rest[0], qx, go), py = lerp(L.rest[1], qy, go) - 50 * Math.sin(go * Math.PI) - 26 * lift, pr = lerp(L.rest[2], tilt, go) + wig;
    P.move(st.pen, px, py, pr, 1.3);
    const pa = pr * Math.PI / 180, [bx, by] = L.base, dx = px - Math.sin(pa) * 262 - bx, dy = py + Math.cos(pa) * 262 - by, len = Math.hypot(dx, dy) || 1;
    const amp = clamp(4200 / len, 5, 15), sag = clamp(110 - len * 0.12, 16, 80);
    let d = '';
    for (let i = 0; i <= 108; i++) {
      const u = i / 108, w = u * 18 * Math.PI, e = Math.min(1, u * 9, (1 - u) * 9) * amp;
      const cx = bx + dx * u + (dx / len) * Math.cos(w) * e * 0.8 - (dy / len) * Math.sin(w) * e;
      const cy = by + dy * u + (dy / len) * Math.cos(w) * e * 0.8 + (dx / len) * Math.sin(w) * e + sag * 4 * u * (1 - u);
      d += (i ? 'L' : 'M') + cx.toFixed(1) + ' ' + cy.toFixed(1);
    }
    st.cord.forEach((e) => e.setAttribute('d', d));

    // れい: 角からのぞく。受け取りでは、傘が届いたら持ち手のシールにもどる
    const [fx, fy, fr, hx, hy, fh] = L.peek;
    const on = pick && lt >= c1 - 0.08, q3 = lt - c3;
    let hide = 1 - ease.back(prog(lt, 0.12, 0.6));
    if (pick) hide = Math.max(hide, ease.io(prog(lt, c1 - 0.42, c1 - 0.14)));
    hide += 0.22 * k + 0.05 * Math.sin(lt * 1.3);
    const auto = MV.autoPose('front', env.t, env);
    st.rei.el.style.zIndex = on ? 3 : 1;
    if (on) {
      const ra = ur * Math.PI / 180, pop = 1 + 0.3 * Math.sin(prog(q3, 0, 0.36) * Math.PI);
      st.rei.set({ x: ux0 - 120 * (1 - ua) - Math.sin(ra) * 150 * us, y: uy + Math.cos(ra) * 150 * us, rot: ur, h: (env.wide ? 260 : 280) * pop, lift: 0, sx: 1, sy: q3 > 0.4 ? MV.bop(env) : 1, pose: q3 >= 0 ? (q3 < 0.6 ? 'front_wide' : 'front_smile') : auto });
    } else {
      st.rei.set({ x: fx + hx * hide, y: fy + hy * hide, rot: fr, h: fh, lift: 0, sx: 1, sy: MV.bop(env), pose: k > 0.3 || (pick && q0 > 0.14 && q0 < 0.7) ? 'front_wide' : auto });
    }
    const R0 = ur0 * Math.PI / 180, kx = ux0 - Math.sin(R0) * (150 * us - 200), ky = uy0 + Math.cos(R0) * (150 * us - 200);   // 持ち手の上の、れいの顔
    st.sparks.forEach((g, i) => {
      const a = prog(q3, i * 0.12, i * 0.12 + 0.28);
      show(g, pick && a > 0);
      P.move(g, kx + [-106, 104, -168][i], ky + [-6, -30, -52][i], 12 * Math.sin(lt * 2 + i), ease.back(a) * (0.8 + 0.2 * Math.sin(lt * 6 + i * 2)));
    });
  },
});
