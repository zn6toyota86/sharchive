# Sharcive（本番サイト）

ビルド不要の静的サイト。フォルダごと GitHub Pages / Netlify に置けば動く（`tools/` と `README.md` は公開されても害はないが、気になれば除外）。

```
index.html      home（平面図＋click anywhere、オープニング）
about.html      about
css/style.css   見た目すべて（PC / スマホは 640px で切替）
js/main.js      最寄り写真を別タブで開く処理・オープニング
js/photos.js    台帳から自動生成（手で触らない）
assets/exterior.jpg  オープニングの外観写真 ← 仮画像
assets/logo.svg      オープニングのロゴ   ← 仮（テキスト）
photos/shah-1.jpg〜shah-92.jpg            ← 仮画像
photo.html      写真1枚を画面に収めて表示（photo.html#shah-5.jpg）
tools/build.py  台帳と平面図からデータを作り直す
```

## 差し替え方
- **写真**：`photos/` に同じファイル名（shah-1.jpg …）で上書き。長辺2000px前後・JPEG・位置情報なしで書き出す。
- **オープニング写真**：photos/shah-5.jpg を使う（本人指定）。`index.html` の `opening__photo` の src で変更可。
- **ロゴ**：Illustratorでアウトライン化→SVG書き出し→ `assets/logo.svg` を上書き。
- **Adobe Fonts**：設定済み（kit gbt5kkf / helvetica-lt-pro）。
- **台帳・平面図を更新したら**：`python3 tools/build.py`（`../ledger/sharehouse_ledger.xlsx` と `../floorplan/floorplan.svg` を読む。「公開=する」かつ x,y がある行だけ載る）。`--placeholders` を付けると足りない画像の仮画像を作る（既存は上書きしない）。

## 仕様メモ
- 押した点を平面図の座標（floorplan.svg の 1000×1000）に変換し、台帳の x,y が一番近い写真を新しいタブの photo.html で開く（縦横どちらの画面でも全体が収まる）。図の外を押しても同じ座標系で計算する。ヘッダーは除外。
- オープニング：外観写真 → 1秒で白飛び → ロゴ → home（計約3.4秒）。押すとスキップ。同じタブで2回目以降は出ない（sessionStorage）。`index.html?opening` で強制再生。OSの「視差効果を減らす」設定時は出さない。
- ロゴ文字（ヘッダー）は Helvetica Bold → 無い端末は Helvetica Neue → Arial の順。
