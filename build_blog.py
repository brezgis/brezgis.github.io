#!/usr/bin/env python3
"""Static blog builder for brezgis.com — "Ledger" layout, single-page.

The blog lives as a section of the homepage. Reads posts/*.md (frontmatter +
Markdown) and produces:
  - blog/<slug>.html   one styled page per post
  - index.html         injects the full post list into the Blog section

Each post page links back to the in-page Blog section. There is no separate
blog index page — the homepage section is the blog.

No external services, no build chain — just python-markdown.
Run from the repo root:  python3 build_blog.py
"""
import os
import re
import html
from datetime import datetime

import markdown

ROOT = os.path.dirname(os.path.abspath(__file__))
POSTS_DIR = os.path.join(ROOT, "posts")
BLOG_DIR = os.path.join(ROOT, "blog")
RESEARCH_SRC = os.path.join(ROOT, "research-posts")  # research entries (Markdown)
RESEARCH_DIR = os.path.join(ROOT, "research")        # rendered research pages
INDEX = os.path.join(ROOT, "index.html")
SITE_URL = "https://brezgis.com"  # for canonical + Open Graph absolute URLs

EXCERPT_WORDS = 20  # how many leading words of each post show in the list
DESC_CHARS = 200    # how many leading characters feed the <meta>/OG description

FONTS = ('<link href="https://fonts.googleapis.com/css2?family=Source+Serif+4:'
         'ital,opsz,wght@0,8..60,300;0,8..60,400;0,8..60,600;1,8..60,300;'
         '1,8..60,400&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">')

POST_TMPL = """<!DOCTYPE html>
<html lang="en">
<head>
  <!-- Google tag (gtag.js): only on the live site, so dev previews and
       local screenshots don't count as visits -->
  <script>
    (function () {{
      var h = location.hostname;
      if (h === 'brezgis.com' || h === 'www.brezgis.com') {{
        window.dataLayer = window.dataLayer || [];
        window.gtag = function () {{ dataLayer.push(arguments); }};
        gtag('js', new Date());
        gtag('config', 'G-GKLF5RCLQJ');
        var ga = document.createElement('script');
        ga.async = true;
        ga.src = 'https://www.googletagmanager.com/gtag/js?id=G-GKLF5RCLQJ';
        document.head.appendChild(ga);
      }}
    }})();
  </script>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title} — Anna Brežģis</title>
  <meta name="description" content="{summary}">
{social}
  <link rel="icon" type="image/png" href="../assets/icons/favicon.png">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  {fonts}
  <link rel="stylesheet" href="../css/style.css">
  <link rel="stylesheet" href="../css/blog.css">{extra_css}
</head>
<body>

  <nav class="navbar" id="navbar">
    <ul>
      <li><a href="../index.html#home" class="nav-link">Home</a></li>
      <li><a href="../index.html#research" class="nav-link{act_research}">Research</a></li>
      <li><a href="../index.html#blog" class="nav-link{act_blog}">Blog</a></li>
      <li><a href="../index.html#sharabara" class="nav-link" lang="ru">Шара-бара</a></li>
    </ul>
  </nav>

  <article class="post">
    <div class="container post-container">
      <a class="post-back" href="{back_href}">← {back_label}</a>
      <header class="post-header">
        <p class="post-date">{date_display}{draft_badge}</p>
        <h1 class="post-title">{title}</h1>{header_extra}
      </header>
      <div class="post-body">
{body}
      </div>
    </div>
  </article>

  {footer}

{script}

</body>
</html>
"""

# Inline email handler for post pages — same obfuscated-display / copy-on-click
# behavior as the homepage.
EMAIL_SCRIPT = """  <script>
    (function () {
    // --- Email: shown obfuscated, assembled only on click and copied to the
    // clipboard (never written into the HTML source). ---
    function copyToClipboard(text) {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        return navigator.clipboard.writeText(text).then(() => true).catch(() => false);
      }
      try {
        const ta = document.createElement('textarea');
        ta.value = text; ta.style.position = 'fixed'; ta.style.opacity = '0';
        document.body.appendChild(ta); ta.select();
        const ok = document.execCommand('copy');
        document.body.removeChild(ta);
        return Promise.resolve(ok);
      } catch (_) { return Promise.resolve(false); }
    }
    function copyEmail(e) {
      e.preventDefault();
      const addr = ['anna', 'brezgis.com'].join('@');
      const clicked = e.currentTarget;
      const label = clicked.querySelector('#email-text');
      copyToClipboard(addr).then((ok) => {
        if (label) {
          const shown = label.textContent;
          label.textContent = ok ? 'Copied \u2713' : addr;
          window.setTimeout(() => { label.textContent = shown; }, 1200);
        } else {
          clicked.title = ok ? 'Copied!' : addr;
          window.setTimeout(() => { clicked.title = 'Click to copy email'; }, 1200);
        }
      });
    }
    window.copyEmail = copyEmail;
    })();
  </script>"""

