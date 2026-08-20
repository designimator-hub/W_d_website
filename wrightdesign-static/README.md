# WRIGHT DESIGN llc — 静的サイト / Static site

Squarespace から移行するための、素の HTML/CSS/JS 一式です。
ビルドツールもデータベースも不要で、`public_html/` の中身をサーバーに
アップロードすればそのまま動きます。

A plain HTML/CSS/JS replacement for the Squarespace site. No build tool and no
database at runtime — upload the contents of `public_html/` and it runs.

---

## 1. 何が入っているか / What's here

```
wrightdesign-static/
├── public_html/            ← ★ この中身をサーバーの公開ディレクトリへ
│   ├── index.html              日本語トップ
│   ├── about.html              ABOUT
│   ├── works.html              WORKS（一覧）
│   ├── client-portal.html      CLIENT PORTAL
│   ├── contact.html            CONTACT
│   ├── privacy.html            プライバシーポリシー
│   ├── 404.html                エラーページ
│   ├── works/                  実績の個別ページ（6件）
│   ├── en/                     英語版（同じ構成一式）
│   ├── assets/
│   │   ├── css/style.css       すべてのスタイル（1ファイル）
│   │   ├── js/main.js          すべての挙動（1ファイル）
│   │   ├── fonts/              自己ホストに切り替える場合のみ使用
│   │   └── img/                画像（README に差し替え手順）
│   ├── contact-send.php        お問い合わせ送信処理（任意・削除可）
│   ├── .htaccess               Apache 用の設定とセキュリティヘッダー
│   ├── robots.txt / sitemap.xml / site.webmanifest / favicon.svg
├── private/                ← ★ public_html と同じ階層へ（Web非公開）
├── server-config/
│   └── nginx.conf.example      nginx を使う場合の設定例
├── build.py                    HTML を生成するスクリプト
├── validate.py                 公開前チェック
└── tools/make_icons.py         アイコン画像の生成
```

日本語版がサイトのルート（`/`）、英語版が `/en/` にあります。
すべてのページに日英の切り替えリンクと `hreflang` を設定済みです。

---

## 2. アップロード手順 / Deploying

1. FTP / SFTP / ファイルマネージャでサーバーに接続します。
2. **`public_html/` の中身**（フォルダごとではなく中身）を、公開ディレクトリに
   アップロードします。ホストによって名前が異なります：
   `public_html` / `www` / `htdocs` / `web`。
3. `private/` フォルダを、公開ディレクトリの **ひとつ上の階層** に置きます。

   ```
   /home/アカウント名/
     ├── private/          ← 非公開
     └── public_html/      ← 公開ディレクトリ
   ```
4. 隠しファイルの `.htaccess` も忘れずにアップロードしてください
   （FTP クライアントの「隠しファイルを表示」を有効に）。
5. ブラウザで表示を確認します。

これだけです。データベースの設定も、パーミッションの変更も不要です
（`private/ratelimit/` だけは Web サーバーから書き込みできる必要があります）。

### nginx の場合

`.htaccess` は Apache 専用です。nginx のホストでは
`server-config/nginx.conf.example` を参考にサーバーブロックを設定してください。
同じセキュリティヘッダーを nginx 用に書き直したものが入っています。

---

## 2.5 デザインを完成させるために必要なもの / To finish the look

レイアウト・配色・構成はライブサイトに合わせてあります。
書体（Inter / Lora）は Google Fonts から読み込み済みです。
以下の2点を入れると、見た目が完成します。

アップロードいただいた画像を反映済みです。現在プレースホルダーは
**1点も残っていません**（`python3 validate.py` の警告 0 件）。

反映した内容：

| 箇所 | 使用ファイル |
|---|---|
| ヘッダーのロゴ | `logo-wd-ja.webp`（日本語版） / `logo-wd-en.webp`（英語版） |
| トップのメインビジュアル | `hero.webp`（Lost Lands のイラスト） |
| クライアントロゴ 13点 | `logos/` |
| トップの3パネル | アニコム / The Brighton Miracle / Player of the Match |
| WORKS 6件のカバー | `works/` |
| Lost Lands のギャラリー 6点 | `works/lost-lands-*` |
| ABOUT のポートレート | `about/portrait.jpg` |

