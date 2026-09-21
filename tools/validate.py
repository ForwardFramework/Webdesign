#!/usr/bin/env python3
"""Sanity checks for the generated site: JSON-LD, internal links, meta, a11y basics.

    python3 tools/validate.py
"""
from __future__ import annotations

import json
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "site")

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link",
        "meta", "param", "source", "track", "wbr"}

errors: list[str] = []
warnings: list[str] = []


class Checker(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.path = path
        self.stack = []
        self.links = []
        self.imgs_without_alt = 0
        self.h1_count = 0
        self.labels = set()
        self.field_ids = set()
        self.ids = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"):
            self.ids.append(a["id"])
        if tag not in VOID:
            self.stack.append(tag)
        if tag == "a" and a.get("href"):
            self.links.append(a["href"])
        if tag == "img" and not a.get("alt") and a.get("alt") != "":
            self.imgs_without_alt += 1
        if tag == "h1":
            self.h1_count += 1
        if tag == "label" and a.get("for"):
            self.labels.add(a["for"])
        if tag in ("input", "select", "textarea"):
            if a.get("type") not in ("hidden", "submit") and a.get("id"):
                self.field_ids.add(a["id"])

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack:
            errors.append("%s: stray </%s>" % (self.path, tag))
            return
        if self.stack[-1] == tag:
            self.stack.pop()
        elif tag in self.stack:
            while self.stack and self.stack.pop() != tag:
                pass
            errors.append("%s: mismatched nesting near </%s>" % (self.path, tag))
        else:
            errors.append("%s: unexpected </%s>" % (self.path, tag))


def check_file(path: str, rel: str) -> None:
    with open(path, encoding="utf-8") as fh:
        source = fh.read()

    checker = Checker(rel)
    checker.feed(source)
    checker.close()
    if checker.stack:
        errors.append("%s: unclosed tags %s" % (rel, checker.stack))
    if checker.h1_count != 1:
        errors.append("%s: expected exactly one <h1>, found %d" % (rel, checker.h1_count))
    if checker.imgs_without_alt:
        errors.append("%s: %d <img> without alt" % (rel, checker.imgs_without_alt))

    dupes = {i for i in checker.ids if checker.ids.count(i) > 1}
    if dupes:
        errors.append("%s: duplicate ids %s" % (rel, sorted(dupes)))

    orphan = checker.field_ids - checker.labels
    if orphan:
        errors.append("%s: form fields without a matching label: %s" % (rel, sorted(orphan)))

    # ---- meta ----
    title = re.search(r"<title>(.*?)</title>", source, re.S)
    if not title:
        errors.append("%s: no <title>" % rel)
    elif len(title.group(1)) > 70:
        warnings.append("%s: title is %d chars (aim for <= 60-70): %s"
                        % (rel, len(title.group(1)), title.group(1)))

    desc = re.search(r'<meta name="description" content="(.*?)">', source, re.S)
    if not desc:
        errors.append("%s: no meta description" % rel)
    elif not (60 <= len(desc.group(1)) <= 165):
        warnings.append("%s: meta description is %d chars (aim for 120-160)"
                        % (rel, len(desc.group(1))))

    if '<link rel="canonical"' not in source:
        errors.append("%s: no canonical link" % rel)

    # ---- JSON-LD ----
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', source, re.S):
        try:
            data = json.loads(block)
        except json.JSONDecodeError as exc:
            errors.append("%s: invalid JSON-LD (%s)" % (rel, exc))
            continue
        if "@graph" not in data:
            errors.append("%s: JSON-LD missing @graph" % rel)
        types = [n.get("@type") for n in data.get("@graph", [])]
        if not types:
            errors.append("%s: JSON-LD graph is empty" % rel)

    return checker.links


def main() -> int:
    html_files = []
    for base, _dirs, files in os.walk(OUT):
        for name in files:
            if name.endswith(".html"):
                html_files.append(os.path.join(base, name))

    known = set()
    for path in html_files:
        rel = "/" + os.path.relpath(path, OUT).replace(os.sep, "/")
        known.add(rel.replace("/index.html", "/") if rel.endswith("index.html") else rel)
    known.add("/")

    all_links = {}
    for path in sorted(html_files):
        rel = "/" + os.path.relpath(path, OUT).replace(os.sep, "/")
        all_links[rel] = check_file(path, rel) or []

    # ---- internal links resolve ----
    for rel, links in all_links.items():
        for href in links:
            if href.startswith(("http://", "https://", "mailto:", "tel:", "#")):
                continue
            target = href.split("#")[0].split("?")[0]
            if not target:
                continue
            if target in known:
                continue
            if os.path.exists(os.path.join(OUT, target.lstrip("/"))):
                continue
            errors.append("%s: broken internal link -> %s" % (rel, href))

    # ---- required files ----
    for required in ("sitemap.xml", "robots.txt", "llms.txt", "site.webmanifest",
                     "favicon.ico", "favicon.svg", "404.html",
                     "assets/css/styles.css", "assets/js/site.js",
                     "assets/img/og-image.jpg", "assets/img/logo-lockup.svg",
                     "assets/fonts/archivo-variable-latin.woff2"):
        if not os.path.exists(os.path.join(OUT, required)):
            errors.append("missing required file: %s" % required)

    # ---- sitemap covers every indexable page ----
    with open(os.path.join(OUT, "sitemap.xml"), encoding="utf-8") as fh:
        sitemap = fh.read()
    for rel in sorted(known):
        if rel in ("/404.html", "/thank-you/"):
            continue
        if rel.endswith(".html"):
            continue
        if rel not in sitemap:
            errors.append("sitemap.xml missing %s" % rel)

    print("Checked %d HTML files." % len(html_files))
    for w in warnings:
        print("  WARN  %s" % w)
    for err in errors:
        print("  FAIL  %s" % err)
    if errors:
        print("\n%d error(s), %d warning(s)" % (len(errors), len(warnings)))
        return 1
    print("\nAll checks passed (%d warnings)." % len(warnings))
    return 0


if __name__ == "__main__":
    sys.exit(main())
