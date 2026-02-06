from app.crawler.utils import normalize_url


def test_normalize_url():
    url = "HTTP://Example.com/test#fragment"
    normalized = normalize_url(url)
    assert normalized == "http://example.com/test/"
