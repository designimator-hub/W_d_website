# フォント / Fonts

サイトの書体は **Poppins**（幾何学的サンセリフ）です。
Google Fonts から読み込むのではなく、ここに置いて自己ホストします。
そうすることで外部への通信がゼロになり、CSP を `font-src 'self'` のまま
維持できます。

The site is set in **Poppins**. It is self-hosted from this folder rather
than loaded from Google Fonts, so the page makes no third-party request and
the CSP can stay at `font-src 'self'`.

## 必要なファイル / Files needed

| ファイル名 | ウェイト |
|---|---|
| `poppins-400.woff2` | Regular 400 |
| `poppins-500.woff2` | Medium 500 |
| `poppins-600.woff2` | SemiBold 600 |
| `poppins-700.woff2` | Bold 700 |

## 入手方法 / How to get them

1. <https://fonts.google.com/specimen/Poppins> を開き「Get font」→「Download all」
2. ダウンロードした `.ttf` を woff2 に変換します
   （<https://transfonter.org/> などのオンライン変換で可。
   subset は Latin + Latin Extended で十分です）
3. 上の表のファイル名にリネームしてこのフォルダに置く

Poppins は SIL Open Font License 1.1 で配布されており、
自己ホストして商用サイトで使用できます。

## 置かなかった場合 / If you skip this

`style.css` のフォールバックにより、Century Gothic / Avenir / Futura など
端末にある近い書体で表示されます。レイアウトは崩れませんが、
本来の見た目とは少し異なります。
