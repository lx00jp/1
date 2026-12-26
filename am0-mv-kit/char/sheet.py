#!/usr/bin/env python3
"""キャラ表（1 枚絵）と Kling 登録用の画像を作るための HTML/SVG を書き出す。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import rei

out = Path(sys.argv[1] if len(sys.argv) > 1 else "out")
out.mkdir(parents=True, exist_ok=True)
P = rei.PAL
n = [0]
def U():
    n[0] += 1
    return f"u{n[0]}"

def svg(inner_fn, w, h, view=None, gloss=False, **kw):
    u = U()
    return rei.doc(inner_fn(uid=u, **kw), uid=u, w=w, h=h, view=view, gloss=gloss)

def mini(inner, w, h, vb):
    """小さな型抜きシール。"""
    u = U()
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="{w}" height="{h}">{rei.defs(P, u)}'
            f'<g filter="url(#diecut{u})">{inner.replace("UID", u)}</g></svg>')

K = P["ink"]
st = f'stroke="{K}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"'
m_star = mini(rei._star(100, 100, 62, P["zero"], K, rot=10, sw=7), 150, 150, "0 0 200 200")
m_zero = mini(f'<ellipse cx="100" cy="100" rx="58" ry="74" fill="url(#holoUID)" {st}/><ellipse cx="100" cy="100" rx="24" ry="40" fill="#252A66" {st}/>', 150, 150, "-10 -10 220 220")
m_tag = mini(f'<g transform="translate(110 110) rotate(-10)"><path d="M -78 -30 L -50 -52 L 80 -52 L 80 52 L -50 52 L -78 30 Z" fill="{P["tag"]}" {st}/>'
             f'<circle cx="-48" cy="0" r="12" fill="#fff" stroke="{P["tag_ring"]}" stroke-width="8"/>'
             f'<text x="22" y="-6" text-anchor="middle" font-family="DotGothic16" font-size="26" fill="{K}">わすれもの</text>'
             f'<text x="22" y="34" text-anchor="middle" font-family="DotGothic16" font-size="34" fill="{K}">No.000</text></g>', 250, 190, "0 20 220 180")
m_zzz = mini(f'<path d="M 30 40 Q 30 20 50 20 L 190 20 Q 210 20 210 40 L 210 100 Q 210 120 190 120 L 110 120 L 80 150 L 86 120 L 50 120 Q 30 120 30 100 Z" fill="#FFFFFF" {st}/>'
             f'<text x="120" y="88" text-anchor="middle" font-family="Zen Maru Gothic" font-weight="900" font-size="46" fill="{K}">ねむ…</text>', 220, 160, "0 0 240 170")

HEAD = "196 -24 608 664"
faces = [
    ("ねむい", dict(eyes="half", mouth="flat", brows="flat")),
    ("にこ", dict(eyes="happy", mouth="smile", brows="up")),
    ("びっくり", dict(eyes="wide", mouth="o", brows="up")),
    ("うたう", dict(eyes="closed", mouth="sing", brows="up")),
    ("あくび", dict(eyes="closed", mouth="yawn", brows="sad")),
    ("しゅん", dict(eyes="half", mouth="wavy", brows="sad")),
]
face_html = "".join(
    f'<div class="face">{svg(rei.front, 190, 207, view=HEAD, **kw)}<span>{name}</span></div>' for name, kw in faces)

chips = [("かみ", P["hair"]), ("ジャケット", P["jacket"]), ("そで", P["sleeve"]), ("0", P["zero"]), ("ミント", P["rib_a"]), ("ピンク", P["rib_b"]), ("線", P["ink"])]
chip_html = "".join(f'<div class="chip"><i style="background:{c}"></i><b>{nm}</b><em>{c}</em></div>' for nm, c in chips)

html = f"""<!doctype html><html lang="ja"><head><meta charset="utf-8"><style>
/*FONTS*/
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:2400px;height:1500px;overflow:hidden}}
body{{font-family:"Zen Maru Gothic",sans-serif;color:#fff;background:#252A66;position:relative}}
.bg{{position:absolute;inset:0;background:
  radial-gradient(1200px 900px at 22% 40%,#4A50A8 0%,rgba(74,80,168,0) 70%),
  radial-gradient(900px 700px at 85% 90%,#3B2F7E 0%,rgba(59,47,126,0) 70%),#252A66}}
.dots{{position:absolute;inset:0;background-image:radial-gradient(rgba(255,255,255,.10) 2.5px,transparent 3px);background-size:44px 44px}}
.hero{{position:absolute;left:70px;top:150px;width:800px;height:1040px;filter:drop-shadow(0 22px 18px rgba(10,10,40,.45))}}
.zero{{position:absolute;left:100px;top:176px;width:740px;height:940px;border:54px solid rgba(255,214,102,.16);border-radius:50%}}
.title{{position:absolute;left:84px;top:54px}}
.title small{{display:block;font-family:"DotGothic16";font-size:34px;letter-spacing:.14em;color:{P["rib_a"]}}}
.name{{position:absolute;left:84px;bottom:54px}}
.name h1{{font-weight:900;font-size:132px;line-height:1;letter-spacing:.02em;text-shadow:0 8px 0 rgba(16,18,60,.55)}}
.name p{{font-family:"DotGothic16";font-size:36px;letter-spacing:.22em;color:{P["zero"]};margin-top:14px}}
.copy{{position:absolute;left:84px;top:104px;font-weight:700;font-size:42px;letter-spacing:.04em;text-shadow:0 4px 0 rgba(16,18,60,.5)}}
.mini{{position:absolute;filter:drop-shadow(0 10px 8px rgba(10,10,40,.45))}}
.col{{position:absolute;left:980px;top:60px;right:60px;bottom:54px;display:flex;flex-direction:column;gap:30px}}
.card{{background:rgba(255,255,255,.07);border:3px solid rgba(255,255,255,.16);border-radius:36px;padding:26px 34px;position:relative}}
.card h2{{font-family:"DotGothic16";font-weight:400;font-size:30px;letter-spacing:.16em;color:{P["rib_a"]};margin-bottom:8px}}
.turn{{display:flex;justify-content:space-around;align-items:flex-end;height:470px}}
.turn div{{text-align:center;font-weight:700;font-size:28px}}
.turn svg{{display:block;filter:drop-shadow(0 12px 10px rgba(10,10,40,.4))}}
.faces{{display:flex;justify-content:space-between}}
.face{{text-align:center;font-weight:700;font-size:26px}}
.face svg{{display:block;filter:drop-shadow(0 8px 8px rgba(10,10,40,.4))}}
.row{{display:flex;gap:30px;flex:1}}
.row .card{{flex:1}}
ul{{list-style:none;font-weight:700;font-size:29px;line-height:1.62}}
ul li b{{display:inline-block;min-width:1.5em;height:1.5em;line-height:1.5em;text-align:center;border-radius:50%;background:{P["zero"]};color:{P["ink"]};margin-right:12px;font-family:"DotGothic16";font-weight:400}}
.chips{{display:grid;grid-template-columns:repeat(7,1fr);gap:8px;margin-top:14px}}
.chip{{display:flex;flex-direction:column;align-items:flex-start;font-size:17px;font-weight:700;white-space:nowrap}}
.chip i{{display:block;width:100%;height:40px;border-radius:12px;border:3px solid #fff}}
.chip em{{font-family:"DotGothic16";font-style:normal;font-size:15px;opacity:.75}}
.prof{{font-weight:700;font-size:27px;line-height:1.62}}
.prof dt{{float:left;clear:left;width:5.2em;color:{P["rib_b"]}}}
.prof dd{{margin-left:5.4em}}
</style></head><body>
<div class="bg"></div><div class="dots"></div>
<div class="zero"></div>
<div class="title"><small>am0. OFFICIAL CHARACTER</small></div>
<div class="hero">{svg(rei.front, 800, 1040, gloss=True, head=-5, arm_r=128, eyes="half", mouth="smile", leg_l=3)}</div>
<div class="mini" style="left:36px;top:300px;transform:rotate(-14deg)">{m_star}</div>
<div class="mini" style="left:690px;top:240px;transform:rotate(12deg)">{m_zero}</div>
<div class="mini" style="left:30px;top:850px;transform:rotate(-6deg)">{m_tag}</div>
<div class="mini" style="left:668px;top:960px;transform:rotate(8deg)">{m_zzz}</div>
<div class="name"><h1>午前れい</h1><p>GOZEN REI</p></div>
<div class="copy">午前0時、はがれて歩きだす。</div>
<div class="col">
  <div class="card"><h2>TURNAROUND</h2><div class="turn">
    <div>{svg(rei.front, 320, 416)}正面</div>
    <div>{svg(rei.side, 320, 416)}横</div>
    <div>{svg(rei.back, 320, 416)}うしろ</div>
  </div></div>
  <div class="card"><h2>FACES</h2><div class="faces">{face_html}</div></div>
  <div class="row">
    <div class="card"><h2>POINT</h2><ul>
      <li><b>1</b>ひとみが「0」の輪</li>
      <li><b>2</b>頭のはがれかけ。裏はホログラム</li>
      <li><b>3</b>わすれものの札 No.000</li>
      <li><b>4</b>手が出ないスタジャン、背中に「0」</li>
      <li><b>5</b>白いふち（シールなので）</li>
    </ul></div>
    <div class="card"><h2>PROFILE / COLOR</h2>
      <dl class="prof"><dt>正体</dt><dd>だれかが忘れていったシール</dd><dt>大きさ</dt><dd>手のひらサイズ</dd><dt>すき</dt><dd>つるつるした面、夜の自販機</dd><dt>にがて</dt><dd>雨、ほこり、ざらざらの壁</dd></dl>
      <div class="chips">{chip_html}</div>
    </div>
  </div>
</div>
</body></html>"""
(out / "sheet.html").write_text(html, encoding="utf-8")
print("wrote", out / "sheet.html")
