#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Static site generator for WRIGHT DESIGN llc.

Rebuild of the Squarespace site as plain HTML. There is no runtime framework:
the output in public_html/ is exactly what gets uploaded. This script exists
only so the Japanese and English trees cannot drift apart.

    python3 build.py
"""

from __future__ import annotations

import html
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT / "public_html"

SITE_ORIGIN = "https://wrightdesign.co.jp"   # <- change to the live domain
BUILD_YEAR = "2026"

COMPANY = "WRIGHT DESIGN llc"
COMPANY_JA = "合同会社ライト　デザイン"
EMAIL = "info@wrightdesign.co.jp"

BEHANCE_URL = "https://www.behance.net/"          # <- set the real profile URL
LINKEDIN_URL = "https://www.linkedin.com/in/james-wrightdesign/"

ADDRESS_JA = "〒160-0023<br>東京都新宿区西新宿 7-21-16<br>菊屋ビル 2F"
ADDRESS_EN = "WRIGHT DESIGN llc<br>Kikuya Bld 2F<br>NishiShinjuku 7-21-16<br>Shinjuku, Tokyo 160-0023"

# The live site keeps its navigation in Latin capitals in both languages,
# so the header reads identically whichever language is selected.
NAV = [
    ("about.html", "ABOUT"),
    ("works.html", "WORKS"),
    ("client-portal.html", "CLIENT PORTAL"),
    ("contact.html", "CONTACT"),
]


def esc(s: str) -> str:
    return html.escape(s, quote=True)


# ---------------------------------------------------------------------------
# Inline SVG (kept in the markup so no extra request is made for 20-byte icons)
# ---------------------------------------------------------------------------

ICON_BEHANCE = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9.4 5.5c1.2 0 2.1.3 2.7.8.6.5.9 1.3.9 2.3 0 .6-.1 1-.4 1.4-.2.4-.6.7-1.1 1 .7.2 1.2.5 1.5 1 .3.5.5 1.1.5 1.8 0 .6-.1 1.1-.3 1.5-.2.4-.5.8-.9 1-.4.3-.8.5-1.3.6-.5.1-1 .2-1.6.2H3V5.5h6.4zM9 9.9c.5 0 .9-.1 1.2-.3.3-.2.4-.6.4-1 0-.3 0-.5-.1-.7-.1-.2-.2-.3-.4-.4-.2-.1-.4-.2-.6-.2H5.9v2.6H9zm.2 5.6c.3 0 .5 0 .8-.1.2-.1.4-.2.6-.3.2-.1.3-.3.4-.5.1-.2.1-.5.1-.8 0-.6-.2-1-.5-1.3-.3-.3-.8-.4-1.4-.4H5.9v3.4h3.3zM17.6 15.4c.3.3.8.5 1.5.5.5 0 .9-.1 1.2-.4.3-.2.6-.5.7-.8h1.9c-.3 1-.8 1.7-1.4 2.1-.6.4-1.4.6-2.3.6-.6 0-1.2-.1-1.7-.3-.5-.2-.9-.5-1.3-.9-.3-.4-.6-.8-.8-1.3-.2-.5-.3-1.1-.3-1.7 0-.6.1-1.2.3-1.7.2-.5.5-1 .8-1.3.4-.4.8-.7 1.3-.9.5-.2 1-.3 1.6-.3.7 0 1.3.1 1.8.4.5.3.9.6 1.2 1 .3.4.6.9.7 1.5.1.6.2 1.1.1 1.8h-5.6c0 .7.2 1.3.3 1.7zm2.7-4.4c-.3-.3-.7-.4-1.2-.4-.4 0-.7.1-.9.2-.2.1-.4.3-.6.4-.1.2-.2.4-.3.6 0 .2-.1.4-.1.5h3.5c-.1-.6-.2-1-.4-1.3zM15.5 6.6h4.4v1.1h-4.4z"/></svg>')

ICON_LINKEDIN = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5zM3 9h4v12H3zM10 9h3.8v1.7h.05c.53-1 1.83-2.05 3.75-2.05 4 0 4.75 2.6 4.75 6V21h-4v-5.5c0-1.3 0-3-1.85-3s-2.13 1.44-2.13 2.92V21H10z"/></svg>')

ICON_MAIL = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M2.5 5.5h19c.55 0 1 .45 1 1v11c0 .55-.45 1-1 1h-19c-.55 0-1-.45-1-1v-11c0-.55.45-1 1-1zm.9 2 8.6 5.6 8.6-5.6H3.4zm17.1 1.6-7.98 5.2a1 1 0 0 1-1.09 0L3.5 9.1v7.4h17V9.1z"/></svg>')

ICON_GLOBE = ('<svg class="lang__globe" viewBox="0 0 24 24" aria-hidden="true">'
              '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.6 3.8 5.7 3.8 9S14.5 18.4 12 21c-2.5-2.6-3.8-5.7-3.8-9S9.5 5.6 12 3z"/></svg>')

ICON_CHEVRON = ('<svg class="lang__chevron" viewBox="0 0 24 24" aria-hidden="true">'
                '<path d="M5 9l7 7 7-7" stroke-linecap="round" stroke-linejoin="round"/></svg>')

ARROW_LEFT = ('<svg viewBox="0 0 24 24" aria-hidden="true">'
              '<path d="M20 12H4m0 0 6-6m-6 6 6 6" stroke-linecap="round" stroke-linejoin="round"/></svg>')
ARROW_RIGHT = ('<svg viewBox="0 0 24 24" aria-hidden="true">'
               '<path d="M4 12h16m0 0-6-6m6 6-6 6" stroke-linecap="round" stroke-linejoin="round"/></svg>')


# ---------------------------------------------------------------------------
# Layout
# ---------------------------------------------------------------------------

def document(lang, page, title, description, body, *, in_works=False):
    """Assemble one complete HTML document."""
    ja = lang == "ja"

    # Path prefix back to the site root
    if in_works:
        base = "../" if ja else "../../"
    else:
        base = "" if ja else "../"

    assets = base + "assets/"
    home = base + "index.html"

    # Canonical + hreflang
    seg = ("works/" if in_works else "") + page
    canonical = f"{SITE_ORIGIN}/{'' if ja else 'en/'}{seg}"
    alt_ja = f"{SITE_ORIGIN}/{seg}"
    alt_en = f"{SITE_ORIGIN}/en/{seg}"

    # Language switch: same page in the other tree
    ja_href = (page if ja else "../" + page) if not in_works else (page if ja else "../../" + seg)
    en_href = ("en/" + seg if ja else page) if not in_works else ("../en/" + seg if ja else page)

    nav_items = "\n".join(
        '            <li><a class="nav__link" href="{href}"{cur}>{label}</a></li>'.format(
            href=base + href,
            cur=' aria-current="page"' if (href == page and not in_works) else "",
            label=esc(label),
        )
        for href, label in NAV
    )

    address = ADDRESS_JA if ja else ADDRESS_EN
    address_html = (f'{esc(COMPANY)}<br>{ADDRESS_JA}' if ja else ADDRESS_EN)
    # The Japanese lockup carries the 合同会社ライト デザイン line beneath
    # the wordmark; the English one does not.
    logo_file = 'logo-wd-ja.webp' if ja else 'logo-wd-en.webp'
    learn_more = "詳しく見る" if ja else "Learn more"
    privacy_label = "プライバシーポリシー" if ja else "Privacy Policy"
    skip = "本文へスキップ" if ja else "Skip to main content"
    menu = "メニューを開閉する" if ja else "Toggle menu"

    return f"""<!DOCTYPE html>
