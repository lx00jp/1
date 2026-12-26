# アニメ調の午前れいを Kling AI で作る（貼り付け用）

午前れいを、アニメ調の絵で固定するための、最初の 1 回だけの手順です。ここで決めた絵が、これからの MV、Shorts、サムネイルの正本になります。

Kling の画面や機能の名前は変わることがあります。違っていたら、近い機能を使ってください。

## 1. 正面の絵を作る
画像生成で、縦長（3:4 か 2:3）にして、次の文を貼ります。

```text
Original 2D anime character, a 20-year-old adult woman, about 6 heads tall, slim build. Lavender bob haircut with straight blunt bangs just above the eyebrows; the inner layer of her hair is a pastel hologram gradient of mint, pink and pale yellow; one curled lock of hair stands on top of her head. Sleepy half-closed eyes with violet-to-pink gradient irises, and each pupil is a small white ring like the digit zero. One small yellow star sticker on her own left cheek. Oversized navy blue varsity jacket with cream sleeves so long that they completely cover her hands; mint and pink striped ribbing at the collar, cuffs and hem; a round butter-yellow patch with the digit 0 on her own left chest. One paper luggage tag printed with 000 hangs from a red string on the right side of her chest. Mint green pleated skirt, white loose socks, white chunky sneakers with mint soles. Clean thin linework, soft two-tone cel shading, bright pastel pop colors, plain light grey background, even lighting. Full body, front view, standing straight, arms relaxed at her sides with the long sleeves hanging over her hands, calm sleepy face, looking at the camera, entire figure in frame.
```

- 参照画像を入れられるときは、`kling/rei_11_front_plain.png`（シール調の正面）を入れます。色と形が伝わりやすくなります。
- 2〜3 頭身のままになるときは、参照を外して文だけで作ります。
- 除外したいものを書く欄があれば、次を貼ります。

```text
photorealistic, 3D render, chibi, child, long hair, twin tails, ponytail, hair ornaments, visible fingers, gloves, different jacket color, different eye color, round black pupils, hat, glasses, jewelry, headphones, weapon, animal ears, extra characters, captions, watermark, logo, changing outfit, changing hairstyle
```

## 2. 6 点がそろった 1 枚を選ぶ
1. 髪: ラベンダーのボブ、まっすぐな前髪、内側がホログラム色、頭のてっぺんに巻いた毛が 1 本
2. 目: 半分とじた眠そうな目で、ひとみが白い「0」の輪
3. ほお: 本人の左ほおに黄色い星
4. 上着: 紺のスタジャン、生成りの長いそで（手が出ていない）、左胸に黄色い「0」
5. 荷札: 赤いひもの付いた紙の荷札 1 枚（「000」）
6. 足元: ミントのプリーツスカート、白いルーズソックス、白い厚底スニーカー

1 つでも違えば、作り直します。そろった 1 枚が正本です。

## 3. 横、うしろ、顔を作る
正本を参照画像に入れて、1 枚ずつ作ります。

横
```text
Original 2D anime character, a 20-year-old adult woman, about 6 heads tall, slim build. Lavender bob haircut with straight blunt bangs just above the eyebrows; the inner layer of her hair is a pastel hologram gradient of mint, pink and pale yellow; one curled lock of hair stands on top of her head. Sleepy half-closed eyes with violet-to-pink gradient irises, and each pupil is a small white ring like the digit zero. One small yellow star sticker on her own left cheek. Oversized navy blue varsity jacket with cream sleeves so long that they completely cover her hands; mint and pink striped ribbing at the collar, cuffs and hem; a round butter-yellow patch with the digit 0 on her own left chest. One paper luggage tag printed with 000 hangs from a red string on the right side of her chest. Mint green pleated skirt, white loose socks, white chunky sneakers with mint soles. Clean thin linework, soft two-tone cel shading, bright pastel pop colors, plain light grey background, even lighting. Same character as the reference image. Full body, exact left side profile so that the star sticker on her left cheek is visible, standing straight, sleepy neutral face.
```

