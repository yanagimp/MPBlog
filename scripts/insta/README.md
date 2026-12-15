Instagram 用の画像テンプレート（1080×1350）。

- `card.html` … 抜き書きカード。日付・本文（`<div class="q">`）・タイトルを書き換える
- `photo.html` … 写真スライド。日付・画像ファイル名・タイトルを書き換える
- `shot.js` … `node shot.js <html の絶対パス> <出力 png>` で書き出す（Playwright）

フォントは Noto Serif JP（`npm pack @fontsource/noto-serif-jp@5.1.0` の
`files/noto-serif-jp-japanese-{400,600}-normal.woff2`）を HTML と同じフォルダに置く。
