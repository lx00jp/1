# am0.studio YouTube優先版

- `index.html`: 2026-12-26 時点の本番トップページに変更を加えたもの。サイトのソースの `index.html` と差し替える。画像、`/js/am0-catalog.js`、`/releases/` は本番側のものを使うため、このフォルダ単体ではデプロイしない。
- `youtube-texts.md`: YouTube のタイトル、概要欄、固定コメント。

新しい動画を出したら、`index.html` の `#videos` 欄、JSON-LD の `VideoObject`、説明文を更新する。