<html lang="{'ja' if ja else 'en'}" dir="ltr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<meta name="author" content="{esc(COMPANY)}">
<meta name="robots" content="index, follow">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="theme-color" content="#1c1c1c">
<link rel="canonical" href="{canonical}">
<link rel="alternate" hreflang="ja" href="{alt_ja}">
<link rel="alternate" hreflang="en" href="{alt_en}">
<link rel="alternate" hreflang="x-default" href="{alt_ja}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{esc(COMPANY)}">
<meta property="og:locale" content="{'ja_JP' if ja else 'en_US'}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{SITE_ORIGIN}/assets/img/og-image.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{base}favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{assets}img/apple-touch-icon.png">
<link rel="manifest" href="{base}site.webmanifest">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:ital,opsz,wght@0,14..32,100..900;1,14..32,100..900&family=Lora:ital,wght@0,400..700;1,400..700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{assets}css/style.css">
<script src="{assets}js/main.js" defer></script>
</head>
<body>
<a class="skip-link" href="#main">{esc(skip)}</a>

<header class="site-header">
  <div class="shell site-header__inner">
    <a class="brand" href="{home}">
      <img class="brand__logo" src="{assets}img/{logo_file}" alt="{esc(COMPANY)}" width="483" height="55">
    </a>

    <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="header-right" aria-label="{esc(menu)}">
      <span class="nav-toggle__bar" aria-hidden="true"></span>
      <span class="nav-toggle__bar" aria-hidden="true"></span>
      <span class="nav-toggle__bar" aria-hidden="true"></span>
    </button>

    <div class="header-right" id="header-right">
      <nav class="nav" aria-label="{'メインナビゲーション' if ja else 'Main'}">
        <ul class="nav__list">
{nav_items}
        </ul>
      </nav>

      <ul class="social">
        <li><a class="social__btn" href="{BEHANCE_URL}" rel="noopener noreferrer" target="_blank" aria-label="Behance">{ICON_BEHANCE}</a></li>
        <li><a class="social__btn" href="{LINKEDIN_URL}" rel="noopener noreferrer" target="_blank" aria-label="LinkedIn">{ICON_LINKEDIN}</a></li>
        <li><a class="social__btn" href="mailto:{EMAIL}" aria-label="Email">{ICON_MAIL}</a></li>
      </ul>

      <div class="lang">
        <button class="lang__btn" type="button" aria-expanded="false" aria-controls="lang-menu">
          {ICON_GLOBE}
          <span>{'日本語' if ja else 'English'}</span>
          {ICON_CHEVRON}
        </button>
        <ul class="lang__menu" id="lang-menu" hidden>
          <li><a href="{ja_href}" hreflang="ja"{' aria-current="true"' if ja else ''}>日本語</a></li>
          <li><a href="{en_href}" hreflang="en"{' aria-current="true"' if not ja else ''}>English</a></li>
        </ul>
      </div>
    </div>
  </div>
</header>

<main id="main">
{body}
</main>

<footer class="site-footer">
  <div class="shell">
    <div class="site-footer__inner">
      <address>{address_html}</address>
      <div class="site-footer__cta">
        <a class="btn" href="{base}about.html"><span class="btn__label">{esc(learn_more)}</span></a>
      </div>
    </div>
    <div class="site-footer__legal">
      <span>&copy; {BUILD_YEAR} {esc(COMPANY)}</span>
      <a href="{base}privacy.html">{esc(privacy_label)}</a>
      <a href="mailto:{EMAIL}">{EMAIL}</a>
    </div>
  </div>
