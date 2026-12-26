/* 場面で共通に使う小道具。どれも SVG の <g> に描き足して、その <g> を返す。
 * 絵のきまり: 手前の物は紺の主線(太さ 7、角は丸)、奥の背景は線なしの面だけ。 */
(() => {
  const { svg, PAL } = MV;
  const P = (MV.P = {});
  const INK = PAL.ink;
  const ST = { stroke: INK, 'stroke-width': 7, 'stroke-linejoin': 'round', 'stroke-linecap': 'round' };
  P.ST = ST;
  P.g = (parent, x = 0, y = 0, rot = 0, s = 1) => svg('g', { transform: `translate(${x} ${y}) rotate(${rot}) scale(${s})` }, parent);
  /** 位置を動かす。 */
  P.move = (g, x, y, rot = 0, sx = 1, sy = sx) => g.setAttribute('transform', `translate(${x.toFixed(2)} ${y.toFixed(2)}) rotate(${rot.toFixed(3)}) scale(${sx.toFixed(4)} ${sy.toFixed(4)})`);

  /** ホログラムなどのグラデーション。場面の SVG ごとに 1 回呼ぶ。id の重複を避けるため key を付ける。 */
  P.defs = (root, key) => {
    const d = svg('defs', {}, root);
    const holo = svg('linearGradient', { id: 'holo_' + key, x1: 0, y1: 0, x2: 1, y2: 1 }, d);
    [[0, '#FFFFFF'], [0.2, '#9FF5E4'], [0.42, '#C9BEFF'], [0.64, '#FFA9DC'], [0.86, '#FFE89A'], [1, '#FFFFFF']]
      .forEach(([o, c]) => svg('stop', { offset: o, 'stop-color': c }, holo));
    const glow = svg('radialGradient', { id: 'glow_' + key }, d);
    [[0, 'rgba(255,217,138,.75)'], [0.45, 'rgba(255,217,138,.22)'], [1, 'rgba(255,217,138,0)']].forEach(([o, c]) => svg('stop', { offset: o, 'stop-color': c }, glow));
    const glowc = svg('radialGradient', { id: 'glowc_' + key }, d);
    [[0, 'rgba(190,200,255,.55)'], [0.5, 'rgba(190,200,255,.16)'], [1, 'rgba(190,200,255,0)']].forEach(([o, c]) => svg('stop', { offset: o, 'stop-color': c }, glowc));
    return { holo: `url(#holo_${key})`, glow: `url(#glow_${key})`, glowc: `url(#glowc_${key})`, el: d };
  };

  P.star = (parent, x, y, r, fill = PAL.yellow, rot = 0, sw = 5) => {
    const pts = [];
    for (let i = 0; i < 10; i++) { const a = ((rot - 90 + i * 36) * Math.PI) / 180; const rr = i % 2 === 0 ? r : r * 0.5; pts.push(`${(rr * Math.cos(a)).toFixed(1)},${(rr * Math.sin(a)).toFixed(1)}`); }
    const g = P.g(parent, x, y);
    svg('polygon', { points: pts.join(' '), fill: '#FFFFFF', stroke: '#FFFFFF', 'stroke-width': sw + 12, 'stroke-linejoin': 'round' }, g);
    svg('polygon', { points: pts.join(' '), fill, stroke: INK, 'stroke-width': sw, 'stroke-linejoin': 'round' }, g);
    return g;
  };
  /** 4 つ角のきらめき（線なし） */
  P.spark = (parent, x, y, r, fill = '#FFFFFF') => {
    const g = P.g(parent, x, y);
    svg('path', { d: `M 0 ${-r} Q ${r * 0.12} ${-r * 0.12} ${r} 0 Q ${r * 0.12} ${r * 0.12} 0 ${r} Q ${-r * 0.12} ${r * 0.12} ${-r} 0 Q ${-r * 0.12} ${-r * 0.12} 0 ${-r} Z`, fill }, g);
    return g;
  };
  /** 「0」の輪 */
  P.zero = (parent, x, y, rx, ry, fill, thick = 0.42, hole = PAL.night1) => {
    const g = P.g(parent, x, y);
    svg('ellipse', Object.assign({ cx: 0, cy: 0, rx, ry, fill }, ST), g);
    svg('ellipse', Object.assign({ cx: 0, cy: 0, rx: rx * (1 - thick), ry: ry * (1 - thick * 0.8), fill: hole }, ST), g);
    return g;
  };
  /** 荷札。text は 2 行まで（配列）。原点は穴の位置。 */
  P.tag = (parent, x, y, rot = 0, lines = ['No.000'], s = 1) => {
    const g = P.g(parent, x, y, rot, s);
    svg('path', Object.assign({ d: 'M -22 -26 L 6 -48 L 150 -48 L 150 48 L 6 48 L -22 26 Z', fill: PAL.tag }, ST), g);
    svg('circle', { cx: 6, cy: 0, r: 11, fill: '#FFFFFF', stroke: PAL.red, 'stroke-width': 8 }, g);
    lines.forEach((t, i) => {
      const e = svg('text', { x: 84, y: lines.length === 1 ? 12 : -8 + i * 36, 'text-anchor': 'middle', 'font-family': 'DotGothic16, monospace', 'font-size': lines.length === 1 ? 34 : 28, fill: INK }, g);
      e.textContent = t;
    });
    return g;
  };
  /** たたんだビニール傘。原点は持ち手のいちばん上（曲がりはじめ）。下に向かって傘が伸びる。 */
  P.umbrella = (parent, x, y, rot = 0, s = 1, opt = {}) => {
    const g = P.g(parent, x, y, rot, s);
    const col = opt.handle || '#FFFFFF';
    // 傘の布（透明）
    svg('path', Object.assign({ d: 'M -26 150 C -34 300 -22 470 0 560 C 22 470 34 300 26 150 Z', fill: 'rgba(230,240,255,.42)' }, ST), g);
    svg('path', { d: 'M -8 170 C -12 300 -8 440 0 520', fill: 'none', stroke: 'rgba(255,255,255,.75)', 'stroke-width': 6, 'stroke-linecap': 'round' }, g);
    svg('path', { d: 'M -28 250 Q 0 262 28 250', fill: 'none', stroke: INK, 'stroke-width': 5, 'stroke-linecap': 'round', opacity: 0.6 }, g);
    // 先
    svg('path', Object.assign({ d: 'M 0 556 L 0 610', fill: 'none' }, ST), g);
    // 持ち手（J の字）
    svg('path', { d: 'M 0 160 L 0 0 C 0 -52 -70 -52 -70 0 L -70 22', fill: 'none', stroke: INK, 'stroke-width': 40, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }, g);
    svg('path', { d: 'M 0 160 L 0 0 C 0 -52 -70 -52 -70 0 L -70 22', fill: 'none', stroke: col, 'stroke-width': 26, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }, g);
    return g;
  };
  /** 窓の明かり付きのビル 1 棟（線なし・背景用）。原点は左下。 */
  P.building = (parent, x, baseY, w, h, body, R, lit = 0.3) => {
    const g = P.g(parent, x, baseY);
    svg('rect', { x: 0, y: -h, width: w, height: h, fill: body }, g);
    if (R() < 0.35) svg('rect', { x: w * 0.3, y: -h - 26, width: w * 0.16, height: 26, fill: body }, g);
    const cols = Math.max(2, Math.floor(w / 46)), rows = Math.max(2, Math.floor(h / 58));
    const gx = w / cols, gy = Math.min(58, (h - 30) / rows);
    const wins = [];
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
      if (R() > lit) continue;
      const col = R() < 0.72 ? '#FFD98A' : (R() < 0.5 ? PAL.mint : PAL.pink);
      wins.push(svg('rect', { x: c * gx + gx * 0.26, y: -h + 22 + r * gy, width: gx * 0.48, height: gy * 0.46, fill: col, opacity: 0.85, rx: 3 }, g));
    }
    g._wins = wins;
    return g;
  };
  /** 街灯。原点は地面。 */
  P.lamp = (parent, x, baseY, defs) => {
    const g = P.g(parent, x, baseY);
    svg('ellipse', { cx: 70, cy: -560, rx: 210, ry: 210, fill: defs.glow }, g);
    svg('path', { d: 'M 0 0 L 0 -540 Q 0 -590 50 -590 L 78 -590', fill: 'none', stroke: INK, 'stroke-width': 22, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }, g);
    svg('path', { d: 'M 0 0 L 0 -540 Q 0 -590 50 -590 L 78 -590', fill: 'none', stroke: '#8C93C9', 'stroke-width': 9, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }, g);
    svg('path', Object.assign({ d: 'M 44 -596 L 128 -596 L 112 -560 L 60 -560 Z', fill: '#FFE9A8' }, ST), g);
    return g;
  };
})();
