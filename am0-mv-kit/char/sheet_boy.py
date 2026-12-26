#!/usr/bin/env python3
"""午前れいと、男の子版（パーカー）を並べた見本の HTML と、Kling の参照用の絵を書き出す。

使い方:
    python3 sheet_boy.py OUTDIR
    node bake.js OUTDIR/sheet_boy.html OUTDIR/sheet_boy.png 2400 1350
    node bake.js OUTDIR/boy_11_front_plain.svg OUTDIR/boy_11_front_plain.png 1536 2048   # ふちなしの正面
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import rei, boy

P = rei.PAL
n = [0]


def fig(inner_fn, w, h, **kw):
    n[0] += 1
    u = f"s{n[0]}"
    inner = inner_fn(uid=u, **kw)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="110 -40 780 1320" width="{w}" height="{h}">{rei.defs(P, u)}'
            f'<g filter="url(#diecut{u})">{inner}</g></svg>')


html = f"""<!doctype html><html lang="ja"><head><meta charset="utf-8"><style>
/*FONTS*/
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:2400px;height:1350px;overflow:hidden}}
body{{font-family:"Zen Maru Gothic",sans-serif;color:#fff;background:#252A66;position:relative}}
.bg{{position:absolute;inset:0;background:
  radial-gradient(1200px 900px at 22% 40%,#4A50A8 0%,rgba(74,80,168,0) 70%),
  radial-gradient(900px 700px at 85% 90%,#3B2F7E 0%,rgba(59,47,126,0) 70%),#252A66}}
.dots{{position:absolute;inset:0;background-image:radial-gradient(rgba(255,255,255,.10) 2.5px,transparent 3px);background-size:44px 44px}}
.title{{position:absolute;left:70px;top:44px}}
.title small{{display:block;font-family:"DotGothic16";font-size:30px;letter-spacing:.14em;color:{P["rib_a"]}}}
.title h1{{font-weight:900;font-size:66px;line-height:1.15;text-shadow:0 6px 0 rgba(16,18,60,.55)}}
.lead{{position:absolute;right:70px;top:66px;width:1000px;text-align:right;font-weight:700;font-size:29px;line-height:1.55}}
.lead b{{color:{P["zero"]}}}
.card{{position:absolute;background:rgba(255,255,255,.07);border:3px solid rgba(255,255,255,.16);border-radius:36px;padding:22px 30px}}
.card h2{{font-family:"DotGothic16";font-weight:400;font-size:32px;letter-spacing:.1em;color:{P["rib_a"]};margin-bottom:4px}}
.card h2 em{{font-style:normal;color:{P["zero"]};margin-left:.6em}}
.card svg{{display:block;filter:drop-shadow(0 12px 10px rgba(10,10,40,.4))}}
.big{{display:flex;justify-content:center}}
.faces{{display:flex;justify-content:space-around;align-items:flex-end}}
.faces div{{text-align:center;font-weight:700;font-size:25px;line-height:1.3}}
ul{{list-style:none;font-weight:700;font-size:26px;line-height:1.45}}
ul li{{margin-top:9px;padding-left:1.1em;text-indent:-1.1em}}
ul li::before{{content:"●";color:{P["zero"]};font-size:.6em;margin-right:.75em;vertical-align:.25em}}
</style></head><body>
<div class="bg"></div><div class="dots"></div>
<div class="title"><small>am0. CHARACTER DRAFT</small><h1>午前れいに近い男の子　下がき</h1></div>
<div class="lead">服は<b>パーカー</b>に決まりました。シール調の下がきです。<br>名前と使い方は、まだ決まっていません。</div>
<div class="card" style="left:60px;top:196px;width:720px;height:1100px"><h2>午前れい<em>いまの絵</em></h2><div class="big">{fig(rei.front, 600, 1015)}</div></div>
<div class="card" style="left:800px;top:196px;width:720px;height:1100px"><h2>男の子<em>下がき</em></h2><div class="big">{fig(boy.front, 600, 1015)}</div></div>
<div class="card" style="left:1540px;top:196px;width:800px;height:470px"><h2>表情</h2><div class="faces">
<div>{fig(boy.front, 200, 338, eyes="happy", mouth="smile", arm_r=126, head=-4)}わらう</div>
<div>{fig(boy.front, 200, 338, eyes="wide", mouth="o")}おどろく</div>
<div>{fig(boy.front, 200, 338, eyes="closed", mouth="sing")}うたう</div>
</div></div>
<div class="card" style="left:1540px;top:686px;width:800px;height:610px"><h2>午前れいと同じ所</h2><ul>
<li>髪の色と、内側のホログラム色、頭の巻き毛</li>
<li>眠そうな目と、白い「0」のひとみ</li>
<li>黄色い「0」、赤いひもの荷札、手が出ない長いそで</li>
<li>ルーズソックスと厚底スニーカー</li>
</ul><h2 style="margin-top:22px">変えた所</h2><ul>
<li>服: ミントのパーカーと、紺の半ズボン</li>
<li>髪: 短くして前髪を流し、横をはねさせた</li>
<li>顔: まゆを太く、ほおの赤みを弱くした</li>
<li>星、巻き毛、「0」、荷札は、午前れいと左右が逆</li>
</ul></div>
</body></html>"""

out = Path(sys.argv[1] if len(sys.argv) > 1 else "out")
out.mkdir(parents=True, exist_ok=True)
(out / "sheet_boy.html").write_text(html, encoding="utf-8")
(out / "boy_11_front_plain.svg").write_text(
    rei.doc(boy.front(), bg="#FFFFFF", diecut=False, w=1536, h=2048, view="-10 -30 1000 1333"), encoding="utf-8")
print("wrote", out / "sheet_boy.html", "and", out / "boy_11_front_plain.svg")
