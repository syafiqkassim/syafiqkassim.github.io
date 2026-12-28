#!/usr/bin/env python3
"""Regenerate feed.xml (RSS 2.0) from data/articles.json. Standard library only.
Run from the repository root: python3 .github/scripts/build_feed.py"""
import json
from datetime import datetime, timezone
from email.utils import format_datetime
from xml.sax.saxutils import escape

SITE = "https://syafiqkassim.uk/"

def rfc822(day):
    try:
        return format_datetime(datetime.strptime(day, "%Y-%m-%d").replace(hour=8, tzinfo=timezone.utc))
    except (TypeError, ValueError):
        return None

with open("data/articles.json", encoding="utf-8") as f:
    articles = [a for a in json.load(f) if a.get("slug") and a.get("title")]
articles.sort(key=lambda a: a.get("date") or "", reverse=True)

items = []
for a in articles:
    link = SITE + "a/" + a["slug"] + "/"
    guid = SITE + "#a-" + a["slug"]  # old address, kept as the ID so feed readers don't show old articles as new
    parts = ["    <item>",
             f"      <title>{escape(a['title'])}</title>",
             f"      <link>{escape(link)}</link>",
             f'      <guid isPermaLink="false">{escape(guid)}</guid>']
    if rfc822(a.get("date")):
        parts.append(f"      <pubDate>{rfc822(a['date'])}</pubDate>")
    for t in a.get("tags") or []:
        parts.append(f"      <category>{escape(t)}</category>")
    if a.get("summary"):
        parts.append(f"      <description>{escape(a['summary'])}</description>")
    parts.append("    </item>")
    items.append("\n".join(parts))

latest = rfc822(articles[0].get("date")) if articles else None
xml = "\n".join([
    '<?xml version="1.0" encoding="UTF-8"?>',
    '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">',
    "  <channel>",
    "    <title>Syafiq Kassim: articles</title>",
    f"    <link>{SITE}</link>",
    f'    <atom:link href="{SITE}feed.xml" rel="self" type="application/rss+xml"/>',
    "    <description>Articles on cybersecurity, QR code phishing and AI by Syafiq Kassim, Gtech.</description>",
    "    <language>en-gb</language>",
] + ([f"    <lastBuildDate>{latest}</lastBuildDate>"] if latest else []) + items + ["  </channel>", "</rss>", ""])

with open("feed.xml", "w", encoding="utf-8") as f:
    f.write(xml)
print(f"feed.xml: {len(items)} articles")
