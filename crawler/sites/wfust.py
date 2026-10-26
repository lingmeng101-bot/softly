import re
from urllib.parse import urljoin

from bs4 import BeautifulSoup

BLOCKED = "blocked"
NEXT_LINK = "span.p_next.p_fun a"

# 通知公告条目形如 <li><a href="..">标题</a><span>2026-10-23</span></li>；
# 日期 span 是 li 的直接子节点，以此排除导航菜单与右侧「图片要闻」（span 在 a 内）
_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

CONTENT_SELECTORS = (
    "div.v_news_content, div#vsb_content, div.content, article, "
    "div.article-content, div.news_content, div.text-content, "
    "div#content, div.main-content, div.article, div.detail-content"
)


def _text(node) -> str:
    return node.get_text(strip=True) if node else ""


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
    soup = BeautifulSoup(html, "lxml")
    title = _text(soup.select_one("title"))

    # 站内错误页标题为「提示信息」，权限页为「系统提示」
    if (len(html) < 2000 and ("无权访问" in html or "系统提示" in html)) or title in ("系统提示", "提示信息"):
        return BLOCKED

    content = soup.select_one(CONTENT_SELECTORS)
    if not content:
        return ""

    for tag in content.find_all(["script", "style", "img", "iframe"]):
        tag.decompose()

    return content.get_text(strip=True)


def next_page_url(html: str, source: str) -> str | None:
    soup = BeautifulSoup(html, "lxml")
    next_tag = soup.select_one(NEXT_LINK)
    if not next_tag or not next_tag.get("href"):
        return None
    return urljoin(source, next_tag.get("href"))