# Click any post photo to open it large; close with the ×, the backdrop, or Esc.
LIGHTBOX_SCRIPT = """  <script>
    (function () {
      var imgs = document.querySelectorAll('.post-body figure img, .post-body .fig-pair-imgs img');
      if (!imgs.length) return;
      var box = document.createElement('div');
      box.className = 'lightbox';
      box.innerHTML = '<button class="lightbox-close" type="button" aria-label="Close">&times;</button><img alt="">';
      document.body.appendChild(box);
      var boxImg = box.querySelector('img');
      function open(im) { boxImg.src = im.currentSrc || im.src; boxImg.alt = im.alt || ''; box.classList.add('open'); document.body.style.overflow = 'hidden'; }
      function close() { box.classList.remove('open'); document.body.style.overflow = ''; boxImg.removeAttribute('src'); }
      imgs.forEach(function (im) { im.addEventListener('click', function () { open(im); }); });
      box.querySelector('.lightbox-close').addEventListener('click', close);
      box.addEventListener('click', function (e) { if (e.target === box) close(); });
      document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && box.classList.contains('open')) close(); });
    })();
  </script>"""

ROW_TMPL = """        <li><a class="postlist-row" href="{href}"{target}>
          <span class="postlist-date">{date_short}</span>
          <span class="postlist-main"><span class="postlist-title">{title}{draft_tag}</span><span class="postlist-sum">{summary}</span></span>
        </a></li>"""


def parse_frontmatter(text):
    meta, body = {}, text
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            for line in text[3:end].strip().splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip()] = v.strip().strip('"').strip("'")
            body = text[end + 4:].lstrip("\n")
    return meta, body


def make_excerpt(body, n=EXCERPT_WORDS):
    """First ~n words of the leading prose, for the post list."""
    words = []
    for line in body.splitlines():
        s = line.strip()
        if not s:
            continue
        if s[0] in "<#|":          # skip HTML blocks, headings, tables
            if words:
                break              # stop once we've passed the opening prose
            continue
        s = re.sub(r"<[^>]+>", "", s)                     # inline HTML tags
        s = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", s)        # images
        s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)    # links -> text
        s = re.sub(r"[*_`>#]", "", s)                     # inline marks
        words.extend(s.split())
        if len(words) >= n:
            break
    text = " ".join(words[:n]).rstrip(",;:—- ")
    if len(words) > n:
        text += "…"
    return text


def make_char_excerpt(body, n=DESC_CHARS):
    """First ~n characters of the leading prose, cut at a sentence boundary
    when possible (else a word boundary). Used as the <meta>/Open Graph
    description when a post carries no hand-written summary."""
    chunks = []
    for line in body.splitlines():
        s = line.strip()
        if not s:
            if chunks:
                break              # stop at the end of the opening paragraph
            continue
        if s[0] in "<#|":          # skip HTML blocks, headings, tables
            if chunks:
                break
            continue
        s = re.sub(r"<[^>]+>", "", s)                     # inline HTML tags
        s = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", s)        # images
        s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)    # links -> text
        s = re.sub(r"[*_`>#]", "", s)                     # inline marks
        chunks.append(s)
    text = " ".join(chunks).strip()
    if len(text) <= n:
        return text
    # keep whole sentences up to the n-char mark (always at least the first);
    # if even the first sentence overshoots, trim to a word boundary + ellipsis
    ends = [mm.start() + 1 for mm in re.finditer(r"[.!?](?=\s|$)", text)]
    chosen = 0
    for e in ends:
        if e <= n:
            chosen = e
        else:
            break
    if not chosen and ends and ends[0] <= n + 40:
        chosen = ends[0]          # first sentence ends just past n — keep it whole
    if chosen:
        return text[:chosen].strip()
    cut = text[:n]
    if " " in cut:
        cut = cut[:cut.rfind(" ")]
    return cut.rstrip(",;:—- ") + "…"


