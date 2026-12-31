#!/usr/bin/env python3
"""Writes the website in the other languages, from index.html and the words in translations/<folder>.json.

  python3 translate.py           writes zh-tw/index.html, ja/index.html and sitemap.xml
  python3 translate.py --check   only says whether they're up to date

index.html is the page; the others are never edited by hand. A text without a translation stops it, and so does a
translation whose English is no longer on the page.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE = "https://detritusapp.com"
FOLDERS = ["zh-tw", "ja"]
ATTRIBUTES = r'(?:alt|aria-label|title|content)="([^"]*)"'


def texts(page):
    """Every text people can see or hear on the page, without the script, the styles and the terminal example."""
    body = re.sub(r"<style>.*?</style>|<script.*?</script>|<pre>.*?</pre>|<!--.*?-->", "", page, flags=re.S)
    found = re.findall(ATTRIBUTES, body) + re.findall(r">([^<]+)<", body)
    return {t.strip() for t in found if re.search(r"[A-Za-z]{2}", t)}


def translated(page, words, folder):
    problems = []
    page, count = re.subn(r"(<!-- version -->)Version ([\d.]+) · (<a [^>]*>)What's new(</a><!-- /version -->)",
                          lambda m: m[1] + words["version"].format(m[2]) + " · " + m[3] + words["news"] + m[4], page)
    if count != 1:
        problems.append("index.html needs its version line")
    # Longest first, so a short text never changes part of a longer one. Marks keep what's done from being touched again.
    done = []
    for english in sorted(words["texts"], key=len, reverse=True):
        pattern = re.compile(r'(?<=[>"])(\s*)' + re.escape(english) + r'(\s*)(?=[<"])')
        done.append(words["texts"][english])
        page, count = pattern.subn(lambda m: f"{m[1]}\0{len(done) - 1}\0{m[2]}", page)
        if not count:
            problems.append(f"not on the page any more: {english}")
    same = set(words["same"])
    problems += [f"no translation: {t}" for t in sorted(texts(page)) if "\0" not in t and t not in same]
    page = re.sub(r"\0(\d+)\0", lambda m: done[int(m[1])], page)

    script = "\n".join(words["script"])
    page, count = re.subn(r"(/\* text \*/\n).*?(\n/\* /text \*/)", lambda m: m[1] + script + m[2], page, flags=re.S)
    if count != 1:
        problems.append("index.html needs one /* text */ … /* /text */ in its script")
    url = f"{SITE}/{folder}/"
    page = page.replace('<html lang="en">', f'<html lang="{words["lang"]}">')
    page = page.replace(f'rel="canonical" href="{SITE}/"', f'rel="canonical" href="{url}"')
    page = page.replace(f'property="og:url" content="{SITE}/"', f'property="og:url" content="{url}"')
    page = re.sub(r'(src|href)="(assets/|appcast\.xml)', r'\1="/\2', page)
    page = page.replace('href="/guides/', f'href="/{folder}/guides/')
    page = page.replace('"/assets/shots/', f'"/assets/shots/{folder}/')
    page = page.replace('</svg>English</summary>', f'</svg>{words["name"]}</summary>')
    page = page.replace(' aria-current="page"', "").replace(f'<a href="/{folder}/"', f'<a href="/{folder}/" aria-current="page"')
    note = f"<!-- Written by translate.py from index.html and translations/{folder}.json. Don't edit it here. -->"
    return page.replace("<!DOCTYPE html>\n", f"<!DOCTYPE html>\n{note}\n"), problems


def sitemap():
    versions = [("en", f"{SITE}/")]
    for folder in FOLDERS:
        words = json.loads((HERE / "translations" / f"{folder}.json").read_text("utf-8"))
        versions.append((words["hreflang"], f"{SITE}/{folder}/"))
    pages = ""
    # The home page, then each guide. The guides are written by hand in every language.
    for path in [""] + [f"guides/{guide.parent.name}/" for guide in sorted((HERE / "guides").glob("*/index.html"))]:
        links = "".join(f'    <xhtml:link rel="alternate" hreflang="{code}" href="{url}{path}"/>\n'
                        for code, url in versions + [("x-default", f"{SITE}/")])
        pages += "".join(f"  <url>\n    <loc>{url}{path}</loc>\n{links}  </url>\n" for _, url in versions)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            f'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n{pages}</urlset>\n')


def main():
    check = "--check" in sys.argv[1:]
    english = (HERE / "index.html").read_text("utf-8")
    files, bad = {HERE / "sitemap.xml": sitemap()}, False
    for folder in FOLDERS:
        words = json.loads((HERE / "translations" / f"{folder}.json").read_text("utf-8"))
        files[HERE / folder / "index.html"], problems = translated(english, words, folder)
        for problem in problems:
            print(f"{folder}: {problem}", file=sys.stderr)
        bad = bad or bool(problems)
    if bad:
        sys.exit(1)
    for path, text in files.items():
        if check:
            if not path.exists() or path.read_text("utf-8") != text:
                sys.exit(f"{path.relative_to(HERE)} is out of date: run python3 translate.py")
        else:
            path.parent.mkdir(exist_ok=True)
            path.write_text(text, "utf-8")


if __name__ == "__main__":
    main()
