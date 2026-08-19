#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Static site generator for WRIGHT DESIGN llc.

Emits plain, dependency-free HTML into public_html/. There is no runtime
framework: the output is exactly what gets uploaded to the server. This script
exists only so the Japanese and English trees cannot drift apart.

    python3 build.py

Everything it writes is deterministic; re-running it is safe.
"""

from __future__ import annotations

import html
import pathlib
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT / "public_html"

SITE_ORIGIN = "https://wrightdesign.co.jp"   # <- change if the domain differs
BUILD_YEAR = "2026"

# ---------------------------------------------------------------------------
# Shared data
# ---------------------------------------------------------------------------

COMPANY = "WRIGHT DESIGN llc"
EMAIL_USER = "info"
EMAIL_HOST = "wrightdesign.co.jp"           # <- change if the address differs

ADDRESS_JA = "〒160-0023<br>東京都新宿区西新宿 7-21-16<br>菊屋ビル 2F"
ADDRESS_EN = "Kikuya Bldg. 2F<br>7-21-16 Nishi-Shinjuku<br>Shinjuku-ku, Tokyo 160-0023 Japan"

NAV = {
    "ja": [
        ("index.html", "ホーム"),
        ("works.html", "実績"),
        ("about.html", "私たちについて"),
        ("resume.html", "経歴"),
        ("contact.html", "お問い合わせ"),
    ],
    "en": [
        ("index.html", "Home"),
        ("works.html", "Works"),
        ("about.html", "About"),
        ("resume.html", "CV"),
        ("contact.html", "Contact"),
    ],
}

UI = {
    "ja": {
        "skip": "本文へスキップ",
        "menu": "メニューを開閉する",
        "brand_sub": "東京｜クリエイティブディレクション",
        "foot_studio": "スタジオ",
        "foot_nav": "サイトマップ",
        "foot_contact": "お問い合わせ",
        "foot_legal": "法務",
        "privacy": "プライバシーポリシー",
        "rights": "All rights reserved.",
        "back_home": "ホームへ戻る",
    },
    "en": {
        "skip": "Skip to main content",
        "menu": "Toggle menu",
        "brand_sub": "Tokyo｜Creative Direction",
        "foot_studio": "Studio",
        "foot_nav": "Sitemap",
        "foot_contact": "Contact",
        "foot_legal": "Legal",
        "privacy": "Privacy Policy",
        "rights": "All rights reserved.",
        "back_home": "Back to home",
    },
}


def esc(s: str) -> str:
    return html.escape(s, quote=True)


# ---------------------------------------------------------------------------
# Layout
# ---------------------------------------------------------------------------

def head_block(lang, page, title, description, body):
    """Assemble one complete HTML document."""
    ui = UI[lang]
    base = "" if lang == "ja" else "../"       # prefix from /en/ back to root
    self_dir = "" if lang == "ja" else "en/"
    assets = base + "assets/"

    # Canonical + hreflang pair
    canonical = f"{SITE_ORIGIN}/{self_dir}{page}"
    alt_ja = f"{SITE_ORIGIN}/{page}"
    alt_en = f"{SITE_ORIGIN}/en/{page}"

    # Language switch links point at the same page in the other tree
    if lang == "ja":
        ja_href, en_href = page, f"en/{page}"
    else:
        ja_href, en_href = f"../{page}", page

    nav_items = "\n".join(
        '          <li><a class="nav__link" href="{href}"{cur}>{label}</a></li>'.format(
            href=(href if lang == "ja" else href),
            cur=' aria-current="page"' if href == page else "",
            label=esc(label),
        )
        for href, label in NAV[lang]
    )

    footer_nav = "\n".join(
        f'            <li><a href="{href}">{esc(label)}</a></li>'
        for href, label in NAV[lang]
    )

    address = ADDRESS_JA if lang == "ja" else ADDRESS_EN
    site_name = COMPANY if lang == "en" else COMPANY

    return f"""<!DOCTYPE html>
<html lang="{'ja' if lang == 'ja' else 'en'}" dir="ltr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<meta name="author" content="{esc(COMPANY)}">
<meta name="robots" content="index, follow">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#f6f4f1" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#101014" media="(prefers-color-scheme: dark)">
<link rel="canonical" href="{canonical}">
<link rel="alternate" hreflang="ja" href="{alt_ja}">
<link rel="alternate" hreflang="en" href="{alt_en}">
<link rel="alternate" hreflang="x-default" href="{alt_ja}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{esc(site_name)}">
<meta property="og:locale" content="{'ja_JP' if lang == 'ja' else 'en_US'}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{SITE_ORIGIN}/assets/img/og-image.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{base}favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{assets}img/apple-touch-icon.png">
<link rel="manifest" href="{base}site.webmanifest">
<link rel="stylesheet" href="{assets}css/style.css">
<script src="{assets}js/main.js" defer></script>
</head>
<body>
<a class="skip-link" href="#main">{esc(ui['skip'])}</a>

<header class="site-header">
  <div class="shell site-header__inner">
    <a class="brand" href="{'index.html' if lang == 'ja' else 'index.html'}">
      <span class="lat">WRIGHT<span class="brand__mark">·</span>DESIGN</span>
      <span class="brand__sub">{esc(ui['brand_sub'])}</span>
    </a>

    <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav" aria-label="{esc(ui['menu'])}">
      <span class="nav-toggle__bar" aria-hidden="true"></span>
      <span class="nav-toggle__bar" aria-hidden="true"></span>
      <span class="nav-toggle__bar" aria-hidden="true"></span>
    </button>

    <nav class="nav" id="site-nav">
      <ul class="nav__list">
{nav_items}
      </ul>
      <div class="lang lat">
        <a href="{ja_href}" hreflang="ja"{' aria-current="true"' if lang == 'ja' else ''}>JA</a>
        <a href="{en_href}" hreflang="en"{' aria-current="true"' if lang == 'en' else ''}>EN</a>
      </div>
    </nav>
  </div>
</header>

<main id="main">
{body}
</main>

<footer class="site-footer">
  <div class="shell">
    <div class="site-footer__grid">
      <div>
        <h2 class="site-footer__title">{esc(ui['foot_studio'])}</h2>
        <p class="lat u-footer-brand">WRIGHT<span class="brand__mark">·</span>DESIGN llc</p>
        <address>{address}</address>
      </div>
      <div>
        <h2 class="site-footer__title">{esc(ui['foot_nav'])}</h2>
        <ul class="footer-list">
{footer_nav}
        </ul>
      </div>
      <div>
        <h2 class="site-footer__title">{esc(ui['foot_contact'])}</h2>
        <ul class="footer-list">
          <li><a class="lat" href="mailto:{EMAIL_USER}@{EMAIL_HOST}">{EMAIL_USER}@{EMAIL_HOST}</a></li>
          <li><a href="contact.html">{esc('お問い合わせフォーム' if lang == 'ja' else 'Contact form')}</a></li>
        </ul>
      </div>
      <div>
        <h2 class="site-footer__title">{esc(ui['foot_legal'])}</h2>
        <ul class="footer-list">
          <li><a href="privacy.html">{esc(ui['privacy'])}</a></li>
        </ul>
      </div>
    </div>
    <div class="site-footer__base">
      <p class="lat u-m-0">&copy; {BUILD_YEAR} {esc(COMPANY)}. {esc(ui['rights'])}</p>
      <p class="u-m-0">{esc('東京・新宿' if lang == 'ja' else 'Shinjuku, Tokyo')}</p>
    </div>
  </div>
