import re
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from .common import next_page_url as _next_page_url
from .common import parse_detail as _parse_detail
from .common import text as _text

NEXT_LINK = "span.p_next.p_fun a"

# 通知公告条目形如 <li><a href="..">标题</a><span>2026-10-23</span></li>；
# 日期 span 是 li 的直接子节点，以此排除导航菜单与右侧「图片要闻」（span 在 a 内）
_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

def parse_list(html: str, source: str) -> list[dict]:
    soup = BeautifulSoup(html, "lxml")
    records = []

    for li in soup.select("li"):
        link_tag = li.find("a", href=True)
        date_span = li.find("span", recursive=False)
        if not link_tag or not date_span:
            continue
        day = _text(date_span)
        if not _DATE_RE.match(day):
            continue

        title = _text(link_tag)
        if not title:
            continue

        records.append(
            {
                "publish_time": day,
                "title": title,
                "url": urljoin(source, link_tag.get("href", "")),
            }
        )

    return records


def parse_detail(html: str) -> str:
    # 站内错误页标题为「提示信息」，权限页为「系统提示」
    return _parse_detail(html, error_titles=("系统提示", "提示信息"))


def next_page_url(html: str, source: str) -> str | None:
    return _next_page_url(html, source, NEXT_LINK)
