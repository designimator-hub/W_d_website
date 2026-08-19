# 画像の差し替え / Image drop-in guide

このフォルダにファイルを置くだけで、プレースホルダーは自動的に消えます。
HTML を編集する必要はありません（ファイル名と拡張子を合わせてください）。

Drop a file at the exact path below and the placeholder disappears on its own —
no HTML editing needed. Keep the filename and the `.jpg` extension as listed.

## 実績 / Works — `works/`

| ファイル名 / File | 推奨サイズ / Size | 用途 / Used on |
|---|---|---|
| `anicom.jpg`                | 1600 × 1150 px | Home (featured), Works |
| `rugby-world-cup-2019.jpg`  | 1600 × 1150 px | Home (featured), Works |
| `mastercard.jpg`            | 1200 × 864 px  | Home, Works |
| `bento-labs.jpg`            | 1200 × 864 px  | Home, Works |
| `syn-world.jpg`             | 1200 × 864 px  | Works |
| `miracle-films.jpg`         | 1200 × 864 px  | Works |
| `eastpool-films.jpg`        | 1200 × 864 px  | Works |
| `tokyo-disneyland.jpg`      | 1200 × 864 px  | Works |

## その他 / Other

| ファイル名 / File | 推奨サイズ / Size | 用途 / Used on |
|---|---|---|
| `about/portrait.jpg`   | 900 × 1080 px  | About（縦位置 / portrait orientation） |
| `og-image.jpg`         | 1200 × 630 px  | SNS シェア時のサムネイル / social sharing |
| `apple-touch-icon.png` | 180 × 180 px   | iOS ホーム画面アイコン |

## 書き出しの目安 / Export notes

- **形式**: JPEG（品質 80 前後）。`.webp` に変えたい場合は、HTML 内の
  `src` の拡張子も合わせて変更してください。
- **容量**: 1 枚 300 KB 以下を目安に。ページ全体で 1.5 MB を超えないように。
- **カラープロファイル**: sRGB。
- **メタデータ**: 書き出し時に Exif（位置情報を含む）を削除してください。
  ImageMagick を使える場合: `mogrify -strip *.jpg`

新しい実績を追加する場合は `build.py` の `WORKS` リストに 1 項目足して
`python3 build.py` を実行すると、日本語版・英語版の両方に反映されます。
