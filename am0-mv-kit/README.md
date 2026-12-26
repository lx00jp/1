# am0. MV キット

am0. の固定キャラクター「午前れい」と、曲の MP3 から MV（横長）と Short（縦）を書き出す道具です。
絵はすべてコードで描くので、何度作ってもキャラクターの絵は変わりません。

## 使い方

```bash
bash mvkit/setup_models.sh
```

```bash
python3 make_mv.py 曲.mp3 --lyrics song/lyrics.txt --title わすれものセンター
```

`out/` に次のものができます。

| ファイル | 中身 |
|---|---|
| `am0_曲名_MV_1080p.mp4` | 横長の MV（1920×1080、30fps） |
| `am0_曲名_Short.mp4` | 縦の Short（1080×1920、サビの前半とエンドカード） |
| `timing_report.md` | 歌詞の各行が歌われる時刻と、その確からしさ |
| `youtube.md` | YouTube に貼るタイトルと説明 |

歌詞の時刻は推定です。ずれている行は `out/timing.json` の時刻を直して、次のように作り直します。

```bash
python3 make_mv.py 曲.mp3 --timing out/timing.json
```

## 必要なもの
- Python 3（numpy）、Node.js、Playwright と Chromium、ffmpeg
- 歌詞の時刻合わせに使う音声認識のモデル（`mvkit/setup_models.sh` が取得する。リポジトリには入れていない）

## 中身
| 場所 | 役割 |
|---|---|
| `char/rei.py` | 午前れいを描くコード（正面・横・背面、表情、腕と脚の角度）。これが絵の正本 |
| `char/sheet.py` `char/export.py` `char/thumb.py` | 設定画、Kling 用の絵と MV 用のコマ、サムネイルを書き出す |
| `char/out/` | 書き出した絵（設定画、Kling 用、MV 用のコマ、サムネイル） |
| `song/` | 歌詞と、Suno に貼る一式 |
| `mvkit/analyze.py` | 拍、小節、盛り上がりを調べる |
| `mvkit/align.py` | 歌詞の各行が歌われる時刻を調べる |
| `mv/plan.js` | どの場面をいつ映すかを決める |
| `mv/engine.js` `mv/props.js` `mv/scenes/` | 絵を描く部分。場面は 1 つ 1 ファイル |
| `mv/render.js` | 1 コマずつ描いて動画にする |
| `mv/still.js` | 指定した時刻の絵を 1 枚だけ書き出す（確認用） |
| `kling/` | Kling でキャラクターを固定する手順と、登録する絵、開始フレーム |
| `fonts/` | 使っているフォント（SIL Open Font License。ライセンス文を同梱） |

## 場面
| 場面 | 使う所 | 中身 |
|---|---|---|
| `shelf` | 前奏、ブリッジ | 忘れものの保管棚。午前0時に、れいが傘の持ち手からはがれる |
| `counter` | 1 番、最後のサビ前半 | 窓口の用紙と番号札。最後は「受取済」のはんこ |
| `handle` | 1 回目の「特徴は えっと」 | 傘の持ち手の大写し |
| `city` | サビ | 夜の街を歩く |
| `genkan` | 2 番 | 玄関に増えていくビニール傘 |
| `phone` | 2 回目の「電話が鳴って」 | 着信と吹き出し |
| `day` | 最後のサビ後半 | 晴れた朝、傘をさして帰る |
| `end` | 最後 | エンドカード |

新しい曲では、`mv/SPEC.md` の決まりに沿って場面を描き足します。

## Kling の動画を入れる
`clips/` に `枠の名前.mp4`（`pre1` `cho1a` `cho1b` `verse2` `pre2` `cho2a` `cho2b` `bridge` `finala` `finalb` `outro`）を置くと、その場面の頭に白いふちの窓として入ります。縦用は `枠の名前_tall.mp4`。無くても MV は完成します。

## 注意
- Claude は音を聴けません。できた動画は、必ず人が通して見て聴いてから公開します。
- 音源（MP3、WAV）と書き出した動画は、このリポジトリに入れません。
