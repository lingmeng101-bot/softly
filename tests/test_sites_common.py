from crawler.sites import common


def test_parse_detail_extracts_content():
    html = "<html><head><title>正常</title></head><body><div class='v_news_content'>正文内容</div></body></html>"
    assert common.parse_detail(html) == "正文内容"


def test_parse_detail_blocked_on_small_system_page():
    assert common.parse_detail("<html><title>系统提示</title></html>") == "blocked"
    assert common.parse_detail("<html><body>无权访问</body></html>") == "blocked"


def test_parse_detail_custom_error_titles():
    html = "<html><head><title>提示信息</title></head><body><div class='v_news_content'>正文</div></body></html>"
    assert common.parse_detail(html) == "正文"
    assert common.parse_detail(html, error_titles=("系统提示", "提示信息")) == "blocked"


def test_next_page_url_selector():
    html = '<html><body><span class="p_next p_fun"><a href="/page2.htm">下一页</a></span></body></html>'
    assert common.next_page_url(html, "https://example.edu.cn/news.htm", "span.p_next.p_fun a") == "https://example.edu.cn/page2.htm"
    assert common.next_page_url("<html></html>", "https://example.edu.cn/", "span.p_next.p_fun a") is None


def test_is_challenge_page():
    assert common.is_challenge_page("<title>Just a moment...</title>") is True
    assert common.is_challenge_page("<html>normal</html>") is False
