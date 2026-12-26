# Kling AI 用の素材セット: 3秒の動画（Duet ver.）

- 作った日: 2026-12-27 / 曲の長さ: 3 分 21 秒（201.2 秒、テンポは 1 分に約 90 拍）
- 要素: `am0_rei_anime`（女の子版）、`am0_rei_boy_anime`（男の子版） / モデル: ry が選ぶ。2 人で同じものを使い、途中で変えない
- 背景: どのクリップも、抜き用の緑 `#00FF00` の 1 色
- 本数: 横（16:9）8 本、各 5 秒。まず ★ の 4 本。歌詞に合わせた動きの 4 本（2 回目）は、そのあとで足す
- 歌詞: ry から受け取り済み（2026-12-27）。`song/lyrics_sanbyou_duet.txt`。この曲の MV には、この歌詞だけを使う

## Kling を動かす人に渡す指示書
同じフォルダーの `TASK.md` は、ブラウザを操作できる Claude の会話にそのまま貼る指示書です（ry が手で進めるときも、同じ順番で使えます）。守ること、作る数、貼る文を、正本 → 要素 → クリップの順に 1 つにまとめてあります。正本は正面と顔の 2 枚ずつ、クリップは ★ の 4 本を 1 回目にしています。文は、この README と `kling/anime/README.md`、`kling/anime_boy/README.md` と同じです。

★ の 4 本（1 人につき顔と全身）が入ると、MV の人物はすべて Kling の絵に替わります。Kling の動画が 1 本でもある人は、その動画だけを使う作りにしてあるためです。残りのクリップは、動きの種類を増やします。

### 渡し方（2026-12-27 に分かったこと）
Kling を操作できるのは、ry のパソコンで動く会話だけです（Claude デスクトップアプリの Code で実行場所を Local にした会話、Cowork、チャット、Chrome の拡張機能）。クラウドで動く会話からは、Kling のサイトに届きません。

- カードで始めるとき: カードの Options で実行場所を Local に変えてから始めます。そのまま始めると、クラウドで始まります。
- 文を貼って始めるとき: ブラウザを操作できる会話に、次の 4 行を貼ります（このリポジトリが公開のあいだは、指示書と参照の絵をログインなしで読めます）。

```text
次の指示書のとおりに、ブラウザで Kling を操作して、am0. の MV「3秒の動画」のアニメ素材を作ってください。
指示書: https://raw.githubusercontent.com/lx00jp/1/refs/heads/claude/jolly-lovelace-gssxaq/am0-mv-kit/kling/sanbyou_no_douga_duet/TASK.md
Kling の画面: https://kling.ai/app/creations/grid?project=new&ac=1
ブラウザを操作する道具がこの会話に無い場合は、何も作らずに、そのことだけを伝えて止まってください。
```

## 背景を緑にする理由
背景が緑 1 色だと、Claude があとで緑を消して、人物だけを切り抜けます。切り抜けると、次のことができます。

- 人物のうしろに、大きい歌詞の文字や網点を置く
- 女の子と男の子を、1 つの画面に並べる（2 人を 1 回で同時に作らせるより、絵が崩れにくい）
- 同じ人物を並べる分身、コマ割り、白いふち取り

緑は、2 人の髪・肌・目の色と離れているので選びました。男の子版のパーカーと女の子版のスカートはミント色で、緑に少し近いので、ミント色が残るように切り抜きの設定を合わせてあります。

## 進め方
1. 女の子版の正本と要素を作る（`kling/anime/README.md`）。
2. 男の子版の正本と要素を作る（`kling/anime_boy/README.md`）。
3. 下の `b02_full`（男の子版の全身）を 1 本だけ作って、Claude に渡す。ミント色のパーカーが緑にいちばん近いので、これがきれいに抜ければ、ほかも抜けます。
4. 問題がなければ、残りの ★ を作る。★ の無いものと 2 回目の 4 本は、そのあとで足す。
5. できたクリップ、正本の画像、使ったモデルの名前を Claude に渡す。

