# Kling AI で「3秒の動画 (Duet ver.)」のアニメ素材を作る（am0. 専用）

この文は、ブラウザを操作できる Claude の会話に、そのまま貼って使います。ry が手で進めるときも、同じ順番で使えます。

## 目的
am0. の曲「3秒の動画 (Duet ver.)」の MV に入れる、午前れい（女の子版と男の子版）のアニメ調の動画を Kling AI で作る。MV の組み立ては、別の会話（クラウド）の Claude が行う。この作業は、素材を作って ry に渡すところまで。

## 守ること
1. am0. 専用。ほかのプロジェクト（Hour Zero など）の設定や素材は使わない。
2. キャラクターは「午前れい」の女の子版と男の子版だけ。ほかの人物を足さない。デザインを変えない。スキルや前のメモに「未明いと」「am0_ito」とあっても、この作業では使わない（2026-12-27 に ry が午前れいに決めた）。
3. Kling AI の操作は、ry がログイン済みのブラウザで行う。ry が使っている画面は `https://kling.ai/app/creations/grid?project=new&ac=1`（2026-12-27 に ry が送った URL）。名前の似た、ほかのサイトは開かない。ログインしていなければ、ry に頼む。パスワードは聞かない。
4. クレジットを使う前に、これから作る枚数と本数、画面に出ている消費クレジットと残りを ry に伝えて、返事を待つ。段階（下の 1〜4）ごとに行う。
5. 課金、上位プラン、追加クレジットの案内が出たら、登録も購入もせずに閉じて ry に伝える。
6. 公開、共有、投稿の操作はしない。
7. モデルと品質（標準か高品質か、解像度）は最初に ry に選んでもらい、最後まで変えない。
8. 文を入れたあと、欄の中身を読み返して確かめてから生成を押す。
9. できた絵と動画は、下の「6 点」で照合する。1 つでも違えば使わない。同じものの作り直しは 2 回まで。それでもそろわなければ、止めて ry に絵を見せる。
10. 文に、実在の作品名、作家名、人物名を足さない。絵に文字を描かせない。左右を反転しない。
11. ブラウザを操作する道具がこの会話に無い場合は、そのことを ry に伝え、下の文を貼る順番で示して止まる。
12. Kling の画面や機能の名前が下の説明と違うときは、近い機能を使う。決められないときは ry に聞く。この文は、Kling ではまだ試していない。
13. 正本の絵（1-2 と 2-2 で選んだ 1 枚）と、最初のクリップ `b02_full` は、できたら ry に見せて、OK をもらってから先へ進む。キャラクターが変わっていないかは、ry が決める。

## 作るもの
| 段階 | 作るもの | 数 |
|---|---|---|
| 1 | 女の子版の正本（正面、顔）と、要素 `am0_rei_anime` | 絵 2 枚 |
| 2 | 男の子版の正本（正面、顔）と、要素 `am0_rei_boy_anime` | 絵 2 枚 |
| 3 | 1 回目のクリップ 4 本（`b02_full` `g02_full` `g01_face` `b01_face`） | 絵 4 枚 + 動画 4 本（各 5 秒） |
| 4 | 2 回目のクリップ 8 本。ry が「続ける」と言ったときだけ | 絵 8 枚 + 動画 8 本（各 5 秒） |

- やり直しの分は、この数に入っていない。
- 段階 3 の 4 本が MV に入ると、人物はすべて Kling の絵に替わる（同じ人で、仮の絵と Kling の絵を混ぜない作りにしてある）。段階 4 は、動きの種類を増やすためのもの。
- どのクリップも、背景は緑 1 色（`#00FF00`）にする。あとで緑を消して人物だけを切り抜き、歌詞の大きい文字やまんがの背景の上に置くため。2 人を並べる画面も、1 人ずつ作ったクリップを並べて作る（そのほうが絵が崩れにくく、キャラクターが変わりにくい）。