def load_posts(src=POSTS_DIR):
    posts = []
    for fn in os.listdir(src):
        if not fn.endswith(".md"):
            continue
        with open(os.path.join(src, fn), encoding="utf-8") as f:
            meta, body = parse_frontmatter(f.read())
        meta["slug"] = meta.get("slug") or os.path.splitext(fn)[0]
        meta["title"] = meta.get("title", meta["slug"])
        meta["summary"] = meta.get("summary", "")
        meta["draft"] = str(meta.get("draft", "")).lower() in ("1", "true", "yes")
        # Press items (`press: <outlet>` + `link: <url>`) are list rows that
        # point at someone else's article: no page of their own, no sitemap URL.
        meta["press"] = meta.get("press", "")
        if meta["press"] and not meta.get("link"):
            raise SystemExit("{}: press items need a `link:` to the article".format(fn))
        # Drafts are undated: they show no date and float to the top of the
        # list (most recently edited first). A post gets its date when it's
        # published.
        if meta["draft"]:
            meta["_dt"] = datetime.strptime(meta["date"], "%Y-%m-%d") if "date" in meta else None
            meta["_mtime"] = os.path.getmtime(os.path.join(src, fn))
            meta["date_display"] = meta["date_short"] = ""
        else:
            if "date" not in meta:
                raise SystemExit("{}: published posts need a `date:` (YYYY-MM-DD)".format(fn))
            dt = datetime.strptime(meta["date"], "%Y-%m-%d")
            meta["_dt"] = dt
            meta["date_display"] = meta.get("display_date") or dt.strftime("%B %Y")
            meta["date_short"] = dt.strftime("%b %Y")
        meta["_body"] = body
        meta["excerpt"] = make_excerpt(body)          # ~20 words, for the post list
        meta["excerpt_long"] = make_char_excerpt(body)  # ~200 chars, for descriptions
        # The <meta>/OG description is the opening of the post itself unless a
        # post sets an explicit `summary:` override in its frontmatter.
        if not meta["summary"]:
            meta["summary"] = meta["excerpt_long"]
        posts.append(meta)
    # A draft's optional `date:` is only a sort key (not shown); undated drafts
    # go first, most recently edited first.
    drafts = sorted((m for m in posts if m["draft"]),
                    key=lambda m: (m["_dt"] is None, m["_dt"] or datetime.min, m["_mtime"]), reverse=True)
    published = sorted((m for m in posts if not m["draft"]), key=lambda m: m["_dt"], reverse=True)
    return drafts + published


def social_meta(m, section="blog"):
    """Open Graph + Twitter-card tags so posts preview nicely when shared.

    Uses a dedicated 1200x630 card at assets/img/blog/og-<slug>.jpg when one
    exists; otherwise falls back to the post's first inline image, then to the
    site portrait. og:image:width/height are only emitted for the known-size
    dedicated card.
    """
    slug = m["slug"]
    canonical = "{}/{}/{}.html".format(SITE_URL, section, slug)
    card_rel = "assets/img/blog/og-{}.jpg".format(slug)
    if os.path.exists(os.path.join(ROOT, card_rel)):
        img = "{}/{}".format(SITE_URL, card_rel)
        dims = ('\n  <meta property="og:image:width" content="1200">'
                '\n  <meta property="og:image:height" content="630">')
    else:
        mm = re.search(r'src="\.\./(assets/[^"]+\.(?:jpg|jpeg|png|webp))"', m["_body"])
        rel = m.get("image") or (mm.group(1) if mm else "assets/img/photo.jpg")
        img = "{}/{}".format(SITE_URL, rel)
        dims = ""
    t = html.escape(m["title"])
    d = html.escape(m["summary"])
    return (
        '  <link rel="canonical" href="{canon}">\n'
        '  <link rel="alternate" type="application/atom+xml" title="Anna Brežģis" href="../feed.xml">\n'
        '  <meta property="og:type" content="article">\n'
        '  <meta property="og:site_name" content="Anna Brežģis">\n'
        '  <meta property="og:title" content="{t}">\n'
        '  <meta property="og:description" content="{d}">\n'
        '  <meta property="og:url" content="{canon}">\n'
        '  <meta property="og:image" content="{img}">{dims}\n'
        '  <meta name="twitter:card" content="summary_large_image">\n'
        '  <meta name="twitter:site" content="@annabrezgis">\n'
        '  <meta name="twitter:title" content="{t}">\n'
        '  <meta name="twitter:description" content="{d}">\n'
        '  <meta name="twitter:image" content="{img}">'
    ).format(canon=canonical, t=t, d=d, img=img, dims=dims)


