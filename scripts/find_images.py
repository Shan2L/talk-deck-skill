"""List image URLs on a web page, largest rendition first per asset.

Usage: python3 find_images.py <page_url> [--grep WORD] [--download DIR]
Finds <img src>, srcset, og:image and AMD DAM paths (/content/dam/...); downloads only when asked.
"""
import argparse
import re
import sys
import urllib.parse
import urllib.request

UA = {"User-Agent": "Mozilla/5.0"}
PAT = re.compile(r"""(?:src|href|content|srcset)\s*=\s*["']([^"']+)["']|(/content/dam/[^"'\s)?]+)""", re.I)
EXT = re.compile(r"\.(jpe?g|png|webp|svg|gif)(?:$|\?)", re.I)


def fetch(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return r.read()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--grep", default="")
    ap.add_argument("--download", default="")
    a = ap.parse_args()
    html = fetch(a.url).decode("utf-8", "replace")
    urls = set()
    for m in PAT.finditer(html):
        for part in (m.group(1) or m.group(2) or "").split(","):
            u = part.strip().split(" ")[0]
            if u and EXT.search(u):
                urls.add(urllib.parse.urljoin(a.url, u))
    # AMD DAM: ".../name.jpg/jcr:content/renditions/name-m.jpg" are smaller copies of ".../name.jpg"
    base = sorted(u for u in urls if "/jcr:content/renditions/" not in u)
    base = [u for u in base if a.grep.lower() in u.lower()]
    for u in base:
        print(u)
    if a.download:
        import os
        os.makedirs(a.download, exist_ok=True)
        for u in base:
            name = os.path.basename(urllib.parse.urlparse(u).path)
            path = os.path.join(a.download, name)
            with open(path, "wb") as f:
                f.write(fetch(u))
            print("saved", path, file=sys.stderr)


if __name__ == "__main__":
    main()