## 参照画像
ry から、次の 2 枚を受け取る（色と形を伝えるための、シール調の正面の絵）。受け取れないときや、画面に入れる所が無いときは、文だけで作る。
- 女の子版: `rei_11_front_plain.png`
- 男の子版: `boy_11_front_plain.png`

## 1. 女の子版の正本と要素

### 1-1. 正面（画像生成。縦長の 3:4 か 2:3。参照画像に `rei_11_front_plain.png`）
```text
Original 2D anime character, a 20-year-old adult woman, about 6 heads tall, slim build. Lavender bob haircut with straight blunt bangs just above the eyebrows; the inner layer of her hair is a pastel hologram gradient of mint, pink and pale yellow; one curled lock of hair stands on top of her head. Sleepy half-closed eyes with violet-to-pink gradient irises, and each pupil is a small white ring like the digit zero. One small yellow star sticker on her own left cheek. Oversized navy blue varsity jacket with cream sleeves so long that they completely cover her hands; mint and pink striped ribbing at the collar, cuffs and hem; a round butter-yellow patch with the digit 0 on her own left chest. One paper luggage tag printed with 000 hangs from a red string on the right side of her chest. Mint green pleated skirt, white loose socks, white chunky sneakers with mint soles. Clean thin linework, soft two-tone cel shading, bright pastel pop colors, plain light grey background, even lighting. Full body, front view, standing straight, arms relaxed at her sides with the long sleeves hanging over her hands, calm sleepy face, looking at the camera, entire figure in frame.
```
除外を書く欄があれば、次を貼る。
```text
photorealistic, 3D render, chibi, child, long hair, twin tails, ponytail, hair ornaments, visible fingers, gloves, different jacket color, different eye color, round black pupils, hat, glasses, jewelry, headphones, weapon, animal ears, extra characters, captions, watermark, logo, changing outfit, changing hairstyle
```
- 2〜3 頭身のままになるときは、参照画像を外して、文だけで作る。

### 1-2. 6 点がそろった 1 枚を選ぶ（これが女の子版の正本）
1. 髪: ラベンダーのボブ、まっすぐな前髪、内側がホログラム色、頭のてっぺんに巻いた毛が 1 本
2. 目: 半分とじた眠そうな目で、ひとみが白い「0」の輪
3. ほお: 本人の左ほおに黄色い星
4. 上着: 紺のスタジャン、生成りの長いそで（手が出ていない）、左胸に黄色い「0」
5. 荷札: 赤いひもの付いた紙の荷札 1 枚（「000」）
6. 足元: ミントのプリーツスカート、白いルーズソックス、白い厚底スニーカー

選んだ 1 枚を ry に見せて、OK をもらってから 1-3 に進む。

### 1-3. 顔（画像生成。正本を参照画像に入れる）
```text
Original 2D anime character, a 20-year-old adult woman, about 6 heads tall, slim build. Lavender bob haircut with straight blunt bangs just above the eyebrows; the inner layer of her hair is a pastel hologram gradient of mint, pink and pale yellow; one curled lock of hair stands on top of her head. Sleepy half-closed eyes with violet-to-pink gradient irises, and each pupil is a small white ring like the digit zero. One small yellow star sticker on her own left cheek. Oversized navy blue varsity jacket with cream sleeves so long that they completely cover her hands; mint and pink striped ribbing at the collar, cuffs and hem; a round butter-yellow patch with the digit 0 on her own left chest. One paper luggage tag printed with 000 hangs from a red string on the right side of her chest. Mint green pleated skirt, white loose socks, white chunky sneakers with mint soles. Clean thin linework, soft two-tone cel shading, bright pastel pop colors, plain light grey background, even lighting. Same character as the reference image. Head and shoulders close-up, front view turned slightly, the white ring pupils, the star sticker on her left cheek and the hologram inner hair clearly visible, faint closed-mouth smile.
```

