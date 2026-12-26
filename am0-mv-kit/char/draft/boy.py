#!/usr/bin/env python3
"""午前れいに近い男の子（下がき）。髪と顔は rei.py の部品を元にし、服は午前れいと変える（3 案）。正面のみ。

下がきです。使うかどうかは ry が決めます。決まるまで、MV とスキルには使いません。

使い方（見本の 1 枚）:
    python3 sheet_boy.py OUTDIR
    node ../bake.js OUTDIR/sheet_boy.html OUTDIR/sheet_boy.png 2400 1350
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import rei

P = rei.PAL


def back_hair(p, uid):
    st = rei._st(p)
    return (f'<path d="M 288 380 C 284 470 302 522 344 542 L 656 542 C 698 522 716 470 712 380 Z" fill="url(#holo{uid})" {st}/>')


def front_hair(p, uid):
    k, st = p["ink"], rei._st(p)
    s = []
    A = s.append
    A(f'<path d="M 284 436 C 268 466 250 484 228 492 C 254 502 284 496 304 478 Z" fill="url(#hairg{uid})" {st}/>')
    A(f'<path d="M 716 428 C 734 460 752 476 774 482 C 750 494 720 490 700 472 Z" fill="url(#hairg{uid})" {st}/>')
    A('<path d="M 334 508 C 294 498 256 440 262 350 C 250 190 370 96 500 96 C 630 96 750 190 738 350 '
      'C 744 440 706 498 666 508 C 688 466 688 400 674 344 '
      'Q 662 362 630 356 L 624 332 Q 592 368 542 362 L 538 334 Q 492 372 424 366 L 418 336 Q 380 360 326 344 '
      f'C 312 400 312 466 334 508 Z" fill="url(#hairg{uid})" {st}/>')
    A(f'<path d="M 310 270 Q 500 188 690 270 Q 500 226 310 270 Z" fill="{p["hair_hi"]}" opacity=".95"/>')
    for d in ("M 624 332 Q 626 302 616 272", "M 418 336 Q 412 306 420 276", "M 538 334 Q 538 316 532 298",
              "M 290 410 Q 286 456 302 492", "M 710 410 Q 714 456 698 492"):
        A(f'<path d="{d}" fill="none" stroke="{k}" stroke-width="4" stroke-linecap="round" opacity=".45"/>')
    return "".join(s)


YEL_SH = "#F2BE45"   # 黄色の影


def shorts(p, fill, shade):
    k, st = p["ink"], rei._st(p)
    return (f'<path d="M 400 872 L 600 872 L 612 976 Q 556 992 503 978 L 500 944 L 497 978 Q 444 992 388 976 Z" fill="{fill}" {st}/>'
            f'<path d="M 576 880 L 600 876 L 612 976 Q 598 981 584 984 Z" fill="{shade}"/>'
            f'<path d="M 391 956 Q 444 972 497 958 M 503 958 Q 556 972 609 956" fill="none" stroke="{k}" stroke-width="4" stroke-linecap="round" opacity=".55"/>'
            f'<path d="M 500 904 L 500 944" fill="none" stroke="{k}" stroke-width="4" stroke-linecap="round" opacity=".55"/>')


def pants(p, fill, shade):
    """長ズボン（くつの上まで）。"""
    k, st = p["ink"], rei._st(p)
    return (f'<path d="M 400 872 L 600 872 L 606 1162 Q 553 1172 500 1162 Q 447 1172 394 1162 Z" fill="{fill}" {st}/>'
            f'<path d="M 578 880 L 600 876 L 606 1162 Q 596 1165 584 1167 Z" fill="{shade}"/>'
            f'<path d="M 500 950 L 500 1160" fill="none" stroke="{k}" stroke-width="5" stroke-linecap="round"/>'
            f'<path d="M 397 1138 Q 447 1150 497 1140 M 503 1140 Q 553 1150 603 1138" fill="none" stroke="{k}" stroke-width="4" stroke-linecap="round" opacity=".55"/>')


def arm(p, angle, side, fill, shade, cuff, r1=None, r2=None):
    """そで。形は午前れいと同じ（長くて手が出ない）。色だけ変えられる。"""
    px = 396 if side < 0 else 604
    sc = "" if side < 0 else " scale(-1 1)"
    st = rei._st(p)
    s = (f'<g transform="translate({px} 628){sc} rotate({angle})">'
         f'<path d="M -30 -22 C -56 10 -70 120 -68 236 Q -22 258 30 238 C 28 150 30 70 36 10 C 34 -16 0 -34 -30 -22 Z" fill="{fill}" {st}/>'
         f'<path d="M 36 10 C 30 70 28 150 30 238 Q 14 245 0 248 C -4 170 6 80 36 10 Z" fill="{shade}"/>'
         f'<path d="M -70 226 Q -22 248 32 228 C 38 256 34 284 20 294 Q -20 310 -58 294 C -72 284 -76 254 -70 226 Z" fill="{cuff}" {st}/>')
    if r1:
        s += f'<path d="M -71 250 Q -20 270 34 250" fill="none" stroke="{r1}" stroke-width="6"/>'
    if r2:
        s += f'<path d="M -68 268 Q -20 288 31 269" fill="none" stroke="{r2}" stroke-width="6"/>'
    return s + '</g>'


def torso(p, fill, shade, hem):
    st = rei._st(p)
    return (f'<path d="M 404 604 C 372 612 350 642 344 692 L 326 888 Q 500 926 674 888 L 656 692 C 650 642 628 612 596 604 Q 500 644 404 604 Z" fill="{fill}" {st}/>'
            f'<path d="M 596 606 C 628 614 650 642 656 692 L 672 884 Q 640 892 606 898 C 622 800 620 700 590 612 Z" fill="{shade}"/>'
            f'<path d="M 329 858 Q 500 896 671 858 L 674 890 Q 500 928 326 890 Z" fill="{hem}" {st}/>')


def patch_and_tag(p, ring=None):
    """れいと左右が逆: 「0」は本人の右胸（向かって左）、荷札は本人の左（向かって右）。"""
    k, st = p["ink"], rei._st(p)
    ring = ring or p["sleeve"]
    s = []
    A = s.append
    A(f'<ellipse cx="410" cy="722" rx="40" ry="50" fill="{ring}" {st}/>')
    A(f'<ellipse cx="410" cy="722" rx="27" ry="37" fill="{p["zero"]}" stroke="{k}" stroke-width="5"/>')
    A(f'<ellipse cx="410" cy="722" rx="11" ry="20" fill="{ring}" stroke="{k}" stroke-width="5"/>')
    A(f'<path d="M 548 618 C 560 650 572 668 582 690" fill="none" stroke="{p["tag_ring"]}" stroke-width="5" stroke-linecap="round"/>')
    A('<g transform="translate(588 738) rotate(12)">'
      f'<path d="M -30 -34 L -14 -54 L 14 -54 L 30 -34 L 30 52 L -30 52 Z" fill="{p["tag"]}" {st}/>'
      f'<circle cx="0" cy="-34" r="10" fill="#FFFFFF" stroke="{p["tag_ring"]}" stroke-width="7"/>'
      f'<text x="0" y="22" text-anchor="middle" font-family="DotGothic16, monospace" font-size="30" fill="{k}">000</text>'
      f'<path d="M -18 36 L 18 36" stroke="{k}" stroke-width="3.5" stroke-linecap="round" opacity=".6"/>'
      '</g>')
    return "".join(s)


def outfit_hoodie(p, arm_l, arm_r, leg_l, leg_r):
    """A パーカー: ミントのパーカー、紺の半ズボン（午前れいと、上と下の色が逆）。"""
    k, st = p["ink"], rei._st(p)
    M, MS, N, NS = p["skirt"], p["skirt_sh"], p["jacket"], p["jacket_sh"]
    s = []
    A = s.append
    A(rei._leg(p, 458, leg_l))
    A(rei._leg(p, 542, leg_r))
    A(shorts(p, N, NS))
    # フード（首のうしろ）
    A(f'<path d="M 392 612 C 364 566 392 524 440 536 L 560 536 C 608 524 636 566 608 612 Q 500 652 392 612 Z" fill="{MS}" {st}/>')
    A(f'<path d="M 472 540 L 472 606 Q 500 620 528 606 L 528 540 Z" fill="{p["skin_sh"]}" {st}/>')
    A(torso(p, M, MS, MS))
    # おなかのポケット
    A(f'<path d="M 424 788 L 576 788 L 602 862 Q 500 884 398 862 Z" fill="{M}" {st}/>')
    A(f'<path d="M 424 788 L 412 824 M 576 788 L 588 824" fill="none" stroke="{k}" stroke-width="4" stroke-linecap="round" opacity=".55"/>')
    A(patch_and_tag(p))
    A(arm(p, arm_l, -1, M, MS, MS, p["sleeve"]))
    A(arm(p, arm_r, 1, M, MS, MS, p["sleeve"]))
    # えりぐりと、ひも
    A(f'<path d="M 440 588 Q 500 630 560 588 L 572 616 Q 500 664 428 616 Z" fill="{MS}" {st}/>')
    for x0, x1, y1 in ((478, 470, 722), (522, 530, 708)):
        A(f'<path d="M {x0} 646 Q {x0 - 2} 690 {x1} {y1}" fill="none" stroke="{k}" stroke-width="11" stroke-linecap="round"/>')
        A(f'<path d="M {x0} 646 Q {x0 - 2} 690 {x1} {y1}" fill="none" stroke="{p["sleeve"]}" stroke-width="5" stroke-linecap="round"/>')
    return "".join(s)


def outfit_vest(p, arm_l, arm_r, leg_l, leg_r):
    """B ベスト: 黄色い中わたのベスト、生成りの長そで、紺の長ズボン。"""
    k, st = p["ink"], rei._st(p)
    Y, N, NS, C, CS = p["zero"], p["jacket"], p["jacket_sh"], p["sleeve"], p["sleeve_sh"]
    s = []
    A = s.append
    A(rei._leg(p, 458, leg_l))
    A(rei._leg(p, 542, leg_r))
    A(pants(p, N, NS))
    A(f'<path d="M 472 540 L 472 606 Q 500 620 528 606 L 528 540 Z" fill="{p["skin_sh"]}" {st}/>')
    A(torso(p, Y, YEL_SH, YEL_SH))
    # 中わたのぬい目と、前のファスナー
    for y in (702, 780):
        A(f'<path d="M {344 - (y - 692) * 0.09:.0f} {y} Q 500 {y + 30} {656 + (y - 692) * 0.09:.0f} {y}" fill="none" stroke="{k}" stroke-width="4" stroke-linecap="round" opacity=".5"/>')
    A(f'<path d="M 500 640 L 500 902" fill="none" stroke="{k}" stroke-width="5" stroke-linecap="round"/>')
    A(patch_and_tag(p))
    A(arm(p, arm_l, -1, C, CS, C, N))
    A(arm(p, arm_r, 1, C, CS, C, N))
    # 立ったえり
    A(f'<path d="M 436 582 Q 500 626 564 582 L 574 620 Q 500 668 426 620 Z" fill="{Y}" {st}/>')
    A(f'<path d="M 500 624 L 500 644" fill="none" stroke="{k}" stroke-width="5" stroke-linecap="round"/>')
    return "".join(s)


def outfit_suit(p, arm_l, arm_r, leg_l, leg_r):
    """C つなぎ: 紺のつなぎ。えりとそで口が生成り。"""
    k, st = p["ink"], rei._st(p)
    N, NS, C = p["jacket"], p["jacket_sh"], p["sleeve"]
    s = []
    A = s.append
    A(rei._leg(p, 458, leg_l))
    A(rei._leg(p, 542, leg_r))
    A(pants(p, N, NS))
    A(f'<path d="M 472 540 L 472 606 Q 500 620 528 606 L 528 540 Z" fill="{p["skin_sh"]}" {st}/>')
    A(torso(p, N, NS, NS))
    # 前のファスナーと、ベルトの金具
    A(f'<path d="M 500 650 L 500 866" fill="none" stroke="{k}" stroke-width="5" stroke-linecap="round"/>')
    A(f'<rect x="478" y="872" width="44" height="34" rx="6" fill="{p["zero"]}" stroke="{k}" stroke-width="5"/>')
    A(patch_and_tag(p))
    A(arm(p, arm_l, -1, N, NS, C, p["rib_a"], p["rib_b"]))
    A(arm(p, arm_r, 1, N, NS, C, p["rib_a"], p["rib_b"]))
    # 生成りのえり
    A(f'<path d="M 432 590 L 500 646 L 466 676 L 420 622 Z" fill="{C}" {st}/>')
    A(f'<path d="M 568 590 L 500 646 L 534 676 L 580 622 Z" fill="{C}" {st}/>')
    return "".join(s)


OUTFITS = {"hoodie": outfit_hoodie, "vest": outfit_vest, "suit": outfit_suit}


def front(p=P, uid="", eyes="half", mouth="flat", head=0, arm_l=12, arm_r=12, leg_l=0, leg_r=0, heads=None,
          outfit="hoodie"):
    k = p["ink"]
    kh, kb = rei._prop(heads)
    hg = f'transform="rotate({head} 500 566)"'
    with rei._part(kb):
        body = OUTFITS[outfit](p, arm_l, arm_r, leg_l, leg_r)
    with rei._part(kh):
        st = rei._st(p)
        hair_b = f'<g {hg}>{back_hair(p, uid)}</g>'
        s = []
        A = s.append
        A(f'<g {hg}>')
        A(f'<path d="M 322 340 C 318 430 352 508 432 550 Q 500 586 568 550 C 648 508 682 430 678 340 C 678 215 598 160 500 160 C 402 160 322 215 322 340 Z" fill="{p["skin"]}" {st}/>')
        A(f'<path d="M 326 340 Q 500 404 674 340 L 674 300 L 326 300 Z" fill="{p["skin_sh"]}" opacity=".7"/>')
        A(f'<ellipse cx="378" cy="488" rx="30" ry="16" fill="{p["blush"]}" opacity=".4"/>')
        A(f'<ellipse cx="622" cy="488" rx="30" ry="16" fill="{p["blush"]}" opacity=".4"/>')
        lash = f'<path d="M -61 -12 L -50 -21" stroke="{k}" stroke-width="8" stroke-linecap="round"/>'
        A(rei._eye(412, 434, p, uid, flip=False, state=eyes).replace(lash, ""))
        A(rei._eye(588, 434, p, uid, flip=True, state=eyes).replace(lash, ""))
        A(rei._mouth(mouth, p))
        A(rei._star(358, 518, 16, p["zero"], k, rot=-12))
        A(front_hair(p, uid))
        A(f'<path d="M 384 381 L 432 379" stroke="{k}" stroke-width="10" stroke-linecap="round" opacity=".9"/>')
        A(f'<path d="M 616 381 L 568 379" stroke="{k}" stroke-width="10" stroke-linecap="round" opacity=".9"/>')
        A(rei._flap(p, uid, mirror=True))
        A('</g>')
        face = "".join(s)
    return rei._grp(hair_b, kh, rei.Y_FLAP) + rei._grp(body, kb, rei.Y_SOLE) + rei._grp(face, kh, rei.Y_FLAP)
