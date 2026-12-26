/* アニメ調の MV の画面。
 * カット表（plan.json）の shots と overlays を、時刻 t の 1 コマとして描く。
 * どこで切り替えるか、だれを映すか、文字と色は plan_anime.py が決める。ここは描くだけ。
 *
 *   await MV.init({ fmt: 'wide', plan })   ->   await MV.render(t)
 *
 * 決まり: 画面全体は揺らさない。人物の左右は反転しない。全面が白や赤に光る点滅は入れない。
 * 右上の「ラフ」の札と、仮の絵の下の枠の名前は出さない（ry の希望）。作業で見たいときだけ、init に tags: true を渡す。
 */
(() => {
  const MV = (window.MV = {});
  const COL = { yellow: '#FFD666', pink: '#FF9CCB', mint: '#7FE8D2', navy: '#2B3170', lav: '#BDB8FF', cream: '#FFF6E6', red: '#E5484D', white: '#FFFFFF', ink: '#20224A' };
  const col = (c) => COL[c] || c;
  const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
  const easeOut = (u) => 1 - Math.pow(1 - clamp(u, 0, 1), 3);
  const pad = (n) => String(n).padStart(5, '0');
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const def = (v, d) => (v === undefined ? d : v);
  const memo = {};
  let plan, W, H, fps, shotEl, ovEl, FULL, cur = -1, live = [], ovKey = null, ovLive = [], uidN = 0, rOff, bOff, TAGS = false;

  function rng(seed) {
    let a = seed >>> 0;
    return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  }
  const svgUrl = (inner) => `url('data:image/svg+xml,${encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">${inner}</svg>`)}')`;   // style="..." の中に入れるので、一重引用符で囲む

  /** 網点。dir（0〜7、45 度きざみ）の向きに点が大きくなる。 */
  function dots(c, dir) {
    const key = `d|${c}|${dir}`;
    if (memo[key]) return memo[key];
    const step = 40, ang = (dir * Math.PI) / 4, ux = Math.cos(ang), uy = Math.sin(ang), out = [];
    const pmax = Math.abs((W / 2) * ux) + Math.abs((H / 2) * uy);
    for (let j = 0, y = 0; y < H + step; j++, y += step * 0.866) {
      for (let x = ((j % 2) * step) / 2; x < W + step; x += step) {
        const u = clamp((((x - W / 2) * ux + (y - H / 2) * uy) / pmax) * 1.05 + 0.12, 0, 1);
        const r = step * 0.6 * Math.pow(u, 0.85);
        if (r > 1.4) out.push(`<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${r.toFixed(1)}"/>`);
      }
    }
    return (memo[key] = svgUrl(`<g fill="${c}">${out.join('')}</g>`));
  }

  /** 集中線。まん中（hole の割合）を空けて、外から中心へ向かう細い三角を並べる。1 カットの中では動かさない。 */
  function lines(c, seed, hole) {
    const key = `l|${c}|${seed}|${hole}`;
    if (memo[key]) return memo[key];
    const R = rng(seed * 7919 + 13), cx = W / 2, cy = H * 0.52, far = Math.hypot(W, H) * 0.62, n = 120, out = [];
    for (let i = 0; i < n; i++) {
      const th = ((i + R() * 0.9) / n) * Math.PI * 2, k = hole * (0.72 + R() * 0.62), half = ((0.12 + R() * 0.8) * Math.PI) / 180;
      const p = (a, rx, ry) => `${(cx + Math.cos(a) * rx).toFixed(0)} ${(cy + Math.sin(a) * ry).toFixed(0)}`;
      out.push(`<path d="M${p(th, (W / 2) * k, (H / 2) * k)}L${p(th - half, far, far)}L${p(th + half, far, far)}Z"/>`);
    }
    return (memo[key] = svgUrl(`<g fill="${c}">${out.join('')}</g>`));
  }

  /** 背景。模様は、ゆっくり動かす（網点は流す、集中線は広げる、放射は回す、しまは流す）。画面全体はゆらさない。a はカットの頭の時刻。 */
  function bgHtml(bg, seed, post, a) {
    if (!bg) return '';
    const id = 'b' + ++uidN, pc = col(bg.pc || 'white');
    const live = (f) => post.push((list) => { const el = document.getElementById(id); list.push((t) => f(el, t)); });
    let pat = '';
    if (bg.pat === 'dots') {
      const ang = (def(bg.dir, 1) * Math.PI) / 4;
      pat = `<div class="pat" id="${id}" style="background-image:${dots(pc, def(bg.dir, 1))};opacity:${def(bg.po, 0.9)}"></div>`;
      live((el, t) => { const d = Math.min(46, (t - a) * 22); el.style.transform = `scale(1.06) translate(${(Math.cos(ang) * d).toFixed(1)}px,${(Math.sin(ang) * d).toFixed(1)}px)`; });
    } else if (bg.pat === 'lines') {
      pat = `<div class="pat" id="${id}" style="background-image:${lines(pc, seed, def(bg.hole, 0.62))};opacity:${def(bg.po, 0.85)};transform-origin:50% 52%"></div>`;
      live((el, t) => { el.style.transform = `scale(${Math.min(1.3, 1 + (t - a) * 0.09).toFixed(4)})`; });
    } else if (bg.pat === 'burst') {
      pat = `<div class="pat burst" id="${id}" style="--c:${pc};opacity:${def(bg.po, 0.9)}"></div>`;
      live((el, t) => el.style.setProperty('--rot', ((t * 9) % 360).toFixed(2) + 'deg'));
    } else if (bg.pat === 'stripes') {   // しまの 1 周期は、横に 132 / sin(38°) = 214.4 px
      pat = `<div class="pat" id="${id}" style="right:-216px;background:repeating-linear-gradient(-38deg, ${pc} 0 44px, transparent 44px 132px);opacity:${def(bg.po, 0.55)}"></div>`;
      live((el, t) => { el.style.transform = `translateX(${(-((t * 80) % 214.4)).toFixed(1)}px)`; });
    }
    return `<div class="bg" style="background:${col(bg.c)}">${pat}</div>`;
  }

  /** 切り抜いた人物。slot の箱（人物が入っている範囲）を、reg の中の決めた場所と大きさに合わせる。 */
  const PH_SEQ = [0, 1, 0, 3, 0, 1, 2, 3];   // 仮の絵のポーズの順番（2 はまばたき）

  function coHtml(e, reg, shot, post) {
    const sl = plan.cutouts[e.slot];
    if (!sl) return '';
    const id = 'c' + ++uidN, [x0, y0, x1, y1] = sl.box, face = sl.framing === 'face';
    const hh = def(e.h, face ? 1.0 : 0.9) * reg.h, s = hh / (y1 - y0);
    const cx = reg.x + def(e.x, 0.5) * reg.w, by = reg.y + def(e.b, face ? 1.0 : 0.975) * reg.h;
    const st = `left:${(cx - (s * (x0 + x1)) / 2).toFixed(1)}px;top:${(by - s * y1).toFixed(1)}px;width:${(s * sl.w).toFixed(1)}px;height:${(s * sl.h).toFixed(1)}px`;
    let h = `<div class="co" id="${id}" style="transform-origin:${cx.toFixed(1)}px ${by.toFixed(1)}px">`;
    (e.echo || []).forEach((c, i) => {   // うしろに置く、色だけの分身
      h += `<img class="cf" style="${st};filter:url(#${silFilter(c)});transform:translate(${((i ? 1 : -1) * def(e.echoDx, 0.17) * hh).toFixed(1)}px,0)">`;
    });
    const f = [];
    if (e.duo) f.push(`url(#${duoFilter(e.duo[0], e.duo[1])})`);
    if (e.shadow) f.push(`drop-shadow(${(hh * 0.016).toFixed(1)}px ${(hh * 0.016).toFixed(1)}px 0 rgba(32,34,74,.85))`);
    h += `<img class="cf" style="${st}${f.length ? ';filter:' + f.join(' ') : ''}">`;
    if (TAGS && sl.ph && !e.notag) h += `<div class="tag" style="left:${cx.toFixed(1)}px;top:${(Math.min(by, reg.y + reg.h) - 58).toFixed(1)}px">仮 ${esc(e.slot)}</div>`;
    h += '</div>';
    post.push((list) => {
      const el = document.getElementById(id), imgs = [...el.querySelectorAll('img.cf')];
      const url = (t) => {
        let i = 0;
        if (sl.ph) {   // 仮の絵: 拍の半分ごと（静かな所は 1 拍ごと）にポーズを替える。男の子版は 2 つずらして、かけ合いに見せる
          if (sl.n > 1 && !e.freeze) { const q = Math.floor((t - plan.beat0) / (plan.beat / (shot.tier === 0 ? 1 : 2)) + 1e-6) + (sl.who === 'boy' ? 2 : 0); i = PH_SEQ[((q % 8) + 8) % 8] % sl.n; }
        } else if (sl.n > 1) { const k = Math.floor((def(e.ct, 0) + (e.freeze ? 0 : t - shot.a)) * sl.fps + 1e-6), m = 2 * sl.n - 2, r = ((k % m) + m) % m; i = r < sl.n ? r : m - r; }
        return `${sl.dir}/${pad(i + 1)}.${sl.ext}`;
      };
      list.push((t, waits) => {
        const u = url(t);
        for (const im of imgs) if (im.dataset.u !== u) { im.dataset.u = u; im.src = u; waits.push(im.decode().catch(() => {})); }
        const dt = t - shot.a;
        let k = 1 + def(e.push, 0.03) * (dt / Math.max(shot.b - shot.a, 0.3));
        if (shot.pop) k *= 1 + 0.06 * (1 - easeOut(dt / (3.2 / fps)));
        const ty = sl.ph ? -0.012 * hh * Math.abs(Math.sin((Math.PI * (t - plan.beat0)) / plan.beat)) : 0;   // 仮の絵は止まっているので、拍で少しはずませる
        el.style.transform = `translate(0px,${ty.toFixed(2)}px) scale(${k.toFixed(4)})`;
      });
    });
    return h;
  }

  /** 文字。style: impact（大きい文字）, ghost（人物のうしろを流れる、ふちだけの文字）, vert（縦書き）, label（小さい文字）。 */
  function typeHtml(e, reg, shot, post) {
    const id = 't' + ++uidN, a = def(e.a, shot.a), b = def(e.b, shot.b);
    const x = reg.x + def(e.x, 0.5) * reg.w, y = reg.y + def(e.y, 0.5) * reg.h;
    if (e.style === 'ghost') {
      const fs = def(e.size, 0.6) * H;
      post.push((list) => { const el = document.getElementById(id); list.push((t) => { el.style.transform = `translate(${(-(t - shot.a) * def(e.speed, 80) - def(e.off, 0.3) * fs).toFixed(1)}px,-50%)`; }); });
      return `<div class="ghost" id="${id}" style="top:${y.toFixed(0)}px;font-size:${fs.toFixed(0)}px;-webkit-text-stroke:${(fs * 0.02).toFixed(1)}px ${col(e.c || 'white')};opacity:${def(e.o, 0.7)}">${(esc(e.text) + '　').repeat(8)}</div>`;
    }
    if (e.style === 'label') {
      const fs = def(e.size, 0.04) * H, font = e.font === 'dot' ? `400 ${fs.toFixed(0)}px 'DotGothic16'` : `900 ${fs.toFixed(0)}px 'Zen Maru Gothic'`;
      const stroke = e.sc ? `-webkit-text-stroke:${(fs * 0.22).toFixed(1)}px ${col(e.sc)};` : '';
      return `<div class="lab" style="left:${x.toFixed(0)}px;top:${y.toFixed(0)}px;font:${font};color:${col(e.c || 'ink')};${stroke}letter-spacing:${def(e.ls, 0.08)}em">${esc(e.text)}</div>`;
    }
    const chars = [...e.text];
    const spans = chars.map((ch, i) => `<span data-i="${i}">${esc(ch)}</span>`);
    if (e.style === 'vert') {
      const fs = def(e.size, 0.075) * H, right = def(e.x, 0.95) >= 0.5;
      const pos = right ? `right:${((1 - def(e.x, 0.95)) * W).toFixed(0)}px` : `left:${(def(e.x, 0.05) * W).toFixed(0)}px`;
      post.push((list) => {
        const sp = [...document.getElementById(id).querySelectorAll('span')];
        list.push((t) => { const n = Math.ceil(sp.length * clamp((t - a) / def(e.r, Math.max(0.2, (b - a) * 0.7)), 0.02, 1)); sp.forEach((s, i) => { s.style.visibility = i < n ? 'visible' : 'hidden'; }); });
      });
      return `<div class="vert" id="${id}" style="${pos};top:${(0.08 * H).toFixed(0)}px;font-size:${fs.toFixed(0)}px">${chars.map((ch, i) => (ch === '\n' ? '<br>' : spans[i])).join('')}</div>`;
    }
    // impact
    const rows = def(e.rows, chars.length > 4 ? 2 : 1), per = Math.ceil(chars.length / rows);
    const fs = def(e.size, per <= 1 ? 0.74 : per === 2 ? 0.6 : per === 3 ? 0.46 : 0.36) * H;
    const sd = fs * 0.055;
    post.push((list) => {
      const sp = [...document.getElementById(id).querySelectorAll('span')];
      list.push((t) => sp.forEach((s, i) => {
        const dt = t - a - i * def(e.stagger, 0);
        s.style.visibility = dt < -1e-6 ? 'hidden' : 'visible';
        s.style.transform = `scale(${(1 + 0.16 * (1 - easeOut(dt / (3.2 / fps)))).toFixed(4)})`;
      }));
    });
    return `<div class="imp" id="${id}" style="left:${x.toFixed(0)}px;top:${y.toFixed(0)}px;font-size:${fs.toFixed(0)}px;color:${col(e.c || 'white')};` +
      `-webkit-text-stroke:${(fs * 0.085).toFixed(1)}px ${col(e.sc || 'ink')};text-shadow:${sd.toFixed(1)}px ${sd.toFixed(1)}px 0 ${col(e.sh || 'ink')};` +
      `transform:translate(-50%,-50%) rotate(${def(e.rot, 0)}deg)">${spans.map((s, i) => ((e.br !== undefined ? i === e.br : i && i % per === 0) ? '<br>' : '') + s).join('')}</div>`;
  }

  const elHtml = (e, reg, shot, post) => (e.k === 'co' ? coHtml(e, reg, shot, post) : typeHtml(e, reg, shot, post));

  /** 色だけのかげ（分身）にするフィルター。 */
  function silFilter(c) {
    const id = 'sil_' + c.replace('#', '');
    if (!document.getElementById(id)) {
      const v = col(c), r = parseInt(v.slice(1, 3), 16) / 255, g = parseInt(v.slice(3, 5), 16) / 255, b = parseInt(v.slice(5, 7), 16) / 255;
      addDef(`<filter id="${id}" color-interpolation-filters="sRGB"><feColorMatrix type="matrix" values="0 0 0 0 ${r} 0 0 0 0 ${g} 0 0 0 0 ${b} 0 0 0 1 0"/></filter>`);
    }
    return id;
  }
  /** 2 色刷り。暗い所を c0、明るい所を c1 にする。 */
  function duoFilter(c0, c1) {
    const id = `duo_${c0}_${c1}`.replace(/#/g, '');
    if (!document.getElementById(id)) {
      const p = (c, i) => parseInt(col(c).slice(1 + 2 * i, 3 + 2 * i), 16) / 255;
      const f = (ch, i) => `<feFunc${ch} type="table" tableValues="${p(c0, i)} ${p(c1, i)}"/>`;
      addDef(`<filter id="${id}" color-interpolation-filters="sRGB"><feColorMatrix type="matrix" values=".299 .587 .114 0 0 .299 .587 .114 0 0 .299 .587 .114 0 0 0 0 0 1 0"/>` +
        `<feComponentTransfer>${f('R', 0)}${f('G', 1)}${f('B', 2)}</feComponentTransfer></filter>`);
    }
    return id;
  }
  function addDef(xml) {
    const g = new DOMParser().parseFromString(`<svg xmlns="http://www.w3.org/2000/svg">${xml}</svg>`, 'image/svg+xml').documentElement.firstChild;
    document.getElementById('defs').appendChild(document.importNode(g, true));
  }

  function build(container, shot, list) {
    const parts = [], post = [];
    if (shot.bg) parts.push(bgHtml(shot.bg, def(shot.seed, 1), post, shot.a));
    for (const e of shot.els || []) parts.push(elHtml(e, FULL, shot, post));
    (shot.panels || []).forEach((p, pi) => {
      const pts = p.poly.map(([x, y]) => [x * W, y * H]), xs = pts.map((q) => q[0]), ys = pts.map((q) => q[1]);
      const reg = { x: Math.min(...xs), y: Math.min(...ys), w: Math.max(...xs) - Math.min(...xs), h: Math.max(...ys) - Math.min(...ys) };
      const inner = [bgHtml(p.bg, def(shot.seed, 1) + 3 + pi, post, shot.a)].concat((p.els || []).map((e) => elHtml(e, reg, shot, post)));
      parts.push(`<div class="panel" style="clip-path:polygon(${pts.map((q) => q[0].toFixed(1) + 'px ' + q[1].toFixed(1) + 'px').join(',')})">${inner.join('')}</div>`);
    });
    container.innerHTML = parts.join('');
    for (const f of post) f(list);
  }

  MV.init = async (cfg) => {
    plan = cfg.plan; fps = plan.fps; TAGS = !!cfg.tags;
    W = cfg.fmt === 'tall' ? 1080 : 1920; H = cfg.fmt === 'tall' ? 1920 : 1080; FULL = { x: 0, y: 0, w: W, h: H };
    const view = document.getElementById('view');
    view.style.width = W + 'px'; view.style.height = H + 'px';
    shotEl = document.getElementById('shot'); ovEl = document.getElementById('ov');
    addDef('<filter id="rgb" x="-3%" y="-3%" width="106%" height="106%" color-interpolation-filters="sRGB">' +
      '<feColorMatrix in="SourceGraphic" type="matrix" values="1 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 1 0" result="r"/><feOffset id="rgbR" in="r" dx="-8" dy="0" result="r2"/>' +
      '<feColorMatrix in="SourceGraphic" type="matrix" values="0 0 0 0 0 0 1 0 0 0 0 0 0 0 0 0 0 0 1 0" result="g"/>' +
      '<feColorMatrix in="SourceGraphic" type="matrix" values="0 0 0 0 0 0 0 0 0 0 0 0 1 0 0 0 0 0 1 0" result="b"/><feOffset id="rgbB" in="b" dx="8" dy="0" result="b2"/>' +
      '<feBlend in="r2" in2="g" mode="screen" result="rg"/><feBlend in="rg" in2="b2" mode="screen"/></filter>');
    rOff = document.getElementById('rgbR'); bOff = document.getElementById('rgbB');
    if (TAGS && plan.rough) document.getElementById('ui').innerHTML = `<div id="rough">${esc(plan.rough)}</div>`;
    await Promise.all(['900 120px "Zen Maru Gothic"', '700 60px "Zen Maru Gothic"', '400 40px "DotGothic16"'].map((f) => document.fonts.load(f, (plan.title || '') + 'あア亜a0')));
    await document.fonts.ready;
  };

  MV.render = async (t) => {
    const S = plan.shots;
    let i = cur >= 0 && t >= S[cur].a && t < S[cur].b ? cur : S.findIndex((s) => t >= s.a && t < s.b);
    if (i < 0) i = t < S[0].a ? 0 : S.length - 1;
    if (i !== cur) { live = []; build(shotEl, S[i], live); cur = i; }
    const s = S[i], waits = [];
    for (const f of live) f(t, waits);
    const act = (plan.overlays || []).filter((o) => t >= o.a && t < o.b), key = act.map((o) => o.id).join(',');
    if (key !== ovKey) { ovKey = key; ovLive = []; const post = []; ovEl.innerHTML = act.map((o) => elHtml(o, FULL, o, post)).join(''); post.forEach((f) => f(ovLive)); }
    for (const f of ovLive) f(t, waits);
    const fr = Math.floor((t - s.a) * fps + 1e-6);   // 色ずれは、カットの頭の 4 コマだけ
    if (s.fx === 'rgb' && fr < 4) { const d = [15, 9, 5, 2][fr]; rOff.setAttribute('dx', -d); bOff.setAttribute('dx', d); shotEl.style.filter = 'url(#rgb)'; } else if (shotEl.style.filter) shotEl.style.filter = '';
    if (waits.length) await Promise.all(waits);
  };
})();