</footer>
</body>
</html>
"""


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------

# Client logo marquee. Each entry looks for assets/img/logos/<slug>.svg and
# falls back to the wordmark text until that file exists.
CLIENTS = [
    ("anicom", "anicom"),
    ("adidas", "adidas"),
    ("nhk", "NHK"),
    ("rugby-world-cup-2019", "RUGBY WORLD CUP 2019"),
    ("shiseido", "SHISEIDO"),
    ("dentsu", "dentsu"),
    ("syn", "syn"),
    ("bell-system24", "Bell System24"),
    ("bento-labs", "BENTO LABS"),
    ("mastercard", "Mastercard"),
    ("okamura", "okamura"),
    ("rapyuta-robotics", "Rapyuta Robotics"),
    ("fox-creek", "FOX CREEK FILMS"),
]

# The three feature panels on the home page.
PANELS = [
    dict(slug="anicom-digital", href="works/anicom-digital.html",
         img="works/anicom-digital.jpg",
         ja_kicker="", en_kicker="",
         ja_title="", en_title="",
         ja_sub="", en_sub=""),
    dict(slug="brighton-miracle", href="works/brighton-miracle.html",
         img="works/brighton-miracle.jpg",
         ja_kicker="INSPIRED BY TRUE EVENTS", en_kicker="INSPIRED BY TRUE EVENTS",
         ja_title="THE BRIGHTON MIRACLE", en_title="THE BRIGHTON MIRACLE",
         ja_sub="ブライトン ミラクル", en_sub="ブライトン ミラクル"),
    dict(slug="player-of-the-match", href="works/player-of-the-match.html",
         img="works/player-of-the-match.jpg",
         ja_kicker="", en_kicker="",
         ja_title="PLAYER OF THE MATCH TROPHY", en_title="PLAYER OF THE MATCH TROPHY",
         ja_sub="FOR EVERY GAME", en_sub="FOR EVERY GAME"),
]

# Work pages. `full` entries have their copy transcribed from the live site.
WORKS = [
    dict(slug="adidas-mycelium", img="works/adidas-mycelium.webp", full=True,
         gallery=[],
         ja_title="「Mycelium」プロップ製作 / セットドレッシング",
         en_title="“Mycelium” Prop fabrication / Set dressing",
         ja_meta="広告キャンペーン｜adidas — stan smith mylo｜2020",
         en_meta="Ad campaign | adidas — stan smith mylo | 2020"),
    dict(slug="brighton-miracle", img="works/brighton-miracle.jpg", full=True,
         gallery=["works/brighton-miracle-1.jpg"],
         ja_title="プロダクション / SFX コンサルティング / キャスティング",
         en_title="Production / SFX Consultation / Casting",
         ja_meta="インディペンデント映画｜The Brighton Miracle｜2019",
         en_meta="Independent Film | The Brighton Miracle | 2019"),
    dict(slug="mastercard-cm", img="works/mastercard-cm.jpg", full=False,
         gallery=[],
         ja_title="Master Card CM",
         en_title="Master Card CM",
         ja_meta="広告キャンペーン｜Mastercard",
         en_meta="Ad campaign | Mastercard"),
    dict(slug="lost-lands", img="works/lost-lands.webp", full=False,
         gallery=["works/lost-lands-1.webp", "works/lost-lands-2.webp",
                  "works/lost-lands-3.webp", "works/lost-lands-4.jpg",
                  "works/lost-lands-5.jpg", "works/lost-lands-6.jpg"],
         ja_title="Lost Lands Theme Park",
         en_title="Lost Lands Theme Park",
         ja_meta="テーマエンターテインメント｜コンセプト / 空間デザイン",
         en_meta="Themed Entertainment | Concept / Spatial design"),
    dict(slug="player-of-the-match", img="works/player-of-the-match.jpg", full=False,
         gallery=[],
         ja_title="Player of the Match Trophy",
         en_title="Player of the Match Trophy",
         ja_meta="プロダクトデザイン / 製作",
         en_meta="Product design / Fabrication"),
    dict(slug="anicom-digital", img="works/anicom-digital.jpg", full=False,
         gallery=[],
         ja_title="アニコム — デジタル / ブランディング",
         en_title="Anicom — Digital / Branding",
         ja_meta="ブランディング｜アニコム ホールディングス",
         en_meta="Branding | Anicom Holdings"),
]

WORK_INDEX = {w["slug"]: i for i, w in enumerate(WORKS)}

# Client portal accordion — the entries shown on the live site.
PORTAL = ["Anicom", "A&E", "ACROSPERA", "Brekoi", "DMBZ",
          "GetUp&Design", "SOS in Bel Air", "GCCT", "Covenant"]


IMG_DIR = OUT / "assets" / "img"


def have(path: str) -> bool:
    """True when an image actually exists, so empty slots can be skipped."""
    return (IMG_DIR / path).is_file()


def media(path, label, cls="", ratio_cls="", alt=None, base="", eager=False):
    """A figure whose CSS placeholder erases itself once the file exists."""
    loading = "" if eager else ' loading="lazy"'
    classes = " ".join(x for x in ["media", cls, ratio_cls] if x)
    return (f'<figure class="{classes}" data-label="{esc(label)}">'
            f'<img src="{base}assets/img/{path}" alt="{esc(alt if alt is not None else label)}"'
            f'{loading} decoding="async" width="1600" height="900"></figure>')


# ---------------------------------------------------------------------------
# Home
# ---------------------------------------------------------------------------

def logo_items(base, duplicate=False):
    """One pass of the marquee.

    Rendered twice so the CSS translateX(-50%) loop is seamless. The second
    pass is decorative: it is hidden from assistive technology so the client
    list is not announced twice, and CSS drops it entirely when the visitor
    prefers reduced motion, since there is no scroll to make seamless.

    Each item carries the client's name as text with the logo layered over it;
    main.js reveals the text only if no logo file decoded.
    """
    cls = "logos__item logos__item--dup" if duplicate else "logos__item"
    hidden = ' aria-hidden="true"' if duplicate else ""
    rows = []
    for slug, name in CLIENTS:
        rows.append(
            f'        <li class="{cls}" data-logo{hidden}>'
            f'<img src="{base}assets/img/logos/{slug}.webp" alt="{esc(name)}"'
            f' loading="lazy" decoding="async">'
            f'<span class="logos__text">{esc(name)}</span></li>')
    return "\n".join(rows)


def home_body(lang, base=""):
    ja = lang == "ja"

    hero_lines = (["クリエイティブディレクション", "プロダクションデザイン",
                   "AM / プロトタイピング", "＆ ファブリケーション"] if ja else
                  ["CREATIVE DIRECTION", "PRODUCTION DESIGN",
                   "AM / PROTOTYPING", "&amp; FABRICATION"])
    hero_html = "<br>".join(hero_lines)

    panels = []
    for p in PANELS:
        title = p["ja_title"] if ja else p["en_title"]
        # No text overlay: the artwork already carries the title, exactly as on
        # the live site. The name is still announced to screen readers.
        label = title or p["slug"].replace("-", " ")
        fig = media(p["img"], "", base=base, alt="")
        panels.append(
            f'      <a class="panel" href="{base}{p["href"]}" '
            f'aria-label="{esc(label)}">{fig}</a>')

    download = "ダウンロード" if ja else "Download"
    roles = ("roles｜クリエイティブディレクター / デザイナー" if ja
             else "roles | creative director designer")
    clients_label = "クライアント" if ja else "Clients"
    featured_label = "注目の実績" if ja else "Featured work"
    prev_label = "前へ" if ja else "Previous"
    next_label = "次へ" if ja else "Next"

    hero_fig = media("hero.webp", "Hero illustration",
                     cls="hero__media media--light", base=base, eager=True, alt="")
    collage_fig = media("works-collage.jpg", "Works",
                        cls="works-band__media media--light", base=base, alt="")
    panels_html = "\n".join(panels)

    return f"""
<section class="hero">
  {hero_fig}
  <div class="hero__copy">
    <h1 class="hero__title">{hero_html}</h1>
  </div>
</section>

<section class="logos" aria-label="{esc(clients_label)}">
  <ul class="logos__track">
{logo_items(base)}
{logo_items(base, duplicate=True)}
  </ul>
</section>

<section class="panels" aria-label="{esc(featured_label)}">
  <button class="panels__arrow panels__arrow--prev" type="button" aria-label="{esc(prev_label)}">{ARROW_LEFT}</button>
  <div class="panels__track">
{panels_html}
  </div>
  <button class="panels__arrow panels__arrow--next" type="button" aria-label="{esc(next_label)}">{ARROW_RIGHT}</button>
</section>

<section class="works-band">
  <div class="works-band__inner">
    <div class="works-band__text">
      <h2 class="works-band__title">WORKS</h2>
      <a class="btn" href="{base}works.html"><span class="btn__label">{esc(download)}</span></a>
      <p class="works-band__note">{esc(roles)}</p>
    </div>
    {collage_fig}
  </div>