### 1-4. 要素を登録する
要素ライブラリ（Element Library）で新しい要素を作り、名前を `am0_rei_anime` にする。主画像に正面、追加画像に顔を入れ、説明欄に次を貼る。横とうしろの絵は、あとで足してよい。
```text
Rei: 2D anime adult woman, lavender bob with blunt bangs and pastel hologram inner hair, one curled lock on top of her head, sleepy half-closed violet-pink eyes with white ring pupils, yellow star sticker on her left cheek, oversized navy varsity jacket with long cream sleeves covering her hands, yellow 0 patch on the chest and a big 0 on the back, paper luggage tag on a red string, mint pleated skirt, white loose socks, white chunky sneakers.
```

## 2. 男の子版の正本と要素

### 2-1. 正面（画像生成。縦長の 3:4 か 2:3。参照画像に `boy_11_front_plain.png`）
```text
Original 2D anime character, a 20-year-old adult man, about 6 heads tall, slim build. Short lavender hair with side-swept bangs and the ends flicking outward near the ears; the inner layer of his hair is a pastel hologram gradient of mint, pink and pale yellow; one curled lock of hair stands on top of his head. Sleepy half-closed eyes with violet-to-pink gradient irises, and each pupil is a small white ring like the digit zero. Slightly thick straight eyebrows. One small yellow star sticker on his own right cheek. Oversized mint green pullover hoodie with the hood down, two cream drawstrings and a front pouch pocket; the sleeves are so long that they completely cover his hands; a round butter-yellow patch with the digit 0 on his own right chest. One paper luggage tag printed with 000 hangs from a red string on the left side of his chest. Navy blue knee-length shorts, white loose socks, white chunky sneakers with mint soles. Clean thin linework, soft two-tone cel shading, bright pastel pop colors, plain light grey background, even lighting. Full body, front view, standing straight, arms relaxed at his sides with the long sleeves hanging over his hands, calm sleepy face, looking at the camera, entire figure in frame.
```
除外を書く欄があれば、次を貼る。
```text
photorealistic, 3D render, chibi, child, long hair, ponytail, hair ornaments, visible fingers, gloves, skirt, varsity jacket, different hoodie color, different eye color, round black pupils, hat, glasses, jewelry, headphones, weapon, animal ears, extra characters, captions, watermark, logo, changing outfit, changing hairstyle
```
- 2〜3 頭身のままになるときは、参照画像を外して、文だけで作る。
- 女の子に見える絵になるときは、文の先頭に `male character, ` を足す。

### 2-2. 6 点がそろった 1 枚を選ぶ（これが男の子版の正本）
1. 髪: ラベンダーの短い髪、片側へ流した前髪、外にはねた毛先、内側がホログラム色、頭のてっぺんに巻いた毛が 1 本
2. 目: 半分とじた眠そうな目で、ひとみが白い「0」の輪。まゆは少し太い
3. ほお: 本人の右ほおに黄色い星（女の子版と左右が逆）
4. 上着: ミントの大きいパーカー、フードとひも 2 本とおなかのポケット、長いそで（手が出ていない）、右胸に黄色い「0」
5. 荷札: 赤いひもの付いた紙の荷札 1 枚（「000」）。左胸
6. 足元: 紺の半ズボン、白いルーズソックス、白い厚底スニーカー

選んだ 1 枚を ry に見せて、OK をもらってから 2-3 に進む。

### 2-3. 顔（画像生成。正本を参照画像に入れる）
```text
Original 2D anime character, a 20-year-old adult man, about 6 heads tall, slim build. Short lavender hair with side-swept bangs and the ends flicking outward near the ears; the inner layer of his hair is a pastel hologram gradient of mint, pink and pale yellow; one curled lock of hair stands on top of his head. Sleepy half-closed eyes with violet-to-pink gradient irises, and each pupil is a small white ring like the digit zero. Slightly thick straight eyebrows. One small yellow star sticker on his own right cheek. Oversized mint green pullover hoodie with the hood down, two cream drawstrings and a front pouch pocket; the sleeves are so long that they completely cover his hands; a round butter-yellow patch with the digit 0 on his own right chest. One paper luggage tag printed with 000 hangs from a red string on the left side of his chest. Navy blue knee-length shorts, white loose socks, white chunky sneakers with mint soles. Clean thin linework, soft two-tone cel shading, bright pastel pop colors, plain light grey background, even lighting. Same character as the reference image. Head and shoulders close-up, front view turned slightly, the white ring pupils, the star sticker on his right cheek and the hologram inner hair clearly visible, faint closed-mouth smile.
```