</footer>
</body>
</html>
"""


# ---------------------------------------------------------------------------
# Works
# ---------------------------------------------------------------------------
# NOTE: titles are the real, publicly known clients. The one-line descriptions
# are neutral placeholders — replace them with the project copy from the
# Squarespace site, and drop the matching photograph into
# public_html/assets/img/works/<slug>.jpg
WORKS = [
    dict(slug="anicom", cat="spatial",
         ja_cat="ブランディング／空間", en_cat="Branding / Spatial",
         ja_title="アニコム ホールディングス",
         en_title="Anicom Holdings",
         ja_desc="インハウスデザイン部門の立ち上げから、ブランド設計、トーン＆マナー、プロダクトデザインまでを統括。オフィス6拠点とテーマ性のある施設3拠点の設計・施工調整を担当。",
         en_desc="Founded and led the in-house design department: brand system, tone and manner, and product design. Designed and coordinated construction of six offices and three themed locations."),
    dict(slug="rugby-world-cup-2019", cat="advertising",
         ja_cat="広告", en_cat="Advertising",
         ja_title="ラグビーワールドカップ 2019",
         en_title="Rugby World Cup 2019",
         ja_desc="大会に関わる広告クリエイティブおよびプロダクションデザイン。",
         en_desc="Advertising creative and production design around the tournament."),
    dict(slug="mastercard", cat="advertising",
         ja_cat="広告", en_cat="Advertising",
         ja_title="Mastercard",
         en_title="Mastercard",
         ja_desc="キャンペーンに向けたコンセプトデザインおよび制作サポート。",
         en_desc="Concept design and production support for campaign work."),
    dict(slug="bento-labs", cat="product",
         ja_cat="プロダクト", en_cat="Product",
         ja_title="Bento Labs",
         en_title="Bento Labs",
         ja_desc="プロダクト開発におけるデザインとプロトタイピング。",
         en_desc="Design and prototyping for product development."),
    dict(slug="syn-world", cat="interactive",
         ja_cat="インタラクティブ", en_cat="Interactive",
         ja_title="Syn World",
         en_title="Syn World",
         ja_desc="インタラクティブ体験のためのコンセプトおよびビジュアル開発。",
         en_desc="Concept and visual development for interactive experiences."),
    dict(slug="miracle-films", cat="film",
         ja_cat="映画・映像", en_cat="Film",
         ja_title="Miracle Films",
         en_title="Miracle Films",
         ja_desc="コンセプトアート、絵コンテ、タイトル、コンポジットなどの映像制作。",
         en_desc="Concept art, storyboards, titles and compositing."),
    dict(slug="eastpool-films", cat="film",
         ja_cat="映画・映像", en_cat="Film",
         ja_title="Eastpool Films",
         en_title="Eastpool Films",
         ja_desc="インディペンデント映画におけるエフェクトおよびプロダクションデザイン。",
         en_desc="Effects and production design for independent film."),
    dict(slug="tokyo-disneyland", cat="themed",
         ja_cat="テーマエンターテインメント", en_cat="Themed Entertainment",
         ja_title="東京ディズニーランド",
         en_title="Tokyo Disneyland",
         ja_desc="オンステージ・アートプロダクションのアーティストとして2年間従事。",
         en_desc="Two years as an on-stage art production artist in the park.")
]

FILTERS = [
    ("all", "すべて", "All"),
    ("advertising", "広告", "Advertising"),
    ("film", "映画・映像", "Film"),
    ("themed", "テーマエンターテインメント", "Themed"),
    ("spatial", "空間", "Spatial"),
    ("product", "プロダクト", "Product"),
    ("interactive", "インタラクティブ", "Interactive"),
]


def work_cards(lang, limit=None, base=""):
    items = WORKS if limit is None else WORKS[:limit]
    out = []
    for w in items:
        cat = w["ja_cat"] if lang == "ja" else w["en_cat"]
        title = w["ja_title"] if lang == "ja" else w["en_title"]
        desc = w["ja_desc"] if lang == "ja" else w["en_desc"]
        out.append(f"""        <article class="work-card reveal" data-cat="{w['cat']}">
          <figure class="media" data-label="{esc(title)}">
            <img src="{base}assets/img/works/{w['slug']}.jpg" alt="{esc(title)}" loading="lazy" decoding="async" width="1200" height="864">
          </figure>
          <div class="work-card__body">
            <p class="work-card__cat">{esc(cat)}</p>
            <h3 class="work-card__title">{esc(title)}</h3>
            <p class="work-card__desc">{esc(desc)}</p>
          </div>
        </article>""")
    return "\n".join(out)


SERVICES = [
    ("01", "クリエイティブディレクション", "Creative Direction",
     "プロジェクトの核となる考え方を定義し、アウトプット全体のトーン＆マナーを設計します。スタイルガイドとデザインボードによって、チーム全体の視覚表現に一貫性を与えます。",
     "Define the idea at the centre of a project and set the tone and manner for everything that comes out of it, held together by style guides and design boards."),
    ("02", "プロダクションデザイン", "Production Design",
     "撮影・展示・空間体験のための美術設計。図面、素材選定、現場での監修までを一貫して担当します。",
     "Art direction and set design for shoots, exhibitions and spatial experiences — drawings, materials, and supervision on site."),
    ("03", "プロトタイピング", "Prototyping",
     "アイデアを早い段階で実物にして検証します。見た目だけでなく、動作や構造まで含めて確かめます。",
     "Get ideas into physical form early and test them — not just how they look, but how they move and hold together."),
    ("04", "ファブリケーション（造形・製作）", "Fabrication",
     "3Dプリント、切削、造形、塗装。デジタル製造と手仕事の両方を用いて実物を仕上げます。",
     "3D printing, machining, sculpting and finishing — digital manufacturing and hand skills used side by side."),
    ("05", "CGI・ビジュアル開発", "CGI & Visual Development",
     "コンセプトアート、絵コンテ、コンポジット、CG。企画を伝えるためのイメージと映像を制作します。",
     "Concept art, storyboards, compositing and CG — the images that let a project be understood before it exists."),
    ("06", "実写・特殊効果サポート", "Practical & Special Effects",
     "カメラ内特殊効果（in-camera SFX）やアニマトロニクスなど、撮影現場で成立する仕掛けを設計・製作します。",
     "In-camera special effects and animatronics: rigs designed and built to work on the day, on set."),
]

CLIENTS = ["Anicom Holdings", "Mastercard", "Rugby World Cup 2019", "Bento Labs",
           "Syn World", "Miracle Films", "Eastpool Films", "Tokyo Disneyland"]


# ---------------------------------------------------------------------------
# Page bodies
# ---------------------------------------------------------------------------

def cta_block(lang):
    if lang == "ja":
        return """
<section class="cta">
  <div class="shell split u-items-center">
    <div>
      <p class="eyebrow">CONTACT</p>
      <h2 class="h2">企画の段階から、<br>ご相談ください。</h2>
    </div>
    <div>
      <p class="lead">つくり方が決まる前の、まだ形になっていない段階からお声がけいただくのがいちばん効果的です。スケジュール、前提条件、ご予算に合わせて、実現可能な進め方をご提案します。</p>
      <p class="u-mt-md"><a class="btn" href="contact.html">お問い合わせ <span class="btn__arrow" aria-hidden="true">→</span></a></p>
    </div>
  </div>
</section>"""
    return """