</section>
"""


# ---------------------------------------------------------------------------
# Works index
# ---------------------------------------------------------------------------

def works_body(lang, base=""):
    ja = lang == "ja"
    cards = []
    for w in WORKS:
        title = w["ja_title"] if ja else w["en_title"]
        meta = w["ja_meta"] if ja else w["en_meta"]
        fig = media(w["img"], title, base=base, alt="")
        cards.append(f"""      <a class="work-card reveal" href="{base}works/{w['slug']}.html">
        {fig}
        <div class="work-card__body">
          <h2 class="work-card__title">{esc(title)}</h2>
          <p class="work-card__meta">{esc(meta)}</p>
        </div>
      </a>""")

    heading = "WORKS"
    lead = ("広告、映画、テーマエンターテインメント、空間デザイン、プロダクト開発、"
            "プロトタイプ製作。分野をまたいで手がけてきた仕事の一部です。" if ja else
            "Film, advertising, theme parks, spatial design, product development and "
            "prototype fabrication — a selection of projects across the fields we work in.")

    return f"""
<section class="section">
  <div class="shell">
    <h1 class="display-title">{heading}</h1>
    <p class="lead u-mb-md">{esc(lead)}</p>
    <div class="work-grid">
{chr(10).join(cards)}
    </div>
  </div>
</section>
"""


# ---------------------------------------------------------------------------
# Work detail pages
# ---------------------------------------------------------------------------
# Body copy below is transcribed from the live site. Please proofread it:
# it was read off screenshots, so a word here or there may need correcting.

ADIDAS_BLOCKS = {
    "en": dict(
        stage_title="Foot Fungus.",
        stage_btn="Read about it here",
        h1="sos in bel air",
        p1=("My friend, Gandalf mailed me (yes, that is his name. He's French.)<br>"
            "&ldquo;Adidas needs a giant mushroom.&rdquo;<br>"
            "The number of Hobbit jokes that jumped to mind.<br>"
            "&ldquo;Sure. How big and by when?&rdquo;<br>"
            "&ldquo;As large as a chair and by Tuesday.&rdquo; (It was Thursday.)<br>"
            "We talked about 3D printing it, but it was too large and not enough time. "
            "So we made it out of styrofoam and angel clay, a super soft foam clay. "
            "It's always fun with such an organic set piece, particularly here where "
            "there was a bit of freedom in getting the shapes down. Mushroom shoes... "
            "what a cool concept."),
        h2="Concept to Construct.",
        p2=("Adidas provided us with a pretty solid concept. At first, they asked if we "
            "could make it exactly like their concept art. Yes, of course we could, but "
            "as time went on, it kept evolving into this ... living thing. Well, not "
            "really living obviously, but the sculpture just kept growing and changing "
            "and taking on new formations and life and in the end, we did in fact put "
            "some real mushrooms on it. Had a good dinner after that, too."),
    ),
    "ja": dict(
        stage_title="Foot Fungus.",
        stage_btn="詳しく読む",
        h1="sos in bel air",
        p1=("友人のガンダルフからメールが届きました（ええ、それが本名です。フランス人です）。<br>"
            "「アディダスが巨大なキノコを必要としている」<br>"
            "頭に浮かんだホビットネタの数といったら。<br>"
            "「いいよ。大きさは？　いつまで？」<br>"
            "「椅子くらいの大きさで、火曜まで」（その日は木曜でした）<br>"
            "3Dプリントも検討しましたが、サイズが大きすぎて時間も足りません。"
            "そこで発泡スチロールと、とても柔らかい軽量粘土「エンジェルクレイ」で製作しました。"
            "こうした有機的なセットピースはいつも楽しい仕事です。とくに今回は、"
            "形を決めていく過程にある程度の自由がありました。キノコの靴——なんて面白いコンセプト。"),
        h2="Concept to Construct.",
        p2=("アディダスからは、かなり作り込まれたコンセプトが提示されました。"
            "当初は「コンセプトアートのとおりに製作できるか」という依頼でした。"
            "もちろん可能です。ただ進めるうちに、それは次第に“生きもの”のように変化していきました。"
            "実際に生きているわけではありませんが、彫刻はどんどん成長し、"
            "新しい形と生命を帯びていきます。最終的には本物のキノコも取り付けました。"
            "そのあとの食事も、なかなかのものでした。"),
    ),
}

BRIGHTON_BLOCKS = {
    "en": dict(
        band="SYN ENTERTAINMENT",
        p1=("The Brighton Miracle is an independent film, made by and for those that love "
            "the game of rugby. In 2015, Japan shocked the world by beating the South "
            "African team, breaking the way forward for Japan to be taken seriously in "
            "the sport."),
        p2=("Max Mannix had come to Japan to scout locations, actors and gamer help. As "
            "soon as I read the script, I was in. When Max told me Temuera Morrison was "
            "set to play Eddie Jones, I basically signed in blood. I was like, "
            "&ldquo;you know that's Jango, Boba, Rex AND Cody, right??&rdquo;<br>"
            "Max said, &ldquo;Who?&rdquo;"),
        stage_title="The movie was to be shot half in Australia, half in Japan.",
        stage_body=("Long before we were over sure the movie would be made (Max always "
                    "knew), Max and I talked over the logistics of using lidar scans of "
                    "the Brighton stadium, crowd simulation, and casting for a whole "
                    "rugby team. Via a few degrees from Kevin Bacon, I happened to know "
                    "three of the original players, but we couldn't use them. We decided "
                    "to use original footage of the game intercut with the movie. Our "
                    "crew handled the production and casting for the Japanese part of "
                    "the shoot as well as some of the pre-viz."),
        stills="A few stills from the movie. You wanna see more, you gotta get Amazon Prime!",
    ),
    "ja": dict(
        band="SYN ENTERTAINMENT",
        p1=("『The Brighton Miracle』は、ラグビーを愛する人たちの手による、"
            "ラグビーを愛する人たちのためのインディペンデント映画です。"
            "2015年、日本代表は南アフリカ代表を破って世界を驚かせ、"
            "日本のラグビーが真剣に受け止められる道を切り開きました。"),
        p2=("マックス・マニックスがロケハン、俳優、そして制作の協力者を探して来日しました。"
            "脚本を読んだ瞬間に、参加を決めました。"
            "エディー・ジョーンズ役にテムエラ・モリソンが決まったと聞いたときは、"
            "血判を押す勢いでした。「あれはジャンゴで、ボバで、レックスで、"
            "しかもコディだぞ？」と言った私に、<br>"
            "マックスは「誰のこと？」と。"),
        stage_title="撮影はオーストラリアと日本で半分ずつ行われる予定でした。",
        stage_body=("映画の実現が確実になるずっと前から（マックスは最初から確信していました）、"
                    "ブライトンのスタジアムの LiDAR スキャンの活用、群衆シミュレーション、"
                    "そしてラグビーチーム一つ分のキャスティングについて話し合っていました。"
                    "ケヴィン・ベーコン数にして数手の縁で、実際の選手3名と面識がありましたが、"
                    "起用はかないませんでした。そこで実際の試合映像を本編に織り込む方法を採りました。"
                    "日本パートの撮影におけるプロダクションとキャスティング、"
                    "および一部のプリビズを当社のチームが担当しています。"),
        stills="映画からのスチールを何点か。もっと見たい方は Amazon Prime へ！",
    ),
}


def work_pager(lang, slug, base):
    """Previous / next project links, as at the foot of each work page."""
    ja = lang == "ja"
    i = WORK_INDEX[slug]
    prev_w = WORKS[i - 1] if i > 0 else None
    next_w = WORKS[i + 1] if i < len(WORKS) - 1 else None

    left = ""
    if prev_w:
        t = prev_w["ja_title"] if ja else prev_w["en_title"]
        left = (f'<a href="{base}works/{prev_w["slug"]}.html">'
                f'<span aria-hidden="true">&lsaquo;</span> {esc(t)}</a>')
    right = ""
    if next_w:
        t = next_w["ja_title"] if ja else next_w["en_title"]
        right = (f'<a class="pager__spacer" href="{base}works/{next_w["slug"]}.html">'
                 f'{esc(t)} <span aria-hidden="true">&rsaquo;</span></a>')

    return f"""
