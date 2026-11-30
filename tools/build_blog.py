#!/usr/bin/env python3
"""
Build /blog from Markdown files in blog/posts/.

    python3 tools/build_blog.py

Add a post by creating blog/posts/your-slug.md. The filename is the URL slug
(blog/posts/your-slug.md is served at /blog/your-slug). No other file needs
editing: this script writes the article, the index, blog/rss.xml, and appends
the posts to sitemap.xml and llms.txt. tools/build.py and tools/build_netlify.py
both run it, so a Netlify deploy picks up a new file on its own.

Front matter, between --- lines, one field per line:

    ---
    title: Post title
    description: One sentence used for the meta description, the index card and the RSS item.
    date: 2026-11-30
    author: Forward Framework
    ---

author is optional and defaults to Forward Framework. Write the body in
Markdown: paragraphs, ## and ### headings, - lists, 1. lists, **bold**,
*italic*, `code`, [links](/path) and > quotes. Do not invent statistics,
clients or testimonials.
"""

import html
import os
import re
import sys
from datetime import datetime, timezone
from email.utils import format_datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as site

ROOT = site.ROOT
POSTS = os.path.join(ROOT, "blog", "posts")
SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def inline(src):
    """Inline Markdown. Text is escaped; only the marks we emit are tags."""
    out = []
    i = 0
    while i < len(src):
        if src.startswith("**", i):
            end = src.find("**", i + 2)
            if end != -1:
                out.append("<strong>" + inline(src[i + 2:end]) + "</strong>")
                i = end + 2
                continue
        if src.startswith("`", i):
            end = src.find("`", i + 1)
            if end != -1:
                out.append("<code>" + html.escape(src[i + 1:end]) + "</code>")
                i = end + 1
                continue
        if src.startswith("[", i):
            m = re.match(r"\[([^\]]+)\]\(([^)\s]+)\)", src[i:])
            if m:
                href = html.escape(m.group(2), quote=True)
                out.append('<a href="' + href + '">' + inline(m.group(1)) + "</a>")
                i += m.end()
                continue
        if src.startswith("*", i):
            end = src.find("*", i + 1)
            if end != -1:
                out.append("<em>" + inline(src[i + 1:end]) + "</em>")
                i = end + 1
                continue
        n = i + 1
        while n < len(src) and src[n] not in "`[*":
            n += 1
        out.append(html.escape(src[i:n]))
        i = n
    return "".join(out)


def markdown_to_html(md):
    lines = md.replace("\r\n", "\n").strip("\n").split("\n")
    blocks = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if line.startswith("### "):
            blocks.append("<h3>" + inline(line[4:].strip()) + "</h3>")
            i += 1
            continue
        if line.startswith("## "):
            blocks.append("<h2>" + inline(line[3:].strip()) + "</h2>")
            i += 1
            continue
        if line.startswith("> "):
            quote = []
            while i < len(lines) and (lines[i].startswith("> ") or lines[i] == ">"):
                quote.append(lines[i][2:] if lines[i].startswith("> ") else "")
                i += 1
            blocks.append("<blockquote><p>" + inline(" ".join(quote).strip()) + "</p></blockquote>")
            continue
        if re.match(r"[-*] ", line):
            items = []
            while i < len(lines) and re.match(r"[-*] ", lines[i]):
                items.append("<li>" + inline(lines[i][2:].strip()) + "</li>")
                i += 1
            blocks.append("<ul>\n" + "\n".join(items) + "\n</ul>")
            continue
        if re.match(r"\d+\. ", line):
            items = []
            while i < len(lines) and re.match(r"\d+\. ", lines[i]):
                items.append("<li>" + inline(re.sub(r"^\d+\. ", "", lines[i]).strip()) + "</li>")
                i += 1
            blocks.append("<ol>\n" + "\n".join(items) + "\n</ol>")
            continue
        para = [line.strip()]
        i += 1
        while i < len(lines) and lines[i].strip() and not _block_start(lines[i]):
            para.append(lines[i].strip())
            i += 1
        blocks.append("<p>" + inline(" ".join(para)) + "</p>")
    html_out = "\n".join(blocks)
    if "<h2>" not in html_out:
        raise SystemExit("A post rendered without a heading — Markdown was not parsed")
    return html_out


def _block_start(line):
    return line.startswith(("## ", "### ", "> ", "- ", "* ")) or bool(re.match(r"\d+\. ", line))


def parse_post(path):
    text = open(path, encoding="utf-8").read().replace("\r\n", "\n")
    if not text.startswith("---\n"):
        raise SystemExit(f"{path} must start with --- front matter")
    end = text.find("\n---\n", 3)
    if end == -1:
        raise SystemExit(f"{path} front matter is not closed with ---")
    meta = {}
    for line in text[4:end].splitlines():
        if not line.strip():
            continue
        if ":" not in line:
            raise SystemExit(f"{path} has a front-matter line without a colon: {line}")
        key, val = line.split(":", 1)
        meta[key.strip()] = val.strip().strip('"').strip("'")
    slug = os.path.splitext(os.path.basename(path))[0]
    if not SLUG.match(slug):
        raise SystemExit(f"{path} slug must be lowercase words separated by hyphens")
    for key in ("title", "description", "date"):
        if not meta.get(key):
            raise SystemExit(f"{path} is missing {key}")
    try:
        datetime.strptime(meta["date"], "%Y-%m-%d")
    except ValueError:
        raise SystemExit(f"{path} date must be YYYY-MM-DD")
    meta["slug"] = slug
    meta["author"] = meta.get("author") or "Forward Framework"
    meta["body"] = text[end + 5:]
    return meta


