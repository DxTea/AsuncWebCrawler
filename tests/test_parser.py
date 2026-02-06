from app.crawler.parser import PageParser


def test_parse_html():
    html = '<html><head><title>Test</title></head><body><a href="/link1">Link</a></body></html>'
    base_url = "http://example.com/"
    title, links = PageParser.parse(html, base_url)
    assert title == "Test"
    assert "http://example.com/link1" in links