<section class="shell">
  <nav class="pager" aria-label="{'実績のページ送り' if ja else 'Project navigation'}">
    {left}
    {right}
  </nav>
</section>
"""


def work_body(work, lang, base):
    """One project page.

    Only image slots with a file actually present are rendered, so a project
    that has just a cover reads as finished rather than as a wall of empty
    placeholders. Adding files to assets/img/works/ and listing them in the
    work's `gallery` fills the page out.
    """
    ja = lang == "ja"
    slug = work["slug"]
    title = work["ja_title"] if ja else work["en_title"]
    meta = work["ja_meta"] if ja else work["en_meta"]
    cover = work["img"]
    gallery = [g for g in work.get("gallery", []) if have(g)]

    head = f"""
<section class="shell">
  <div class="page-title">
    <h1 class="page-title__main">{esc(title)}</h1>
    <p class="page-title__meta">{esc(meta)}</p>
  </div>
</section>
"""

    # The cover doubles as the stage image at the top of every project page.
    stage_fig = media(cover, title, base=base, eager=True, alt="")

    def grid(images):
        if not images:
            return ""
        cells = "\n".join("      " + media(g, title, base=base, alt="")
                           for g in images)
        return f'\n  <div class="grid-3 u-mt-md">\n{cells}\n  </div>\n'

    if slug == "adidas-mycelium":
        t = ADIDAS_BLOCKS["ja" if ja else "en"]
        body = f"""
<section class="stage">
  {stage_fig}
  <div class="stage__copy">
    <p class="stage__title">{esc(t["stage_title"])}</p>
    <a class="btn btn--sm" href="#story"><span class="btn__label">{esc(t["stage_btn"])}</span></a>
  </div>
</section>

<section class="shell section" id="story">
  <div class="duo__body u-narrow">
    <h2 class="duo__title duo__title--underline">{esc(t["h1"])}</h2>
    <p>{t["p1"]}</p>
    <h2 class="duo__title u-mt-lg">{esc(t["h2"])}</h2>
    <p>{t["p2"]}</p>
  </div>{grid(gallery)}
</section>
"""

    elif slug == "brighton-miracle":
        t = BRIGHTON_BLOCKS["ja" if ja else "en"]
        # With a gallery image available, keep the two-column treatment;
        # otherwise let the copy run full measure.
        if gallery:
            intro = f"""
<section class="shell">
  <div class="duo">
    {media(gallery[0], title, cls="duo__media", base=base, alt="")}
    <div class="duo__body reveal">
      <p>{t["p1"]}</p>
      <p>{t["p2"]}</p>
    </div>
  </div>
</section>
"""
            rest = gallery[1:]
        else:
            intro = f"""
<section class="shell section">
  <div class="duo__body u-narrow">
    <p>{t["p1"]}</p>
    <p>{t["p2"]}</p>
  </div>
</section>
"""
            rest = []

        body = f"""
<section class="stage">
  {stage_fig}
</section>

<section class="u-black">
  <h2 class="band-title">{esc(t["band"])}</h2>
</section>
{intro}
<section class="shell section">
  <div class="duo__body u-narrow">
    <h2 class="duo__title u-mb-md">{esc(t["stage_title"])}</h2>
    <p>{t["stage_body"]}</p>
    <p class="u-mt-md">{esc(t["stills"])}</p>
  </div>{grid(rest)}
</section>
"""

    else:
        lead = ("この実績の詳細は準備中です。ご興味のある方はお問い合わせください。" if ja else
                "More on this project is being prepared. Please get in touch if you "
                "would like to know more.")
        body = f"""
<section class="stage">
  {stage_fig}
</section>

<!-- TODO: add the body copy for this project. Photography can be dropped into
     assets/img/works/ and listed in this work's `gallery` in build.py. -->
<section class="shell section">
  <div class="duo__body u-narrow"><p>{esc(lead)}</p></div>{grid(gallery)}
