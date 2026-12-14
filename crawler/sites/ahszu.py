from urllib.parse import urljoin

from bs4 import BeautifulSoup

from .common import next_page_url as _next_page_url
from .common import parse_detail as _parse_detail
from .common import text as _text

LIST_ITEM = 'li[id^="line_u12_"]'
NEXT_LINK = "span.p_next.p_fun a"


def parse_list(html: str, source: str) -> list[dict]:

    soup = BeautifulSoup(html, "lxml")
    records = []

    for item in soup.select(LIST_ITEM):
        month = _text(item.select_one("div.text-ldata p"))
        day = _text(item.select_one("div.text-ldata span"))
        full_day = f"{month}-{day}" if month and day else ""

        title = _text(item.select_one("div.text-linfo h3"))

        summary = _text(item.select_one("div.text-linfo p"))
        if len(summary) > 30:
            summary = summary[:30] + "..."

        link_tag = item.select_one("a[href]")
        href = link_tag.get("href", "") if link_tag else ""

        if not title or not href:
            continue

        records.append(
            {
                "publish_time": full_day,
                "title": title,
                "summary": summary,
                "url": urljoin(source, href),
            }
        )

    return records


def parse_detail(html: str) -> str:
    return _parse_detail(html)


def next_page_url(html: str, source: str) -> str | None:
    return _next_page_url(html, source, NEXT_LINK)
