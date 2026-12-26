#!/usr/bin/env python3
"""午前れい (Gozen Rei) — am0. の固定キャラクター。

絵はすべてこのファイルの数式（SVG パス）で描く。写真や他作品の画像は使わない。
同じ関数からキャラ表、Kling 登録用の正面・横・背面、MV 用の素材を書き出すので、
どの絵でも形と色が一致する。デザインを変えるときは、このファイルだけを直す。

使い方:
    python3 rei.py OUTDIR        # SVG 一式を書き出す
"""
import math
import sys
from pathlib import Path

W, H = 1000, 1300

PAL = {
    "ink": "#20224A",
    "skin": "#FFE9DC",
    "skin_sh": "#F7CBB9",
    "hair": "#BDB8FF",       # ラベンダー
    "hair_lo": "#A79DF6",    # 毛先側
    "hair_sh": "#8F86E6",    # 影・うしろ髪
    "hair_hi": "#ECE9FF",
    "jacket": "#2B3170",
    "jacket_sh": "#20265C",
    "sleeve": "#FFF6E6",
    "sleeve_sh": "#EBDCC2",
    "rib_a": "#7FE8D2",      # ミント
    "rib_b": "#FF9CCB",      # ピンク
    "zero": "#FFD666",       # バターイエロー
    "blush": "#FF9BB0",
    "skirt": "#7FE8D2",
    "skirt_sh": "#5FCDB8",
    "sock": "#FFFFFF",
    "sock_sh": "#DDE0F2",
    "shoe": "#FFFFFF",
    "tag": "#F2D7A0",
    "tag_ring": "#E5484D",
    "mouth": "#B8405E",
    "tongue": "#FF8FA3",
}

SW = 7  # 主線の太さ

# --- 等身（頭身）---
# 目印の高さ（いまの版の座標）: はがれかけの先、髪のてっぺん、あご、足の裏
Y_FLAP, Y_HAIR, Y_CHIN, Y_SOLE = 20, 96, 568, 1232
HEADS = (Y_SOLE - Y_HAIR) / (Y_CHIN - Y_HAIR)   # いまの版は約 2.4 等身
_K = 1.0   # いま描いている部品の拡大率。主線の太さを、どの等身でも同じにするために使う


def _prop(heads):
    """等身から (頭の拡大率, 体の拡大率) を出す。heads=None は、いまの版（どちらも 1）。

    頭は「はがれかけの先」を、体は「足の裏」を動かさずに拡大・縮小する。
    だから絵の枠も身長も、どの等身でも同じになる（MV の素材を同じ枠のまま差し替えられる）。
    頭の高さ（髪のてっぺん〜あご）× heads ＝ 髪のてっぺん〜足の裏、になるように決める。"""
    if heads is None:
        return 1.0, 1.0
    kh = (Y_SOLE - Y_FLAP) / ((Y_CHIN - Y_HAIR) * heads + (Y_HAIR - Y_FLAP))
    chin = Y_FLAP + kh * (Y_CHIN - Y_FLAP)
    kb = (Y_SOLE - chin) / (Y_SOLE - Y_CHIN)
    return kh, kb


class _part:
    """with _part(k): の中で作った部品は、あとで k 倍して置く。主線は k で割っておくので、太さは変わらない。"""

    def __init__(self, k):
        self.k = k

    def __enter__(self):
        global _K
        self.prev, _K = _K, self.k

    def __exit__(self, *a):
        global _K
        _K = self.prev


def _grp(inner, k, ay):
    """部品を、(500, ay) を動かさずに k 倍する。k=1 のときは何も足さない（いまの版と同じ文字列になる）。"""
    if k == 1:
        return inner
    return f'<g transform="translate(500 {ay}) scale({k:.5f}) translate(-500 {-ay})">{inner}</g>'


def defs(p=PAL, uid=""):
    """グラデーションと、シールのふち（白い型抜き）を作るフィルター。"""
    return f"""
<defs>
  <linearGradient id="holo{uid}" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#FFFFFF"/>
    <stop offset=".2" stop-color="#9FF5E4"/>
    <stop offset=".42" stop-color="#C9BEFF"/>
    <stop offset=".64" stop-color="#FFA9DC"/>
    <stop offset=".86" stop-color="#FFE89A"/>
    <stop offset="1" stop-color="#FFFFFF"/>
  </linearGradient>
  <linearGradient id="hairg{uid}" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{p['hair']}"/>
    <stop offset=".55" stop-color="{p['hair']}"/>
    <stop offset="1" stop-color="{p['hair_lo']}"/>
  </linearGradient>
  <linearGradient id="iris{uid}" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#1C1F5C"/>
    <stop offset=".5" stop-color="#5A49C7"/>
    <stop offset="1" stop-color="#FF86C4"/>
  </linearGradient>
  <filter id="diecut{uid}" x="-15%" y="-15%" width="130%" height="130%" color-interpolation-filters="sRGB">
    <feMorphology in="SourceAlpha" operator="dilate" radius="9" result="d"/>
    <feGaussianBlur in="d" stdDeviation="7" result="b"/>
    <feComponentTransfer in="b" result="t"><feFuncA type="linear" slope="24" intercept="-9"/></feComponentTransfer>
    <feFlood flood-color="#FFFFFF"/><feComposite in2="t" operator="in" result="white"/>
    <feMerge><feMergeNode in="white"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
</defs>"""