def load_posts():
    if not os.path.isdir(POSTS):
        raise SystemExit(f"Missing {POSTS}")
    files = [os.path.join(POSTS, f) for f in os.listdir(POSTS) if f.endswith(".md")]
    posts = [parse_post(f) for f in files]
    if not posts:
        raise SystemExit("blog/posts has no Markdown files")
    posts.sort(key=lambda p: p["date"], reverse=True)
    return posts


def pretty_date(iso):
    dt = datetime.strptime(iso, "%Y-%m-%d")
    return f"{dt.strftime('%B')} {dt.day}, {dt.year}"


def rss_date(iso):
    dt = datetime.strptime(iso, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    return format_datetime(dt)


def article_head(post):
    title = html.escape(post["title"], quote=True)
    author = html.escape(post["author"], quote=True)
    return (
        f'<meta property="article:published_time" content="{post["date"]}">\n'
        f'<meta property="article:modified_time" content="{post["date"]}">\n'
        f'<meta property="article:author" content="{author}">\n'
        f'<link rel="alternate" type="application/rss+xml" title="{title}" href="/blog/rss.xml">\n'
    )


def render_posts(posts):
    for post in posts:
        url = f"{site.SITE}/blog/{post['slug']}.html"
        trail = [("Home", "/"), ("Blog", "/blog/"), (post["title"], None)]
        body_html = markdown_to_html(post["body"])
        author = html.escape(post["author"])
        title = html.escape(post["title"])
        body = f"""
{site.crumbs(trail)}
<section class="hero" style="padding-block:clamp(2.5rem,5vw,4rem) clamp(2rem,4vw,3rem)">
  <div class="wrap">
    <div style="max-width:760px">
      <span class="eyebrow">Blog</span>
      <h1 class="balance">{title}</h1>
      <p class="article-meta">
        <span>By {author}</span>
        <time datetime="{post['date']}">{pretty_date(post['date'])}</time>
      </p>
    </div>
  </div>
</section>
<article class="section">
  <div class="wrap prose">
{body_html}
  </div>
</article>
"""
        schema = {"@context": "https://schema.org", "@graph": [
            site.crumb_schema(trail),
            {
                "@type": "BlogPosting",
                "@id": url + "#article",
                "headline": post["title"],
                "description": post["description"],
                "datePublished": post["date"],
                "dateModified": post["date"],
                "author": {
                    "@type": "Organization",
                    "name": post["author"],
                    "@id": site.SITE + "/#organization",
                },
                "publisher": {"@id": site.SITE + "/#organization"},
                "image": site.SITE + "/assets/img/og-image.png",
                "inLanguage": "en-US",
                "url": url,
                "mainEntityOfPage": {"@type": "WebPage", "@id": url + "#webpage"},
            },
            {
                "@type": "WebPage",
                "@id": url + "#webpage",
                "url": url,
                "name": post["title"],
                "isPartOf": {"@id": site.SITE + "/#website"},
                "about": {"@id": url + "#article"},
                "inLanguage": "en-US",
                "dateModified": post["date"],
            },
        ]}
        site.page(
            f"blog/{post['slug']}.html",
            html.escape(post["title"]),
            html.escape(post["description"], quote=True),
            body,
            schema=schema,
            active="/blog/",
            og_type="article",
            extra_head=article_head(post),
        )


def render_index(posts):
    cards = []
    for post in posts:
        cards.append(
            f'<a class="post-card" href="/blog/{post["slug"]}.html">'
            f'<span class="eyebrow">{pretty_date(post["date"])}</span>'
            f'<h2>{html.escape(post["title"])}</h2>'
            f'<p>{html.escape(post["description"])}</p>'
            f'</a>'
        )
    trail = [("Home", "/"), ("Blog", None)]
    url = site.SITE + "/blog/"
    body = f"""
{site.crumbs(trail)}
<section class="hero" style="padding-block:clamp(2.5rem,5vw,4rem) clamp(2rem,4vw,3rem)">
  <div class="wrap">
    <div style="max-width:760px">
      <span class="eyebrow">Blog</span>
      <h1 class="balance">Notes on getting found, and on answering the lead.</h1>
      <p class="lede">Writing from the same work as the services: how a local business gets described accurately when a buyer asks an AI, and how an enquiry gets a useful reply while it is still warm.</p>
    </div>
  </div>
</section>
<section class="section section--alt section--line">
  <div class="wrap">
    <div class="post-list">
      {''.join(cards)}
    </div>
    <p class="small muted mt-6 mb-0"><a href="/blog/rss.xml">Subscribe with RSS</a></p>
  </div>
</section>
"""
    schema = {"@context": "https://schema.org", "@graph": [
        site.crumb_schema(trail),
        {
            "@type": "Blog",
            "@id": url + "#blog",
            "name": "Forward Framework Blog",
            "description": "Notes on AI search for local businesses and on answering a new lead while the enquiry is still warm.",
            "url": url,
            "publisher": {"@id": site.SITE + "/#organization"},
            "blogPost": [{"@id": f"{site.SITE}/blog/{p['slug']}.html#article"} for p in posts],
            "inLanguage": "en-US",
        },
        {
            "@type": "WebPage",
            "@id": url + "#webpage",
            "url": url,
            "name": "Blog | Forward Framework",
            "isPartOf": {"@id": site.SITE + "/#website"},
            "mainEntity": {"@id": url + "#blog"},
            "inLanguage": "en-US",
            "dateModified": posts[0]["date"],
        },
    ]}
    site.page(
        "blog/index.html",
        "Blog | Forward Framework",
        "Notes on AI search for local businesses and on answering a new lead while the enquiry is still warm.",
        body,
        schema=schema,
        active="/blog/",
        extra_head='<link rel="alternate" type="application/rss+xml" title="Forward Framework Blog" href="/blog/rss.xml">\n',
    )


def render_rss(posts):
    items = []
    for post in posts:
        link = f"{site.SITE}/blog/{post['slug']}.html"
        items.append(
            "    <item>\n"
            f"      <title>{html.escape(post['title'])}</title>\n"
            f"      <link>{link}</link>\n"
            f"      <guid isPermaLink=\"true\">{link}</guid>\n"
            f"      <pubDate>{rss_date(post['date'])}</pubDate>\n"
            f"      <description>{html.escape(post['description'])}</description>\n"
            "    </item>"
        )
    rss = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>Forward Framework</title>
    <link>{site.SITE}/blog/</link>
    <description>Notes on AI search for local businesses and on answering a new lead while the enquiry is still warm.</description>
    <language>en-us</language>
    <lastBuildDate>{rss_date(posts[0]['date'])}</lastBuildDate>
    <atom:link href="{site.SITE}/blog/rss.xml" rel="self" type="application/rss+xml"/>
{chr(10).join(items)}
  </channel>
</rss>
"""
    path = os.path.join(ROOT, "blog", "rss.xml")
    open(path, "w", encoding="utf-8").write(rss)
    print("  wrote blog/rss.xml")


def update_sitemap(posts):
    path = os.path.join(ROOT, "sitemap.xml")
    xml = open(path, encoding="utf-8").read()
    if "</urlset>" not in xml:
        raise SystemExit("sitemap.xml has no </urlset>")
    # The closing tag sits in the last <url> chunk. Pull it off before
    # filtering, or dropping the blog entries drops the closing tag with them.
    xml = xml.replace("</urlset>", "")
    parts = xml.split("<url>")
    kept = [parts[0]]
    for part in parts[1:]:
        loc = part.split("</loc>", 1)[0]
        if "/blog" in loc:
            continue
        kept.append("<url>" + part)
    xml = "".join(kept).rstrip() + "\n"
    entries = [(f"{site.SITE}/blog/", posts[0]["date"], "weekly", "0.7")]
    for post in posts:
        entries.append((f"{site.SITE}/blog/{post['slug']}.html", post["date"], "monthly", "0.6"))
    block = "".join(
        f"""  <url>
    <loc>{loc}</loc>
    <lastmod>{lastmod}</lastmod>
    <changefreq>{freq}</changefreq>
    <priority>{pri}</priority>
  </url>
"""
        for loc, lastmod, freq, pri in entries
    )
    xml = xml + block + "</urlset>\n"
    open(path, "w", encoding="utf-8").write(xml)
    print("  updated sitemap.xml")


def update_llms(posts):
    path = os.path.join(ROOT, "llms.txt")
    text = open(path, encoding="utf-8").read()
    text = re.sub(r"\n## Blog\n.*\Z", "", text, flags=re.S).rstrip() + "\n"
    lines = ["", "## Blog", ""]
    lines.append(
        f"- [Blog]({site.SITE}/blog/): notes on AI search for local businesses and on answering a new lead while the enquiry is still warm"
    )
    for post in posts:
        lines.append(
            f"- [{post['title']}]({site.SITE}/blog/{post['slug']}.html): {post['description']}"
        )
    open(path, "w", encoding="utf-8").write(text + "\n".join(lines) + "\n")
    print("  updated llms.txt")


def build():
    posts = load_posts()
    os.makedirs(os.path.join(ROOT, "blog"), exist_ok=True)
    render_posts(posts)
    render_index(posts)
    render_rss(posts)
    update_sitemap(posts)
    update_llms(posts)
    print(f"  blog: {len(posts)} posts")


if __name__ == "__main__":
    build()