まだ使っていない画像が **161点** あります。プロジェクトごとの推測を
[`assets/img/UNASSIGNED.md`](public_html/assets/img/UNASSIGNED.md) にまとめました。
どのプロジェクトのものか教えていただければ、該当ページに組み込みます。

---

## 3. 公開前に必ず変更する箇所 / Change these before going live

| ファイル | 箇所 | 内容 |
|---|---|---|
| `build.py` | `SITE_ORIGIN` | 本番のドメイン（`https://…`）。canonical と sitemap に使われます |
| `build.py` | `EMAIL_HOST` / `EMAIL_USER` | 表示するメールアドレス |
| `public_html/contact-send.php` | `MAIL_TO` / `MAIL_FROM` / `ALLOWED_HOSTS` | 送信先と許可ドメイン |
| `public_html/.htaccess` | 2章の www / apex の向き | どちらを正規URLにするか |
| `public_html/robots.txt` | `Sitemap:` | 本番ドメイン |

`build.py` を変更したあとは、必ず再生成してください：

```bash
python3 build.py      # HTML を書き出す
python3 validate.py   # リンク切れ・CSP 違反などを検査
```

---

## 4. 内容を編集するには / Editing the content

**HTML を直接編集しても構いません。** その場合 `build.py` は使わないでください
（次に実行したとき上書きされます）。

日英2言語ぶんを一度に更新したい場合は `build.py` を編集するのが安全です。

- 文章 … `build.py` 内の各 `*_body()` 関数
- 実績の追加 … `WORKS` リストに1項目追加して `python3 build.py`
- サービス項目 … `SERVICES` リスト
- 経歴 … `CV_ROLES` / `CV_EDU` / `CV_CERTS`
- 色・文字サイズ … `public_html/assets/css/style.css` 冒頭の「1. Design tokens」

### 画像

`public_html/assets/img/README.md` に、必要なファイル名とサイズの一覧があります。
**指定のパスに画像を置くだけで、プレースホルダーは自動的に消えます。**
HTML を書き換える必要はありません。

---

## 5. お問い合わせフォーム / The contact form

`contact-send.php` は PHP が動くサーバーでのみ必要です。

**PHP を使わない場合** — `contact-send.php` を削除し、`contact.html` と
`en/contact.html` の `<form>…</form>` を消してください。メールアドレスの
リンクだけが残り、他は問題なく動作します。

**使う場合** — ファイル冒頭の設定4項目を書き換えてください。
`ALLOWED_HOSTS` に本番のホスト名が入っていないと、すべての送信が拒否されます。

送信テストのあと、`private/ratelimit/` にファイルが作られていることを確認すると、
レート制限が機能していることがわかります。

---

## 6. セキュリティ / Security

詳細は [`SECURITY.md`](SECURITY.md) を参照してください。要点：

- 外部ドメインへの通信がゼロ。フォント・スクリプト・解析タグを一切読み込みません
- そのため CSP を `default-src 'none'` まで絞れています（`unsafe-inline` なし）
- トラッキング Cookie なし、`localStorage` の使用なし
- HTTPS 強制、HSTS、クリックジャッキング・MIME スニッフィング対策を `.htaccess` に同梱
- フォームは Origin 検証・ボットトラップ・レート制限・ヘッダーインジェクション対策つき

---

## 7. 動作要件 / Requirements

- **サーバー**: 静的ファイルを配信できれば何でも可（Apache / nginx / IIS）
- **PHP**: お問い合わせフォームを使う場合のみ。PHP 7.4 以上
- **ブラウザ**: Chrome / Safari / Firefox / Edge の現行版。
  JavaScript を切っても全ページ・全文章が読め、リンクも動作します
- **フォント**: 欧文は Inter / Lora を Google Fonts から読み込み。
  和文は端末内蔵のフォント（游ゴシック、ヒラギノ角ゴ、Noto Sans JP など）を使用するため、
  日本語のための追加読み込みは発生しません。
  外部通信を無くしたい場合は `assets/fonts/README.md` の自己ホスト手順を参照