def _st(p):
    return f'stroke="{p["ink"]}" stroke-width="{SW / _K:g}" stroke-linejoin="round" stroke-linecap="round"'


def _eye(cx, cy, p, uid, flip=False, state="half", sx=1.0, tag=""):
    """片目。flip=True で左右反転（向かって右の目）。state: half / wide / closed / happy"""
    k = p["ink"]
    S = 1.12
    t = f'transform="translate({cx} {cy}) scale({(-1 if flip else 1) * S * sx} {S})"'
    if state == "closed":
        return (f'<g {t}><path d="M -50 0 Q 0 20 50 -4" fill="none" stroke="{k}" stroke-width="10" stroke-linecap="round"/>'
                f'<path d="M -58 -8 L -49 1" stroke="{k}" stroke-width="8" stroke-linecap="round"/></g>')
    if state == "happy":
        return f'<g {t}><path d="M -46 12 Q 0 -30 46 10" fill="none" stroke="{k}" stroke-width="10" stroke-linecap="round"/></g>'
    if state == "wide":
        shape = "M -50 -18 Q 0 -46 50 -22 C 54 16 34 46 2 46 C -32 46 -54 14 -50 -18 Z"
        lid = "M -52 -16 Q 0 -46 52 -22"
        iy, ry = 2, 40
    else:  # half（ねむたげ）
        shape = "M -50 -22 Q 0 -32 50 -28 C 54 6 34 34 2 34 C -32 34 -54 6 -50 -22 Z"
        lid = "M -52 -21 Q 0 -32 52 -28"
        iy, ry = -2, 38
    cid = f"ec{uid}{tag}{'R' if flip else 'L'}{state}"
    g = [f'<g {t}>']
    g.append(f'<clipPath id="{cid}"><path d="{shape}"/></clipPath>')
    g.append(f'<path d="{shape}" fill="#FFFFFF"/>')
    g.append(f'<g clip-path="url(#{cid})">')
    g.append(f'<ellipse cx="2" cy="{iy}" rx="36" ry="{ry}" fill="url(#iris{uid})"/>')
    g.append(f'<ellipse cx="2" cy="{iy + 25}" rx="23" ry="9" fill="#FFD3EE" opacity=".9"/>')
    # 瞳のかわりに「0」の輪
    g.append(f'<ellipse cx="2" cy="{iy + 3}" rx="11" ry="15.5" fill="none" stroke="#FFFFFF" stroke-width="6"/>')
    g.append(f'<circle cx="-18" cy="{iy - 13}" r="7" fill="#FFFFFF"/>')
    g.append(f'<circle cx="22" cy="{iy + 14}" r="3.5" fill="#FFFFFF" opacity=".9"/>')
    # まぶたの影
    g.append(f'<path d="{lid} L 52 -9 Q 0 -15 -52 -4 Z" fill="{k}" opacity=".3"/>')
    g.append('</g>')
    g.append(f'<path d="{shape}" fill="none" stroke="{k}" stroke-width="4.5" stroke-linejoin="round"/>')
    g.append(f'<path d="{lid}" fill="none" stroke="{k}" stroke-width="11" stroke-linecap="round"/>')
    g.append(f'<path d="M -61 -12 L -50 -21" stroke="{k}" stroke-width="8" stroke-linecap="round"/>')
    if state == "half":
        g.append(f'<path d="M -40 -41 Q 0 -51 40 -46" fill="none" stroke="{k}" stroke-width="3.5" stroke-linecap="round" opacity=".4"/>')
    g.append('</g>')
    return "".join(g)