<section class="cta">
  <div class="shell split u-items-center">
    <div>
      <p class="eyebrow">CONTACT</p>
      <h2 class="h2">Bring us in<br>while it is still an idea.</h2>
    </div>
    <div>
      <p class="lead">The most useful time to talk is before the method is fixed. Tell us the schedule, the constraints and the budget, and we will come back with a way to actually make it.</p>
      <p class="u-mt-md"><a class="btn" href="contact.html">Get in touch <span class="btn__arrow" aria-hidden="true">&rarr;</span></a></p>
    </div>
  </div>
</section>"""


def home_body(lang, base=""):
    if lang == "ja":
        services = "\n".join(
            f"""      <article class="card reveal">
        <p class="card__num lat">{n}</p>
        <h3 class="card__title">{esc(ja)}</h3>
        <p class="card__text">{esc(dja)}</p>
      </article>""" for n, ja, en, dja, den in SERVICES)
        clients = "\n".join(f'      <li class="lat">{esc(c)}</li>' for c in CLIENTS)
        return f"""
<section class="hero">
  <div class="shell hero__inner">
    <p class="eyebrow">Tokyo — Creative Direction &amp; Production Design</p>
    <h1 class="display hero__title">つくることを前提に、<br><span class="accent">デザインする。</span></h1>
    <p class="lead hero__lead">{esc(COMPANY)} は、東京・新宿を拠点とするクリエイティブスタジオです。コンセプト設計、デザイン、エンジニアリング、そして実際に手を動かす造形までを、ひとつの制作プロセスとしてつなぎます。</p>
    <p class="hero__actions">
      <a class="btn" href="works.html">実績を見る <span class="btn__arrow" aria-hidden="true">→</span></a>
      <a class="btn btn--ghost" href="contact.html">お問い合わせ</a>
    </p>
    <ul class="hero__meta">
      <li>拠点：東京・新宿</li>
      <li>広告・映画・空間・プロダクト</li>
      <li>日本語 / English</li>
    </ul>
  </div>
</section>

<section class="section">
  <div class="shell split">
    <div class="reveal">
      <p class="eyebrow">Approach</p>
      <h2 class="h2">「どうつくるか」を、<br>いちばん最初に考える。</h2>
    </div>
    <div class="reveal">
      <p class="lead">広告、映画、テーマエンターテインメント、インタラクティブ体験、プロダクト開発。領域は異なっても、私たちの進め方は一貫しています。企画の初期段階から実制作の条件を織り込むことで、絵に描いただけで終わらない設計になります。</p>
      <p class="lead">撮影、展示、空間体験、そして実写の特殊効果まで。品質と実行可能性の両方を、同じテーブルの上で扱います。</p>
    </div>
  </div>
</section>

<section class="section section--tint">
  <div class="shell">
    <div class="section-head reveal">
      <p class="eyebrow">Services</p>
      <h2 class="h1 section-head__title">提供するもの</h2>
      <p class="lead">コンセプトから実物まで、必要な範囲でご一緒します。</p>
    </div>
    <div class="cards">
{services}
    </div>
  </div>
</section>

<section class="section">
  <div class="shell">
    <div class="section-head reveal">
      <p class="eyebrow">Selected Works</p>
      <h2 class="h1 section-head__title">実績</h2>
    </div>
    <div class="works-grid works-grid--featured">
{work_cards(lang, limit=4, base=base)}
    </div>
    <p class="u-mt-xl"><a class="link" href="works.html">すべての実績を見る <span aria-hidden="true">→</span></a></p>
  </div>
</section>

<section class="section section--tint">
  <div class="shell">
    <div class="section-head reveal">
      <p class="eyebrow">Clients</p>
      <h2 class="h2 section-head__title">これまでのクライアント</h2>
    </div>
    <ul class="clients reveal">
{clients}
    </ul>
  </div>
</section>
{cta_block(lang)}"""

    services = "\n".join(
        f"""      <article class="card reveal">
        <p class="card__num lat">{n}</p>
        <h3 class="card__title">{esc(en)}</h3>
        <p class="card__text">{esc(den)}</p>
      </article>""" for n, ja, en, dja, den in SERVICES)
    clients = "\n".join(f'      <li class="lat">{esc(c)}</li>' for c in CLIENTS)
    return f"""
<section class="hero">
  <div class="shell hero__inner">
    <p class="eyebrow">Tokyo — Creative Direction &amp; Production Design</p>
    <h1 class="display hero__title">Designed with<br><span class="accent">making in mind.</span></h1>
    <p class="lead hero__lead">{esc(COMPANY)} is a creative studio in Shinjuku, Tokyo, connecting concept, design, engineering and hands-on fabrication in one production-minded process.</p>
    <p class="hero__actions">
      <a class="btn" href="works.html">See the work <span class="btn__arrow" aria-hidden="true">&rarr;</span></a>
      <a class="btn btn--ghost" href="contact.html">Get in touch</a>
    </p>
    <ul class="hero__meta">
      <li>Based in Shinjuku, Tokyo</li>
      <li>Advertising / Film / Spatial / Product</li>
      <li>English &amp; Japanese</li>
    </ul>
  </div>
</section>

<section class="section">
  <div class="shell split">
    <div class="reveal">
      <p class="eyebrow">Approach</p>
      <h2 class="h2">How it gets built<br>is the first question.</h2>
    </div>
    <div class="reveal">
      <p class="lead">Advertising, film, themed entertainment, interactive experiences, product development — the fields differ, the method does not. Bringing the realities of production into the earliest stage of a project is what keeps a design from stopping at the drawing.</p>
      <p class="lead">Across shoots, exhibitions, spatial experiences and practical effects, quality and executability sit on the same table.</p>
    </div>
  </div>
</section>

<section class="section section--tint">
  <div class="shell">
    <div class="section-head reveal">
      <p class="eyebrow">Services</p>
      <h2 class="h1 section-head__title">What we do</h2>
      <p class="lead">From concept through to the finished object — at whatever depth a project needs.</p>
    </div>
    <div class="cards">
{services}
    </div>
  </div>
</section>

<section class="section">
  <div class="shell">
    <div class="section-head reveal">
      <p class="eyebrow">Selected Works</p>
      <h2 class="h1 section-head__title">Works</h2>
    </div>
    <div class="works-grid works-grid--featured">
{work_cards(lang, limit=4, base=base)}
    </div>
    <p class="u-mt-xl"><a class="link" href="works.html">View all work <span aria-hidden="true">&rarr;</span></a></p>
  </div>
</section>

<section class="section section--tint">
  <div class="shell">
    <div class="section-head reveal">
      <p class="eyebrow">Clients</p>
      <h2 class="h2 section-head__title">Selected clients</h2>
    </div>
    <ul class="clients reveal">
{clients}
    </ul>
  </div>
</section>
{cta_block(lang)}"""


def works_body(lang, base=""):
    chips = "\n".join(
        f'      <button class="filter" type="button" data-filter="{key}" aria-pressed="{"true" if key == "all" else "false"}">{esc(ja if lang == "ja" else en)}</button>'
        for key, ja, en in FILTERS)

    if lang == "ja":
        head = """
<section class="page-head">
  <div class="shell">
    <p class="eyebrow">Works</p>
    <h1 class="h1 page-head__title">実績</h1>
    <p class="lead">広告、映画、テーマエンターテインメント、空間デザイン、プロダクト開発、プロトタイプ製作。分野をまたいで手がけてきた仕事の一部をご紹介します。</p>
  </div>
