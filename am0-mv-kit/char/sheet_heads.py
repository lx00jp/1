#!/usr/bin/env python3
"""等身の見本（いまの版と、等身を変えた版を並べた 1 枚絵）の HTML を書き出す。

使い方:
    python3 sheet_heads.py OUTDIR [等身]      # 等身を省くと 2（二等身）
    node bake.js OUTDIR/sheet_heads.html OUTDIR/sheet_heads.png 2400 1400
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import rei

out = Path(sys.argv[1] if len(sys.argv) > 1 else "out")
out.mkdir(parents=True, exist_ok=True)
N = float(sys.argv[2]) if len(sys.argv) > 2 else 2.0
P = rei.PAL
kh, kb = rei._prop(N)
n = [0]


def U():
    n[0] += 1
    return f"h{n[0]}"


def fig(fn, x, heads=None, **kw):
    """1 人ぶん。x は置く位置（絵の座標のまま、横にずらす）。"""
    u = U()
    inner = getattr(rei, fn)(uid=u, heads=heads, **kw)
    return f'<g transform="translate({x} 0)">{rei.defs(P, u)}<g filter="url(#diecut{u})">{inner}</g></g>'


def turn(heads, marks):
    """正面・横・うしろを並べ、頭 1 個ぶんの目もりを付ける。marks = [(高さ, ラベル)]"""
    X0, STEP, WID = 250, 660, 2260
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -40 {WID} 1400" width="1076" height="667">']
    top, chin = marks[0][0], marks[1][0]
    unit = chin - top
    # 頭 1 個ぶんごとの帯（左の目もり）
    y, i = top, 0
    while y < rei.Y_SOLE - 1:
        y2 = min(y + unit, rei.Y_SOLE)
        col = (P["zero"], P["rib_a"], P["rib_b"])[i % 3]
        s.append(f'<rect x="40" y="{y + 4:.1f}" width="84" height="{y2 - y - 8:.1f}" rx="18" fill="{col}" opacity=".95"/>')
        part = (y2 - y) / unit
        lab = f"{i + 1}" if part > 0.98 else f"{part:.1f}"
        s.append(f'<text x="82" y="{(y + y2) / 2 + 22:.1f}" text-anchor="middle" font-family="Zen Maru Gothic" font-weight="900" font-size="{62 if part > 0.98 else 44}" fill="{P["ink"]}">{lab}</text>')
        y, i = y2, i + 1
    for yy, lab in marks:
        s.append(f'<path d="M 140 {yy:.1f} L {WID - 20} {yy:.1f}" stroke="#FFFFFF" stroke-width="3" stroke-dasharray="14 14" opacity=".45"/>')
    for j, (fn, name) in enumerate((("front", "正面"), ("side", "横"), ("back", "うしろ"))):
        s.append(fig(fn, X0 + j * STEP - 150, heads))
        s.append(f'<text x="{X0 + j * STEP + 350}" y="1336" text-anchor="middle" font-family="Zen Maru Gothic" font-weight="700" font-size="50" fill="#FFFFFF">{name}</text>')
    s.append('</svg>')
    return "".join(s)


def pose(fn, name, **kw):
    u = U()
    inner = getattr(rei, fn)(uid=u, heads=N, **kw)
    return (f'<div class="pose"><svg xmlns="http://www.w3.org/2000/svg" viewBox="110 -40 780 1320" width="171" height="290">{rei.defs(P, u)}'
            f'<g filter="url(#diecut{u})">{inner}</g></svg><span>{name}</span></div>')


chin_new = rei.Y_FLAP + kh * (rei.Y_CHIN - rei.Y_FLAP)
top_new = rei.Y_FLAP + kh * (rei.Y_HAIR - rei.Y_FLAP)
now = turn(None, [(rei.Y_HAIR, "髪のてっぺん"), (rei.Y_CHIN, "あご"), (rei.Y_SOLE, "足の裏")])
new = turn(N, [(top_new, "髪のてっぺん"), (chin_new, "あご"), (rei.Y_SOLE, "足の裏")])
label = "二等身" if abs(N - 2) < 1e-6 else f"{N:g} 等身"
poses = "".join([
    pose("front", "ねむい"),
    pose("front", "手をふる", head=-5, arm_r=100, eyes="half", mouth="smile", leg_l=3),
    pose("front", "ばんざい", arm_l=102, arm_r=102, eyes="happy", mouth="sing", brows="up"),
    pose("front", "うたう", eyes="closed", mouth="sing", brows="up"),
    pose("side", "あるく", leg_n=-16, leg_f=14, arm=14),
    pose("side", "あるく", leg_n=14, leg_f=-16, arm=-10),
])

html = f"""<!doctype html><html lang="ja"><head><meta charset="utf-8"><style>
/*FONTS*/
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:2400px;height:1400px;overflow:hidden}}
body{{font-family:"Zen Maru Gothic",sans-serif;color:#fff;background:#252A66;position:relative}}
.bg{{position:absolute;inset:0;background:
  radial-gradient(1200px 900px at 22% 40%,#4A50A8 0%,rgba(74,80,168,0) 70%),
  radial-gradient(900px 700px at 85% 90%,#3B2F7E 0%,rgba(59,47,126,0) 70%),#252A66}}
.dots{{position:absolute;inset:0;background-image:radial-gradient(rgba(255,255,255,.10) 2.5px,transparent 3px);background-size:44px 44px}}
.title{{position:absolute;left:70px;top:44px}}
.title small{{display:block;font-family:"DotGothic16";font-size:30px;letter-spacing:.14em;color:{P["rib_a"]}}}
.title h1{{font-weight:900;font-size:66px;line-height:1.15;text-shadow:0 6px 0 rgba(16,18,60,.55)}}
.lead{{position:absolute;right:70px;top:66px;width:1100px;text-align:right;font-weight:700;font-size:29px;line-height:1.55}}
.lead b{{color:{P["zero"]}}}
.card{{position:absolute;background:rgba(255,255,255,.07);border:3px solid rgba(255,255,255,.16);border-radius:36px;padding:22px 30px}}
.card h2{{font-family:"DotGothic16";font-weight:400;font-size:32px;letter-spacing:.1em;color:{P["rib_a"]};margin-bottom:4px}}
.card h2 em{{font-style:normal;color:{P["zero"]};margin-left:.6em}}
.card svg{{display:block;filter:drop-shadow(0 12px 10px rgba(10,10,40,.4))}}
.poses{{position:absolute;left:300px;right:26px;top:16px;display:flex;justify-content:space-between;align-items:flex-end}}
.pose{{text-align:center;font-weight:700;font-size:25px;line-height:1.3}}
ul{{list-style:none;font-weight:700;font-size:28px;line-height:1.5}}
ul li{{margin-top:12px;padding-left:1.1em;text-indent:-1.1em}}
ul li::before{{content:"●";color:{P["zero"]};font-size:.6em;margin-right:.75em;vertical-align:.25em}}
</style></head><body>
<div class="bg"></div><div class="dots"></div>
<div class="title"><small>am0. OFFICIAL CHARACTER</small><h1>午前れい　等身の見本</h1></div>
<div class="lead">左の色の帯 1 本が、<b>あたま 1 個ぶん</b>です。<br>身長と線の太さは同じで、頭と体の割合だけを変えています。</div>
<div class="card" style="left:60px;top:196px;width:1136px;height:752px"><h2>いまの版<em>約 {rei.HEADS:.1f} 等身</em></h2>{now}</div>
<div class="card" style="left:1216px;top:196px;width:1136px;height:752px"><h2>{label}<em>見本</em></h2>{new}</div>
<div class="card" style="left:60px;top:968px;width:1400px;height:380px"><h2>{label}の<br>ポーズ</h2><div class="poses">{poses}</div></div>
<div class="card" style="left:1480px;top:968px;width:872px;height:380px"><h2>変えた所</h2><ul>
<li>頭を {kh:.2f} 倍、体を {kb:.2f} 倍にした</li>
<li>顔、髪、服の形と色は、いまの版と同じ</li>
<li>腕を上げるポーズは、頭にかくれないように角度を下げた</li>
</ul></div>
</body></html>"""
(out / "sheet_heads.html").write_text(html, encoding="utf-8")
print("wrote", out / "sheet_heads.html")