</section>
"""

    return head + body + work_pager(lang, slug, base)


# ---------------------------------------------------------------------------
# About
# ---------------------------------------------------------------------------

def about_body(lang, base=""):
    ja = lang == "ja"

    if ja:
        paras = [
            "WRIGHT DESIGN llc は、東京・新宿にあるデザインコンサルティング／プロダクションスタジオです。"
            "コンセプト設計、デザイン、エンジニアリング、そして実際に手を動かす造形までを、"
            "ひとつの制作プロセスとしてつなぎます。",
            "広告、映画、テーマエンターテインメント、インタラクティブ体験、プロダクト開発。"
            "領域は異なっても、企画の初期段階から「どうつくるか」を織り込んで設計します。"
            "撮影、展示、空間体験、実写の特殊効果まで、品質と実行可能性の両方を同じテーブルの上で扱います。",
            "代表のジェームス・ライトは、ディズニーパークス、東京ディズニーランドでの"
            "オンステージ・アートプロダクション、映画、空間デザイン、造形・製作、"
            "そして MIT xPRO での先端製造の研究までを横断してきました。",
            "1992年、ノースカロライナ大学チャペルヒル校の Radio, Television and Motion Picture "
            "Institute に参加。1996年にノースカロライナ大学グリーンズボロ校を卒業し、"
            "英語学およびコミュニケーション学の学士号を取得。2000年に東京ディズニーランドへ異動し、"
            "オンステージのアーティストとして2年間従事しました。",
            "2021年には MIT xPRO の「Additive Manufacturing for Innovative Design and Production"
            "（3Dプリンティング）」修了証を取得。ディズニー・イマジニアの Luc Steadman 氏のもとで"
            "テーマパークデザインを、ピクサーのアートディレクター Anthony Christov 氏のもとで"
            "ビジュアルデベロップメントとアートディレクションを学びました。"
            "Stan Winston Character Arts では、クリーチャーデザイン、造形・製作、プロダクションデザイン、"
            "アニマトロニクスデザイン、カメラ内特殊効果を修めています。",
            "アニコム ホールディングスでは、コンサルタントとして関わった後、2009年から専任として"
            "インハウスデザイン部門を立ち上げました。現在もブランディング、ソフトウェア開発、"
            "プロダクトデザインの3チームをメンタリングしています。",
        ]
        services_head = "提供するもの"
        services = ["クリエイティブディレクション", "プロダクションデザイン",
                    "AM / プロトタイピング", "ファブリケーション（造形・製作）",
                    "CGI・ビジュアル開発", "実写・特殊効果サポート"]
        studio_head = "スタジオ概要"
        facts = [("名称", COMPANY + "（" + COMPANY_JA + "）"),
                 ("所在地", "〒160-0023 東京都新宿区西新宿 7-21-16 菊屋ビル 2F"),
                 ("代表", "ジェームス・ライト（Creative Director / Production Designer）"),
                 ("対応言語", "日本語・英語")]
    else:
        paras = [
            "WRIGHT DESIGN llc is a design consulting and production studio in Shinjuku, "
            "Tokyo, connecting concept, design, engineering and hands-on fabrication in "
            "one production-minded process.",
            "Advertising, film, themed entertainment, interactive experiences, product "
            "development — the fields differ, the method does not. Bringing the realities "
            "of production into the earliest stage of a project is what keeps a design "
            "from stopping at the drawing. Across shoots, exhibitions, spatial experiences "
            "and practical effects, quality and executability sit on the same table.",
            "Founder James Wright brings experience from Disney Parks, on-stage art "
            "production at Tokyo Disneyland, film, spatial design, fabrication and "
            "advanced manufacturing studies through MIT xPRO.",
            "In 1992 he attended UNC Chapel Hill's Radio, Television and Motion Picture "
            "Institute, and in 1996 graduated from the University of North Carolina at "
            "Greensboro with a BA in English and Communication. He transferred to Tokyo "
            "Disneyland in 2000 and worked as an on-stage artist for two years.",
            "In 2021 he received a certificate from MIT xPRO in Additive Manufacturing "
            "for Innovative Design and Production (3D printing). He studied theme-park "
            "design under Disney Imagineer Luc Steadman, and visual development and art "
            "direction under Pixar art director Anthony Christov. At Stan Winston "
            "Character Arts he studied creature design, fabrication, production design, "
            "animatronic design and in-camera special effects.",
            "At Anicom Holdings he began as a consultant before joining exclusively in "
            "2009 to build the in-house design department, and still mentors three teams "
            "across branding, software development and product design.",
        ]
        services_head = "What we do"
        services = ["Creative Direction", "Production Design", "AM / Prototyping",
                    "Fabrication", "CGI & Visual Development",
                    "Practical & Special Effects"]
        studio_head = "Studio"
        facts = [("Name", COMPANY),
                 ("Address", "Kikuya Bld 2F, NishiShinjuku 7-21-16, Shinjuku, Tokyo 160-0023"),
                 ("Principal", "James Wright — Creative Director / Production Designer"),
                 ("Languages", "English and Japanese")]

    body_paras = "\n      ".join(f"<p>{p}</p>" for p in paras)
    service_items = "\n      ".join(f"<li>{esc(s)}</li>" for s in services)
    fact_rows = "\n      ".join(
        f'<div class="facts__row"><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>'
        for k, v in facts)

    return f"""
<section class="section">
  <div class="shell shell--inset">
    <h1 class="display-title">ABOUT</h1>
    <div class="duo">
      {media("about/portrait.jpg", "Portrait", cls="duo__media u-portrait", base=base, alt="James Wright")}
      <div class="duo__body reveal">
      {body_paras}
      </div>
    </div>
  </div>
</section>

<section class="shell shell--inset section">
  <h2 class="duo__title">{esc(services_head)}</h2>
  <ul class="service-list">
      {service_items}
  </ul>
</section>

<section class="shell shell--inset section">
  <h2 class="duo__title">{esc(studio_head)}</h2>
  <dl class="facts">
      {fact_rows}
  </dl>
</section>
"""


# ---------------------------------------------------------------------------
# Client portal
# ---------------------------------------------------------------------------

def portal_body(lang, base=""):
    ja = lang == "ja"
    note = ("担当プロジェクトの資料・進行状況はこちらから。アクセス情報をお持ちでない場合は"
            "担当者までご連絡ください。" if ja else
            "Project files and status for current clients. If you do not have access "
            "details, please get in touch with your contact here.")
    open_label = "開く" if ja else "Open"

    items = []
    for i, name in enumerate(PORTAL):
        pid = f"portal-{i}"
        items.append(f"""      <li class="accordion__item">
        <h2>
          <button class="accordion__btn" type="button" aria-expanded="false" aria-controls="{pid}">
            <span class="accordion__icon" aria-hidden="true"></span>
            <span>{esc(name)}</span>
          </button>
        </h2>
        <div class="accordion__panel" id="{pid}" hidden>
          <div class="accordion__inner">
            <p><a href="mailto:{EMAIL}?subject={esc(name)}">{esc(open_label)} — {esc(name)}</a></p>
          </div>
        </div>
      </li>""")

    return f"""
<section class="section">
  <div class="shell shell--inset">
    <h1 class="display-title">Client Portal</h1>
    <p class="lead u-mb-md">{esc(note)}</p>
    <ul class="accordion">
{chr(10).join(items)}
    </ul>
  </div>
</section>
"""


# ---------------------------------------------------------------------------
# Contact
# ---------------------------------------------------------------------------

def contact_body(lang, base=""):
    ja = lang == "ja"

    if ja:
        lead = "ご相談内容をお聞かせください。"
        L = dict(name="お名前", first="姓", last="名", email="メールアドレス",
                 message="お問い合わせ内容", req="（必須）", send="送信",
                 sending="送信中…",
                 note="送信いただいた内容は、お問い合わせへの回答のみに使用します。"
                      "第三者への提供は行いません。")
    else:
        lead = "Let us know what we can do for you."
        L = dict(name="Name", first="First Name", last="Last Name", email="Email",
                 message="Message", req="(required)", send="Send",
                 sending="Sending…",
                 note="What you send is used only to answer your enquiry. "
                      "It is never passed to third parties.")

    return f"""
