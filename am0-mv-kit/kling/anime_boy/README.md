# アニメ調の午前れい（男の子版）を Kling AI で作る（貼り付け用）

午前れいの男の子版を、アニメ調の絵で固定するための、最初の 1 回だけの手順です。女の子版（`kling/anime/README.md`）と同じ進め方で、文と名前だけが違います。服は 2026-12-27 に ry が決めた「パーカー」です。

Kling の画面や機能の名前は変わることがあります。違っていたら、近い機能を使ってください。

## 1. 正面の絵を作る
画像生成で、縦長（3:4 か 2:3）にして、次の文を貼ります。

```text
Original 2D anime character, a 20-year-old adult man, about 6 heads tall, slim build. Short lavender hair with side-swept bangs and the ends flicking outward near the ears; the inner layer of his hair is a pastel hologram gradient of mint, pink and pale yellow; one curled lock of hair stands on top of his head. Sleepy half-closed eyes with violet-to-pink gradient irises, and each pupil is a small white ring like the digit zero. Slightly thick straight eyebrows. One small yellow star sticker on his own right cheek. Oversized mint green pullover hoodie with the hood down, two cream drawstrings and a front pouch pocket; the sleeves are so long that they completely cover his hands; a round butter-yellow patch with the digit 0 on his own right chest. One paper luggage tag printed with 000 hangs from a red string on the left side of his chest. Navy blue knee-length shorts, white loose socks, white chunky sneakers with mint soles. Clean thin linework, soft two-tone cel shading, bright pastel pop colors, plain light grey background, even lighting. Full body, front view, standing straight, arms relaxed at his sides with the long sleeves hanging over his hands, calm sleepy face, looking at the camera, entire figure in frame.
```

- 参照画像を入れられるときは、`kling/anime_boy/boy_11_front_plain.png`（シール調の正面）を入れます。色と形が伝わりやすくなります。
- 2〜3 頭身のままになるときは、参照を外して文だけで作ります。
- 女の子に見える絵になるときは、文の先頭に `male character, ` を足します。
- 除外したいものを書く欄があれば、次を貼ります。

```text
photorealistic, 3D render, chibi, child, long hair, ponytail, hair ornaments, visible fingers, gloves, skirt, varsity jacket, different hoodie color, different eye color, round black pupils, hat, glasses, jewelry, headphones, weapon, animal ears, extra characters, captions, watermark, logo, changing outfit, changing hairstyle
```

## 2. 6 点がそろった 1 枚を選ぶ
1. 髪: ラベンダーの短い髪、片側へ流した前髪、外にはねた毛先、内側がホログラム色、頭のてっぺんに巻いた毛が 1 本
2. 目: 半分とじた眠そうな目で、ひとみが白い「0」の輪。まゆは少し太い
3. ほお: 本人の右ほおに黄色い星（女の子版と左右が逆）
4. 上着: ミントの大きいパーカー、フードとひも 2 本とおなかのポケット、長いそで（手が出ていない）、右胸に黄色い「0」
5. 荷札: 赤いひもの付いた紙の荷札 1 枚（「000」）。左胸
6. 足元: 紺の半ズボン、白いルーズソックス、白い厚底スニーカー

1 つでも違えば、作り直します。そろった 1 枚が正本です。

## 3. 横、うしろ、顔を作る
正本を参照画像に入れて、1 枚ずつ作ります。

横
```text
Original 2D anime character, a 20-year-old adult man, about 6 heads tall, slim build. Short lavender hair with side-swept bangs and the ends flicking outward near the ears; the inner layer of his hair is a pastel hologram gradient of mint, pink and pale yellow; one curled lock of hair stands on top of his head. Sleepy half-closed eyes with violet-to-pink gradient irises, and each pupil is a small white ring like the digit zero. Slightly thick straight eyebrows. One small yellow star sticker on his own right cheek. Oversized mint green pullover hoodie with the hood down, two cream drawstrings and a front pouch pocket; the sleeves are so long that they completely cover his hands; a round butter-yellow patch with the digit 0 on his own right chest. One paper luggage tag printed with 000 hangs from a red string on the left side of his chest. Navy blue knee-length shorts, white loose socks, white chunky sneakers with mint soles. Clean thin linework, soft two-tone cel shading, bright pastel pop colors, plain light grey background, even lighting. Same character as the reference image. Full body, exact right side profile so that the star sticker on his right cheek is visible, standing straight, sleepy neutral face.
```

