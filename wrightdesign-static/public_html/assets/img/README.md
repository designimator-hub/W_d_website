# 画像の差し替え / Image drop-in guide

指定のパスにファイルを置くだけで、プレースホルダーは自動的に消えます。
HTML を編集する必要はありません（ファイル名と拡張子を合わせてください）。

Drop a file at the exact path below and the placeholder disappears on its own —
no HTML editing needed. Keep the filename and extension exactly as listed.

## 必要なファイル / Files referenced by the build

| パス / Path | 推奨サイズ / Size |
|---|---|
| `about/portrait.jpg` | 900 × 1060 px |
| `hero.jpg` | 2800 × 760 px |
| `logos/adidas.svg` | 高さ 80px 程度 / ~80px tall（SVG 推奨） |
| `logos/anicom.svg` | 高さ 80px 程度 / ~80px tall（SVG 推奨） |
| `logos/bell-system24.svg` | 高さ 80px 程度 / ~80px tall（SVG 推奨） |
| `logos/bento-labs.svg` | 高さ 80px 程度 / ~80px tall（SVG 推奨） |
| `logos/mastercard.svg` | 高さ 80px 程度 / ~80px tall（SVG 推奨） |
| `logos/nhk.svg` | 高さ 80px 程度 / ~80px tall（SVG 推奨） |
| `logos/rugby-world-cup-2019.svg` | 高さ 80px 程度 / ~80px tall（SVG 推奨） |
| `logos/syn.svg` | 高さ 80px 程度 / ~80px tall（SVG 推奨） |
| `works-collage.jpg` | 1600 × 930 px |
| `works/adidas-mycelium-1.jpg` | 1200 × 1040 px |
| `works/adidas-mycelium-2.jpg` | 1200 × 1040 px |
| `works/adidas-mycelium-3.jpg` | 1200 × 1040 px |
| `works/adidas-mycelium-4.jpg` | 1200 × 1040 px |
| `works/adidas-mycelium-5.jpg` | 1200 × 1040 px |
| `works/adidas-mycelium-6.jpg` | 1200 × 1040 px |
| `works/adidas-mycelium-final.jpg` | 1200 × 1040 px |
| `works/adidas-mycelium-hero.jpg` | 1200 × 1040 px |
| `works/adidas-mycelium-logo.jpg` | 1200 × 1040 px |
| `works/adidas-mycelium-sculpt.jpg` | 1200 × 1040 px |
| `works/adidas-mycelium.jpg` | 1200 × 1040 px |
| `works/anicom-digital-hero.jpg` | 1200 × 1040 px |
| `works/anicom-digital.jpg` | 1200 × 1040 px |
| `works/brighton-miracle-1.jpg` | 1200 × 1040 px |
| `works/brighton-miracle-2.jpg` | 1200 × 1040 px |
| `works/brighton-miracle-3.jpg` | 1200 × 1040 px |
| `works/brighton-miracle-4.jpg` | 1200 × 1040 px |
| `works/brighton-miracle-5.jpg` | 1200 × 1040 px |
| `works/brighton-miracle-6.jpg` | 1200 × 1040 px |
| `works/brighton-miracle-eddie.jpg` | 1200 × 1040 px |
| `works/brighton-miracle-match.jpg` | 1200 × 1040 px |
| `works/brighton-miracle.jpg` | 1200 × 1040 px |
| `works/lost-lands-hero.jpg` | 1200 × 1040 px |
| `works/lost-lands.jpg` | 1200 × 1040 px |
| `works/mastercard-cm-hero.jpg` | 1200 × 1040 px |
| `works/mastercard-cm.jpg` | 1200 × 1040 px |
| `works/player-of-the-match-hero.jpg` | 1200 × 1040 px |
| `works/player-of-the-match.jpg` | 1200 × 1040 px |

クライアントロゴ（`logos/`）は **白背景に載る**ため、濃色（単色）の SVG を
推奨します。ファイルが無い場合は社名テキストが表示されるので、
未入手のロゴがあってもレイアウトは崩れません。

Client logos sit on a **white** band, so supply dark monochrome SVGs. Until a
file exists the client's name renders as text instead, so a missing logo never
leaves a hole.

## 書き出しの目安 / Export notes

- **形式**: 写真は JPEG（品質 80 前後）、ロゴは SVG。
- **容量**: 1 枚 300 KB 以下を目安に。
- **カラープロファイル**: sRGB。
- **メタデータ**: 書き出し時に Exif（位置情報を含む）を削除してください。

新しい実績を追加する場合は `build.py` の `WORKS` リストに 1 項目足して
`python3 build.py` を実行すると、日本語版・英語版の両方に反映されます。