def get_footer():
    """Reuse the homepage footer verbatim so post pages stay in sync."""
    with open(INDEX, encoding="utf-8") as f:
        s = f.read()
    m = re.search(r'<footer class="footer".*?</footer>', s, re.S)
    return m.group(0) if m else ""



def asset_url(u):
    """Append ?v=<mtime> to a local stylesheet/script path so browsers refetch it
    after it changes (a stale cached CSS file broke the metaphor tables once)."""
    u = u.strip()
    if u.startswith(("http://", "https://")) or "?" in u:
        return u
    path = os.path.normpath(os.path.join(BLOG_DIR, u))   # pages live one level down
    try:
        return "{}?v={}".format(u, int(os.path.getmtime(path)))
    except OSError:
        return u


def version_scripts(body_html):
    """Version local <script src="../js/..."> tags inside page bodies the same way."""
    return re.sub(r'(<script src=")(\.\./js/[^"?]+)(")',
                  lambda mm: mm.group(1) + asset_url(mm.group(2)) + mm.group(3), body_html)


_IMG_TAG = re.compile(r"<img\b[^>]*>", re.I)
_IMG_SIZE_CACHE = {}


def _img_size(src):
    """Intrinsic (w, h) of a local raster image referenced from blog/, or None."""
    if not src or re.match(r"^(https?:)?//|^data:", src) or src.lower().endswith(".svg"):
        return None
    path = os.path.normpath(os.path.join(BLOG_DIR, src.split("?")[0].split("#")[0]))
    if path not in _IMG_SIZE_CACHE:
        try:
            from PIL import Image
            with Image.open(path) as im:
                _IMG_SIZE_CACHE[path] = im.size
        except Exception:
            _IMG_SIZE_CACHE[path] = None
    return _IMG_SIZE_CACHE[path]


def enhance_imgs(body_html):
    """Give post images intrinsic width/height (so the page doesn't jump as they
    arrive; CSS keeps height:auto), decoding="async", and loading="lazy" on all
    but the first, so a photo-heavy post only fetches what's near the screen.
    Attributes already written by hand in the markdown are left alone."""
    seen = [0]

    def fix(m):
        tag = m.group(0)
        seen[0] += 1
        has = lambda a: re.search(r"\s{}\s*=".format(a), tag, re.I)
        add = []
        src = re.search(r'\ssrc\s*=\s*"([^"]*)"', tag, re.I)
        size = _img_size(html.unescape(src.group(1))) if src else None
        if size and not has("width") and not has("height"):
            add.append('width="{}" height="{}"'.format(*size))
        if not has("loading") and seen[0] > 1:
            add.append('loading="lazy"')
        if not has("decoding"):
            add.append('decoding="async"')
        if not add:
            return tag
        end = -2 if tag.endswith("/>") else -1
        return tag[:end].rstrip() + " " + " ".join(add) + tag[end:]

    return _IMG_TAG.sub(fix, body_html)


def render_posts(posts):
    os.makedirs(BLOG_DIR, exist_ok=True)
    footer = get_footer()
    md = markdown.Markdown(extensions=["extra", "smarty", "sane_lists"])
    for m in posts:
        if m["press"]:
            continue
        md.reset()
        body_html = enhance_imgs(version_scripts(md.convert(m["_body"])))
        # optional frontmatter `css: path.css, other.css` -> extra head links
        extra_css = "".join(
            '\n  <link rel="stylesheet" href="{}">'.format(html.escape(asset_url(u)))
            for u in m.get("css", "").split(",") if u.strip()
        )
        out = POST_TMPL.format(
            title=html.escape(m["title"]),
            summary=html.escape(m["summary"]),
            social=social_meta(m),
            extra_css=extra_css,
            fonts=FONTS,
            act_research="", act_blog=" active",
            back_href="../index.html#blog", back_label="All posts", header_extra="",
            date_display=html.escape(m["date_display"]),
            draft_badge='<span class="post-draft-badge">draft</span>' if m["draft"] else "",
            body=body_html,
            footer=footer,
            script=EMAIL_SCRIPT + "\n" + LIGHTBOX_SCRIPT,
        )
        with open(os.path.join(BLOG_DIR, m["slug"] + ".html"), "w", encoding="utf-8") as f:
            f.write(out)