## クリップの表
| 名前 | だれ | 構図 | 動き | 先に作る |
|---|---|---|---|---|
| `g01_face` | 女の子版 | 上半身 | 歌う | ★ |
| `g02_full` | 女の子版 | 全身 | 左右にゆれる | ★ |
| `g03_look` | 女の子版 | 上半身 | こちらを見る |  |
| `g04_phone` | 女の子版 | 上半身 | スマホから顔を上げる |  |
| `b01_face` | 男の子版 | 上半身 | 歌う | ★ |
| `b02_full` | 男の子版 | 全身 | 左右にゆれる | ★ |
| `b03_look` | 男の子版 | 上半身 | こちらを見る |  |
| `b04_phone` | 男の子版 | 上半身 | スマホから顔を上げる |  |

- 5 秒のクリップを 0.3〜1.5 秒ずつに切って、曲の全体でくり返し使います。
- 使う場所は、歌詞のパート分けの印で決めています。

| 曲の場所 | 時刻（目安） | 画面に出る人 |
|---|---|---|
| サビ（2 人のハーモニー）3 回、間奏、ギターソロ、ブリッジ、最後 | 0:12〜0:33、1:10〜1:31、1:31〜1:52、2:24〜2:57 など | 2 人 |
| 1 番（Verse 1 と Pre-Chorus: Male） | 0:38〜1:08 | 男の子版 |
| 2 番（Verse 2 と Pre-Chorus: Female） | 1:52〜2:22 | 女の子版 |
| 最後のせりふ「ねえ、撮ってるの？」（Outro: Female） | 3:05〜3:07 | 女の子版 |

- スマホのクリップ（`g04_phone`、`b04_phone`）は、歌詞の「深夜二時の 画面が ひかる」「なんども 見たのに 気づかなかった」に合います。
- 最後のせりふ「ねえ、撮ってるの？」には、`g03_look`（女の子版がこちらを見る）を使います（`song/chunks_sanbyou_duet.json` の `slot`）。

## g01_face（女の子版、上半身、歌う）

開始フレーム（画像生成。16:9。要素 `am0_rei_anime` を指定）
```text
@am0_rei_anime Upper body shot from the chest up, facing the camera, in the center of the frame, with a little space above the curled lock of hair. Calm sleepy face, mouth slightly open as if singing softly. Background: one solid flat chroma key green color (#00FF00) filling the whole frame, with no gradient, no floor line, no shadow and no objects. Flat even lighting, with no green light or green reflection on the character. 2D anime illustration, clean thin linework, soft two-tone cel shading. Her hairstyle, outfit and colors are exactly as the element, and her hands are hidden inside the long cream sleeves. No captions, no logo, no extra characters.
```
動き（画像から動画。5 秒。開始フレームを入れ、要素を結び付ける）
```text
She sings softly: her mouth opens and closes gently, she blinks once, and her head sways a little to the left and right. The background stays the same solid flat green for the whole clip. Fixed camera. 2D anime animation, clean linework, flat cel shading. Her hairstyle, outfit, colors and face do not change. Her hands stay inside the long sleeves. No new characters, no captions, no camera shake.
```
保存する名前: `g01_face.mp4`

## g02_full（女の子版、全身、左右にゆれる）

開始フレーム（画像生成。16:9。要素 `am0_rei_anime` を指定）
```text
@am0_rei_anime Full body shot, facing the camera, standing in the center, the entire figure inside the frame with space above the head and below the shoes. Relaxed sleepy face with a small closed-mouth smile. Background: one solid flat chroma key green color (#00FF00) filling the whole frame, with no gradient, no floor line, no shadow and no objects. Flat even lighting, with no green light or green reflection on the character. 2D anime illustration, clean thin linework, soft two-tone cel shading. Her hairstyle, outfit and colors are exactly as the element, and her hands are hidden inside the long cream sleeves. No captions, no logo, no extra characters.
```
動き（画像から動画。5 秒。開始フレームを入れ、要素を結び付ける）
```text
She sways gently from side to side in a slow steady rhythm, shifting her weight from one foot to the other, and the long sleeves swing a little. Her feet stay on the same spot and the whole figure stays inside the frame. The background stays the same solid flat green for the whole clip. Fixed camera. 2D anime animation, clean linework, flat cel shading. Her hairstyle, outfit, colors and face do not change. Her hands stay inside the long sleeves. No new characters, no captions, no camera shake.
```
保存する名前: `g02_full.mp4`