<section class="section">
  <div class="shell">
    <div class="duo">
      <div>
        <h1 class="contact-lead">{esc(lead)}</h1>
        <div class="contact-social">
          <a href="{BEHANCE_URL}" rel="noopener noreferrer" target="_blank" aria-label="Behance">{ICON_BEHANCE}</a>
          <a href="{LINKEDIN_URL}" rel="noopener noreferrer" target="_blank" aria-label="LinkedIn">{ICON_LINKEDIN}</a>
          <a href="mailto:{EMAIL}" aria-label="Email">{ICON_MAIL}</a>
        </div>
      </div>

      <div>
        <!-- Posts to a same-origin PHP handler. Without PHP, delete this form
             and keep the mailto links; nothing else depends on it. -->
        <form class="form" method="post" action="{base}contact-send.php" data-guard novalidate>
          <p class="form__legend">{esc(L['name'])}</p>
          <div class="field-row">
            <div class="field">
              <label class="field__label" for="f-first">{esc(L['first'])} <span class="field__opt">{esc(L['req'])}</span></label>
              <input class="input" type="text" id="f-first" name="first_name" required maxlength="80" autocomplete="given-name">
            </div>
            <div class="field">
              <label class="field__label" for="f-last">{esc(L['last'])} <span class="field__opt">{esc(L['req'])}</span></label>
              <input class="input" type="text" id="f-last" name="last_name" required maxlength="80" autocomplete="family-name">
            </div>
          </div>

          <div class="field">
            <label class="field__label" for="f-email">{esc(L['email'])} <span class="field__opt">{esc(L['req'])}</span></label>
            <input class="input" type="email" id="f-email" name="email" required maxlength="180" autocomplete="email" inputmode="email">
          </div>

          <div class="field">
            <label class="field__label" for="f-message">{esc(L['message'])} <span class="field__opt">{esc(L['req'])}</span></label>
            <textarea class="textarea" id="f-message" name="message" required maxlength="5000" rows="4"></textarea>
          </div>

          <!-- Anti-spam: a bait field bots fill in, plus a render timestamp the
               server uses to reject instant submissions. Both checked server-side. -->
          <div class="hp" aria-hidden="true">
            <label for="f-website">Website</label>
            <input type="text" id="f-website" name="website" tabindex="-1" autocomplete="off">
          </div>
          <input type="hidden" name="form_ts" value="">

          <div>
            <button class="btn" type="submit" data-sending="{esc(L['sending'])}"><span class="btn__label">{esc(L['send'])}</span></button>
          </div>
          <p class="form__note">{esc(L['note'])}</p>
        </form>
      </div>
    </div>
  </div>
</section>
"""


# ---------------------------------------------------------------------------
# Privacy / 404
# ---------------------------------------------------------------------------

def privacy_body(lang, base=""):
    ja = lang == "ja"
    if ja:
        title = "プライバシーポリシー"
        blocks = [
            ("1. 取得する情報",
             "お問い合わせフォームおよびメールを通じて、お名前、メールアドレス、"
             "お問い合わせ内容をお預かりします。加えて、サーバーの稼働記録として、"
             "アクセス日時、参照元、IPアドレス、ブラウザの種類が自動的に記録されます。"),
            ("2. 利用目的",
             "お預かりした情報は、お問い合わせへの回答、およびご相談いただいた業務の遂行の"
             "ためにのみ利用します。それ以外の目的には使用しません。"),
            ("3. 第三者提供",
             "法令に基づく場合を除き、ご本人の同意なく第三者に個人情報を提供することはありません。"),
            ("4. クッキー・アクセス解析",
             "当サイトはトラッキングクッキーを使用しません。また、第三者による広告配信・"
             "アクセス解析のスクリプトも一切設置していません。"),
            ("5. 安全管理",
             "当サイトは全ページを HTTPS で配信し、お預かりした情報への不正アクセス、紛失、"
             "改ざん、漏えいを防ぐために必要かつ適切な措置を講じます。"),
            ("6. 開示・訂正・削除のご請求",
             "個人情報の開示、訂正、利用停止、削除のご請求は、下記の連絡先までご連絡ください。"),
            ("7. お問い合わせ窓口",
             f"{COMPANY}　〒160-0023 東京都新宿区西新宿 7-21-16 菊屋ビル 2F　{EMAIL}"),
        ]
        updated = f"最終更新：{BUILD_YEAR}年"
    else:
        title = "Privacy Policy"
        blocks = [
            ("1. What we collect",
             "Through the contact form and by email we receive your name, email address "
             "and the content of your message. Our server additionally records standard "
             "access logs: timestamp, referrer, IP address and browser type."),
            ("2. How it is used",
             "Only to answer your enquiry and to carry out any work that follows from it."),
            ("3. Third parties",
             "We do not share personal information with third parties without your "
             "consent, except where required by law."),
            ("4. Cookies and analytics",
             "This site sets no tracking cookies and loads no third-party advertising or "
             "analytics scripts."),
            ("5. Security",
             "The whole site is served over HTTPS, and we take appropriate measures to "
             "protect the information you send."),
            ("6. Access, correction and deletion",
             "To request disclosure, correction, suspension of use or deletion of your "
             "personal information, contact us at the address below."),
            ("7. Contact",
             f"{COMPANY}, Kikuya Bld 2F, NishiShinjuku 7-21-16, Shinjuku, Tokyo "
             f"160-0023 — {EMAIL}"),
        ]
        updated = f"Last updated: {BUILD_YEAR}"

    sections = "\n    ".join(
        f'<h2 class="duo__title u-mt-md">{esc(h)}</h2><div class="duo__body"><p>{esc(b)}</p></div>'
        for h, b in blocks)

    return f"""
<section class="section">
  <div class="shell u-narrow">
    <h1 class="display-title">{esc(title)}</h1>
    {sections}
    <p class="form__note u-mt-lg">{esc(updated)}</p>
  </div>
</section>
"""


def notfound_body(lang, base=""):
    ja = lang == "ja"
    title = "404"
    msg = ("お探しのページは移動または削除された可能性があります。" if ja else
           "The page you were looking for may have moved or been removed.")
    back = "ホームへ戻る" if ja else "Back to home"
    return f"""
<section class="section">
  <div class="shell u-narrow u-center">
    <h1 class="display-title">{title}</h1>
    <p class="lead u-mb-md">{esc(msg)}</p>
    <p><a class="btn" href="{base}index.html"><span class="btn__label">{esc(back)}</span></a></p>
  </div>