うしろ
```text
Original 2D anime character, a 20-year-old adult woman, about 6 heads tall, slim build. Lavender bob haircut with straight blunt bangs just above the eyebrows; the inner layer of her hair is a pastel hologram gradient of mint, pink and pale yellow; one curled lock of hair stands on top of her head. Sleepy half-closed eyes with violet-to-pink gradient irises, and each pupil is a small white ring like the digit zero. One small yellow star sticker on her own left cheek. Oversized navy blue varsity jacket with cream sleeves so long that they completely cover her hands; mint and pink striped ribbing at the collar, cuffs and hem; a round butter-yellow patch with the digit 0 on her own left chest. One paper luggage tag printed with 000 hangs from a red string on the right side of her chest. Mint green pleated skirt, white loose socks, white chunky sneakers with mint soles. Clean thin linework, soft two-tone cel shading, bright pastel pop colors, plain light grey background, even lighting. Same character as the reference image. Full body, back view, standing straight. A large butter-yellow digit 0 on the back of the navy jacket. The curled lock on top of her head and the hologram inner hair at the nape are visible.
```

顔
```text
Original 2D anime character, a 20-year-old adult woman, about 6 heads tall, slim build. Lavender bob haircut with straight blunt bangs just above the eyebrows; the inner layer of her hair is a pastel hologram gradient of mint, pink and pale yellow; one curled lock of hair stands on top of her head. Sleepy half-closed eyes with violet-to-pink gradient irises, and each pupil is a small white ring like the digit zero. One small yellow star sticker on her own left cheek. Oversized navy blue varsity jacket with cream sleeves so long that they completely cover her hands; mint and pink striped ribbing at the collar, cuffs and hem; a round butter-yellow patch with the digit 0 on her own left chest. One paper luggage tag printed with 000 hangs from a red string on the right side of her chest. Mint green pleated skirt, white loose socks, white chunky sneakers with mint soles. Clean thin linework, soft two-tone cel shading, bright pastel pop colors, plain light grey background, even lighting. Same character as the reference image. Head and shoulders close-up, front view turned slightly, the white ring pupils, the star sticker on her left cheek and the hologram inner hair clearly visible, faint closed-mouth smile.
```

正面・うしろ・顔を 1 枚にまとめた設定画がほしいときは、次を使います。

```text
Original 2D anime character, a 20-year-old adult woman, about 6 heads tall, slim build. Lavender bob haircut with straight blunt bangs just above the eyebrows; the inner layer of her hair is a pastel hologram gradient of mint, pink and pale yellow; one curled lock of hair stands on top of her head. Sleepy half-closed eyes with violet-to-pink gradient irises, and each pupil is a small white ring like the digit zero. One small yellow star sticker on her own left cheek. Oversized navy blue varsity jacket with cream sleeves so long that they completely cover her hands; mint and pink striped ribbing at the collar, cuffs and hem; a round butter-yellow patch with the digit 0 on her own left chest. One paper luggage tag printed with 000 hangs from a red string on the right side of her chest. Mint green pleated skirt, white loose socks, white chunky sneakers with mint soles. Clean thin linework, soft two-tone cel shading, bright pastel pop colors, plain light grey background, even lighting. Character reference sheet on one image: full-body front view on the left, full-body back view in the middle, large face close-up on the right, the same character in all three, plain off-white background, no captions.
```

## 4. 要素を登録する
要素ライブラリ（Element Library）で新しい要素を作り、名前を `am0_rei_anime` にします。主画像に正面、追加画像に横・うしろ・顔を入れ、説明欄に次を貼ります。

```text
Rei: 2D anime adult woman, lavender bob with blunt bangs and pastel hologram inner hair, one curled lock on top of her head, sleepy half-closed violet-pink eyes with white ring pupils, yellow star sticker on her left cheek, oversized navy varsity jacket with long cream sleeves covering her hands, yellow 0 patch on the chest and a big 0 on the back, paper luggage tag on a red string, mint pleated skirt, white loose socks, white chunky sneakers.
```

## 5. できたら
正面・横・うしろ・顔の 4 枚と、使ったモデルの名前を Claude に渡してください。Claude が 6 点を照合して、この場所（`kling/anime/`）に置きます。

- `rei_a_front.png`、`rei_b_side.png`、`rei_c_back.png`、`rei_d_face.png`
- モデルは、途中で変えません。

## 権利について
- 参照に入れるのは、午前れい自身の絵だけです。ほかの作品の画像や、作品名・作家名は入れません。
- 収益化するチャンネルで使うので、商用利用できるプランかどうかを Kling の現行の規約で確かめてから公開してください。