うしろ
```text
Original 2D anime character, a 20-year-old adult man, about 6 heads tall, slim build. Short lavender hair with side-swept bangs and the ends flicking outward near the ears; the inner layer of his hair is a pastel hologram gradient of mint, pink and pale yellow; one curled lock of hair stands on top of his head. Sleepy half-closed eyes with violet-to-pink gradient irises, and each pupil is a small white ring like the digit zero. Slightly thick straight eyebrows. One small yellow star sticker on his own right cheek. Oversized mint green pullover hoodie with the hood down, two cream drawstrings and a front pouch pocket; the sleeves are so long that they completely cover his hands; a round butter-yellow patch with the digit 0 on his own right chest. One paper luggage tag printed with 000 hangs from a red string on the left side of his chest. Navy blue knee-length shorts, white loose socks, white chunky sneakers with mint soles. Clean thin linework, soft two-tone cel shading, bright pastel pop colors, plain light grey background, even lighting. Same character as the reference image. Full body, back view, standing straight. The hood hangs down behind his shoulders, and a large butter-yellow digit 0 is printed on the back of the mint hoodie below the hood. The curled lock on top of his head and the hologram inner hair at the nape are visible.
```

顔
```text
Original 2D anime character, a 20-year-old adult man, about 6 heads tall, slim build. Short lavender hair with side-swept bangs and the ends flicking outward near the ears; the inner layer of his hair is a pastel hologram gradient of mint, pink and pale yellow; one curled lock of hair stands on top of his head. Sleepy half-closed eyes with violet-to-pink gradient irises, and each pupil is a small white ring like the digit zero. Slightly thick straight eyebrows. One small yellow star sticker on his own right cheek. Oversized mint green pullover hoodie with the hood down, two cream drawstrings and a front pouch pocket; the sleeves are so long that they completely cover his hands; a round butter-yellow patch with the digit 0 on his own right chest. One paper luggage tag printed with 000 hangs from a red string on the left side of his chest. Navy blue knee-length shorts, white loose socks, white chunky sneakers with mint soles. Clean thin linework, soft two-tone cel shading, bright pastel pop colors, plain light grey background, even lighting. Same character as the reference image. Head and shoulders close-up, front view turned slightly, the white ring pupils, the star sticker on his right cheek and the hologram inner hair clearly visible, faint closed-mouth smile.
```

正面・うしろ・顔を 1 枚にまとめた設定画がほしいときは、次を使います。
```text
Original 2D anime character, a 20-year-old adult man, about 6 heads tall, slim build. Short lavender hair with side-swept bangs and the ends flicking outward near the ears; the inner layer of his hair is a pastel hologram gradient of mint, pink and pale yellow; one curled lock of hair stands on top of his head. Sleepy half-closed eyes with violet-to-pink gradient irises, and each pupil is a small white ring like the digit zero. Slightly thick straight eyebrows. One small yellow star sticker on his own right cheek. Oversized mint green pullover hoodie with the hood down, two cream drawstrings and a front pouch pocket; the sleeves are so long that they completely cover his hands; a round butter-yellow patch with the digit 0 on his own right chest. One paper luggage tag printed with 000 hangs from a red string on the left side of his chest. Navy blue knee-length shorts, white loose socks, white chunky sneakers with mint soles. Clean thin linework, soft two-tone cel shading, bright pastel pop colors, plain light grey background, even lighting. Character reference sheet on one image: full-body front view on the left, full-body back view in the middle, large face close-up on the right, the same character in all three, plain off-white background, no captions.
```

## 4. 要素を登録する
要素ライブラリ（Element Library）で新しい要素を作り、名前を `am0_rei_boy_anime` にします。主画像に正面、追加画像に横・うしろ・顔を入れ、説明欄に次を貼ります。

```text
Rei (boy version): 2D anime adult man, short lavender hair with side-swept bangs, flicked ends and pastel hologram inner hair, one curled lock on top of his head, sleepy half-closed violet-pink eyes with white ring pupils, yellow star sticker on his right cheek, oversized mint hoodie with long sleeves covering his hands, yellow 0 patch on the chest and a big 0 on the back, paper luggage tag on a red string, navy shorts, white loose socks, white chunky sneakers.
```

## 5. できたら
正面・横・うしろ・顔の 4 枚と、使ったモデルの名前を Claude に渡してください。Claude が 6 点を照合して、この場所（`kling/anime_boy/`）に置きます。

- `boy_a_front.png`、`boy_b_side.png`、`boy_c_back.png`、`boy_d_face.png`
- モデルは、女の子版と同じものを使い、途中で変えません。

## まだ決まっていないこと
- 名前。いまは「午前れい（男の子版）」と呼んでいます。
- 背中の大きい「0」は、女の子版に合わせて Claude が足した案です。いらなければ、うしろの文から `and a large butter-yellow digit 0 is printed on the back of the mint hoodie below the hood` を消してください。
- この文は、Kling ではまだ試していません。

## 権利について
- 参照に入れるのは、午前れい自身の絵だけです。ほかの作品の画像や、作品名・作家名は入れません。
- 収益化するチャンネルで使うので、商用利用できるプランかどうかを Kling の現行の規約で確かめてから公開してください。
