# Kling AI 用の素材セット: わすれものセンター（エレクトロスウィング版）

- 作った日: 2026-12-27 / 曲の長さ: 2 分 20 秒 / 要素: `am0_rei_anime` / モデル: ry が選ぶ。途中で変えない
- 色: `#FFD666` 黄色、`#FF9CCB` ピンク、`#E5484D` 赤（文字は紺 `#20224A` と白）
- 本数: 横 6 本、縦 1 本（各 5 秒）。1 回目のサビまでの分です。残りは、できた絵柄を ry が見てから作ります。

人物は、どのクリップも午前れいだけです。先に `kling/anime/README.md` の手順で、要素 `am0_rei_anime` を作ってください。

| 名前 | 使う場所 | 種類 | 向き | 長さ |
|---|---|---|---|---|
| `s01_counter` | 0:00〜0:11 イントロ | 場面 | 16:9 | 5 秒 |
| `s02_bell` | 0:11〜0:13「はい、つぎのかた！」 | 場面 | 16:9 | 5 秒 |
| `c01_face` | 0:13〜0:16「わ・わ・わすれもの なくしたの なあに？」 | 色の面（黄色） | 16:9 | 5 秒 |
| `c02_tilt` | 0:16〜0:20「傘？ 鍵？ それとも あの子の名前？」 | 色の面（ピンク） | 16:9 | 5 秒 |
| `c03_sway` | 0:20〜0:26「返してあげない」「取りに来るまで わたしのもの」 | 色の面（赤） | 16:9 | 5 秒 |
| `s03_shelf` | 0:26〜0:31 サビのあとの間奏 | 場面 | 16:9 | 5 秒 |
| `v01_face_tall` | Short の冒頭「わ・わ・わすれもの」 | 色の面（黄色） | 9:16 | 5 秒 |

## 作り方（どのクリップも同じ）
1. 画像生成で、要素 `am0_rei_anime` を指定して、開始フレームを作る。6 点（`kling/anime/README.md` の 2）がそろった 1 枚を選ぶ。
2. 画像から動画で、その開始フレームを入れ、要素を結び付けて（Bind Subject）、動きの文を貼る。長さは 5 秒。
3. 除外したいものを書く欄があれば、次を貼る。

```text
photorealistic, 3D render, chibi, child, extra characters, extra limbs, visible fingers, changing outfit, changing hairstyle, different eye color, captions, subtitles, watermark, logo, camera shake, fast camera movement, morphing, flicker
```

4. できた動画を、表の名前で保存して Claude に渡す。Claude が最初・中間・最後の 3 コマで 6 点を照合する。

文字（歌詞や題名）は Kling に描かせません。あとで、ry の歌詞から Claude が足します。

## s01_counter
使う場所: 0:00〜0:11 イントロ

開始フレーム（画像生成。要素 `am0_rei_anime` を指定、16:9）
```text
@am0_rei_anime sitting behind the wooden counter of a small lost-and-found office at midnight, resting her cheek on her sleeve-covered hand, sleepy half-closed eyes. A small brass desk bell on the counter. Behind her, tall shelves full of umbrellas, keys and cardboard boxes, each with a blank paper tag. Warm desk lamp light, deep indigo shadows, mint and pink accents. Medium shot from the waist up, she is in the left half of the frame with empty space on the right. 16:9. 2D anime illustration, clean thin linework, soft two-tone cel shading. Her hairstyle, outfit and colors are exactly as the element, and her hands are hidden inside the long cream sleeves. No captions, no logo, no extra characters.
```
動き（画像から動画。上の開始フレームを入れ、要素を結び付ける。5 秒）
```text
She slowly lifts her head from her sleeve, blinks twice and looks at the camera. Fixed camera. 2D anime animation, clean linework, flat cel shading. Her hairstyle, outfit, colors and face do not change. Her hands stay inside the long sleeves. No new characters, no captions, no camera shake.
```
保存する名前: `s01_counter.mp4`
## s02_bell
使う場所: 0:11〜0:13「はい、つぎのかた！」

開始フレーム（画像生成。要素 `am0_rei_anime` を指定、16:9）
```text
@am0_rei_anime behind the same lost-and-found counter, close-up of her upper body leaning forward over the counter, one sleeve-covered hand raised just above a small brass desk bell, sleepy eyes and a faint smile. Shelves with tagged umbrellas and boxes out of focus behind her. Warm desk lamp light, deep indigo shadows. 16:9. 2D anime illustration, clean thin linework, soft two-tone cel shading. Her hairstyle, outfit and colors are exactly as the element, and her hands are hidden inside the long cream sleeves. No captions, no logo, no extra characters.
```
動き（画像から動画。上の開始フレームを入れ、要素を結び付ける。5 秒）
```text
She taps the desk bell once with her sleeve-covered hand, then looks up at the camera. Fixed camera. 2D anime animation, clean linework, flat cel shading. Her hairstyle, outfit, colors and face do not change. Her hands stay inside the long sleeves. No new characters, no captions, no camera shake.
```
保存する名前: `s02_bell.mp4`
## c01_face
使う場所: 0:13〜0:16「わ・わ・わすれもの なくしたの なあに？」

