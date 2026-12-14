"""各站点解析器共用的 HTML 小工具。

三个校园新闻网（ahszu / xsyu / wfust）用的是同一套 CMS：
同样的正文容器选择器、同样的「系统提示 / 无权访问」拦截页判定、同样的 p_next 翻页，
三个站点模块各抄了一份。按「三次法则」收拢到这里。
只收真正重复的部分：站点特有的列表选择器与解析仍留在各自模块。
"""

from urllib.parse import urljoin

from bs4 import BeautifulSoup

BLOCKED = "blocked"

CONTENT_SELECTORS = (
    "div.v_news_content, div#vsb_content, div.content, article, "
    "div.article-content, div.news_content, div.text-content, "
    "div#content, div.main-content, div.article, div.detail-content"
)

DEFAULT_ERROR_TITLES = ("系统提示",)


def text(node) -> str:
    return node.get_text(strip=True) if node else ""


def is_blocked_page(html: str, soup: BeautifulSoup, error_titles: tuple[str, ...] = DEFAULT_ERROR_TITLES) -> bool:
    title = text(soup.select_one("title"))
    return (len(html) < 2000 and ("无权访问" in html or "系统提示" in html)) or title in error_titles


def parse_detail(html: str, *, error_titles: tuple[str, ...] = DEFAULT_ERROR_TITLES) -> str:
    soup = BeautifulSoup(html, "lxml")
    if is_blocked_page(html, soup, error_titles):
        return BLOCKED

    content = soup.select_one(CONTENT_SELECTORS)
    if not content:
        return ""

    for tag in content.find_all(["script", "style", "img", "iframe"]):
        tag.decompose()

    return content.get_text(strip=True)


def next_page_url(html: str, source: str, selector: str) -> str | None:
    soup = BeautifulSoup(html, "lxml")
    next_tag = soup.select_one(selector)
    if not next_tag or not next_tag.get("href"):
        return None
    return urljoin(source, next_tag.get("href"))


def is_challenge_page(html: str) -> bool:
    """挑战页 / 安全验证页的轻量标记检查（不做任何绕过）。"""
    head = (html or "")[:4000].lower()
    return any(marker in head for marker in ("just a moment", "cf-chl", "请稍候", "正在进行安全验证"))