### 2-4. 要素を登録する
名前を `am0_rei_boy_anime` にする。主画像に正面、追加画像に顔を入れ、説明欄に次を貼る。
```text
Rei (boy version): 2D anime adult man, short lavender hair with side-swept bangs, flicked ends and pastel hologram inner hair, one curled lock on top of his head, sleepy half-closed violet-pink eyes with white ring pupils, yellow star sticker on his right cheek, oversized mint hoodie with long sleeves covering his hands, yellow 0 patch on the chest and a big 0 on the back, paper luggage tag on a red string, navy shorts, white loose socks, white chunky sneakers.
```

## 3. 1 回目のクリップ（4 本）

進め方（どのクリップも同じ）
1. 画像生成で、16:9 にして、要素を選び、「開始フレーム」の文を貼って作る。文の先頭の `@am0_rei_anime`（男の子版は `@am0_rei_boy_anime`）は、要素を選ぶ印。画面で同じ名前の要素を選ぶ。
2. できた絵を照合する。6 点（その構図で見える所）がそろっていること。背景が緑 1 色で、影や床の線が無いこと。そろわなければ作り直す。
3. 「画像から動画」で、その絵を開始フレームに入れ、要素を結び付け、5 秒にして、「動き」の文を貼って作る。
4. 動画の最初、まん中、最後の 3 か所を見て、6 点と、緑の背景が保たれていることを確かめる。
5. 透かし（ロゴ）なしで保存できるときは、なしで保存する。名前を「保存する名前」に変える。透かしを消せないときは、そのことを報告に書く。

除外を書く欄があれば、どのクリップにも次を貼る。
```text
photorealistic, 3D render, chibi, child, extra characters, extra limbs, visible fingers, changing outfit, changing hairstyle, different eye color, captions, subtitles, watermark, logo, camera shake, fast camera movement, morphing, flicker, background scenery, gradient background, cast shadow on the background, green tint on skin or hair
```

うまくいかないとき
- 緑の背景が途中で変わる: 「動き」の文の先頭に `Keep the plain green screen background.` を足す。
- 男の子版のパーカー（ミント色）が緑と見分けにくい: 背景をマゼンタ 1 色にして作り直す（文の `chroma key green color (#00FF00)` を `magenta color (#FF00FF)` に、`green` を `magenta` に変える）。

最初に `b02_full` を作る（ミント色のパーカーが緑にいちばん近いので、これで背景の色を決める）。できたら ry に見せて、OK をもらってから残りの 3 本に進む。

#### `b02_full`（男の子版、全身、左右にゆれる）
開始フレーム（画像生成。16:9。要素 `am0_rei_boy_anime` を選ぶ）
```text
@am0_rei_boy_anime Full body shot, facing the camera, standing in the center, the entire figure inside the frame with space above the head and below the shoes. Relaxed sleepy face with a small closed-mouth smile. Background: one solid flat chroma key green color (#00FF00) filling the whole frame, with no gradient, no floor line, no shadow and no objects. Flat even lighting, with no green light or green reflection on the character. 2D anime illustration, clean thin linework, soft two-tone cel shading. His hairstyle, outfit and colors are exactly as the element, and his hands are hidden inside the long mint sleeves. No captions, no logo, no extra characters.
```
動き（画像から動画。5 秒。上の開始フレームを入れ、要素 `am0_rei_boy_anime` を結び付ける）
```text
He sways gently from side to side in a slow steady rhythm, shifting his weight from one foot to the other, and the long sleeves swing a little. His feet stay on the same spot and the whole figure stays inside the frame. The background stays the same solid flat green for the whole clip. Fixed camera. 2D anime animation, clean linework, flat cel shading. His hairstyle, outfit, colors and face do not change. His hands stay inside the long sleeves. No new characters, no captions, no camera shake.
```
保存する名前: `b02_full.mp4`

