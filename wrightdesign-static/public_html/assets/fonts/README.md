# フォント / Fonts

現在、本文書体は **Inter**（サンセリフ）、セリフ体として **Lora** を
Google Fonts から読み込んでいます。各ページの `<head>` に次の3行が入っています。

```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:..." rel="stylesheet">
```

このフォルダは空のままで構いません。**自己ホストに切り替える場合のみ**
以下の手順でファイルを置いてください。

---

## 自己ホストへの切り替え（任意）/ Switching to self-hosted (optional)

CDN 読み込みには2つのコストがあります。

1. **CSP を緩める必要がある** — `style-src` と `font-src` に Google の
   2ドメインを許可しています。自己ホストにすれば `'self'` のみに戻せます。
2. **訪問者のブラウザが Google に接続する** — 表示のたびに外部リクエストが
   発生します（IP アドレスが Google に渡ります）。

見た目はまったく同じまま、両方を解消できます。

### 手順

1. <https://fonts.google.com/specimen/Inter> と
   <https://fonts.google.com/specimen/Lora> から「Get font」→「Download all」
2. 可変フォント（variable）の `.ttf` を woff2 に変換
   （<https://transfonter.org/> などで可）。ファイル名は
   `inter-var.woff2` / `lora-var.woff2` としてこのフォルダに置く
3. `assets/css/style.css` の冒頭に次を追加：

   ```css
   @font-face {
     font-family: "Inter";
     src: url("../fonts/inter-var.woff2") format("woff2");
     font-weight: 100 900; font-style: normal; font-display: swap;
   }
   @font-face {
     font-family: "Lora";
     src: url("../fonts/lora-var.woff2") format("woff2");
     font-weight: 400 700; font-style: normal; font-display: swap;
   }
   ```

4. `build.py` 内の `<link ...fonts.googleapis.com...>` の3行を削除して
   `python3 build.py` を実行
5. `public_html/.htaccess` と `server-config/nginx.conf.example` の CSP から
   `https://fonts.googleapis.com` と `https://fonts.gstatic.com` を削除。
   あわせて `Cross-Origin-Embedder-Policy` を `credentialless` から
   `require-corp` に戻せます
6. `public_html/contact-send.php` の CSP からも同じ2ドメインを削除

Inter・Lora はいずれも SIL Open Font License 1.1 で、自己ホストして
商用サイトで使用できます。

---

## 日本語について / A note on Japanese

Inter と Lora には日本語のグリフが含まれていません。
`style.css` のフォントスタックにより、日本語部分は端末内蔵の
ヒラギノ角ゴ / 游ゴシック / Noto Sans JP などで自動的に表示されます。
そのため日本語のために追加で読み込むフォントはありません（表示も高速です）。