開始フレーム（画像生成。要素 `am0_rei_anime` を指定、16:9）
```text
@am0_rei_anime, face close-up from the shoulders up, facing the camera, sleepy half-closed eyes with the white ring pupils clearly visible, faint closed-mouth smile. Flat solid butter-yellow background (#FFD666), no gradient, no objects, even lighting, no shadow on the background. Her face is in the center of the frame. 16:9. 2D anime illustration, clean thin linework, soft two-tone cel shading. Her hairstyle, outfit and colors are exactly as the element, and her hands are hidden inside the long cream sleeves. No captions, no logo, no extra characters.
```
動き（画像から動画。上の開始フレームを入れ、要素を結び付ける。5 秒）
```text
She winks with her left eye and smiles with her mouth closed. The curled lock on top of her head sways slightly. Fixed camera. 2D anime animation, clean linework, flat cel shading. Her hairstyle, outfit, colors and face do not change. Her hands stay inside the long sleeves. No new characters, no captions, no camera shake.
```
保存する名前: `c01_face.mp4`
## c02_tilt
使う場所: 0:16〜0:20「傘？ 鍵？ それとも あの子の名前？」

開始フレーム（画像生成。要素 `am0_rei_anime` を指定、16:9）
```text
@am0_rei_anime, upper body from the waist up, facing the camera, both sleeve-covered hands raised to her cheeks, sleepy eyes, small open mouth as if asking a question. Flat solid pink background (#FF9CCB), no gradient, no objects, even lighting, no shadow on the background. She is in the center of the frame. 16:9. 2D anime illustration, clean thin linework, soft two-tone cel shading. Her hairstyle, outfit and colors are exactly as the element, and her hands are hidden inside the long cream sleeves. No captions, no logo, no extra characters.
```
動き（画像から動画。上の開始フレームを入れ、要素を結び付ける。5 秒）
```text
She tilts her head to one side and then to the other, as if asking a question. Fixed camera. 2D anime animation, clean linework, flat cel shading. Her hairstyle, outfit, colors and face do not change. Her hands stay inside the long sleeves. No new characters, no captions, no camera shake.
```
保存する名前: `c02_tilt.mp4`
## c03_sway
使う場所: 0:20〜0:26「返してあげない」「取りに来るまで わたしのもの」

開始フレーム（画像生成。要素 `am0_rei_anime` を指定、16:9）
```text
@am0_rei_anime, full body, facing the camera, standing with her feet slightly apart and both long sleeves lifted a little, mischievous closed-mouth smile. Flat solid red background (#E5484D), no gradient, no objects, even lighting, no shadow on the background. Her whole figure is in frame with space on both sides. 16:9. 2D anime illustration, clean thin linework, soft two-tone cel shading. Her hairstyle, outfit and colors are exactly as the element, and her hands are hidden inside the long cream sleeves. No captions, no logo, no extra characters.
```
動き（画像から動画。上の開始フレームを入れ、要素を結び付ける。5 秒）
```text
She sways side to side on the beat, swinging both long sleeves. Fixed camera. 2D anime animation, clean linework, flat cel shading. Her hairstyle, outfit, colors and face do not change. Her hands stay inside the long sleeves. No new characters, no captions, no camera shake.
```
保存する名前: `c03_sway.mp4`

体を大きく動かすので、形が崩れやすいクリップです。崩れたら、動きを `She nods to the beat with a small smile.` に替えてください。

## s03_shelf
使う場所: 0:26〜0:31 サビのあとの間奏

開始フレーム（画像生成。要素 `am0_rei_anime` を指定、16:9）
```text
@am0_rei_anime seen from behind, standing in an aisle between tall storage shelves in the lost-and-found office at midnight, looking up at the shelves. The big yellow 0 on the back of her navy jacket is visible. The shelves hold umbrellas, keys on hooks and cardboard boxes with blank paper tags. Pale cool light from above, deep indigo shadows, mint and pink accents. Full body, she is in the center of the frame. 16:9. 2D anime illustration, clean thin linework, soft two-tone cel shading. Her hairstyle, outfit and colors are exactly as the element, and her hands are hidden inside the long cream sleeves. No captions, no logo, no extra characters.
```
動き（画像から動画。上の開始フレームを入れ、要素を結び付ける。5 秒）
```text
She turns around to face the camera and tilts her head. Fixed camera. 2D anime animation, clean linework, flat cel shading. Her hairstyle, outfit, colors and face do not change. Her hands stay inside the long sleeves. No new characters, no captions, no camera shake.
```
保存する名前: `s03_shelf.mp4`
## v01_face_tall
使う場所: Short の冒頭「わ・わ・わすれもの」

開始フレーム（画像生成。要素 `am0_rei_anime` を指定、9:16）
```text
@am0_rei_anime, medium shot from the waist up, facing the camera, sleepy half-closed eyes with the white ring pupils visible, faint closed-mouth smile, one long sleeve raised beside her face. Flat solid butter-yellow background (#FFD666), no gradient, no objects, even lighting, no shadow on the background. She is in the lower two thirds of the frame with large empty space above her head. 9:16. 2D anime illustration, clean thin linework, soft two-tone cel shading. Her hairstyle, outfit and colors are exactly as the element, and her hands are hidden inside the long cream sleeves. No captions, no logo, no extra characters.
```
動き（画像から動画。上の開始フレームを入れ、要素を結び付ける。5 秒）
```text
She waves the raised sleeve twice and smiles with her mouth closed. Fixed camera. 2D anime animation, clean linework, flat cel shading. Her hairstyle, outfit, colors and face do not change. Her hands stay inside the long sleeves. No new characters, no captions, no camera shake.
```
保存する名前: `v01_face_tall.mp4`

## まだできていないこと
- このクリップを MV に入れる仕組み（大きい文字の歌詞、網点や集中線の背景、拍に合わせた切り替え）は、次に MV を作る回にキットへ足します。いまのキットは、別の名前の枠（`pre1` など）に白いふちの窓として入れる作りです。
- この文は、まだ Kling で試していません。最初の 1 本で絵柄を見て、合わない所は文を直します。
