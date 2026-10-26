from crawler.sites import get_parser, wfust

SOURCE = "https://www.wfust.edu.cn/xwlistnew.jsp?urltype=tree.TreeTempUrl&wbtreeid=1106"

LIST_HTML = """
<html><body>
<ul class="subNav">
  <li><a id="current" href="../index.htm">学校首页</a></li>
  <li><a href="../xygk/xxjj.htm">学校简介</a></li>
  <li><a href="javascript:;">无链接栏目</a></li>
</ul>
<ul>
  <li><a href="../info/1106/21825.htm" target="_blank">化工与环境学院组织开展消防暨地震防灾减灾应急演练 </a><span>2026-10-25</span></li>
  <li><a href="https://ctbpsp.com/#/bulletinDetail?uuid=abc&amp;inpvalue=%E6%BD%8D">潍坊科技学院2027年纸质期刊采购项目 </a><span>2026-10-21</span></li>
</ul>
<div class="tplist_r">
  <div class="news_tit">图片要闻</div>
  <ul>
    <li><a href="../info/1019/21424.htm" target="_blank"><img src="/__local/a.jpg"><span>聚力攻坚担使命</span></a></li>
  </ul>
</div>
</body></html>
"""


def test_parse_list_extracts_dated_items():
    items = wfust.parse_list(LIST_HTML, SOURCE)
    assert len(items) == 2
    assert items[0]["url"] == "https://www.wfust.edu.cn/info/1106/21825.htm"
    assert items[0]["publish_time"] == "2026-10-25"
    assert items[0]["title"].startswith("化工与环境学院")
    # 招标平台等外链同样属于通知公告，一并入库
    assert items[1]["url"].startswith("https://ctbpsp.com/")
    assert items[1]["publish_time"] == "2026-10-21"


def test_parse_list_excludes_image_news_and_nav():
    items = wfust.parse_list(LIST_HTML, SOURCE)
    # 图片要闻的 span 在 a 内、导航条目无日期，均不应出现在结果里
    assert all("聚力攻坚" not in it["title"] for it in items)
    assert all("学校首页" not in it["title"] for it in items)
    assert all("学校简介" not in it["title"] for it in items)


PAGE_HTML = """
<html><body>
<div class="pb_sys_common">
<span class="p_pages">
<span class="p_no_d">1</span>
<span class="p_no"><a href="?totalpage=131&amp;PAGENUM=2&amp;urltype=tree.TreeTempUrl&amp;wbtreeid=1106">2</a></span>
<span class="p_next p_fun"><a href="?totalpage=131&amp;PAGENUM=2&amp;urltype=tree.TreeTempUrl&amp;wbtreeid=1106">下页</a></span>
</span></div>
</body></html>
"""

LAST_PAGE_HTML = """
<html><body>
<div class="pb_sys_common">
<span class="p_pages">
<span class="p_next_d p_fun_d">下页</span>
</span></div>
</body></html>
"""


def test_next_page_url():
    # query 形式的相对翻页链接：保留路径、替换 query
    assert (
        wfust.next_page_url(PAGE_HTML, SOURCE)
        == "https://www.wfust.edu.cn/xwlistnew.jsp?totalpage=131&PAGENUM=2&urltype=tree.TreeTempUrl&wbtreeid=1106"
    )


def test_next_page_url_none_on_last_page():
    assert wfust.next_page_url(LAST_PAGE_HTML, SOURCE) is None


DETAIL_HTML = """
<html><head><title>化工与环境学院组织开展消防暨地震防灾减灾应急演练-潍坊科技学院</title></head>
<body>
<div class="nyc_c">
  <div class="nyc_c_tit"><h1>化工与环境学院组织开展消防暨地震防灾减灾应急演练</h1>
    <span>2026-10-25</span><span>编辑：宣传部</span></div>
  <div class="nyc_c_cotent">
    <div id="vsb_content">
      <p>10月21日，学院组织开展应急演练活动。</p>
      <script>_showDynClicks("wbnews", 1, 2);</script>
      <p>师生有序撤离。</p>
    </div>
  </div>
</div>
</body></html>
"""


def test_parse_detail_extracts_content():
    text = wfust.parse_detail(DETAIL_HTML)
    assert "应急演练活动" in text and "师生有序撤离" in text
    assert "_showDynClicks" not in text
    assert "编辑：宣传部" not in text


def test_parse_detail_error_page_is_blocked():
    html = "<html><head><title>提示信息</title></head><body><p>内容迷失在了宇宙中</p></body></html>"
    assert wfust.parse_detail(html) == "blocked"


def test_parse_detail_no_content_returns_empty():
    assert wfust.parse_detail("<html><head><title>正常页</title></head><body><p>没有正文容器</p></body></html>") == ""


def test_get_parser_routes_to_wfust():
    assert get_parser("https://www.wfust.edu.cn/index/tzgg.htm") is wfust