def row(m):
    # Press items show a ↗ after the title and open the article in a new tab;
    # their list text is a quoted opening of the article (the post body).
    press = bool(m.get("press"))
    summary = m["excerpt"]
    if press:
        summary = "\u201c{}\u201d".format(m["excerpt"]) if m["excerpt"] else m["summary"]
    return ROW_TMPL.format(
        href=html.escape(m["link"]) if press else "blog/" + m["slug"] + ".html",
        target=' target="_blank" rel="noopener"' if press else "",
        date_short=html.escape(m["date_short"]),
        title=html.escape(m["title"]),
        draft_tag=(' <span class="draft-tag">draft</span>' if m["draft"] else "")
                  + (' <span class="postlist-ext" aria-label="external link">&#8599;</span>' if press else ""),
        summary=html.escape(summary),
    )


def ensure_scaffold(s):
    if "css/blog.css" not in s:
        s = s.replace(
            '<link rel="stylesheet" href="css/style.css">',
            '<link rel="stylesheet" href="css/style.css">\n'
            '  <link rel="stylesheet" href="css/blog.css">',
        )
    s = s.replace("and the things in between. Coming soon.",
                  "and the things in between.")
    if "BLOG:CARDS:START" not in s:
        s = re.sub(
            r'<div class="blog-preview">.*?</div>\s*</div>',
            '<div class="blog-preview">\n'
            '        <!-- BLOG:CARDS:START -->\n'
            '        <!-- BLOG:CARDS:END -->\n'
            '      </div>',
            s, count=1, flags=re.S,
        )
    return s


# Research feed, after itsmaks.com: entries grouped by year (the year sits in a
# left gutter on its first entry), each with a picture, title, authors (Anna in
# bold), a quiet venue line, a blurb, and a row of plain links.
FEED_ITEM_TMPL = """          <li class="rfeed-item">
            <a class="rfeed-imglink" href="{href}" tabindex="-1" aria-hidden="true">{img}</a>
            <div class="rfeed-text">
              <h4 class="rfeed-title"><a href="{href}">{title}</a>{draft_tag}</h4>
{authors}              <p class="rfeed-meta">{meta}</p>
              <p class="rfeed-blurb">{blurb}</p>
{links}            </div>
          </li>"""

ME = "Anna Brežģis"


def research_authors(m):
    """frontmatter `authors: A, B, Anna Brežģis`, Anna in bold. Entries without
    an `authors:` line (e.g. course papers) show no author line at all."""
    names = [n.strip() for n in m.get("authors", "").split(",") if n.strip()]
    return ", ".join("<strong>{}</strong>".format(html.escape(n)) if n.rstrip("*") == ME
                     else html.escape(n) for n in names)


def research_meta_line(m):
    """'Paper · NeurReps 2026' — whichever parts the entry has."""
    parts = [m.get("kind", ""), m.get("venue", "")]
    return " · ".join(html.escape(p) for p in parts if p)


def research_links(m, from_index=False):
    """frontmatter `links: PDF | ../assets/…; OpenReview | https://…`. Paths are
    written relative to the entry page; the homepage feed drops the leading ../"""
    out = []
    for item in m.get("links", "").split(";"):
        if "|" in item:
            label, url = (x.strip() for x in item.split("|", 1))
            if from_index and url.startswith("../"):
                url = url[3:]
            out.append('<a href="{}" target="_blank" rel="noopener">{}</a>'.format(
                html.escape(url), html.escape(label)))
    return out


