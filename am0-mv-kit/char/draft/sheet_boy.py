#!/usr/bin/env python3
"""午前れいと、男の子版の下がき（服 3 案）を並べた見本の HTML を書き出す。

下がきです。使うかどうか、どの服にするかは ry が決めます。

使い方:
    python3 sheet_boy.py OUTDIR
    node ../bake.js OUTDIR/sheet_boy.html OUTDIR/sheet_boy.png 2400 1350
    node ../bake.js OUTDIR/boy_front_plain_hoodie.svg OUTDIR/boy_front_plain_hoodie.png 1536 2048   # Kling の参照用（ふちなし）
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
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


def card(x, title, sub, figure, note):
    return (f'<div class="card" style="left:{x}px;top:196px;width:550px;height:880px"><h2>{title}<em>{sub}</em></h2>'
            f'<div class="big">{figure}</div><p>{note}</p></div>')


cards = "".join([
    card(60, "午前れい", "いまの絵", fig(rei.front, 442, 748), "紺のスタジャン、ミントのスカート"),
    card(630, "A", "パーカー", fig(boy.front, 442, 748, outfit="hoodie"), "ミントのパーカー、紺の半ズボン"),
    card(1200, "B", "ベスト", fig(boy.front, 442, 748, outfit="vest"), "黄色いベスト、生成りのそで、紺のズボン"),
    card(1770, "C", "つなぎ", fig(boy.front, 442, 748, outfit="suit"), "紺のつなぎ、えりとそで口が生成り"),
])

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
.lead{{position:absolute;right:70px;top:66px;width:1100px;text-align:right;font-weight:700;font-size:29px;line-height:1.55}}
.lead b{{color:{P["zero"]}}}
.card{{position:absolute;background:rgba(255,255,255,.07);border:3px solid rgba(255,255,255,.16);border-radius:36px;padding:20px 28px}}
.card h2{{font-family:"DotGothic16";font-weight:400;font-size:34px;letter-spacing:.1em;color:{P["rib_a"]};margin-bottom:2px}}
.card h2 em{{font-style:normal;color:{P["zero"]};margin-left:.6em}}
.card svg{{display:block;filter:drop-shadow(0 12px 10px rgba(10,10,40,.4))}}
.card p{{text-align:center;font-weight:700;font-size:24px;margin-top:6px;white-space:nowrap}}
.big{{display:flex;justify-content:center}}
.cols{{display:flex;gap:60px}}
.cols>div{{flex:1}}
ul{{list-style:none;font-weight:700;font-size:25px;line-height:1.4}}
ul li{{margin-top:6px;padding-left:1.1em;text-indent:-1.1em}}
ul li::before{{content:"●";color:{P["zero"]};font-size:.6em;margin-right:.75em;vertical-align:.25em}}
</style></head><body>
<div class="bg"></div><div class="dots"></div>
<div class="title"><small>am0. CHARACTER DRAFT</small><h1>午前れいに近い男の子　服の案</h1></div>
<div class="lead">服は午前れいと変えて、<b>A・B・C の 3 案</b>を描きました。<br>シール調の下がきです。名前と使い方は、まだ決めていません。</div>
{cards}
<div class="card" style="left:60px;top:1096px;width:2260px;height:214px;padding-top:16px"><div class="cols">
<div><h2>3 案とも、午前れいと同じ所</h2><ul>
<li>髪の色と内側のホログラム色、頭の巻き毛、眠そうな目と白い「0」のひとみ</li>
<li>黄色い「0」、赤いひもの荷札、手が出ない長いそで、厚底スニーカー</li>
</ul></div>
<div><h2>午前れいと変えた所</h2><ul>
<li>服。髪は短くして前髪を流し、横をはねさせた。まゆは太く、ほおの赤みは弱く</li>
<li>星、巻き毛、「0」、荷札の位置は、午前れいと左右が逆</li>
</ul></div>
</div></div>
</body></html>"""

out = Path(sys.argv[1] if len(sys.argv) > 1 else "out")
out.mkdir(parents=True, exist_ok=True)
(out / "sheet_boy.html").write_text(html, encoding="utf-8")
for name in boy.OUTFITS:
    (out / f"boy_front_plain_{name}.svg").write_text(
        rei.doc(boy.front(outfit=name), bg="#FFFFFF", diecut=False, w=1536, h=2048, view="-10 -30 1000 1333"), encoding="utf-8")
print("wrote", out / "sheet_boy.html")