def _mouth(kind, p, cx=500, cy=512):
    k = p["ink"]
    t = f'transform="translate({cx} {cy})"'
    if kind == "flat":
        return f'<path {t} d="M -13 -3 Q 0 5 13 -3" fill="none" stroke="{k}" stroke-width="5.5" stroke-linecap="round"/>'
    if kind == "line":
        return f'<path {t} d="M -11 0 L 11 0" fill="none" stroke="{k}" stroke-width="5.5" stroke-linecap="round"/>'
    if kind == "smile":
        return f'<path {t} d="M -20 -8 Q 0 14 20 -8" fill="none" stroke="{k}" stroke-width="5.5" stroke-linecap="round"/>'
    if kind == "o":
        return f'<ellipse {t} cx="0" cy="0" rx="9" ry="11" fill="{p["mouth"]}" stroke="{k}" stroke-width="5"/>'
    if kind == "sing":
        return (f'<g {t}><path d="M -22 -12 Q 0 -20 22 -12 Q 18 22 0 22 Q -18 22 -22 -12 Z" fill="{p["mouth"]}" stroke="{k}" stroke-width="5.5" stroke-linejoin="round"/>'
                f'<path d="M -12 12 Q 0 2 12 12 Q 6 20 0 20 Q -6 20 -12 12 Z" fill="{p["tongue"]}"/></g>')
    if kind == "yawn":
        return (f'<g {t}><path d="M -24 -18 Q 0 -28 24 -18 Q 22 30 0 30 Q -22 30 -24 -18 Z" fill="{p["mouth"]}" stroke="{k}" stroke-width="5.5" stroke-linejoin="round"/>'
                f'<path d="M -14 18 Q 0 6 14 18 Q 8 28 0 28 Q -8 28 -14 18 Z" fill="{p["tongue"]}"/></g>')
    if kind == "wavy":
        return f'<path {t} d="M -18 0 Q -12 -8 -6 0 Q 0 8 6 0 Q 12 -8 18 0" fill="none" stroke="{k}" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/>'
    return ""