#### `g02_full`（女の子版、全身、左右にゆれる）
開始フレーム（画像生成。16:9。要素 `am0_rei_anime` を選ぶ）
```text
@am0_rei_anime Full body shot, facing the camera, standing in the center, the entire figure inside the frame with space above the head and below the shoes. Relaxed sleepy face with a small closed-mouth smile. Background: one solid flat chroma key green color (#00FF00) filling the whole frame, with no gradient, no floor line, no shadow and no objects. Flat even lighting, with no green light or green reflection on the character. 2D anime illustration, clean thin linework, soft two-tone cel shading. Her hairstyle, outfit and colors are exactly as the element, and her hands are hidden inside the long cream sleeves. No captions, no logo, no extra characters.
```
動き（画像から動画。5 秒。上の開始フレームを入れ、要素 `am0_rei_anime` を結び付ける）
```text
She sways gently from side to side in a slow steady rhythm, shifting her weight from one foot to the other, and the long sleeves swing a little. Her feet stay on the same spot and the whole figure stays inside the frame. The background stays the same solid flat green for the whole clip. Fixed camera. 2D anime animation, clean linework, flat cel shading. Her hairstyle, outfit, colors and face do not change. Her hands stay inside the long sleeves. No new characters, no captions, no camera shake.
```
保存する名前: `g02_full.mp4`

#### `g01_face`（女の子版、上半身、歌う）
開始フレーム（画像生成。16:9。要素 `am0_rei_anime` を選ぶ）
```text
@am0_rei_anime Upper body shot from the chest up, facing the camera, in the center of the frame, with a little space above the curled lock of hair. Calm sleepy face, mouth slightly open as if singing softly. Background: one solid flat chroma key green color (#00FF00) filling the whole frame, with no gradient, no floor line, no shadow and no objects. Flat even lighting, with no green light or green reflection on the character. 2D anime illustration, clean thin linework, soft two-tone cel shading. Her hairstyle, outfit and colors are exactly as the element, and her hands are hidden inside the long cream sleeves. No captions, no logo, no extra characters.
```
動き（画像から動画。5 秒。上の開始フレームを入れ、要素 `am0_rei_anime` を結び付ける）
```text
She sings softly: her mouth opens and closes gently, she blinks once, and her head sways a little to the left and right. The background stays the same solid flat green for the whole clip. Fixed camera. 2D anime animation, clean linework, flat cel shading. Her hairstyle, outfit, colors and face do not change. Her hands stay inside the long sleeves. No new characters, no captions, no camera shake.
```
保存する名前: `g01_face.mp4`

#### `b01_face`（男の子版、上半身、歌う）
開始フレーム（画像生成。16:9。要素 `am0_rei_boy_anime` を選ぶ）
```text
@am0_rei_boy_anime Upper body shot from the chest up, facing the camera, in the center of the frame, with a little space above the curled lock of hair. Calm sleepy face, mouth slightly open as if singing softly. Background: one solid flat chroma key green color (#00FF00) filling the whole frame, with no gradient, no floor line, no shadow and no objects. Flat even lighting, with no green light or green reflection on the character. 2D anime illustration, clean thin linework, soft two-tone cel shading. His hairstyle, outfit and colors are exactly as the element, and his hands are hidden inside the long mint sleeves. No captions, no logo, no extra characters.
```
動き（画像から動画。5 秒。上の開始フレームを入れ、要素 `am0_rei_boy_anime` を結び付ける）
```text
He sings softly: his mouth opens and closes gently, he blinks once, and his head sways a little to the left and right. The background stays the same solid flat green for the whole clip. Fixed camera. 2D anime animation, clean linework, flat cel shading. His hairstyle, outfit, colors and face do not change. His hands stay inside the long sleeves. No new characters, no captions, no camera shake.
```
保存する名前: `b01_face.mp4`

