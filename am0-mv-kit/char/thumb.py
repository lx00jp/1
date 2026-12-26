#!/usr/bin/env python3
"""YouTube のサムネイル（1280x720）を作る HTML を書き出す。
使い方: python3 thumb.py OUTDIR "1行目" "2行目"    例: python3 thumb.py out わすれもの センター"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import rei

out = Path(sys.argv[1] if len(sys.argv) > 1 else "out")
l1 = sys.argv[2] if len(sys.argv) > 2 else "わすれもの"
l2 = sys.argv[3] if len(sys.argv) > 3 else "センター"
out.mkdir(parents=True, exist_ok=True)
P = rei.PAL
K = P["ink"]
st = f'stroke="{K}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"'
hero = rei.doc(rei.front(uid="h", head=-6, arm_r=128, eyes="half", mouth="smile", leg_l=3), uid="h", w=560, h=728, gloss=True)
umb = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-140 -90 300 760" width="252" height="640">{rei.defs(P, "u")}<g filter="url(#diecutu)">'
       f'<path d="M -26 150 C -34 300 -22 470 0 560 C 22 470 34 300 26 150 Z" fill="#DCE8FF" {st}/>'
       f'<path d="M -8 170 C -12 300 -8 440 0 520" fill="none" stroke="#FFFFFF" stroke-width="6" stroke-linecap="round"/>'
       f'<path d="M 0 556 L 0 610" fill="none" {st}/>'
       f'<path d="M 0 160 L 0 0 C 0 -52 -70 -52 -70 0 L -70 22" fill="none" stroke="{K}" stroke-width="40" stroke-linecap="round" stroke-linejoin="round"/>'
       f'<path d="M 0 160 L 0 0 C 0 -52 -70 -52 -70 0 L -70 22" fill="none" stroke="#FFFFFF" stroke-width="26" stroke-linecap="round" stroke-linejoin="round"/>'
       '</g></svg>')
tag = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 20 220 180" width="230" height="188">{rei.defs(P, "t")}<g filter="url(#diecutt)">'
       f'<g transform="translate(110 110) rotate(-10)"><path d="M -78 -30 L -50 -52 L 80 -52 L 80 52 L -50 52 L -78 30 Z" fill="{P["tag"]}" {st}/>'
       f'<circle cx="-48" cy="0" r="12" fill="#fff" stroke="{P["tag_ring"]}" stroke-width="8"/>'
       f'<text x="22" y="-6" text-anchor="middle" font-family="DotGothic16" font-size="26" fill="{K}">わすれもの</text>'
       f'<text x="22" y="34" text-anchor="middle" font-family="DotGothic16" font-size="34" fill="{K}">No.000</text></g></g></svg>')
html = f"""<!doctype html><html lang="ja"><head><meta charset="utf-8"><style>
/*FONTS*/
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1280px;height:720px;overflow:hidden}}
body{{font-family:"Zen Maru Gothic",sans-serif;background:#1C2052;position:relative}}
.bg{{position:absolute;inset:0;background:radial-gradient(760px 620px at 24% 46%,#4F56B8 0%,rgba(79,86,184,0) 70%),radial-gradient(700px 500px at 92% 100%,#3B2F7E 0%,rgba(59,47,126,0) 70%),#191C4B}}
.dots{{position:absolute;inset:0;background-image:radial-gradient(rgba(255,255,255,.10) 2px,transparent 2.6px);background-size:36px 36px}}
.ring{{position:absolute;left:42px;top:44px;width:500px;height:632px;border-radius:50%;border:46px solid transparent;background:linear-gradient(135deg,#fff,#9FF5E4 22%,#C9BEFF 45%,#FFA9DC 68%,#FFE89A 88%,#fff) border-box;-webkit-mask:linear-gradient(#000 0 0) padding-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask-composite:exclude;opacity:.85}}
.hero{{position:absolute;left:14px;top:6px;filter:drop-shadow(0 16px 14px rgba(8,10,40,.5))}}
.umb{{position:absolute;left:1010px;top:60px;transform:rotate(18deg);filter:drop-shadow(0 14px 12px rgba(8,10,40,.5))}}
.tag{{position:absolute;left:520px;top:520px;transform:rotate(-4deg);filter:drop-shadow(0 10px 8px rgba(8,10,40,.5))}}
.lab{{position:absolute;white-space:nowrap;font-weight:900;color:{K};background:#fff;border-radius:34px;padding:2px 44px 12px;line-height:1.15;box-shadow:0 14px 0 rgba(8,10,44,.65),0 30px 40px rgba(8,10,44,.4)}}
.l1{{left:506px;top:158px;font-size:130px;transform:rotate(-4deg)}}
.l2{{left:640px;top:330px;font-size:138px;background:{P["zero"]};transform:rotate(2.5deg)}}
.am{{position:absolute;left:560px;top:66px;font-family:"DotGothic16";font-size:44px;letter-spacing:.18em;color:{P["rib_a"]}}}
</style></head><body>
<div class="bg"></div><div class="dots"></div><div class="ring"></div>
<div class="umb">{umb}</div>
<div class="am">am0.</div>
<div class="lab l1">{l1}</div>
<div class="lab l2">{l2}</div>
<div class="tag">{tag}</div>
<div class="hero">{hero}</div>
</body></html>"""
(out / "thumb.html").write_text(html, encoding="utf-8")
print("wrote", out / "thumb.html")