</section>"""
    else:
        head = """
<section class="page-head">
  <div class="shell">
    <p class="eyebrow">Works</p>
    <h1 class="h1 page-head__title">Selected work</h1>
    <p class="lead">Film, advertising, theme parks, spatial design, product development and prototype fabrication — a selection of projects across the fields we work in.</p>
  </div>
</section>"""

    return f"""{head}

<section class="section">
  <div class="shell">
    <!-- The filter bar stays hidden until JS confirms it can drive it, so the
         full list is always present for search engines and no-JS visitors. -->
    <div class="filters" hidden>
{chips}
    </div>
    <p class="visually-hidden" id="filter-status" role="status" aria-live="polite"></p>

    <!-- TODO: replace the one-line descriptions with the real project copy,
         and add photography at assets/img/works/<slug>.jpg -->
    <div class="works-grid works-grid--featured" data-filterable>
{work_cards(lang, base=base)}
    </div>
  </div>
</section>
{cta_block(lang)}"""


def about_body(lang, base=""):
    if lang == "ja":
        return f"""
<section class="page-head">
  <div class="shell">
    <p class="eyebrow">About</p>
    <h1 class="h1 page-head__title">私たちについて</h1>
    <p class="lead">{esc(COMPANY)} は、東京・新宿にあるデザインコンサルティング／プロダクションスタジオです。考えることと、つくることを分けません。</p>
  </div>
</section>

<section class="section">
  <div class="shell split">
    <figure class="media reveal u-portrait" data-label="Portrait">
      <img src="{base}assets/img/about/portrait.jpg" alt="ジェームス・ライト" loading="lazy" decoding="async" width="900" height="1080">
    </figure>
    <div class="reveal">
      <p class="eyebrow">Founder &amp; Creative Director</p>
      <h2 class="h1 u-mb-md">ジェームス・ライト<br><span class="lat muted u-name-latin">JAMES WRIGHT</span></h2>
      <p class="lead">ディズニーパークス、東京ディズニーランドでのオンステージ・アートプロダクション、映画、空間デザイン、造形・製作、そして先端製造まで。異なる現場を横断してきた経験が、そのまま制作の引き出しになっています。</p>
      <p class="lead">1992年、ノースカロライナ大学チャペルヒル校の Radio, Television and Motion Picture Institute に参加。1996年にノースカロライナ大学グリーンズボロ校を卒業し、英語学およびコミュニケーション学の学士号を取得しました。</p>
      <p class="lead">2000年に東京ディズニーランドへ異動し、オンステージのアーティストとして2年間従事。2004年に結婚し、以降は東京を拠点に活動しています。</p>
      <p class="lead">2021年には MIT xPRO の「Additive Manufacturing for Innovative Design and Production（3Dプリンティング）」修了証を取得。ディズニー・イマジニアの Luc Steadman 氏のもとでテーマパークデザインを、ピクサーのアートディレクター Anthony Christov 氏のもとでビジュアルデベロップメントとアートディレクションを学びました。Stan Winston Character Arts では、クリーチャーデザイン、造形・製作、プロダクションデザイン、アニマトロニクスデザイン、カメラ内特殊効果を修めています。</p>
      <p class="lead">アニコム ホールディングスでは、コンサルタントとして関わった後、2009年から専任としてインハウスデザイン部門を立ち上げました。現在もブランディング、ソフトウェア開発、プロダクトデザインの3チームをメンタリングしています。ディズニーのアニメーター Derek Thompson 氏とポッドキャスト「Random Fandom」の共同ホストも務めています。</p>
    </div>
  </div>
</section>

<section class="section section--tint">
  <div class="shell">
    <div class="section-head reveal">
      <p class="eyebrow">Studio</p>
      <h2 class="h1 section-head__title">スタジオ概要</h2>
    </div>
    <dl class="facts reveal">
      <div class="facts__row"><dt class="facts__key">名称</dt><dd class="facts__val lat">{esc(COMPANY)}</dd></div>
      <div class="facts__row"><dt class="facts__key">所在地</dt><dd class="facts__val">{ADDRESS_JA.replace('<br>', ' ')}</dd></div>
      <div class="facts__row"><dt class="facts__key">代表</dt><dd class="facts__val">ジェームス・ライト（Creative Director / Production Designer）</dd></div>
      <div class="facts__row"><dt class="facts__key">事業内容</dt><dd class="facts__val">クリエイティブディレクション、プロダクションデザイン、プロトタイピング、ファブリケーション、CGI、実写・特殊効果サポート</dd></div>
      <div class="facts__row"><dt class="facts__key">対応領域</dt><dd class="facts__val">広告／映画・映像／テーマエンターテインメント／インタラクティブ体験／プロダクト開発／空間デザイン</dd></div>
      <div class="facts__row"><dt class="facts__key">対応言語</dt><dd class="facts__val">日本語・英語</dd></div>
    </dl>
  </div>
</section>
{cta_block(lang)}"""

    return f"""
<section class="page-head">
  <div class="shell">
    <p class="eyebrow">About</p>
    <h1 class="h1 page-head__title">About the studio</h1>
    <p class="lead">{esc(COMPANY)} is a design consulting and production studio in Shinjuku, Tokyo. Thinking and making are not separate jobs here.</p>
  </div>
</section>

<section class="section">
  <div class="shell split">
    <figure class="media reveal u-portrait" data-label="Portrait">
      <img src="{base}assets/img/about/portrait.jpg" alt="James Wright" loading="lazy" decoding="async" width="900" height="1080">
    </figure>
    <div class="reveal">
      <p class="eyebrow">Founder &amp; Creative Director</p>
      <h2 class="h1 lat u-mb-md">James Wright</h2>
      <p class="lead">Experience from Disney Parks, on-stage art production at Tokyo Disneyland, film, spatial design, fabrication and advanced manufacturing — different rooms, one accumulated toolkit.</p>
      <p class="lead">In 1992 he attended UNC Chapel Hill's Radio, Television and Motion Picture Institute, and in 1996 graduated from the University of North Carolina at Greensboro with a BA in English and Communication.</p>
      <p class="lead">He transferred to Tokyo Disneyland in 2000 and worked as an on-stage artist for two years. He married in 2004 and has been based in Tokyo since.</p>
      <p class="lead">In 2021 he received a certificate from MIT xPRO in Additive Manufacturing for Innovative Design and Production (3D printing). He studied theme-park design under Disney Imagineer Luc Steadman, and visual development and art direction under Pixar art director Anthony Christov. At Stan Winston Character Arts he studied creature design, fabrication, production design, animatronic design and in-camera special effects.</p>
      <p class="lead">At Anicom Holdings he began as a consultant before joining exclusively in 2009 to build the in-house design department, and still mentors three teams across branding, software development and product design. He also co-hosts the podcast <em>Random Fandom</em> with Disney animator Derek Thompson.</p>
    </div>
  </div>
</section>