## 4. 2 回目のクリップ（8 本。ry が「続ける」と言ったときだけ）

1 回目の 4 本を ry に渡して、MV に入れた結果を ry が見てから進める。進め方は 3 と同じ。

#### `g03_look`（女の子版、上半身、こちらを見る）
開始フレーム（画像生成。16:9。要素 `am0_rei_anime` を選ぶ）
```text
@am0_rei_anime Upper body shot from the chest up, in the center of the frame. Her body is turned slightly toward the left side of the frame, so that her left cheek with the star sticker faces the camera, and she is looking away from the camera with sleepy eyes. Background: one solid flat chroma key green color (#00FF00) filling the whole frame, with no gradient, no floor line, no shadow and no objects. Flat even lighting, with no green light or green reflection on the character. 2D anime illustration, clean thin linework, soft two-tone cel shading. Her hairstyle, outfit and colors are exactly as the element, and her hands are hidden inside the long cream sleeves. No captions, no logo, no extra characters.
```
動き（画像から動画。5 秒。上の開始フレームを入れ、要素 `am0_rei_anime` を結び付ける）
```text
She slowly turns her head to face the camera, blinks, and gives a small closed-mouth smile. The background stays the same solid flat green for the whole clip. Fixed camera. 2D anime animation, clean linework, flat cel shading. Her hairstyle, outfit, colors and face do not change. Her hands stay inside the long sleeves. No new characters, no captions, no camera shake.
```
保存する名前: `g03_look.mp4`

#### `g04_phone`（女の子版、上半身、スマホから顔を上げる）
開始フレーム（画像生成。16:9。要素 `am0_rei_anime` を選ぶ）
```text
@am0_rei_anime Upper body shot from the chest up, facing the camera, in the center of the frame. She holds a plain dark smartphone in both hands, the hands covered by the long cream sleeves, and looks down at its screen with sleepy eyes. The back of the phone faces the camera and has no logo and no text. Background: one solid flat chroma key green color (#00FF00) filling the whole frame, with no gradient, no floor line, no shadow and no objects. Flat even lighting, with no green light or green reflection on the character. 2D anime illustration, clean thin linework, soft two-tone cel shading. Her hairstyle, outfit and colors are exactly as the element, and her hands are hidden inside the long cream sleeves. No captions, no logo, no extra characters.
```
動き（画像から動画。5 秒。上の開始フレームを入れ、要素 `am0_rei_anime` を結び付ける）
```text
She keeps looking at the phone for a moment, then slowly raises her eyes to the camera and smiles a little. The phone stays in her sleeve-covered hands. The background stays the same solid flat green for the whole clip. Fixed camera. 2D anime animation, clean linework, flat cel shading. Her hairstyle, outfit, colors and face do not change. Her hands stay inside the long sleeves. No new characters, no captions, no camera shake.
```
保存する名前: `g04_phone.mp4`

#### `b03_look`（男の子版、上半身、こちらを見る）
開始フレーム（画像生成。16:9。要素 `am0_rei_boy_anime` を選ぶ）
```text
@am0_rei_boy_anime Upper body shot from the chest up, in the center of the frame. His body is turned slightly toward the right side of the frame, so that his right cheek with the star sticker faces the camera, and he is looking away from the camera with sleepy eyes. Background: one solid flat chroma key green color (#00FF00) filling the whole frame, with no gradient, no floor line, no shadow and no objects. Flat even lighting, with no green light or green reflection on the character. 2D anime illustration, clean thin linework, soft two-tone cel shading. His hairstyle, outfit and colors are exactly as the element, and his hands are hidden inside the long mint sleeves. No captions, no logo, no extra characters.
```
動き（画像から動画。5 秒。上の開始フレームを入れ、要素 `am0_rei_boy_anime` を結び付ける）
```text
He slowly turns his head to face the camera, blinks, and gives a small closed-mouth smile. The background stays the same solid flat green for the whole clip. Fixed camera. 2D anime animation, clean linework, flat cel shading. His hairstyle, outfit, colors and face do not change. His hands stay inside the long sleeves. No new characters, no captions, no camera shake.
```
保存する名前: `b03_look.mp4`

