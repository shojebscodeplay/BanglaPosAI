"""What Google sees: home page, sitemap, robots.txt, and which pages it may index."""
import pathlib
import re

from app.core.config import settings

FRONTEND = pathlib.Path(__file__).resolve().parent.parent / "frontend"
PUBLIC = {"login.html", "register.html"}


def test_home_page_names_the_site(client):
    r = client.get("/")
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/html")
    assert '"@type": "WebSite", "name": "BanglaPosAI"' in r.text
    assert f'<link rel="canonical" href="{settings.SITE_URL}/">' in r.text
    assert "{SITE_URL}" not in r.text
    assert client.head("/").status_code == 200  # uptime pingers use HEAD


def test_sitemap_lists_only_public_pages(client):
    text = client.get("/sitemap.xml").text
    locs = re.findall(r"<loc>(.*?)</loc>", text)
    assert locs == [f"{settings.SITE_URL}{p}" for p in ("/", "/frontend/register.html", "/frontend/login.html")]
    # every page carries a W3C date, so Google knows when it last changed
    assert len(re.findall(r"<lastmod>\d{4}-\d{2}-\d{2}</lastmod>", text)) == len(locs)


def test_robots_keeps_crawlers_off_the_api(client):
    text = client.get("/robots.txt").text
    assert "Disallow: /api/" in text and f"Sitemap: {settings.SITE_URL}/sitemap.xml" in text


def test_only_public_pages_are_indexable():
    for page in FRONTEND.rglob("*.html"):
        html = page.read_text(encoding="utf-8")
        noindex = '<meta name="robots" content="noindex">' in html
        if page.name in PUBLIC and page.parent == FRONTEND:
            assert not noindex and f'<link rel="canonical" href="{settings.SITE_URL}/frontend/{page.name}">' in html, page
        else:
            assert noindex, f"{page} needs a login, so it should carry noindex"
