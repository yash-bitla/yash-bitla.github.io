"""Build the site into dist/.

    python build.py            # build
    python build.py --serve    # build, serve at http://localhost:8000, rebuild on change
    python build.py --drafts   # include posts marked draft: true
"""

import argparse
import http.server
import shutil
import threading
import time
import tomllib
from dataclasses import dataclass
from datetime import date
from functools import partial
from pathlib import Path
from urllib.parse import urlencode

import markdown

import oss
from jinja2 import Environment, FileSystemLoader, select_autoescape
from markupsafe import Markup

ROOT = Path(__file__).parent
DIST = ROOT / "dist"
HOME_PROJECTS = 5  # the home page shows this many, and /projects/ shows all of them
HOME_POSTS = 3  # the same for posts and /blog/
HOME_PAPERS = 3  # the same for papers and /research/


@dataclass(frozen=True)
class Post:
    slug: str
    title: str
    date: date
    summary: str
    draft: bool
    category: str
    image: str  # link preview, 1200 x 630. Empty: the picture of the site
    image_alt: str
    html: Markup


def load_post(path: Path) -> Post:
    """A post is a Markdown file that starts with a `key: value` block between two `---` lines."""
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise ValueError(f"{path.name}: missing front matter")
    header, body = text[4:].split("\n---\n", 1)
    meta = dict(line.split(":", 1) for line in header.splitlines() if line.strip())
    meta = {key.strip(): value.strip() for key, value in meta.items()}
    for key in ("title", "date", "summary"):
        if key not in meta:
            raise ValueError(f"{path.name}: front matter needs '{key}'")
    html = markdown.markdown(
        body,
        extensions=["fenced_code", "tables", "footnotes", "codehilite"],
        extension_configs={"codehilite": {"guess_lang": False}},
    )
    return Post(
        slug=path.stem,
        title=meta["title"],
        date=date.fromisoformat(meta["date"]),
        summary=meta["summary"],
        draft=meta.get("draft", "false").lower() == "true",
        category=meta.get("category", "Engineering"),
        image=meta.get("image", ""),
        image_alt=meta.get("image_alt", ""),
        html=Markup(html),
    )


def load_cafes(path: Path) -> list[dict]:
    """The cafes that have a position. A cafe without one waits in the file until its branch is known."""
    cafes = [c for c in tomllib.loads(path.read_text(encoding="utf-8"))["cafes"] if "lat" in c]
    for cafe in cafes:
        query = urlencode({"api": 1, "query": f"{cafe['name']}, {cafe['area']}, {cafe['city']}"})
        cafe["link"] = f"https://www.google.com/maps/search/?{query}"
    return cafes


def build(drafts: bool = False) -> None:
    site = tomllib.loads((ROOT / "site.toml").read_text(encoding="utf-8"))
    posts = [load_post(p) for p in sorted((ROOT / "content" / "posts").glob("*.md"))]
    posts = sorted((p for p in posts if drafts or not p.draft), key=lambda p: p.date, reverse=True)

    cafes = load_cafes(ROOT / "content" / "cafes.toml")
    places: dict[str, list[dict]] = {}
    for cafe in cafes:
        places.setdefault(cafe["city"], []).append(cafe)

    env = Environment(
        loader=FileSystemLoader(ROOT / "templates"),
        autoescape=select_autoescape(["html", "xml"]),
    )
    env.filters["day"] = lambda iso: date.fromisoformat(iso).strftime("%b %-d, %Y")
    env.filters["day_short"] = lambda iso: date.fromisoformat(iso).strftime("%b %-d")
    env.filters["stars"] = lambda n: f"{n / 1000:.1f}k".replace(".0k", "k") if n >= 1000 else str(n)

    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(ROOT / "static", DIST)

    def render(template: str, out: str, **context: object) -> None:
        target = DIST / out
        target.parent.mkdir(parents=True, exist_ok=True)
        html = env.get_template(template).render(site=site, posts=posts, cafes=cafes, places=places, **context)
        target.write_text(html, encoding="utf-8")

    render("index.html", "index.html", home_projects=HOME_PROJECTS, home_posts=HOME_POSTS,
           home_papers=HOME_PAPERS)
    render("research.html", "research/index.html")
    render("projects.html", "projects/index.html")
    render("cafes.html", "cafes/index.html")
    render("404.html", "404.html")
    render("oss.html", "oss/index.html", oss=oss.load(ROOT, site.get("oss", {})))
    if posts:
        render("blog.html", "blog/index.html")
        render("feed.xml", "feed.xml")
        for post in posts:
            render("post.html", f"blog/{post.slug}/index.html", post=post)
    print(f"built {len(posts)} post(s) into {DIST}")


def snapshot() -> dict[Path, float]:
    """Last-modified time of every source file."""
    sources = [ROOT / "site.toml", *(ROOT / "content").rglob("*"), *(ROOT / "templates").rglob("*"),
               *(ROOT / "static").rglob("*")]
    return {p: p.stat().st_mtime for p in sources if p.is_file()}


def watch(drafts: bool) -> None:
    """Rebuild when a source file changes, so a browser refresh shows the edit."""
    seen = snapshot()
    while True:
        time.sleep(1)
        now = snapshot()
        if now != seen:
            seen = now
            try:
                build(drafts=drafts)
            except Exception as error:  # keep serving the last good build
                print(f"build failed: {error}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--serve", action="store_true")
    parser.add_argument("--drafts", action="store_true")
    args = parser.parse_args()
    build(drafts=args.drafts)
    if args.serve:
        threading.Thread(target=watch, args=(args.drafts,), daemon=True).start()
        handler = partial(http.server.SimpleHTTPRequestHandler, directory=str(DIST))
        print("serving at http://localhost:8000 (rebuilds when a file changes)")
        http.server.ThreadingHTTPServer(("localhost", 8000), handler).serve_forever()


if __name__ == "__main__":
    main()
