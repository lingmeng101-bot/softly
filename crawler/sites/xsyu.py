from urllib.parse import urljoin

from bs4 import BeautifulSoup

from .common import next_page_url as _next_page_url
from .common import parse_detail as _parse_detail
from .common import text as _text

LIST_ITEM = "ul.ej_list li"
NEXT_LINK = "span.p_next.p_fun a"

def parse_list(html: str, source: str) -> list[dict]:
    soup = BeautifulSoup(html, "lxml")
    records = []

    for item in soup.select(LIST_ITEM):
        day = _text(item.select_one("p.date_list.fr"))

        link_tag = item.select_one("a[href*='/info/']")
        if not link_tag:
            continue
        href = link_tag.get("href", "")
        if not href:
            continue

        title = (link_tag.get("title") or "").strip() or _text(link_tag)
        if not title:
            continue

        records.append(
            {
                "publish_time": day,
                "title": title,
                "url": urljoin(source, href),
            }
        )

    return records


def parse_detail(html: str) -> str:
    return _parse_detail(html)


def next_page_url(html: str, source: str) -> str | None:
    return _next_page_url(html, source, NEXT_LINK)