#### `b04_phone`（男の子版、上半身、スマホから顔を上げる）
開始フレーム（画像生成。16:9。要素 `am0_rei_boy_anime` を選ぶ）
```text
@am0_rei_boy_anime Upper body shot from the chest up, facing the camera, in the center of the frame. He holds a plain dark smartphone in both hands, the hands covered by the long mint sleeves, and looks down at its screen with sleepy eyes. The back of the phone faces the camera and has no logo and no text. Background: one solid flat chroma key green color (#00FF00) filling the whole frame, with no gradient, no floor line, no shadow and no objects. Flat even lighting, with no green light or green reflection on the character. 2D anime illustration, clean thin linework, soft two-tone cel shading. His hairstyle, outfit and colors are exactly as the element, and his hands are hidden inside the long mint sleeves. No captions, no logo, no extra characters.
```
動き（画像から動画。5 秒。上の開始フレームを入れ、要素 `am0_rei_boy_anime` を結び付ける）
```text
He keeps looking at the phone for a moment, then slowly raises his eyes to the camera and smiles a little. The phone stays in his sleeve-covered hands. The background stays the same solid flat green for the whole clip. Fixed camera. 2D anime animation, clean linework, flat cel shading. His hairstyle, outfit, colors and face do not change. His hands stay inside the long sleeves. No new characters, no captions, no camera shake.
```
保存する名前: `b04_phone.mp4`

#### `g05_laugh`（女の子版、上半身、風の中で笑う）
開始フレーム（画像生成。16:9。要素 `am0_rei_anime` を選ぶ）
```text
@am0_rei_anime Upper body shot from the chest up, facing the camera, in the center of the frame, with a little space above the curled lock of hair. She is smiling with her mouth closed, and her hair is lifted slightly to one side by a light wind. Background: one solid flat chroma key green color (#00FF00) filling the whole frame, with no gradient, no floor line, no shadow and no objects. Flat even lighting, with no green light or green reflection on the character. 2D anime illustration, clean thin linework, soft two-tone cel shading. Her hairstyle, outfit and colors are exactly as the element, and her hands are hidden inside the long cream sleeves. No captions, no logo, no extra characters.
```
動き（画像から動画。5 秒。上の開始フレームを入れ、要素 `am0_rei_anime` を結び付ける）
```text
A light wind moves her hair and sleeves. She laughs for about three seconds with her eyes closed and her mouth open, then looks at the camera and says a short word. The background stays the same solid flat green for the whole clip. Fixed camera. 2D anime animation, clean linework, flat cel shading. Her hairstyle, outfit, colors and face do not change. Her hands stay inside the long sleeves. No new characters, no captions, no camera shake.
```
保存する名前: `g05_laugh.mp4`

#### `g06_cover`（女の子版、上半身、レンズをふさぐ）
開始フレーム（画像生成。16:9。要素 `am0_rei_anime` を選ぶ）
```text
@am0_rei_anime Upper body shot from the chest up, facing the camera, in the center of the frame. She leans slightly toward the camera with a curious sleepy face and her mouth a little open, as if asking a question. Her right arm is beginning to rise, with the hand hidden inside the long cream sleeve. Background: one solid flat chroma key green color (#00FF00) filling the whole frame, with no gradient, no floor line, no shadow and no objects. Flat even lighting, with no green light or green reflection on the character. 2D anime illustration, clean thin linework, soft two-tone cel shading. Her hairstyle, outfit and colors are exactly as the element, and her hands are hidden inside the long cream sleeves. No captions, no logo, no extra characters.
```
動き（画像から動画。5 秒。上の開始フレームを入れ、要素 `am0_rei_anime` を結び付ける）
```text
She comes closer to the camera, says a short question, then reaches her right arm forward and covers the camera lens with her sleeve-covered right hand, so that the cream sleeve fills most of the frame at the end. The background stays the same solid flat green for the whole clip. Fixed camera. 2D anime animation, clean linework, flat cel shading. Her hairstyle, outfit, colors and face do not change. Her hands stay inside the long sleeves. No new characters, no captions, no camera shake.
```
保存する名前: `g06_cover.mp4`