## g03_look（女の子版、上半身、こちらを見る）

開始フレーム（画像生成。16:9。要素 `am0_rei_anime` を指定）
```text
@am0_rei_anime Upper body shot from the chest up, in the center of the frame. Her body is turned slightly toward the left side of the frame, so that her left cheek with the star sticker faces the camera, and she is looking away from the camera with sleepy eyes. Background: one solid flat chroma key green color (#00FF00) filling the whole frame, with no gradient, no floor line, no shadow and no objects. Flat even lighting, with no green light or green reflection on the character. 2D anime illustration, clean thin linework, soft two-tone cel shading. Her hairstyle, outfit and colors are exactly as the element, and her hands are hidden inside the long cream sleeves. No captions, no logo, no extra characters.
```
動き（画像から動画。5 秒。開始フレームを入れ、要素を結び付ける）
```text
She slowly turns her head to face the camera, blinks, and gives a small closed-mouth smile. The background stays the same solid flat green for the whole clip. Fixed camera. 2D anime animation, clean linework, flat cel shading. Her hairstyle, outfit, colors and face do not change. Her hands stay inside the long sleeves. No new characters, no captions, no camera shake.
```
保存する名前: `g03_look.mp4`

## g04_phone（女の子版、上半身、スマホから顔を上げる）

歌詞の「なんども 見たのに 気づかなかった」（2 番、女の子版のパート）に合わせます。

開始フレーム（画像生成。16:9。要素 `am0_rei_anime` を指定）
```text
@am0_rei_anime Upper body shot from the chest up, facing the camera, in the center of the frame. She holds a plain dark smartphone in both hands, the hands covered by the long cream sleeves, and looks down at its screen with sleepy eyes. The back of the phone faces the camera and has no logo and no text. Background: one solid flat chroma key green color (#00FF00) filling the whole frame, with no gradient, no floor line, no shadow and no objects. Flat even lighting, with no green light or green reflection on the character. 2D anime illustration, clean thin linework, soft two-tone cel shading. Her hairstyle, outfit and colors are exactly as the element, and her hands are hidden inside the long cream sleeves. No captions, no logo, no extra characters.
```
動き（画像から動画。5 秒。開始フレームを入れ、要素を結び付ける）
```text
She keeps looking at the phone for a moment, then slowly raises her eyes to the camera and smiles a little. The phone stays in her sleeve-covered hands. The background stays the same solid flat green for the whole clip. Fixed camera. 2D anime animation, clean linework, flat cel shading. Her hairstyle, outfit, colors and face do not change. Her hands stay inside the long sleeves. No new characters, no captions, no camera shake.
```
保存する名前: `g04_phone.mp4`

## b01_face（男の子版、上半身、歌う）

開始フレーム（画像生成。16:9。要素 `am0_rei_boy_anime` を指定）
```text
@am0_rei_boy_anime Upper body shot from the chest up, facing the camera, in the center of the frame, with a little space above the curled lock of hair. Calm sleepy face, mouth slightly open as if singing softly. Background: one solid flat chroma key green color (#00FF00) filling the whole frame, with no gradient, no floor line, no shadow and no objects. Flat even lighting, with no green light or green reflection on the character. 2D anime illustration, clean thin linework, soft two-tone cel shading. His hairstyle, outfit and colors are exactly as the element, and his hands are hidden inside the long mint sleeves. No captions, no logo, no extra characters.
```
動き（画像から動画。5 秒。開始フレームを入れ、要素を結び付ける）
```text
He sings softly: his mouth opens and closes gently, he blinks once, and his head sways a little to the left and right. The background stays the same solid flat green for the whole clip. Fixed camera. 2D anime animation, clean linework, flat cel shading. His hairstyle, outfit, colors and face do not change. His hands stay inside the long sleeves. No new characters, no captions, no camera shake.
```
保存する名前: `b01_face.mp4`

## b02_full（男の子版、全身、左右にゆれる）