<section class="section section--tint">
  <div class="shell">
    <div class="section-head reveal">
      <p class="eyebrow">Studio</p>
      <h2 class="h1 section-head__title">Details</h2>
    </div>
    <dl class="facts reveal">
      <div class="facts__row"><dt class="facts__key">Name</dt><dd class="facts__val lat">{esc(COMPANY)}</dd></div>
      <div class="facts__row"><dt class="facts__key">Address</dt><dd class="facts__val">{ADDRESS_EN.replace('<br>', ', ')}</dd></div>
      <div class="facts__row"><dt class="facts__key">Principal</dt><dd class="facts__val">James Wright — Creative Director / Production Designer</dd></div>
      <div class="facts__row"><dt class="facts__key">Services</dt><dd class="facts__val">Creative direction, production design, prototyping, fabrication, CGI, practical and special effects support</dd></div>
      <div class="facts__row"><dt class="facts__key">Fields</dt><dd class="facts__val">Advertising / Film / Themed entertainment / Interactive / Product development / Spatial design</dd></div>
      <div class="facts__row"><dt class="facts__key">Languages</dt><dd class="facts__val">English and Japanese</dd></div>
    </dl>
  </div>
</section>
{cta_block(lang)}"""


CV_ROLES = [
    dict(year="2009 —",
         ja_title="デザイン責任者（ブランディング／トーン＆マナー／プロダクトデザイン）",
         en_title="Head of Design — Branding, Tone & Manner, Product Design",
         ja_org="アニコム ホールディングス", en_org="Anicom Holdings",
         ja_body="コンサルタントとして関わった後、2009年に専任として参画し、インハウスデザイン部門を立ち上げ。小規模な相互会社から現在の規模へと成長する過程を支えました（年平均成長率11％、2022年の経常収益 53,022 百万円）。現在はブランディング、ソフトウェア開発、プロダクトデザインの3チーム（デザイナー、コピーライター、メディアプロデューサー、プロジェクトマネージャー）をメンタリングしています。クリエイティブ戦略を統括し、スタイルガイドとデザインボードによって全社の視覚表現を方向づけるほか、オフィス6拠点・テーマ性のある施設3拠点の設計と施工調整、各種イベント／ショーの制作も担当しました。",
         en_body="Joined as a consultant, then exclusively from 2009 to create the in-house design department, helping take the company from a small mutual to its current standing (average yearly growth 11%; 2022 recurring revenue ¥53,022mn). Mentors three teams — branding, software development and product design — spanning designers, copywriters, media producers and project managers. Leads creative strategy, producing the style guides and design boards that drive company-wide visual output, and designed and coordinated construction of six offices and three themed locations, plus multiple events and shows."),
    dict(year="2000 — 2002",
         ja_title="オンステージ・アーティスト",
         en_title="On-stage Artist",
         ja_org="東京ディズニーランド", en_org="Tokyo Disneyland",
         ja_body="ウォルト・ディズニー・ワールドでの勤務を経て2000年に東京へ異動。パークのオンステージ・アートプロダクションに2年間従事しました。",
         en_body="Transferred to Tokyo in 2000 after working as an artist in the Walt Disney World parks, spending two years in on-stage art production."),
    dict(year="Ongoing",
         ja_title="クリエイティブディレクター／プロダクションデザイナー",
         en_title="Creative Director / Production Designer",
         ja_org="WRIGHT DESIGN llc", en_org="WRIGHT DESIGN llc",
         ja_body="独立系映画のエフェクト、タイトル、コマーシャルのモーショングラフィックス、コンセプトアート、絵コンテ、コンポジットなど。CM とインディペンデント映画の双方で制作を手がけています。",
         en_body="Effects and titles for independent film, motion graphics for commercials, concept art, storyboards and compositing across both TV commercial and indie film production."),
]

CV_EDU = [
    ("2021", "MIT xPRO — Additive Manufacturing for Innovative Design and Production（3Dプリンティング）修了証",
     "MIT xPRO — Certificate, Additive Manufacturing for Innovative Design and Production (3D printing)"),
    ("1996", "ノースカロライナ大学グリーンズボロ校 — 文学士（英語学・コミュニケーション学）",
     "University of North Carolina at Greensboro — BA, English and Communication"),
    ("1992", "ノースカロライナ大学チャペルヒル校 — Radio, Television and Motion Picture Institute",
     "UNC Chapel Hill — Radio, Television and Motion Picture Institute"),
]

CV_CERTS = [
    ("テーマエンターテインメントデザイン — ディズニー・イマジニア Luc Steadman 氏に師事",
     "Themed Entertainment Design — under Disney Imagineer Luc Steadman"),
    ("ビジュアルデベロップメント／アートディレクション — ピクサー アートディレクター Anthony Christov 氏に師事",
     "Visual Development & Art Direction — under Pixar art director Anthony Christov"),
    ("クリーチャーデザイン／造形・製作 — Stan Winston Character Arts",
     "Creature Design & Fabrication — Stan Winston Character Arts"),
    ("プロダクションデザイン／アニマトロニクスデザイン — Stan Winston Character Arts",
     "Production Design & Animatronic Design — Stan Winston Character Arts"),
    ("カメラ内特殊効果（in-camera SFX）", "In-camera Special Effects"),
    ("アディティブ・マニュファクチャリング（3Dプリンティング）", "Additive Manufacturing (3D printing)"),
]


def resume_body(lang, base=""):
    ja = lang == "ja"

    roles = "\n".join(f"""      <li class="timeline__item reveal">
        <p class="timeline__year">{esc(r['year'])}</p>
        <h3 class="timeline__title">{esc(r['ja_title'] if ja else r['en_title'])}</h3>
        <p class="timeline__org">{esc(r['ja_org'] if ja else r['en_org'])}</p>
        <p class="timeline__body">{esc(r['ja_body'] if ja else r['en_body'])}</p>
      </li>""" for r in CV_ROLES)

    edu = "\n".join(f"""      <li class="timeline__item reveal">
        <p class="timeline__year">{esc(y)}</p>
        <p class="timeline__body">{esc(j if ja else e)}</p>
      </li>""" for y, j, e in CV_EDU)

    certs = "\n".join(f"      <li>{esc(j if ja else e)}</li>" for j, e in CV_CERTS)

    if ja:
        return f"""
<section class="page-head">
  <div class="shell shell--narrow">
    <p class="eyebrow">Curriculum Vitae</p>
    <h1 class="h1 page-head__title">経歴</h1>
    <p class="lead">ジェームス・ライト — クリエイティブディレクター／プロダクションデザイナー（東京）</p>
    <p class="u-mt-md"><a class="btn btn--ghost" href="contact.html">お問い合わせ</a></p>
  </div>
</section>

<section class="section">
  <div class="shell shell--narrow">
    <div class="stats reveal u-mb-xl">
      <div><p class="stat__num lat">11%</p><p class="stat__label">在籍企業の年平均成長率</p></div>
      <div><p class="stat__num lat">6 + 3</p><p class="stat__label">設計したオフィス拠点とテーマ施設</p></div>
      <div><p class="stat__num lat">3</p><p class="stat__label">メンタリングしているチーム</p></div>
    </div>

    <div class="section-head reveal">
      <p class="eyebrow">Experience</p>
      <h2 class="h2 section-head__title">職務経歴</h2>
    </div>
    <ol class="timeline">
{roles}
    </ol>
  </div>
</section>

<section class="section section--tint">
  <div class="shell shell--narrow">
    <div class="section-head reveal">
      <p class="eyebrow">Education</p>
      <h2 class="h2 section-head__title">学歴</h2>
    </div>
    <ol class="timeline">
{edu}
    </ol>
  </div>
</section>

<section class="section">
  <div class="shell shell--narrow">
    <div class="section-head reveal">
      <p class="eyebrow">Certificates</p>
      <h2 class="h2 section-head__title">修了証・専門トレーニング</h2>
    </div>
    <ul class="bullets reveal">
{certs}
    </ul>
  </div>
