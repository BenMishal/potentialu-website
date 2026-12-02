#!/usr/bin/env python3
"""Build the PotentialU pages: _src/<page>.html (the page's <main> content) wrapped in the shared
header, footer and scripts. Each page keeps its own <head> (title, description, share tags, JSON-LD)
from the last committed version, with the old stylesheets and scripts swapped for the new ones.
Run from the repo root:  python3 _tools/build_pages.py
Writes index.html and, for every other page, both <page>.html and <page>/index.html."""
import re, subprocess, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = [("index", "/"), ("schools", "/schools"), ("bcs-tech10", "/bcs-tech10"),
         ("students", "/students"), ("employers", "/employers"), ("about", "/about"), ("contact", "/contact"), ("credits", "/credits")]
NAV = [("/schools", "Schools", "Schools &amp; Universities"), ("/bcs-tech10", "BCS Tech10", "BCS Tech10 Curriculum"),
       ("/students", "Students", "Students"), ("/employers", "Employers", "Employers &amp; Hiring"),
       ("/about", "About", "About Us"), ("/contact", "Contact", "Contact")]

def page_head(page):
    """The page's own head (title, description, share tags, JSON-LD) from _src/<page>.head.html."""
    return "\n" + (ROOT / "_src" / f"{page}.head.html").read_text().rstrip()

def committed_head(page):
    path = "index.html" if page == "index" else f"{page}.html"
    html = subprocess.run(["git", "show", f"HEAD:{path}"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    head = html[html.index("<head>") + 6: html.index("</head>")]
    drop = [r'.*fonts\.googleapis\.com/css2.*', r'.*href="/assets/style\.css".*', r'.*/assets/kit/motion/motion\.css.*',
            r'.*m-enter.*', r'.*mo-js.*', r'.*modulepreload.*', r'.*name="site-kind".*', r'.*name="theme-color".*',
            r'.*rel="preconnect".*']
    lines = [l for l in head.split("\n") if not any(re.fullmatch(p, l) for p in drop)]
    return "\n".join(lines).rstrip()

def header(current):
    cur = lambda h: ' aria-current="page"' if h == current else ""
    links = "\n".join(f'        <a href="{h}"{cur(h)}>{t}</a>' for h, t, _ in NAV)
    dlinks = "\n".join(f'      <a href="{h}"{cur(h)}>{d}</a>' for h, _, d in NAV)
    return f'''  <a class="skip-link" href="#main">Skip to content</a>
{ANNOUNCE}

  <header class="site-header">
    <div class="wrap">
      <a class="brand" href="/"><img src="/assets/logo-navy.png" width="831" height="140" alt="PotentialU Education"></a>
      <nav class="nav" aria-label="Main">
{links}
      </nav>
      <a class="btn btn--primary" href="/contact">Partner with us</a>
      <button class="menu-btn" id="menuBtn" type="button" aria-expanded="false" aria-controls="drawer" aria-label="Menu">
        <svg width="22" height="22" viewBox="0 0 24 24" aria-hidden="true"><path d="M3 7h18M3 17h18" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>
      </button>
    </div>
    <div class="drawer" id="drawer">
{dlinks}
      <a class="btn btn--primary" href="/contact">Partner with us</a>
    </div>
  </header>'''

FOOTER = (ROOT / "_tools" / "footer.html").read_text()
ANNOUNCE = (ROOT / "_tools" / "announce.html").read_text().rstrip()

def build(page, current):
    src = (ROOT / "_src" / f"{page}.html").read_text().rstrip()
    src = re.sub(r"<!--include:([a-z-]+)-->", lambda m: (ROOT / "_tools" / f"{m.group(1)}.html").read_text().rstrip(), src)
    has_moment = "data-moment=" in src
    moment_ids = sorted(set(re.findall(r'data-moment="([^"]+)"', src)))
    head_extra = ['  <meta name="theme-color" content="#F7F3EC" />',
                  '  <meta name="site-kind" content="other"><meta name="page-type" content="service">',
                  '  <link rel="preconnect" href="https://fonts.googleapis.com" />',
                  '  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />',
                  '  <link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght,SOFT@0,9..144,400..600,0..100;1,9..144,400..600,0..100&family=Figtree:wght@400;500;600&display=swap" rel="stylesheet" />',
                  '  <link rel="stylesheet" href="/assets/site.css" />',
                  '  <link rel="stylesheet" href="/assets/kit/motion/motion.css" />',
                  "  <script>document.documentElement.classList.add('m-enter');setTimeout(()=>document.documentElement.classList.add('m-enter-done'),700)</script>"]
    if has_moment:
        head_extra.append("  <script>document.documentElement.classList.add('mo-js');setTimeout(()=>document.documentElement.classList.add('mo-safe'),2500)</script>")
        pre = ['<link rel="modulepreload" href="/assets/kit/moments/moments.js">', '<link rel="modulepreload" href="/assets/kit/moments/lib.js">']
        pre += [f'<link rel="modulepreload" href="/assets/kit/moments/{m}/moment.js">' for m in moment_ids]
        head_extra.append("  " + "".join(pre))
    scripts = ['  <script src="/assets/site.js"></script>', '  <script type="module" src="/assets/kit/motion/motion.js"></script>']
    if has_moment:
        scripts.append('  <script type="module" src="/assets/kit/moments/moments.js"></script>')
    html = ("<!DOCTYPE html>\n<html lang=\"en\" data-type=\"service\" data-motion>\n<head>"
            + page_head(page) + "\n" + "\n".join(head_extra) + "\n</head>\n<body>\n"
            + header(current) + "\n\n  <main id=\"main\">\n" + src + "\n  </main>\n\n" + FOOTER.rstrip() + "\n\n"
            + "\n".join(scripts) + "\n</body>\n</html>\n")
    if page == "index": outs = [ROOT / "index.html"]
    elif page == "credits": outs = [ROOT / "credits.html"]
    else: outs = [ROOT / f"{page}.html", ROOT / page / "index.html"]
    for o in outs:
        o.parent.mkdir(parents=True, exist_ok=True)
        o.write_text(html)
    return [str(o.relative_to(ROOT)) for o in outs]

if __name__ == "__main__":
    for page, current in PAGES:
        print(page, "->", ", ".join(build(page, current)))
