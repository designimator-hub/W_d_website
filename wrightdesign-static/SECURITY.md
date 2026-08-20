# セキュリティ設計 / Security notes

このサイトのセキュリティは「攻撃対象を減らす」ことを中心に設計されています。
Squarespace のような動的 CMS と違い、公開されているのは静的ファイルだけです。
管理画面もログインもデータベースもないため、乗っ取られる入口がそもそもありません。

The approach here is reduction: what is published is a set of static files.
There is no admin panel, no login, no database and no plugin system, so the
usual compromise routes do not exist.

---

## 1. 外部リソースは Google Fonts のみ / One third-party origin

このサイトが接続する外部ドメインは、**フォント配信の2つだけ**です。

| ドメイン | 用途 | 許可している CSP ディレクティブ |
|---|---|---|
| `fonts.googleapis.com` | `@font-face` のスタイルシート | `style-src` |
| `fonts.gstatic.com` | フォント本体（.woff2） | `font-src` |

それ以外は一切ありません。

- アクセス解析・広告・埋め込みウィジェットを使用しない
- CDN からライブラリを読み込まない（JavaScript は自作の1ファイルのみ、約 8KB）
- **上記2ドメインにスクリプトの実行は許可していません**（`script-src` は
  `'self'` のみ）。仮に Google Fonts が侵害されても、実行できるのは
  CSS の範囲に限られます

### トレードオフについて

フォントを CDN から読み込むことには2つのコストがあります。

1. **CSP の例外が2つ必要** — 自己ホストなら `style-src 'self'` /
   `font-src 'self'` に戻せます
2. **訪問者のブラウザが Google に接続する** — ページ表示のたびに外部
   リクエストが発生し、IP アドレスが Google に渡ります。EU の GDPR 対応が
   必要な場合、この点が論点になることがあります

**見た目を一切変えずに両方を解消できます。**
手順は `public_html/assets/fonts/README.md` に記載しています（作業10分程度）。

### Cross-Origin-Embedder-Policy について

Google のフォント用スタイルシートは `Cross-Origin-Resource-Policy` ヘッダーを
返さないため、`require-corp` のままではブラウザが読み込みを拒否します。
そのため `credentialless` に変更しています（クレデンシャルを送らない形で
クロスオリジン取得を許可する設定）。自己ホストに切り替えた場合は
`require-corp` に戻してください。

## 2. Content-Security-Policy

`.htaccess` で以下のポリシーを配信しています。

```
default-src 'none';
script-src 'self';
style-src 'self' https://fonts.googleapis.com;
img-src 'self' data:;
font-src 'self' https://fonts.gstatic.com;
connect-src 'self'; manifest-src 'self';
form-action 'self'; base-uri 'none'; frame-ancestors 'none';
object-src 'none'; media-src 'self'; worker-src 'none';
upgrade-insecure-requests
```

注目すべきは **`'unsafe-inline'` も `'unsafe-eval'` も含まれていない**ことです。
多くのサイトはインライン `<script>` や `style="…"` 属性のせいでこれらを外せず、
XSS 対策としての CSP がほとんど機能しなくなっています。

このサイトは HTML 内に

- インライン `<script>`
- `onclick=` などのイベント属性
- `style="…"` 属性

を **1つも使っていません**（`validate.py` が毎回検査し、混入したら
ビルドを失敗させます）。そのため、万一どこかに文字列を注入されても、
ブラウザ側でスクリプトの実行を拒否できます。

## 3. HTTP セキュリティヘッダー

| ヘッダー | 値 | 目的 |
|---|---|---|
| `Strict-Transport-Security` | 2年・サブドメイン含む | HTTPS へのダウングレード攻撃を防ぐ |
| `X-Frame-Options` / `frame-ancestors` | `DENY` / `'none'` | クリックジャッキング（透明な枠での重ね表示）を防ぐ |
| `X-Content-Type-Options` | `nosniff` | ブラウザによる MIME 型の推測を止める |
| `Referrer-Policy` | `strict-origin-when-cross-origin` | 外部サイトに詳細な URL を渡さない |
| `Permissions-Policy` | カメラ・マイク・位置情報などすべて無効 | 不要な端末機能へのアクセスを遮断 |
| `Cross-Origin-Opener-Policy` | `same-origin` | 別タブからの干渉を防ぐ |
| `Cross-Origin-Resource-Policy` | `same-origin` | 他サイトからの読み込みを拒否 |

あわせて `Server` / `X-Powered-By` を削除し、使用しているソフトウェアの
バージョンを外部に知らせないようにしています。

## 4. サーバー側の制限

- HTTP は HTTPS に 301 リダイレクト
- ディレクトリ一覧の表示を禁止（`Options -Indexes`）
- ドットファイル、`.bak` / `.log` / `.sql` / `.ini` などへのアクセスを拒否
- `GET` / `HEAD` / `POST` / `OPTIONS` 以外のメソッドを 405 で拒否
- WordPress 狙いの定番の探索パス（`wp-admin` など）は即 404
- nginx 設定例では、`contact-send.php` **以外の** `.php` の実行を禁止
  （万一ファイルを置かれても実行されない）

## 5. お問い合わせフォーム

`contact-send.php` は、フォーム経由の攻撃で典型的なものを個別に塞いでいます。

| 対策 | 内容 |
|---|---|
| **メールヘッダーインジェクション** | ヘッダーに入る値に改行（CR/LF）が含まれていれば拒否。これが最も重要な対策です |
| **CSRF** | `Origin` / `Referer` を検証し、自サイト以外からの送信を拒否 |
| **ボット** | 人間には見えない入力欄（ハニーポット）＋ 送信までの経過秒数の下限 |
| **スパム大量送信** | IP ごと・サイト全体それぞれに時間あたりの上限。排他ロックで同時送信も取りこぼしません |
| **XSS** | 画面に出す値はすべて `htmlspecialchars` でエスケープ |
| **コマンド実行** | 入力値をシェル・ファイルパス・`eval` に渡す箇所が存在しません |
| **情報漏えい** | エラーの詳細は画面に出さずログへ。`display_errors` を無効化 |

レート制限のカウンタは `private/` に置き、Web からは参照できません。

## 6. プライバシー

- トラッキング Cookie を発行しません
- `localStorage` / `sessionStorage` を使用しません
- アクセス解析を導入していません
- ただしフォント読み込みのため、訪問者のブラウザは Google のサーバーに
  接続します。これを避けたい場合はフォントの自己ホストへ切り替えてください
  （`assets/fonts/README.md`）

サーバーの標準的なアクセスログのみが記録されます。この方針は
`privacy.html` に日本語・英語で明記しています。

---

## 公開後に確認すること / Post-launch checklist

1. **HTTPS 証明書** が有効か（Let's Encrypt など）
2. `https://securityheaders.com/` でスキャン → A 以上を目標
3. `https://www.ssllabs.com/ssltest/` で TLS 設定を確認 → A 以上
4. `.htaccess` の www / apex のリダイレクトが意図どおりか
5. お問い合わせフォームの送信テスト（届くか、迷惑メール判定されないか）
6. **HSTS の注意** — `Strict-Transport-Security` はブラウザに長期間記憶されます。
   すべてのサブドメインで HTTPS が動作することを確認してから有効にしてください。
   不安な場合は、まず `max-age=300` で数日運用してから本来の値に戻すのが安全です。
7. メールが迷惑メール扱いされる場合は、ドメインの **SPF / DKIM / DMARC** を設定