</section>

<section class="section section--tint">
  <div class="shell shell--narrow">
    <div class="section-head reveal">
      <p class="eyebrow">Clients</p>
      <h2 class="h2 section-head__title">主なクライアント</h2>
    </div>
    <ul class="bullets reveal">
      <li>アニコム ホールディングス（インハウスデザイン部門の立ち上げ・統括）</li>
      <li>Bento Labs</li>
      <li>Syn World</li>
      <li>Miracle Films</li>
      <li>Eastpool Films</li>
      <li>ラグビーワールドカップ 2019</li>
      <li>Mastercard</li>
    </ul>
  </div>
</section>
{cta_block(lang)}"""

    return f"""
<section class="page-head">
  <div class="shell shell--narrow">
    <p class="eyebrow">Curriculum Vitae</p>
    <h1 class="h1 page-head__title">CV</h1>
    <p class="lead">James Wright — Creative Director / Production Designer, Tokyo</p>
    <p class="u-mt-md"><a class="btn btn--ghost" href="contact.html">Get in touch</a></p>
  </div>
</section>

<section class="section">
  <div class="shell shell--narrow">
    <div class="stats reveal u-mb-xl">
      <div><p class="stat__num lat">11%</p><p class="stat__label">Average yearly growth at Anicom</p></div>
      <div><p class="stat__num lat">6 + 3</p><p class="stat__label">Offices and themed locations designed</p></div>
      <div><p class="stat__num lat">3</p><p class="stat__label">Teams currently mentored</p></div>
    </div>

    <div class="section-head reveal">
      <p class="eyebrow">Experience</p>
      <h2 class="h2 section-head__title">Experience</h2>
    </div>
    <ol class="timeline">
{roles}
    </ol>
  </div>
</section>

<section class="section section--tint">
  <div class="shell shell--narrow">
    <div class="section-head reveal">
      <p class="eyebrow">Education</p>
      <h2 class="h2 section-head__title">Education</h2>
    </div>
    <ol class="timeline">
{edu}
    </ol>
  </div>
</section>

<section class="section">
  <div class="shell shell--narrow">
    <div class="section-head reveal">
      <p class="eyebrow">Certificates</p>
      <h2 class="h2 section-head__title">Certificates &amp; training</h2>
    </div>
    <ul class="bullets reveal">
{certs}
    </ul>
  </div>
</section>

<section class="section section--tint">
  <div class="shell shell--narrow">
    <div class="section-head reveal">
      <p class="eyebrow">Clients</p>
      <h2 class="h2 section-head__title">Selected clients</h2>
    </div>
    <ul class="bullets reveal">
      <li>Anicom Holdings — founded and lead the in-house design department</li>
      <li>Bento Labs</li>
      <li>Syn World</li>
      <li>Miracle Films</li>
      <li>Eastpool Films</li>
      <li>Rugby World Cup 2019</li>
      <li>Mastercard</li>
    </ul>
  </div>
</section>
{cta_block(lang)}"""


def contact_body(lang, base=""):
    ja = lang == "ja"
    mail = f"{EMAIL_USER}@{EMAIL_HOST}"

    if ja:
        return f"""
<section class="page-head">
  <div class="shell">
    <p class="eyebrow">Contact</p>
    <h1 class="h1 page-head__title">お問い合わせ</h1>
    <p class="lead">プロジェクトのご相談、お見積り、取材のご依頼など、お気軽にご連絡ください。日本語・英語のどちらでも対応いたします。</p>
  </div>
</section>

<section class="section">
  <div class="shell split">
    <div class="reveal">
      <h2 class="h3 u-mb-sm">スタジオ</h2>
      <address class="address">
        <strong class="lat">{esc(COMPANY)}</strong><br>
        {ADDRESS_JA}
      </address>
      <p class="u-mt-sm">
        <a class="link lat" href="mailto:{mail}">{mail}</a>
      </p>
      <p class="muted u-mt-md u-small">
        ご返信は通常2〜3営業日以内に差し上げます。<br>
        お預かりした情報の取り扱いについては<a class="link" href="privacy.html">プライバシーポリシー</a>をご確認ください。
      </p>
    </div>

    <div class="reveal">
      <h2 class="h3 u-mb-md">フォームから送る</h2>

      <!-- The form posts to a same-origin PHP handler. If you are hosting
           without PHP, delete this <form> and keep the mailto link above. -->
      <form class="form" method="post" action="contact-send.php" data-guard novalidate>
        <div class="field">
          <label class="field__label" for="f-name">お名前<span class="field__req">必須</span></label>
          <input class="input" type="text" id="f-name" name="name" required maxlength="100" autocomplete="name">
        </div>
        <div class="field">
          <label class="field__label" for="f-company">会社名・団体名</label>
          <input class="input" type="text" id="f-company" name="company" maxlength="120" autocomplete="organization">
        </div>
        <div class="field">
          <label class="field__label" for="f-email">メールアドレス<span class="field__req">必須</span></label>
          <input class="input" type="email" id="f-email" name="email" required maxlength="180" autocomplete="email" inputmode="email">
        </div>
        <div class="field">
          <label class="field__label" for="f-subject">件名</label>
          <input class="input" type="text" id="f-subject" name="subject" maxlength="150">
        </div>
        <div class="field">
          <label class="field__label" for="f-message">お問い合わせ内容<span class="field__req">必須</span></label>
          <textarea class="textarea" id="f-message" name="message" required maxlength="5000"></textarea>
          <span class="field__hint">プロジェクトの概要、スケジュール、ご予算の目安をお書き添えいただけると、より具体的にご返答できます。</span>
        </div>

        <!-- Anti-spam: a bait field bots fill in, and a render timestamp the
             server uses to reject instant submissions. Both are checked
             server-side; neither replaces that check. -->
        <div class="hp" aria-hidden="true">
          <label for="f-website">Website</label>
          <input type="text" id="f-website" name="website" tabindex="-1" autocomplete="off">
        </div>
        <input type="hidden" name="form_ts" value="">

        <div>
          <button class="btn" type="submit" data-sending="送信中…">送信する <span class="btn__arrow" aria-hidden="true">→</span></button>
        </div>
        <p class="form__note">送信いただいた内容は、お問い合わせへの回答のみに使用します。第三者への提供は行いません。</p>
      </form>
    </div>
  </div>
</section>"""

    return f"""
<section class="page-head">
  <div class="shell">
    <p class="eyebrow">Contact</p>
    <h1 class="h1 page-head__title">Get in touch</h1>
    <p class="lead">Project enquiries, estimates and press requests are all welcome. We work in English and Japanese.</p>
  </div>
</section>