def _star(cx, cy, r, fill, k, rot=0, sw=4):
    pts = []
    for i in range(10):
        a = math.radians(rot - 90 + i * 36)
        rr = r if i % 2 == 0 else r * 0.5
        pts.append(f"{cx + rr * math.cos(a):.1f},{cy + rr * math.sin(a):.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{fill}" stroke="{k}" stroke-width="{sw}" stroke-linejoin="round"/>'


def _flap(p, uid, mirror=False):
    """頭のてっぺんの「はがれかけ」。表は髪の色、裏はホログラム。"""
    k = p["ink"]
    t = 'transform="translate(1000 0) scale(-1 1)"' if mirror else ""
    return (f'<g {t}>'
            f'<path d="M 552 110 C 548 58 596 14 664 20 C 700 24 716 52 700 78 C 690 94 668 96 656 84 C 650 100 646 116 646 134 C 622 116 588 108 552 110 Z" fill="url(#hairg{uid})" {_st(p)}/>'
            f'<path d="M 664 20 C 700 24 716 52 700 78 C 690 94 668 96 656 84 C 666 66 664 44 640 30 C 648 24 656 21 664 20 Z" fill="url(#holo{uid})" {_st(p)}/>'
            f'<path d="M 574 98 C 580 66 604 44 634 36" fill="none" stroke="{p["hair_hi"]}" stroke-width="5" stroke-linecap="round"/>'
            '</g>')


def _arm(p, angle, side):
    """そで（萌え袖）。肩を中心に回せる。side=-1 が向かって左。"""
    px = 396 if side < 0 else 604
    sc = "" if side < 0 else " scale(-1 1)"
    st = _st(p)
    return (f'<g transform="translate({px} 628){sc} rotate({angle})">'
            f'<path d="M -30 -22 C -56 10 -70 120 -68 236 Q -22 258 30 238 C 28 150 30 70 36 10 C 34 -16 0 -34 -30 -22 Z" fill="{p["sleeve"]}" {st}/>'
            f'<path d="M 36 10 C 30 70 28 150 30 238 Q 14 245 0 248 C -4 170 6 80 36 10 Z" fill="{p["sleeve_sh"]}"/>'
            f'<path d="M -70 226 Q -22 248 32 228 C 38 256 34 284 20 294 Q -20 310 -58 294 C -72 284 -76 254 -70 226 Z" fill="{p["jacket_sh"]}" {st}/>'
            f'<path d="M -71 250 Q -20 270 34 250" fill="none" stroke="{p["rib_a"]}" stroke-width="6"/>'
            f'<path d="M -68 268 Q -20 288 31 269" fill="none" stroke="{p["rib_b"]}" stroke-width="6"/>'
            '</g>')


def _leg(p, x, angle=0, back=False):
    """あし 1 本（ひざ下はルーズソックス、厚底スニーカー）。"""
    k = p["ink"]
    st = _st(p)
    s = [f'<g transform="translate({x} 884) rotate({angle})">']
    s.append(f'<path d="M -33 0 L -31 176 L 31 176 L 33 0 Z" fill="{p["skin"]}" {st}/>')
    s.append(f'<path d="M -33 0 L -32 70 L 32 70 L 33 0 Z" fill="{p["skin_sh"]}" opacity=".7"/>')
    s.append(f'<path d="M -34 140 C -50 158 -52 188 -42 208 C -54 228 -50 258 -40 280 L 40 280 C 50 258 54 228 42 208 C 52 188 50 158 34 140 Z" fill="{p["sock"]}" {st}/>')
    for y, o in ((174, .4), (208, .55), (246, .4)):
        s.append(f'<path d="M -40 {y} Q 0 {y + 13} 40 {y}" fill="none" stroke="{k}" stroke-width="4" stroke-linecap="round" opacity="{o}"/>')
    s.append(f'<path d="M -46 268 C -66 288 -68 322 -56 348 L 56 348 C 68 322 66 288 46 268 Z" fill="{p["shoe"]}" {st}/>')
    s.append(f'<path d="M -62 316 L 62 316 C 62 330 60 340 56 348 L -56 348 C -60 340 -62 330 -62 316 Z" fill="{p["rib_a"]}" {st}/>')
    if not back:
        s.append(f'<path d="M -30 278 Q 0 306 30 278" fill="none" stroke="{p["rib_b"]}" stroke-width="9" stroke-linecap="round"/>')
    else:
        s.append(f'<path d="M -14 276 L -14 312 M 14 276 L 14 312" fill="none" stroke="{p["rib_b"]}" stroke-width="8" stroke-linecap="round"/>')
    s.append('</g>')
    return "".join(s)


def _skirt(p):
    st = _st(p)
    s = [f'<path d="M 336 872 Q 500 910 664 872 L 678 940 Q 500 980 322 940 Z" fill="{p["skirt"]}" {st}/>']
    for x in (372, 424, 476, 524, 576, 628):
        dx = (x - 500) * 0.06
        y0 = 896 - abs(x - 500) * 0.06
        y1 = 968 - abs(x - 500) * 0.14
        s.append(f'<path d="M {x} {y0:.0f} L {x + dx:.0f} {y1:.0f}" fill="none" stroke="{p["ink"]}" stroke-width="4" stroke-linecap="round" opacity=".55"/>')
    return "".join(s)


def _torso(p, back=False):
    k = p["ink"]
    st = _st(p)
    s = []
    A = s.append
    A(f'<path d="M 404 604 C 372 612 350 642 344 692 L 326 888 Q 500 926 674 888 L 656 692 C 650 642 628 612 596 604 Q 500 644 404 604 Z" fill="{p["jacket"]}" {st}/>')
    A(f'<path d="M 596 606 C 628 614 650 642 656 692 L 672 884 Q 640 892 606 898 C 622 800 620 700 590 612 Z" fill="{p["jacket_sh"]}"/>')
    A(f'<path d="M 329 858 Q 500 896 671 858 L 674 890 Q 500 928 326 890 Z" fill="{p["jacket_sh"]}" {st}/>')
    A(f'<path d="M 330 868 Q 500 906 670 868" fill="none" stroke="{p["rib_a"]}" stroke-width="6"/>')
    A(f'<path d="M 329 880 Q 500 918 671 880" fill="none" stroke="{p["rib_b"]}" stroke-width="6"/>')
    if not back:
        A(f'<path d="M 500 640 L 500 902" fill="none" stroke="{k}" stroke-width="5" stroke-linecap="round"/>')
        for y in (694, 754, 814):
            A(f'<circle cx="500" cy="{y}" r="10" fill="{p["sleeve"]}" stroke="{k}" stroke-width="4.5"/>')
    else:
        # 背中の大きな「0」
        A(f'<ellipse cx="500" cy="748" rx="74" ry="92" fill="{p["sleeve"]}" {st}/>')
        A(f'<ellipse cx="500" cy="748" rx="56" ry="74" fill="{p["zero"]}" stroke="{k}" stroke-width="5"/>')
        A(f'<ellipse cx="500" cy="748" rx="24" ry="42" fill="{p["jacket"]}" stroke="{k}" stroke-width="5"/>')
    return "".join(s)


def _patch_and_tag(p):
    k = p["ink"]
    st = _st(p)
    s = []
    A = s.append
    A(f'<ellipse cx="590" cy="722" rx="40" ry="50" fill="{p["sleeve"]}" {st}/>')
    A(f'<ellipse cx="590" cy="722" rx="27" ry="37" fill="{p["zero"]}" stroke="{k}" stroke-width="5"/>')
    A(f'<ellipse cx="590" cy="722" rx="11" ry="20" fill="{p["sleeve"]}" stroke="{k}" stroke-width="5"/>')
    A(f'<path d="M 452 618 C 440 650 428 668 418 690" fill="none" stroke="{p["tag_ring"]}" stroke-width="5" stroke-linecap="round"/>')
    A('<g transform="translate(412 738) rotate(-12)">'
      f'<path d="M -30 -34 L -14 -54 L 14 -54 L 30 -34 L 30 52 L -30 52 Z" fill="{p["tag"]}" {st}/>'
      f'<circle cx="0" cy="-34" r="10" fill="#FFFFFF" stroke="{p["tag_ring"]}" stroke-width="7"/>'
      f'<text x="0" y="22" text-anchor="middle" font-family="DotGothic16, monospace" font-size="30" fill="{k}">000</text>'
      f'<path d="M -18 36 L 18 36" stroke="{k}" stroke-width="3.5" stroke-linecap="round" opacity=".6"/>'
      '</g>')
    return "".join(s)


HAIR_OUT = ("M 320 590 C 276 562 252 470 262 350 C 250 190 370 96 500 96 C 630 96 750 190 738 350 "
            "C 748 470 724 562 680 590 ")


def _back_hair(p, uid):
    st = _st(p)
    return (f'<path d="M 262 350 C 250 190 370 96 500 96 C 630 96 750 190 738 350 C 746 450 734 530 706 578 '
            f'C 694 600 668 606 650 596 L 350 596 C 332 606 306 600 294 578 C 266 530 254 450 262 350 Z" fill="{p["hair_sh"]}" {st}/>'
            # えりあしの内側はホログラム（インナーカラー）
            f'<path d="M 300 360 L 700 360 L 700 560 C 694 588 668 598 650 592 L 350 592 C 332 598 306 588 300 560 Z" fill="url(#holo{uid})"/>')


def _front_hair(p, uid):
    k = p["ink"]
    st = _st(p)
    s = []
    A = s.append
    A('<path d="' + HAIR_OUT +
      'C 692 556 696 512 692 470 C 688 428 680 384 674 344 '
      'Q 648 366 612 356 L 604 332 Q 572 372 518 360 L 510 336 Q 468 374 408 360 L 400 334 Q 366 366 326 344 '
      f'C 320 384 312 428 308 470 C 304 512 308 556 320 590 Z" fill="url(#hairg{uid})" {st}/>')
    # 天使の輪
    A(f'<path d="M 310 270 Q 500 188 690 270 Q 500 226 310 270 Z" fill="{p["hair_hi"]}" opacity=".95"/>')
    # 毛束の線
    for d in ("M 604 332 Q 607 300 598 268", "M 400 334 Q 397 302 406 270", "M 510 336 Q 510 316 506 298",
              "M 286 430 Q 282 490 296 540", "M 714 430 Q 718 490 704 540"):
        A(f'<path d="{d}" fill="none" stroke="{k}" stroke-width="4" stroke-linecap="round" opacity=".45"/>')
    # 毛先のはがれ（向かって左だけ外にはねて、裏のホログラムが見える）
    A(f'<path d="M 320 590 C 300 606 268 606 246 588 C 268 586 284 574 292 552 C 296 568 306 582 320 590 Z" fill="url(#holo{uid})" {st}/>')
    return "".join(s)


def front(p=PAL, uid="", eyes="half", mouth="flat", brows="flat", head=0,
          arm_l=12, arm_r=12, leg_l=0, leg_r=0, parts="all", heads=None):
    """正面。head は首のかしげ（度）、arm_* は肩の回転（度。12 で自然に下ろす。150 で上げる）。
    heads は等身（None = いまの版。2 = 二等身）。"""
    k = p["ink"]
    kh, kb = _prop(heads)
    hg = f'transform="rotate({head} 500 566)"'

    with _part(kb):   # --- 体 ---
        st = _st(p)
        s = []
        A = s.append
        A(_leg(p, 458, leg_l))
        A(_leg(p, 542, leg_r))
        A(_skirt(p))
        A(f'<path d="M 472 540 L 472 606 Q 500 620 528 606 L 528 540 Z" fill="{p["skin_sh"]}" {st}/>')
        A(_torso(p))
        A(_patch_and_tag(p))
        A(_arm(p, arm_l, -1))
        A(_arm(p, arm_r, 1))
        A(f'<path d="M 440 588 Q 500 630 560 588 L 572 616 Q 500 664 428 616 Z" fill="{p["jacket_sh"]}" {st}/>')
        A(f'<path d="M 436 604 Q 500 650 564 604" fill="none" stroke="{p["rib_a"]}" stroke-width="6"/>')
        body = "".join(s)

    with _part(kh):   # --- 頭 ---
        st = _st(p)
        hair_b = f'<g {hg}>{_back_hair(p, uid)}</g>'
        s = []
        A = s.append
        A(f'<g {hg}>')
        A(f'<path d="M 322 340 C 318 430 352 508 432 550 Q 500 586 568 550 C 648 508 682 430 678 340 C 678 215 598 160 500 160 C 402 160 322 215 322 340 Z" fill="{p["skin"]}" {st}/>')
        A(f'<path d="M 326 340 Q 500 404 674 340 L 674 300 L 326 300 Z" fill="{p["skin_sh"]}" opacity=".7"/>')
        A(f'<ellipse cx="378" cy="488" rx="30" ry="16" fill="{p["blush"]}" opacity=".55"/>')
        A(f'<ellipse cx="622" cy="488" rx="30" ry="16" fill="{p["blush"]}" opacity=".55"/>')
        A(_eye(412, 434, p, uid, flip=False, state=eyes))
        A(_eye(588, 434, p, uid, flip=True, state=eyes))
        A(_mouth(mouth, p))
        A(_star(642, 518, 16, p["zero"], k, rot=12))
        A(_front_hair(p, uid))
        by = {"flat": (386, 382, 430, 378), "up": (386, 370, 430, 360), "sad": (386, 372, 430, 384)}[brows]
        A(f'<path d="M {by[0]} {by[1]} L {by[2]} {by[3]}" stroke="{k}" stroke-width="8" stroke-linecap="round" opacity=".85"/>')
        A(f'<path d="M {1000 - by[0]} {by[1]} L {1000 - by[2]} {by[3]}" stroke="{k}" stroke-width="8" stroke-linecap="round" opacity=".85"/>')
        A(_flap(p, uid))
        A('</g>')
        face = "".join(s)

    # 重ねる順: うしろ髪 → 体 → 顔と前髪
    return _grp(hair_b, kh, Y_FLAP) + _grp(body, kb, Y_SOLE) + _grp(face, kh, Y_FLAP)


def back(p=PAL, uid="", heads=None):
    """背面。heads は等身（None = いまの版。2 = 二等身）。"""
    k = p["ink"]
    kh, kb = _prop(heads)

    with _part(kb):   # --- 体 ---
        st = _st(p)
        s = []
        A = s.append
        A(_leg(p, 458, 0, back=True))
        A(_leg(p, 542, 0, back=True))
        A(_skirt(p))
        A(_torso(p, back=True))
        A(_arm(p, 12, -1))
        A(_arm(p, 12, 1))
        A(f'<path d="M 440 588 Q 500 610 560 588 L 572 620 Q 500 644 428 620 Z" fill="{p["jacket_sh"]}" {st}/>')
        A(f'<path d="M 434 606 Q 500 630 566 606" fill="none" stroke="{p["rib_a"]}" stroke-width="6"/>')
        body = "".join(s)

    with _part(kh):   # --- 頭 ---
        st = _st(p)
        s = []
        A = s.append
        # うしろ頭（ボブ）
        A(f'<path d="M 262 350 C 250 190 370 96 500 96 C 630 96 750 190 738 350 C 746 450 734 530 706 578 '
          f'C 694 600 668 606 650 596 Q 500 620 350 596 C 332 606 306 600 294 578 C 266 530 254 450 262 350 Z" fill="url(#hairg{uid})" {st}/>')
        A(f'<path d="M 310 270 Q 500 188 690 270 Q 500 226 310 270 Z" fill="{p["hair_hi"]}" opacity=".95"/>')
        for d in ("M 500 110 Q 496 300 500 600", "M 400 330 Q 388 460 404 596", "M 600 330 Q 612 460 596 596",
                  "M 318 420 Q 308 500 326 572", "M 682 420 Q 692 500 674 572"):
            A(f'<path d="{d}" fill="none" stroke="{k}" stroke-width="4" stroke-linecap="round" opacity=".4"/>')
        # 毛先のはがれ（背面では向かって右）
        A(f'<path d="M 680 590 C 700 606 732 606 754 588 C 732 586 716 574 708 552 C 704 568 694 582 680 590 Z" fill="url(#holo{uid})" {st}/>')
        A(_flap(p, uid, mirror=True))
        hd = "".join(s)

    return _grp(body, kb, Y_SOLE) + _grp(hd, kh, Y_FLAP)


def side(p=PAL, uid="", eyes="half", mouth="flat", arm=6, leg_n=0, leg_f=0, heads=None):
    """横（向かって左向き。本人の左側が見える）。heads は等身（None = いまの版。2 = 二等身）。"""
    k = p["ink"]
    kh, kb = _prop(heads)

    with _part(kb):   # --- 体（えりまで）---
        st = _st(p)
        s = []
        A = s.append

        def leg(x, angle, far):
            g = [f'<g transform="translate({x} 884) rotate({angle})"' + (' opacity="1"' if not far else '') + '>']
            skin = p["skin_sh"] if far else p["skin"]
            g.append(f'<path d="M -30 0 L -28 176 L 28 176 L 30 0 Z" fill="{skin}" {st}/>')
            g.append(f'<path d="M -32 140 C -46 158 -48 188 -38 208 C -50 228 -46 258 -36 280 L 38 280 C 48 258 50 228 40 208 C 50 188 48 158 32 140 Z" fill="{p["sock_sh"] if far else p["sock"]}" {st}/>')
            for y, o in ((174, .4), (208, .55), (246, .4)):
                g.append(f'<path d="M -36 {y} Q 0 {y + 13} 38 {y}" fill="none" stroke="{k}" stroke-width="4" stroke-linecap="round" opacity="{o}"/>')
            # くつ（つま先が左）
            g.append(f'<path d="M 44 266 L 46 348 L -74 348 C -96 348 -102 322 -90 306 C -74 286 -52 274 -28 266 Z" fill="{p["sock_sh"] if far else p["shoe"]}" {st}/>')
            g.append(f'<path d="M 46 316 L 46 348 L -74 348 C -92 348 -100 330 -96 316 Z" fill="{p["skirt_sh"] if far else p["rib_a"]}" {st}/>')
            g.append(f'<path d="M -52 282 Q -30 300 -6 300" fill="none" stroke="{p["rib_b"]}" stroke-width="9" stroke-linecap="round"/>')
            g.append('</g>')
            return "".join(g)

        A(leg(478, leg_f, True))
        A(leg(520, leg_n, False))
        # スカート
        A(f'<path d="M 420 872 Q 500 896 590 872 L 604 940 Q 500 968 404 940 Z" fill="{p["skirt"]}" {st}/>')
        for x in (446, 492, 540):
            A(f'<path d="M {x} 894 L {x - 3} 958" fill="none" stroke="{k}" stroke-width="4" stroke-linecap="round" opacity=".55"/>')
        # くび
        A(f'<path d="M 462 540 L 462 610 L 520 610 L 520 540 Z" fill="{p["skin_sh"]}" {st}/>')
        # 胴（前が左）
        A(f'<path d="M 452 604 C 420 620 404 660 400 720 L 392 886 Q 500 916 606 886 L 600 720 C 598 660 584 620 556 604 Z" fill="{p["jacket"]}" {st}/>')
        A(f'<path d="M 394 858 Q 500 888 604 858 L 606 888 Q 500 918 392 888 Z" fill="{p["jacket_sh"]}" {st}/>')
        A(f'<path d="M 394 868 Q 500 898 604 868" fill="none" stroke="{p["rib_a"]}" stroke-width="6"/>')
        A(f'<path d="M 393 880 Q 500 910 605 880" fill="none" stroke="{p["rib_b"]}" stroke-width="6"/>')
        # 胸の「0」（斜めから見えるので細い）
        A(f'<ellipse cx="424" cy="724" rx="19" ry="48" fill="{p["sleeve"]}" {st}/>')
        A(f'<ellipse cx="424" cy="724" rx="10" ry="34" fill="{p["zero"]}" stroke="{k}" stroke-width="5"/>')
        # 荷札のひもが前に少し見える
        A(f'<path d="M 440 622 C 422 640 408 652 398 672" fill="none" stroke="{p["tag_ring"]}" stroke-width="5" stroke-linecap="round"/>')
        A('<g transform="translate(390 716) rotate(10)">'
          f'<path d="M -12 -34 L -4 -52 L 8 -52 L 14 -34 L 14 50 L -12 50 Z" fill="{p["tag"]}" {st}/>'
          f'<circle cx="1" cy="-34" r="7" fill="#FFFFFF" stroke="{p["tag_ring"]}" stroke-width="6"/></g>')
        # そで（手前）
        A(f'<g transform="translate(506 630) rotate({arm})">'
          f'<path d="M -34 -24 C -52 10 -58 120 -54 236 Q -8 258 44 238 C 44 150 44 70 44 10 C 40 -18 -4 -36 -34 -24 Z" fill="{p["sleeve"]}" {st}/>'
          f'<path d="M -56 226 Q -8 248 46 228 C 52 256 48 284 34 294 Q -6 310 -44 294 C -58 284 -62 254 -56 226 Z" fill="{p["jacket_sh"]}" {st}/>'
          f'<path d="M -57 250 Q -6 270 48 250" fill="none" stroke="{p["rib_a"]}" stroke-width="6"/>'
          f'<path d="M -54 268 Q -6 288 45 269" fill="none" stroke="{p["rib_b"]}" stroke-width="6"/></g>')
        # えり
        A(f'<path d="M 442 590 L 548 590 L 556 622 L 432 622 Z" fill="{p["jacket_sh"]}" {st}/>')
        A(f'<path d="M 436 606 L 552 606" fill="none" stroke="{p["rib_a"]}" stroke-width="6"/>')
        body = "".join(s)

    with _part(kh):   # --- 頭 ---
        st = _st(p)
        s = []
        A = s.append
        # うしろ髪（かげ）
        A(f'<path d="M 470 560 L 690 560 L 672 596 C 640 608 560 606 470 596 Z" fill="{p["hair_sh"]}" {st}/>')
        # かお（左向き）
        A(f'<path d="M 520 240 L 330 240 C 304 300 300 372 302 412 Q 282 440 300 458 C 300 500 318 540 366 560 Q 440 580 520 548 Z" fill="{p["skin"]}" {st}/>')
        A(f'<path d="M 308 352 Q 400 396 500 352 L 500 300 L 308 300 Z" fill="{p["skin_sh"]}" opacity=".7"/>')
        A(f'<ellipse cx="392" cy="490" rx="30" ry="17" fill="{p["blush"]}" opacity=".55"/>')
        A(_eye(366, 436, p, uid, flip=True, state=eyes, sx=0.72, tag="s"))
        A(_star(422, 520, 16, p["zero"], k, rot=12))
        if mouth == "sing":
            A(f'<path d="M 302 500 Q 330 494 334 510 Q 328 530 306 526 Z" fill="{p["mouth"]}" stroke="{k}" stroke-width="5" stroke-linejoin="round"/>')
        else:
            A(f'<path d="M 304 510 Q 316 516 328 510" fill="none" stroke="{k}" stroke-width="5.5" stroke-linecap="round"/>')
        # 髪（横）
        A('<path d="M 312 350 C 292 310 288 262 300 218 C 330 132 420 96 500 96 C 640 96 746 196 734 356 '
          'C 730 452 712 536 676 588 C 662 606 628 608 612 594 L 474 594 C 456 600 440 594 432 580 '
          'C 448 528 456 460 450 398 C 448 378 442 362 434 350 Q 402 378 364 362 L 358 340 Q 338 366 312 350 Z" '
          f'fill="url(#hairg{uid})" {st}/>')
        A(f'<path d="M 318 250 Q 440 170 660 240 Q 470 206 318 250 Z" fill="{p["hair_hi"]}" opacity=".95"/>')
        for d in ("M 358 340 Q 356 306 366 276", "M 560 300 Q 584 440 556 592", "M 660 330 Q 676 460 642 590", "M 470 420 Q 476 500 462 570"):
            A(f'<path d="{d}" fill="none" stroke="{k}" stroke-width="4" stroke-linecap="round" opacity=".4"/>')
        A(f'<path d="M 344 386 L 384 380" stroke="{k}" stroke-width="8" stroke-linecap="round" opacity=".85"/>')
        # うしろの毛先のはがれ
        A(f'<path d="M 676 588 C 700 604 730 602 750 584 C 730 584 714 572 706 552 C 700 566 690 580 676 588 Z" fill="url(#holo{uid})" {st}/>')
        # てっぺんのはがれかけ（横から）
        A(f'<g transform="translate(-70 0)">{_flap(p, uid)}</g>')
        hd = "".join(s)

    return _grp(body, kb, Y_SOLE) + _grp(hd, kh, Y_FLAP)


def doc(inner, p=PAL, uid="", w=W, h=H, diecut=True, bg=None, view=None, gloss=False):
    """1 枚の SVG にする。diecut=白いふち、gloss=シールの光沢。"""
    vb = view or f"0 0 {W} {H}"
    rect = f'<rect x="-5000" y="-5000" width="10000" height="10000" fill="{bg}"/>' if bg else ""
    g = f'<g filter="url(#diecut{uid})">{inner}</g>' if diecut else inner
    extra = ""
    if gloss:
        inner2 = inner.replace(f'id="ec{uid}', f'id="g_ec{uid}').replace(f'url(#ec{uid}', f'url(#g_ec{uid}')
        extra = (f'<defs><filter id="wh{uid}" x="-15%" y="-15%" width="130%" height="130%">'
                 '<feMorphology in="SourceAlpha" operator="dilate" radius="9" result="d"/>'
                 '<feGaussianBlur in="d" stdDeviation="7" result="b"/>'
                 '<feComponentTransfer in="b" result="t"><feFuncA type="linear" slope="24" intercept="-9"/></feComponentTransfer>'
                 '<feFlood flood-color="#FFFFFF"/><feComposite in2="t" operator="in"/></filter>'
                 f'<mask id="mk{uid}" maskUnits="userSpaceOnUse" x="-200" y="-200" width="1400" height="1700"><g filter="url(#wh{uid})">{inner2}</g></mask></defs>'
                 f'<g mask="url(#mk{uid})">'
                 '<polygon points="540,-80 720,-80 190,1380 10,1380" fill="#FFFFFF" opacity=".15"/>'
                 '<polygon points="770,-80 815,-80 285,1380 240,1380" fill="#FFFFFF" opacity=".15"/></g>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="{w}" height="{h}">'
            f'{defs(p, uid)}{rect}{g}{extra}</svg>')


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    out.mkdir(parents=True, exist_ok=True)
    bg = "#3A3F86"
    (out / "front.svg").write_text(doc(front(), bg=bg), encoding="utf-8")
    (out / "back.svg").write_text(doc(back(), bg=bg), encoding="utf-8")
    (out / "side.svg").write_text(doc(side(), bg=bg), encoding="utf-8")
    (out / "wave.svg").write_text(doc(front(head=-5, arm_r=150, eyes="happy", mouth="smile", leg_l=4), bg=bg), encoding="utf-8")
    print("wrote", out)
