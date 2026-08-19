# セキュリティ設計 / Security notes

このサイトのセキュリティは「攻撃対象を減らす」ことを中心に設計されています。
Squarespace のような動的 CMS と違い、公開されているのは静的ファイルだけです。
管理画面もログインもデータベースもないため、乗っ取られる入口がそもそもありません。

The approach here is reduction: what is published is a set of static files.
There is no admin panel, no login, no database and no plugin system, so the
usual compromise routes do not exist.

---

## 1. 外部リソースがゼロ / No third-party resources

このサイトは、どの外部ドメインにも接続しません。

- Web フォントを読み込まない（端末内蔵の日本語フォントを使用）
- アクセス解析・広告・埋め込みウィジェットを一切使用しない
- CDN からライブラリを読み込まない（JavaScript は自作の 1 ファイルのみ、約 7KB）

そのため、**第三者のサーバーが侵害されても、このサイトには影響しません。**
訪問者の閲覧情報が外部に送られることもありません。

## 2. Content-Security-Policy

`.htaccess` で以下のポリシーを配信しています。

```
default-src 'none';
script-src 'self'; style-src 'self'; img-src 'self' data:;
font-src 'self'; connect-src 'self'; manifest-src 'self';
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

を **1 つも使っていません**（`validate.py` が毎回検査します）。
そのため、万一どこかに文字列を注入されても、ブラウザ側でスクリプトの実行を
拒否できます。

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