<section class="section">
  <div class="shell split">
    <div class="reveal">
      <h2 class="h3 u-mb-sm">Studio</h2>
      <address class="address">
        <strong class="lat">{esc(COMPANY)}</strong><br>
        {ADDRESS_EN}
      </address>
      <p class="u-mt-sm">
        <a class="link lat" href="mailto:{mail}">{mail}</a>
      </p>
      <p class="muted u-mt-md u-small">
        We normally reply within two to three business days.<br>
        See our <a class="link" href="privacy.html">privacy policy</a> for how enquiries are handled.
      </p>
    </div>

    <div class="reveal">
      <h2 class="h3 u-mb-md">Send a message</h2>

      <form class="form" method="post" action="contact-send.php" data-guard novalidate>
        <div class="field">
          <label class="field__label" for="f-name">Name<span class="field__req">required</span></label>
          <input class="input" type="text" id="f-name" name="name" required maxlength="100" autocomplete="name">
        </div>
        <div class="field">
          <label class="field__label" for="f-company">Company</label>
          <input class="input" type="text" id="f-company" name="company" maxlength="120" autocomplete="organization">
        </div>
        <div class="field">
          <label class="field__label" for="f-email">Email<span class="field__req">required</span></label>
          <input class="input" type="email" id="f-email" name="email" required maxlength="180" autocomplete="email" inputmode="email">
        </div>
        <div class="field">
          <label class="field__label" for="f-subject">Subject</label>
          <input class="input" type="text" id="f-subject" name="subject" maxlength="150">
        </div>
        <div class="field">
          <label class="field__label" for="f-message">Message<span class="field__req">required</span></label>
          <textarea class="textarea" id="f-message" name="message" required maxlength="5000"></textarea>
          <span class="field__hint">A sketch of the project, the schedule and a budget range lets us answer with something concrete.</span>
        </div>

        <div class="hp" aria-hidden="true">
          <label for="f-website">Website</label>
          <input type="text" id="f-website" name="website" tabindex="-1" autocomplete="off">
        </div>
        <input type="hidden" name="form_ts" value="">

        <div>
          <button class="btn" type="submit" data-sending="Sending&hellip;">Send message <span class="btn__arrow" aria-hidden="true">&rarr;</span></button>
        </div>
        <p class="form__note">What you send is used only to answer your enquiry. It is never passed to third parties.</p>
      </form>
    </div>
  </div>
</section>"""


def privacy_body(lang, base=""):
    if lang == "ja":
        return f"""
<section class="page-head">
  <div class="shell shell--narrow">
    <p class="eyebrow">Legal</p>
    <h1 class="h1 page-head__title">プライバシーポリシー</h1>
    <p class="lead">{esc(COMPANY)}（以下「当スタジオ」）は、お問い合わせに際してお預かりする個人情報を、以下の方針に基づいて取り扱います。</p>
  </div>
</section>

<section class="section">
  <div class="shell shell--narrow">
    <h2 class="h3 u-mb-sm">1. 取得する情報</h2>
    <p class="measure">お問い合わせフォームおよびメールを通じて、お名前、会社名・団体名、メールアドレス、お問い合わせ内容をお預かりします。加えて、サーバーの稼働記録として、アクセス日時、参照元、IPアドレス、ブラウザの種類が自動的に記録されます。</p>

    <h2 class="h3 u-mt-lg">2. 利用目的</h2>
    <p class="measure">お預かりした情報は、お問い合わせへの回答、およびご相談いただいた業務の遂行のためにのみ利用します。それ以外の目的には使用しません。</p>

    <h2 class="h3 u-mt-lg">3. 第三者提供</h2>
    <p class="measure">法令に基づく場合を除き、ご本人の同意なく第三者に個人情報を提供することはありません。</p>

    <h2 class="h3 u-mt-lg">4. クッキー・アクセス解析</h2>
    <p class="measure">当サイトはクッキーを使用しません。また、第三者による広告配信・アクセス解析のスクリプトも一切設置していません。お問い合わせフォームをご利用の場合に限り、不正送信を防ぐ目的でセッションクッキーを一時的に使用することがあります。</p>

    <h2 class="h3 u-mt-lg">5. 安全管理</h2>
    <p class="measure">当サイトは全ページを HTTPS（暗号化通信）で配信し、お預かりした情報への不正アクセス、紛失、改ざん、漏えいを防ぐために必要かつ適切な措置を講じます。</p>

    <h2 class="h3 u-mt-lg">6. 保有期間</h2>
    <p class="measure">お問い合わせの内容は、対応の完了後、業務上必要な期間を経過した時点で速やかに削除します。</p>

    <h2 class="h3 u-mt-lg">7. 開示・訂正・削除のご請求</h2>
    <p class="measure">ご本人からの個人情報の開示、訂正、利用停止、削除のご請求については、下記の連絡先までご連絡ください。速やかに対応いたします。</p>

    <h2 class="h3 u-mt-lg">8. お問い合わせ窓口</h2>
    <p class="measure">
      <strong class="lat">{esc(COMPANY)}</strong><br>
      {ADDRESS_JA}<br>
      <a class="link lat" href="mailto:{EMAIL_USER}@{EMAIL_HOST}">{EMAIL_USER}@{EMAIL_HOST}</a>
    </p>

    <p class="muted u-mt-xl u-small">最終更新：{BUILD_YEAR}年</p>
  </div>
</section>"""

    return f"""
<section class="page-head">
  <div class="shell shell--narrow">
    <p class="eyebrow">Legal</p>
    <h1 class="h1 page-head__title">Privacy policy</h1>
    <p class="lead">{esc(COMPANY)} handles the personal information you send us according to the policy below.</p>
  </div>
</section>

<section class="section">
  <div class="shell shell--narrow">
    <h2 class="h3 u-mb-sm">1. What we collect</h2>
    <p class="measure">Through the contact form and by email we receive your name, company, email address and the content of your message. Our server additionally records standard access logs: timestamp, referrer, IP address and browser type.</p>

    <h2 class="h3 u-mt-lg">2. How it is used</h2>
    <p class="measure">Only to answer your enquiry and to carry out any work that follows from it. Nothing else.</p>

    <h2 class="h3 u-mt-lg">3. Third parties</h2>
    <p class="measure">We do not share personal information with third parties without your consent, except where required by law.</p>

    <h2 class="h3 u-mt-lg">4. Cookies and analytics</h2>
    <p class="measure">This site sets no tracking cookies and loads no third-party advertising or analytics scripts. A temporary session cookie is used only while you are using the contact form, to prevent forged submissions.</p>

    <h2 class="h3 u-mt-lg">5. Security</h2>
    <p class="measure">The whole site is served over HTTPS, and we take appropriate measures to protect the information you send from unauthorised access, loss, alteration and disclosure.</p>

    <h2 class="h3 u-mt-lg">6. Retention</h2>
    <p class="measure">Enquiry content is deleted once it is no longer needed for the matter it relates to.</p>

    <h2 class="h3 u-mt-lg">7. Access, correction and deletion</h2>
    <p class="measure">To request disclosure, correction, suspension of use or deletion of your personal information, contact us at the address below and we will respond promptly.</p>

    <h2 class="h3 u-mt-lg">8. Contact</h2>
    <p class="measure">
      <strong class="lat">{esc(COMPANY)}</strong><br>
      {ADDRESS_EN}<br>
      <a class="link lat" href="mailto:{EMAIL_USER}@{EMAIL_HOST}">{EMAIL_USER}@{EMAIL_HOST}</a>
    </p>

    <p class="muted u-mt-xl u-small">Last updated: {BUILD_YEAR}</p>
  </div>
</section>"""


def notfound_body(lang, base=""):
    if lang == "ja":
        return """
<section class="hero hero--compact">
  <div class="shell hero__inner">
    <p class="eyebrow">Error 404</p>
    <h1 class="display hero__title">ページが<br><span class="accent">見つかりません。</span></h1>
    <p class="lead hero__lead">お探しのページは移動または削除された可能性があります。お手数ですが、以下のリンクからお進みください。</p>
    <p class="hero__actions">
      <a class="btn" href="/">ホームへ戻る <span class="btn__arrow" aria-hidden="true">→</span></a>
      <a class="btn btn--ghost" href="/works.html">実績を見る</a>
    </p>
  </div>