#### `g07_earphone`（女の子版、上半身、目をとじて聴く）
開始フレーム（画像生成。16:9。要素 `am0_rei_anime` を選ぶ）
```text
@am0_rei_anime Upper body shot from the chest up, facing the camera, in the center of the frame. She wears one small white wireless earphone in her right ear only, and holds her sleeve-covered right hand lightly against that ear. Sleepy eyes looking slightly down. Background: one solid flat chroma key green color (#00FF00) filling the whole frame, with no gradient, no floor line, no shadow and no objects. Flat even lighting, with no green light or green reflection on the character. 2D anime illustration, clean thin linework, soft two-tone cel shading. Her hairstyle, outfit and colors are exactly as the element, and her hands are hidden inside the long cream sleeves. No captions, no logo, no extra characters.
```
動き（画像から動画。5 秒。上の開始フレームを入れ、要素 `am0_rei_anime` を結び付ける）
```text
She slowly closes her eyes and tilts her head a little, listening. After a moment she opens her eyes and looks up, as if she has noticed something. The earphone stays in her right ear. The background stays the same solid flat green for the whole clip. Fixed camera. 2D anime animation, clean linework, flat cel shading. Her hairstyle, outfit, colors and face do not change. Her hands stay inside the long sleeves. No new characters, no captions, no camera shake.
```
保存する名前: `g07_earphone.mp4`

#### `b05_film`（男の子版、上半身、スマホで撮る）
開始フレーム（画像生成。16:9。要素 `am0_rei_boy_anime` を選ぶ）
```text
@am0_rei_boy_anime Upper body shot from the chest up, facing the camera, in the center of the frame. He holds a plain dark smartphone sideways in both hands, the hands covered by the long mint sleeves, at chest height, with the back of the phone toward the camera. The phone has no logo and no text. Calm sleepy face with a small smile. Background: one solid flat chroma key green color (#00FF00) filling the whole frame, with no gradient, no floor line, no shadow and no objects. Flat even lighting, with no green light or green reflection on the character. 2D anime illustration, clean thin linework, soft two-tone cel shading. His hairstyle, outfit and colors are exactly as the element, and his hands are hidden inside the long mint sleeves. No captions, no logo, no extra characters.
```
動き（画像から動画。5 秒。上の開始フレームを入れ、要素 `am0_rei_boy_anime` を結び付ける）
```text
He raises the phone to the level of his chin and points it at the camera as if filming, looks over the top of the phone at the camera, and smiles. The phone stays in his sleeve-covered hands and never covers his eyes. The background stays the same solid flat green for the whole clip. Fixed camera. 2D anime animation, clean linework, flat cel shading. His hairstyle, outfit, colors and face do not change. His hands stay inside the long sleeves. No new characters, no captions, no camera shake.
```
保存する名前: `b05_film.mp4`

## 5. 終わったら ry に伝えること
- できたファイルの場所と名前（動画、正本の絵 4 枚、開始フレームの絵）
- 使ったモデルの名前
- 使ったクレジットと、残り
- 作り直した回数と、照合でそろわなかった点
- 透かしが入っているかどうか
- 動画と正本の絵を、MV を組み立てている会話（クラウド）に渡してほしいこと。そこで Claude が緑を消して、MV に入れる
