# 午前れいを Kling で固定する手順

> 2026-12-27: キャラクターは午前れいで固定し、絵柄はアニメ調を正本にしました（ry の指示）。
> アニメ調の午前れいの作り方は `anime/README.md`、曲ごとの貼り付け表は `<曲の名前>/README.md` にあります。
> この下は、シール調の絵を Kling に覚えさせる、これまでの手順です。

午前れいは、絵を先に描いてあります。Kling には「作らせる」のではなく、この絵を「覚えさせる」使い方をします。

## 1. 要素を登録する
1. Kling の要素ライブラリ（Element Library）で新しい要素を作り、名前を `am0_rei` にします。
2. 主画像に `rei_01_front.png` を入れます。
3. 追加画像に `rei_02_side.png`、`rei_03_back.png`、`rei_04_face.png` を入れます。
4. 説明欄に次を貼ります。

```text
Rei: a small flat sticker character of a sleepy girl with a white die-cut border. Lavender bob hair with blunt bangs, one curled lock on top of her head whose underside is holographic, hologram inner hair color. Half-closed violet-to-pink eyes with a white ring "0" instead of pupils. Small yellow star sticker on her left cheek. Oversized navy varsity jacket with cream sleeves that hide her hands, mint and pink striped ribbing, a yellow "0" patch on the chest and a big "0" on the back. A paper luggage tag "000" on a red string. Mint pleated skirt, white loose socks, white chunky sneakers with mint soles. Flat vector 2D, thick navy outlines.
```

白いふちがうまく再現されないときだけ、ふちなしの予備（`rei_11_front_plain.png`、`rei_12_side_plain.png`、`rei_13_back_plain.png`）で別の要素を作って試します。

## 2. 動画を作る（画像から動画）
動画は必ず「画像から動画」で、`start/` にある開始フレームから作ります。開始フレームは MV の場面と同じ絵なので、つながりが崩れません。要素 `am0_rei` を結び付けます（Bind Subject）。長さは 5 秒です。

| 保存する名前 | 開始フレーム | 使う場所 | 動きのプロンプト |
|---|---|---|---|
| `pre1.mp4` | `start/pre1_wide.png` | 1 回目の「特徴は えっと」 | 下の A |
| `cho1b.mp4` | `start/cho1b_wide.png` | 1 回目のサビ後半 | 下の B |
| `bridge.mp4` | `start/bridge_wide.png` | 「午前0時 シャッターの向こう」 | 下の C |
| `finalb.mp4` | `start/finalb_wide.png` | 最後のサビ後半 | 下の D |
| `cho1a_tall.mp4` | `start/cho1a_tall.png` | Short（縦） | 下の B |

全部そろえる必要はありません。ある分だけ MV に入ります。1 本も無くても MV は完成します。

### 共通（A〜D の末尾に必ず付ける）
```text
Fixed camera. Flat 2D vector animation with thick navy outlines. The white sticker border stays around her. Her hairstyle, outfit, colors and face do not change. No new characters, no text.
```

### A 持ち手からはがれる
```text
The small sticker girl on the umbrella handle slowly peels her upper body away from the handle, yawns once and blinks. The umbrella and the background stay still.
```
### B 夜の街を歩く
```text
The sticker girl walks to the left with small bouncy steps. The curled lock on top of her head bounces. City lights and a train move slowly behind her.
```
### C ふり向く
```text
She stands still seen from behind, then slowly turns around to face the camera and blinks. Pale light stripes drift across the wall.
```
### D こっちを見る
```text
The clear umbrella sways gently as if someone is carrying it while walking. The sticker girl on the handle looks at the camera, blinks and tilts her head.
```

### 除外
```text
photorealistic, 3D render, realistic human, hands, extra characters, extra limbs, changing outfit, changing hairstyle, different eye color, text, watermark, logo, camera shake, fast camera movement, morphing
```

## 3. できた動画の確かめ方
最初、真ん中、最後の 3 コマで、次の 6 点を見ます。1 つでも違えば使いません。

1. ひとみが白い「0」の輪になっている
2. 頭のてっぺんのはがれかけが 1 本ある
3. 髪はラベンダーのボブで、内側がホログラム
4. 紺のスタジャンで、生成りのそでから手が出ていない
5. 胸と背中の「0」、赤いひもの荷札がある
6. 白いふちがある

## 4. MV に入れる
できた MP4 を上の表の名前にして、Claude に渡します。その時間に、シールのような白いふちの窓として入ります。

## 権利について
- 参照に使うのは、この絵だけです。ほかの作品の画像や、作品名・作家名は入れません。
- 収益化するチャンネルで使うので、商用利用できるプランかどうかを Kling の現行の規約で確かめてから公開してください。