</section>"""
    return """
<section class="hero hero--compact">
  <div class="shell hero__inner">
    <p class="eyebrow">Error 404</p>
    <h1 class="display hero__title">Page<br><span class="accent">not found.</span></h1>
    <p class="lead hero__lead">The page you were looking for may have moved or been removed. Try one of the links below.</p>
    <p class="hero__actions">
      <a class="btn" href="/en/">Back to home <span class="btn__arrow" aria-hidden="true">&rarr;</span></a>
      <a class="btn btn--ghost" href="/en/works.html">See the work</a>
    </p>
  </div>
</section>"""


# ---------------------------------------------------------------------------
# Page manifest
# ---------------------------------------------------------------------------

PAGES = [
    dict(file="index.html", body=home_body,
         ja_title=f"{COMPANY}｜東京のクリエイティブディレクション／プロダクションデザイン",
         en_title=f"{COMPANY} | Creative Direction and Production Design in Tokyo",
         ja_desc="東京・新宿のクリエイティブスタジオ。コンセプト設計からデザイン、造形・製作までを一貫した制作プロセスでつなぎます。広告、映画、テーマエンターテインメント、空間、プロダクト開発。",
         en_desc="A Tokyo creative studio connecting concept, design, engineering and hands-on fabrication in one production-minded process. Advertising, film, themed entertainment, spatial and product work.",
         priority="1.0"),
    dict(file="works.html", body=works_body,
         ja_title=f"実績｜{COMPANY}", en_title=f"Works | {COMPANY}",
         ja_desc="広告、映画、テーマエンターテインメント、空間デザイン、プロダクト開発、プロトタイプ製作。WRIGHT DESIGN llc の制作実績。",
         en_desc="Selected projects across film, advertising, theme parks, spatial design, product development and prototype fabrication.",
         priority="0.9"),
    dict(file="about.html", body=about_body,
         ja_title=f"私たちについて｜{COMPANY}", en_title=f"About | {COMPANY}",
         ja_desc="東京・新宿のデザインコンサルティング／プロダクションスタジオ。代表 ジェームス・ライトの経歴とスタジオ概要。",
         en_desc="A design consulting and production studio in Shinjuku, Tokyo. The background of founder James Wright and details of the studio.",
         priority="0.8"),
    dict(file="resume.html", body=resume_body,
         ja_title=f"経歴｜ジェームス・ライト｜{COMPANY}", en_title=f"CV | James Wright | {COMPANY}",
         ja_desc="ジェームス・ライト（クリエイティブディレクター／プロダクションデザイナー、東京）の職務経歴、学歴、修了証、主なクライアント。",
         en_desc="The experience, education, certificates and clients of James Wright, creative director and production designer in Tokyo.",
         priority="0.8"),
    dict(file="contact.html", body=contact_body,
         ja_title=f"お問い合わせ｜{COMPANY}", en_title=f"Contact | {COMPANY}",
         ja_desc="プロジェクトのご相談、お見積り、取材のご依頼はこちらから。日本語・英語で対応いたします。東京都新宿区西新宿。",
         en_desc="Project enquiries, estimates and press requests. We work in English and Japanese. Nishi-Shinjuku, Tokyo.",
         priority="0.7"),
    dict(file="privacy.html", body=privacy_body,
         ja_title=f"プライバシーポリシー｜{COMPANY}", en_title=f"Privacy Policy | {COMPANY}",
         ja_desc="WRIGHT DESIGN llc の個人情報の取り扱いについて。",
         en_desc="How WRIGHT DESIGN llc handles personal information.",
         priority="0.3"),
    dict(file="404.html", body=notfound_body,
         ja_title=f"ページが見つかりません｜{COMPANY}", en_title=f"Page not found | {COMPANY}",
         ja_desc="お探しのページは見つかりませんでした。URL をご確認いただくか、トップページから改めてお進みください。",
         en_desc="The page you were looking for could not be found. Check the URL, or start again from the home page.",
         priority=None),
]


# ---------------------------------------------------------------------------
# Static extras
# ---------------------------------------------------------------------------

FAVICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <rect width="64" height="64" rx="10" fill="#14141a"/>
  <path d="M12 20l6.5 24h5.2L28 30.5 32.3 44h5.2L44 20h-5.4l-4 16.2L30.6 20h-5.2l-4 16.2L17.4 20z" fill="#f6f4f1"/>
  <circle cx="49" cy="24" r="4" fill="#c1452a"/>
</svg>
"""

WEBMANIFEST = """{
  "name": "WRIGHT DESIGN llc",
  "short_name": "WRIGHT DESIGN",
  "description": "東京・新宿のクリエイティブディレクション／プロダクションデザインスタジオ",
  "lang": "ja",
  "start_url": "/",
  "scope": "/",
  "display": "standalone",
  "background_color": "#f6f4f1",
  "theme_color": "#14141a",
  "icons": [
    { "src": "/favicon.svg", "sizes": "any", "type": "image/svg+xml", "purpose": "any" },
    { "src": "/assets/img/apple-touch-icon.png", "sizes": "180x180", "type": "image/png" }
  ]
}
"""

ROBOTS = f"""# {COMPANY}
User-agent: *
Allow: /
Disallow: /contact-send.php

Sitemap: {SITE_ORIGIN}/sitemap.xml
"""


def sitemap():
    rows = []
    for p in PAGES:
        if p["priority"] is None:
            continue
        for lang in ("ja", "en"):
            prefix = "" if lang == "ja" else "en/"
            loc = f"{SITE_ORIGIN}/{prefix}{p['file']}"
            rows.append(f"""  <url>
    <loc>{loc}</loc>
    <xhtml:link rel="alternate" hreflang="ja" href="{SITE_ORIGIN}/{p['file']}"/>
    <xhtml:link rel="alternate" hreflang="en" href="{SITE_ORIGIN}/en/{p['file']}"/>
    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE_ORIGIN}/{p['file']}"/>
    <changefreq>monthly</changefreq>
    <priority>{p['priority']}</priority>
  </url>""")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"\n'
            '        xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            + "\n".join(rows) + "\n</urlset>\n")


# ---------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------

def main() -> int:
    (OUT / "en").mkdir(parents=True, exist_ok=True)
    written = []

    for lang in ("ja", "en"):
        base = "" if lang == "ja" else "../"
        target_dir = OUT if lang == "ja" else OUT / "en"
        for p in PAGES:
            title = p["ja_title"] if lang == "ja" else p["en_title"]
            desc = p["ja_desc"] if lang == "ja" else p["en_desc"]
            doc = head_block(lang, p["file"], title, desc, p["body"](lang, base))
            path = target_dir / p["file"]
            path.write_text(doc, encoding="utf-8")
            written.append(path)

    (OUT / "favicon.svg").write_text(FAVICON, encoding="utf-8")
    (OUT / "site.webmanifest").write_text(WEBMANIFEST, encoding="utf-8")
    (OUT / "robots.txt").write_text(ROBOTS, encoding="utf-8")
    (OUT / "sitemap.xml").write_text(sitemap(), encoding="utf-8")
    written += [OUT / "favicon.svg", OUT / "site.webmanifest",
                OUT / "robots.txt", OUT / "sitemap.xml"]

    for path in written:
        print("  wrote", path.relative_to(ROOT))
    print(f"\n{len(written)} files written to {OUT.relative_to(ROOT)}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