</section>
"""


# ---------------------------------------------------------------------------
# Page manifest
# ---------------------------------------------------------------------------

PAGES = [
    dict(file="index.html", body=home_body, priority="1.0",
         ja_title=f"{COMPANY}｜東京のクリエイティブディレクション／プロダクションデザイン",
         en_title=f"{COMPANY} | Creative Direction and Production Design in Tokyo",
         ja_desc="東京・新宿のクリエイティブスタジオ。クリエイティブディレクション、プロダクションデザイン、"
                 "AM・プロトタイピング、ファブリケーション。広告、映画、テーマエンターテインメント、プロダクト開発。",
         en_desc="A Tokyo creative studio for creative direction, production design, "
                 "AM / prototyping and fabrication across advertising, film, themed "
                 "entertainment and product development."),
    dict(file="about.html", body=about_body, priority="0.8",
         ja_title=f"ABOUT｜{COMPANY}", en_title=f"About | {COMPANY}",
         ja_desc="東京・新宿のデザインコンサルティング／プロダクションスタジオ。"
                 "代表 ジェームス・ライトの経歴とスタジオ概要。",
         en_desc="A design consulting and production studio in Shinjuku, Tokyo. The "
                 "background of founder James Wright and details of the studio."),
    dict(file="works.html", body=works_body, priority="0.9",
         ja_title=f"WORKS｜{COMPANY}", en_title=f"Works | {COMPANY}",
         ja_desc="広告、映画、テーマエンターテインメント、空間デザイン、プロダクト開発、"
                 "プロトタイプ製作。WRIGHT DESIGN llc の制作実績。",
         en_desc="Selected projects across film, advertising, theme parks, spatial "
                 "design, product development and prototype fabrication."),
    dict(file="client-portal.html", body=portal_body, priority="0.4",
         ja_title=f"CLIENT PORTAL｜{COMPANY}", en_title=f"Client Portal | {COMPANY}",
         ja_desc="クライアント各社向けのプロジェクト資料・進行状況のご案内。",
         en_desc="Project files and status for current clients of WRIGHT DESIGN llc."),
    dict(file="contact.html", body=contact_body, priority="0.7",
         ja_title=f"CONTACT｜{COMPANY}", en_title=f"Contact | {COMPANY}",
         ja_desc="プロジェクトのご相談、お見積り、取材のご依頼はこちらから。"
                 "日本語・英語で対応いたします。東京都新宿区西新宿。",
         en_desc="Project enquiries, estimates and press requests. We work in English "
                 "and Japanese. Nishi-Shinjuku, Tokyo."),
    dict(file="privacy.html", body=privacy_body, priority="0.3",
         ja_title=f"プライバシーポリシー｜{COMPANY}", en_title=f"Privacy Policy | {COMPANY}",
         ja_desc="WRIGHT DESIGN llc の個人情報の取り扱いについて。",
         en_desc="How WRIGHT DESIGN llc handles personal information."),
    dict(file="404.html", body=notfound_body, priority=None,
         ja_title=f"ページが見つかりません｜{COMPANY}", en_title=f"Page not found | {COMPANY}",
         ja_desc="お探しのページは見つかりませんでした。URL をご確認いただくか、"
                 "トップページから改めてお進みください。",
         en_desc="The page you were looking for could not be found. Check the URL, or "
                 "start again from the home page."),
]


# ---------------------------------------------------------------------------
# Static extras
# ---------------------------------------------------------------------------

FAVICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <rect width="64" height="64" rx="8" fill="#1c1c1c"/>
  <path d="M8 20 L18 46 L30 28 L42 46 L52 20" fill="none" stroke="#ffffff"
        stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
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
  "background_color": "#1c1c1c",
  "theme_color": "#1c1c1c",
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

    def add(seg, priority):
        rows.append(f"""  <url>
    <loc>{SITE_ORIGIN}/{seg}</loc>
    <xhtml:link rel="alternate" hreflang="ja" href="{SITE_ORIGIN}/{seg}"/>
    <xhtml:link rel="alternate" hreflang="en" href="{SITE_ORIGIN}/en/{seg}"/>
    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE_ORIGIN}/{seg}"/>
    <changefreq>monthly</changefreq>
    <priority>{priority}</priority>
  </url>""")

    for p in PAGES:
        if p["priority"] is not None:
            add(p["file"], p["priority"])
    for w in WORKS:
        add(f"works/{w['slug']}.html", "0.6")

    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"\n'
            '        xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            + "\n".join(rows) + "\n</urlset>\n")


# ---------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------

def main() -> int:
    for d in ("en", "works", "en/works"):
        (OUT / d).mkdir(parents=True, exist_ok=True)

    written = []

    for lang in ("ja", "en"):
        top = OUT if lang == "ja" else OUT / "en"

        for p in PAGES:
            base = "" if lang == "ja" else "../"
            title = p["ja_title"] if lang == "ja" else p["en_title"]
            desc = p["ja_desc"] if lang == "ja" else p["en_desc"]
            doc = document(lang, p["file"], title, desc, p["body"](lang, base))
            path = top / p["file"]
            path.write_text(doc, encoding="utf-8")
            written.append(path)

        for w in WORKS:
            base = "../" if lang == "ja" else "../../"
            title = w["ja_title"] if lang == "ja" else w["en_title"]
            meta = w["ja_meta"] if lang == "ja" else w["en_meta"]
            page_title = f"{title}｜{COMPANY}" if lang == "ja" else f"{title} | {COMPANY}"
            if lang == "ja":
                desc = f"{title}｜{meta}｜{COMPANY} の制作実績。東京・新宿のクリエイティブディレクション／プロダクションデザインスタジオ。"
            else:
                desc = f"{title} — {meta}. A project by {COMPANY}, a creative direction and production design studio in Shinjuku, Tokyo."
            doc = document(lang, f"{w['slug']}.html", page_title, desc,
                           work_body(w, lang, base), in_works=True)
            path = top / "works" / f"{w['slug']}.html"
            path.write_text(doc, encoding="utf-8")
            written.append(path)

    (OUT / "favicon.svg").write_text(FAVICON, encoding="utf-8")
    (OUT / "site.webmanifest").write_text(WEBMANIFEST, encoding="utf-8")
    (OUT / "robots.txt").write_text(ROBOTS, encoding="utf-8")
    (OUT / "sitemap.xml").write_text(sitemap(), encoding="utf-8")
    written += [OUT / "favicon.svg", OUT / "site.webmanifest",
                OUT / "robots.txt", OUT / "sitemap.xml"]

    print(f"{len(written)} files written to {OUT.relative_to(ROOT)}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