開始フレーム（画像生成。16:9。要素 `am0_rei_boy_anime` を指定）
```text
@am0_rei_boy_anime Full body shot, facing the camera, standing in the center, the entire figure inside the frame with space above the head and below the shoes. Relaxed sleepy face with a small closed-mouth smile. Background: one solid flat chroma key green color (#00FF00) filling the whole frame, with no gradient, no floor line, no shadow and no objects. Flat even lighting, with no green light or green reflection on the character. 2D anime illustration, clean thin linework, soft two-tone cel shading. His hairstyle, outfit and colors are exactly as the element, and his hands are hidden inside the long mint sleeves. No captions, no logo, no extra characters.
```
動き（画像から動画。5 秒。開始フレームを入れ、要素を結び付ける）
```text
He sways gently from side to side in a slow steady rhythm, shifting his weight from one foot to the other, and the long sleeves swing a little. His feet stay on the same spot and the whole figure stays inside the frame. The background stays the same solid flat green for the whole clip. Fixed camera. 2D anime animation, clean linework, flat cel shading. His hairstyle, outfit, colors and face do not change. His hands stay inside the long sleeves. No new characters, no captions, no camera shake.
```
保存する名前: `b02_full.mp4`

## b03_look（男の子版、上半身、こちらを見る）

開始フレーム（画像生成。16:9。要素 `am0_rei_boy_anime` を指定）
```text
@am0_rei_boy_anime Upper body shot from the chest up, in the center of the frame. His body is turned slightly toward the right side of the frame, so that his right cheek with the star sticker faces the camera, and he is looking away from the camera with sleepy eyes. Background: one solid flat chroma key green color (#00FF00) filling the whole frame, with no gradient, no floor line, no shadow and no objects. Flat even lighting, with no green light or green reflection on the character. 2D anime illustration, clean thin linework, soft two-tone cel shading. His hairstyle, outfit and colors are exactly as the element, and his hands are hidden inside the long mint sleeves. No captions, no logo, no extra characters.
```
動き（画像から動画。5 秒。開始フレームを入れ、要素を結び付ける）
```text
He slowly turns his head to face the camera, blinks, and gives a small closed-mouth smile. The background stays the same solid flat green for the whole clip. Fixed camera. 2D anime animation, clean linework, flat cel shading. His hairstyle, outfit, colors and face do not change. His hands stay inside the long sleeves. No new characters, no captions, no camera shake.
```
保存する名前: `b03_look.mp4`

## b04_phone（男の子版、上半身、スマホから顔を上げる）

歌詞の「深夜二時の 画面が ひかる」（1 番、男の子版のパート）に合わせます。

開始フレーム（画像生成。16:9。要素 `am0_rei_boy_anime` を指定）
```text
@am0_rei_boy_anime Upper body shot from the chest up, facing the camera, in the center of the frame. He holds a plain dark smartphone in both hands, the hands covered by the long mint sleeves, and looks down at its screen with sleepy eyes. The back of the phone faces the camera and has no logo and no text. Background: one solid flat chroma key green color (#00FF00) filling the whole frame, with no gradient, no floor line, no shadow and no objects. Flat even lighting, with no green light or green reflection on the character. 2D anime illustration, clean thin linework, soft two-tone cel shading. His hairstyle, outfit and colors are exactly as the element, and his hands are hidden inside the long mint sleeves. No captions, no logo, no extra characters.
```
動き（画像から動画。5 秒。開始フレームを入れ、要素を結び付ける）
```text
He keeps looking at the phone for a moment, then slowly raises his eyes to the camera and smiles a little. The phone stays in his sleeve-covered hands. The background stays the same solid flat green for the whole clip. Fixed camera. 2D anime animation, clean linework, flat cel shading. His hairstyle, outfit, colors and face do not change. His hands stay inside the long sleeves. No new characters, no captions, no camera shake.
```
保存する名前: `b04_phone.mp4`

## 2 回目: 歌詞に合わせた動き（★ の 4 本が抜けることを確かめてから）

歌詞の場面を、人物の動きだけで見せるクリップです。背景は同じ緑 1 色にします。場所や小物（段ボール、麦茶、踏切、窓）の絵は Kling に描かせず、必要なら Claude が図形と文字で足します。