def render_research(entries):
    os.makedirs(RESEARCH_DIR, exist_ok=True)
    footer = get_footer()
    md = markdown.Markdown(extensions=["extra", "smarty", "sane_lists"])
    for m in entries:
        md.reset()
        links = research_links(m)
        extra = ""
        if m.get("authors"):
            extra += '\n        <p class="research-page-authors">{}</p>'.format(research_authors(m))
        extra += '\n        <p class="research-page-meta">{}</p>'.format(research_meta_line(m))
        if links:
            extra += '\n        <p class="research-page-links">{}</p>'.format(
                '<span class="rfeed-sep"> · </span>'.join(l.replace("</a>", " &#8599;</a>") for l in links))
        if m.get("image") and m.get("hero") != "none":   # hero: none -> thumbnail only
            extra += '\n        <img class="research-page-hero" src="../{}" alt="">'.format(html.escape(m["image"]))
        out = POST_TMPL.format(
            title=html.escape(m["title"]),
            summary=html.escape(m.get("blurb") or m["summary"]),
            social=social_meta(m, "research"),
            extra_css='\n  <link rel="stylesheet" href="../css/research.css">' + "".join(
                '\n  <link rel="stylesheet" href="{}">'.format(html.escape(asset_url(u)))
                for u in m.get("css", "").split(",") if u.strip()),
            fonts=FONTS,
            act_research=" active", act_blog="",
            back_href="../index.html#research", back_label="Research",
            header_extra=extra,
            date_display="",
            draft_badge='<span class="post-draft-badge">draft</span>' if m["draft"] else "",
            body=version_scripts(md.convert(m["_body"])),
            footer=footer,
            script=EMAIL_SCRIPT + "\n" + LIGHTBOX_SCRIPT,
        )
        with open(os.path.join(RESEARCH_DIR, m["slug"] + ".html"), "w", encoding="utf-8") as f:
            f.write(out)


def update_research_feed(entries):
    # Grouped by year (a heading above each group), newest first. The author line only appears on co-authored work
    # (it's Anna's own site); the venue sits under the title and any outside links at the bottom.
    if entries:
        def meta(m):
            return research_meta_line(m)
        def links(m):
            ls = [a.replace("</a>", " &#8599;</a>") for a in research_links(m, from_index=True)]
            return ('              <p class="rfeed-meta rfeed-links">{}</p>\n'.format(
                '<span class="rfeed-sep"> · </span>'.join(ls)) if ls else "")
        groups = []                       # [(year, [entries])], newest first; a heading above each
        for m in entries:
            year = str(m["_dt"].year) if m["_dt"] else "Drafts"
            if not groups or groups[-1][0] != year:
                groups.append((year, []))
            groups[-1][1].append(m)
        parts = []
        for year, ms in groups:
            items = "\n".join(FEED_ITEM_TMPL.format(
            href="research/" + m["slug"] + ".html",
            img=('<img class="rfeed-img" src="{}" alt="" loading="lazy">'.format(html.escape(m["image"]))
                 if m.get("image") else '<span class="rfeed-img rfeed-img--empty"></span>'),
            title=html.escape(m["title"]),
            draft_tag=' <span class="draft-tag">draft</span>' if m["draft"] else "",
            authors=('              <p class="rfeed-authors">{}</p>\n'.format(research_authors(m))
                     if [n for n in m.get("authors", "").split(",") if n.strip() and n.strip() != ME] else ""),
            meta=meta(m),
            blurb=html.escape(m.get("blurb") or m["excerpt"]),
            links=links(m),
        ) for m in ms)
            parts.append('        <section class="rfeed-year">\n'
                         '          <h3 class="rfeed-yearlabel">{}</h3>\n'
                         '          <ul class="rfeed">\n{}\n          </ul>\n'
                         '        </section>'.format(year, items))
        block = "\n" + "\n".join(parts) + "\n        "
    else:
        block = '\n        <p class="section-intro">Coming soon!</p>\n        '
    with open(INDEX, encoding="utf-8") as f:
        s = f.read()
    s = re.sub(
        r"(<!-- RESEARCH:FEED:START -->).*?(<!-- RESEARCH:FEED:END -->)",
        lambda mm: mm.group(1) + block + mm.group(2),
        s, flags=re.S,
    )
    with open(INDEX, "w", encoding="utf-8") as f:
        f.write(s)


def update_index(posts):
    # The in-page Blog section IS the full blog — every post, no teaser,
    # no separate /blog/ page.
    rows = "\n".join(row(m) for m in posts)
    block = '\n        <ul class="postlist">\n' + rows + '\n        </ul>\n        '
    with open(INDEX, encoding="utf-8") as f:
        s = f.read()
    s = ensure_scaffold(s)
    s = re.sub(
        r"(<!-- BLOG:CARDS:START -->).*?(<!-- BLOG:CARDS:END -->)",
        lambda mm: mm.group(1) + block + mm.group(2),
        s, flags=re.S,
    )
    with open(INDEX, "w", encoding="utf-8") as f:
        f.write(s)