| 名前 | だれ | 歌詞 | 動き |
|---|---|---|---|
| `g05_laugh` | 女の子版 | 「さんびょうだけ きみが わらってる」「風の音で 聞こえないんだ」 | 風の中で笑う |
| `g06_cover` | 女の子版 | 「「撮ってるの？」って 近づいて／レンズを ふさぐ 右手」「ねえ、撮ってるの？」 | 近づいて、そでの右手でレンズをふさぐ |
| `g07_earphone` | 女の子版 | 「片方の イヤホン」「音量 上げて 目を とじたら」 | 片方の耳に手を当てて、目をとじる |
| `b05_film` | 男の子版 | 「つぎを 撮りにいく」 | スマホをこちらに向けて撮る |

- 歌詞の「ぼく」が撮る側、「きみ」が撮られる側です。デュエットでは、男の子版を「ぼく」、女の子版を「きみ」として割り当てました（最後のせりふが女の子版のパートなので）。逆がよければ、言ってください。
- この 4 本を受け取ったら、曲の設定（`song/sanbyou_duet.json`）に枠を足して、歌詞の行に合わせて置きます。

### g05_laugh（女の子版、上半身、風の中で笑う）

開始フレーム（画像生成。16:9。要素 `am0_rei_anime` を指定）
```text
@am0_rei_anime Upper body shot from the chest up, facing the camera, in the center of the frame, with a little space above the curled lock of hair. She is smiling with her mouth closed, and her hair is lifted slightly to one side by a light wind. Background: one solid flat chroma key green color (#00FF00) filling the whole frame, with no gradient, no floor line, no shadow and no objects. Flat even lighting, with no green light or green reflection on the character. 2D anime illustration, clean thin linework, soft two-tone cel shading. Her hairstyle, outfit and colors are exactly as the element, and her hands are hidden inside the long cream sleeves. No captions, no logo, no extra characters.
```
動き（画像から動画。5 秒。開始フレームを入れ、要素を結び付ける）
```text
A light wind moves her hair and sleeves. She laughs for about three seconds with her eyes closed and her mouth open, then looks at the camera and says a short word. The background stays the same solid flat green for the whole clip. Fixed camera. 2D anime animation, clean linework, flat cel shading. Her hairstyle, outfit, colors and face do not change. Her hands stay inside the long sleeves. No new characters, no captions, no camera shake.
```
保存する名前: `g05_laugh.mp4`

### g06_cover（女の子版、上半身、レンズをふさぐ）

開始フレーム（画像生成。16:9。要素 `am0_rei_anime` を指定）
```text
@am0_rei_anime Upper body shot from the chest up, facing the camera, in the center of the frame. She leans slightly toward the camera with a curious sleepy face and her mouth a little open, as if asking a question. Her right arm is beginning to rise, with the hand hidden inside the long cream sleeve. Background: one solid flat chroma key green color (#00FF00) filling the whole frame, with no gradient, no floor line, no shadow and no objects. Flat even lighting, with no green light or green reflection on the character. 2D anime illustration, clean thin linework, soft two-tone cel shading. Her hairstyle, outfit and colors are exactly as the element, and her hands are hidden inside the long cream sleeves. No captions, no logo, no extra characters.
```
動き（画像から動画。5 秒。開始フレームを入れ、要素を結び付ける）
```text
She comes closer to the camera, says a short question, then reaches her right arm forward and covers the camera lens with her sleeve-covered right hand, so that the cream sleeve fills most of the frame at the end. The background stays the same solid flat green for the whole clip. Fixed camera. 2D anime animation, clean linework, flat cel shading. Her hairstyle, outfit, colors and face do not change. Her hands stay inside the long sleeves. No new characters, no captions, no camera shake.
```
保存する名前: `g06_cover.mp4`

### g07_earphone（女の子版、上半身、目をとじて聴く）