SITEMAP = os.path.join(ROOT, "sitemap.xml")


def write_sitemap(posts, research=()):
    """sitemap.xml: the homepage plus every published (non-draft) post.
    Post lastmod is the post date; the homepage takes the newest post's date.
    A future date (a research page dated to its conference) is capped at today."""
    published = [m for m in posts if not m["draft"]]
    research = [m for m in research if not m["draft"]]
    newest = max((m["_dt"] for m in published + research), default=datetime.now())
    urls = [(SITE_URL + "/", newest, "weekly", "1.0")]
    urls += [("{}/blog/{}.html".format(SITE_URL, m["slug"]), m["_dt"], "yearly", "0.7")
             for m in published if not m["press"]]
    urls += [("{}/research/{}.html".format(SITE_URL, m["slug"]), m["_dt"], "monthly", "0.8") for m in research]
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    today = datetime.now()
    for loc, dt, freq, pri in urls:
        dt = min(dt, today)
        lines += ["  <url>",
                  "    <loc>{}</loc>".format(html.escape(loc)),
                  "    <lastmod>{}</lastmod>".format(dt.strftime("%Y-%m-%d")),
                  "    <changefreq>{}</changefreq>".format(freq),
                  "    <priority>{}</priority>".format(pri),
                  "  </url>"]
    lines.append("</urlset>")
    with open(SITEMAP, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return len(urls)


FEED = os.path.join(ROOT, "feed.xml")


def write_feed(posts):
    """feed.xml: an Atom feed of every published (non-draft) post, newest first,
    with the post summary as content and the canonical URL as the entry id."""
    published = [m for m in posts if not m["draft"]]
    updated = max((m["_dt"] for m in published), default=datetime.now())
    iso = lambda dt: dt.strftime("%Y-%m-%dT00:00:00Z")
    out = ['<?xml version="1.0" encoding="utf-8"?>',
           '<feed xmlns="http://www.w3.org/2005/Atom">',
           '  <title>Anna Brežģis</title>',
           '  <subtitle>Blog: updates, essays, and stray thoughts.</subtitle>',
           '  <link href="{}/"/>'.format(SITE_URL),
           '  <link href="{}/feed.xml" rel="self"/>'.format(SITE_URL),
           '  <id>{}/</id>'.format(SITE_URL),
           '  <updated>{}</updated>'.format(iso(updated)),
           '  <author><name>Anna Brežģis</name></author>']
    for m in published:
        url = m["link"] if m["press"] else "{}/blog/{}.html".format(SITE_URL, m["slug"])
        out += ['  <entry>',
                '    <title>{}</title>'.format(html.escape(m["title"])),
                '    <link href="{}"/>'.format(url),
                '    <id>{}</id>'.format(url),
                '    <published>{}</published>'.format(iso(m["_dt"])),
                '    <updated>{}</updated>'.format(iso(m["_dt"])),
                '    <summary>{}</summary>'.format(html.escape(m["summary"])),
                '  </entry>']
    out.append('</feed>')
    with open(FEED, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    return len(published)


def main():
    posts = load_posts()
    research = load_posts(RESEARCH_SRC) if os.path.isdir(RESEARCH_SRC) else []
    render_posts(posts)
    update_index(posts)
    render_research(research)
    update_research_feed(research)
    n_urls = write_sitemap(posts, research)
    n_feed = write_feed(posts)
    print("Wrote feed.xml ({} entries)".format(n_feed))
    print("Wrote sitemap.xml ({} URLs)".format(n_urls))
    print("Built {} post(s) + in-page blog section:".format(len(posts)))
    for m in posts:
        flag = " [draft]" if m["draft"] else " [press]" if m["press"] else ""
        print("  - {:<20} {}{}".format(m["slug"], m["date_short"], flag))
    print("Built {} research entr{}:".format(len(research), "y" if len(research) == 1 else "ies"))
    for m in research:
        flag = " [draft]" if m["draft"] else ""
        print("  - {:<20} {}{}".format(m["slug"], m["date_short"], flag))


if __name__ == "__main__":
    main()