開始フレーム（画像生成。16:9。要素 `am0_rei_anime` を指定）
```text
@am0_rei_anime Upper body shot from the chest up, facing the camera, in the center of the frame. She wears one small white wireless earphone in her right ear only, and holds her sleeve-covered right hand lightly against that ear. Sleepy eyes looking slightly down. Background: one solid flat chroma key green color (#00FF00) filling the whole frame, with no gradient, no floor line, no shadow and no objects. Flat even lighting, with no green light or green reflection on the character. 2D anime illustration, clean thin linework, soft two-tone cel shading. Her hairstyle, outfit and colors are exactly as the element, and her hands are hidden inside the long cream sleeves. No captions, no logo, no extra characters.
```
動き（画像から動画。5 秒。開始フレームを入れ、要素を結び付ける）
```text
She slowly closes her eyes and tilts her head a little, listening. After a moment she opens her eyes and looks up, as if she has noticed something. The earphone stays in her right ear. The background stays the same solid flat green for the whole clip. Fixed camera. 2D anime animation, clean linework, flat cel shading. Her hairstyle, outfit, colors and face do not change. Her hands stay inside the long sleeves. No new characters, no captions, no camera shake.
```
保存する名前: `g07_earphone.mp4`

### b05_film（男の子版、上半身、スマホで撮る）

開始フレーム（画像生成。16:9。要素 `am0_rei_boy_anime` を指定）
```text
@am0_rei_boy_anime Upper body shot from the chest up, facing the camera, in the center of the frame. He holds a plain dark smartphone sideways in both hands, the hands covered by the long mint sleeves, at chest height, with the back of the phone toward the camera. The phone has no logo and no text. Calm sleepy face with a small smile. Background: one solid flat chroma key green color (#00FF00) filling the whole frame, with no gradient, no floor line, no shadow and no objects. Flat even lighting, with no green light or green reflection on the character. 2D anime illustration, clean thin linework, soft two-tone cel shading. His hairstyle, outfit and colors are exactly as the element, and his hands are hidden inside the long mint sleeves. No captions, no logo, no extra characters.
```
動き（画像から動画。5 秒。開始フレームを入れ、要素を結び付ける）
```text
He raises the phone to the level of his chin and points it at the camera as if filming, looks over the top of the phone at the camera, and smiles. The phone stays in his sleeve-covered hands and never covers his eyes. The background stays the same solid flat green for the whole clip. Fixed camera. 2D anime animation, clean linework, flat cel shading. His hairstyle, outfit, colors and face do not change. His hands stay inside the long sleeves. No new characters, no captions, no camera shake.
```
保存する名前: `b05_film.mp4`

## 除外（書く欄があれば、どのクリップにも貼る）
```text
photorealistic, 3D render, chibi, child, extra characters, extra limbs, visible fingers, changing outfit, changing hairstyle, different eye color, captions, subtitles, watermark, logo, camera shake, fast camera movement, morphing, flicker, background scenery, gradient background, cast shadow on the background, green tint on skin or hair
```

## 受け取ったあとに Claude がすること
1. `clips/sanbyou_no_douga_duet/` に置く（動画はコミットしない）。
2. 最初、中間、最後の 3 コマで、6 点を照合する。
3. `python3 mv/anime/prep_cutouts.py` で緑を消し、白いふちを付けて、切り抜きのコマにする。
4. `python3 make_anime_mv.py` で、仮の絵（シール調）をクリップに入れ替えて MV を書き出す。

## 注意
- この文は、Kling ではまだ試していません。緑の背景が保たれないときは、動きの文の先頭に `Keep the plain green screen background.` を足してください。
- 緑でパーカーやスカートまで抜けてしまうときは、背景をマゼンタ 1 色にして作り直してください（文の `chroma key green color (#00FF00)` を `magenta color (#FF00FF)` に、`green` を `magenta` に変える）。背景の色は、Claude の側で自動で見分けます。
- 白 1 色（`#FFFFFF`）でも切り抜けますが、そでや靴下の白い所が欠けやすいので、最後の手段にしてください。
- 切り抜きは、シール調の絵を緑・マゼンタ・白の背景に置いたテスト用の動画で確かめました（顔のアップも、ミント色のパーカーも抜けずに残る）。Kling の実物では、まだ確かめていません。
- 文字を Kling に描かせません。歌詞と題名は、あとで Claude が正しい歌詞から足します。
- 左右を反転しません。星と「0」の位置で、女の子版と男の子版を見分けます。
