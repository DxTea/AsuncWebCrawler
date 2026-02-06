import pytest
import asyncio
from app.crawler.fetcher import PageFetcher
import httpx


@pytest.mark.asyncio
async def test_fetch_success(monkeypatch):
    semaphore = asyncio.Semaphore(1)
    fetcher = PageFetcher(semaphore, 2)

    async def mock_get(url):
        class Response:
            def __init__(self, url):
                self.text = "<html>OK</html>"
                self.url = url  # Конечный URL после редиректа

            def raise_for_status(self):
                pass

        return Response(url)

    monkeypatch.setattr(fetcher.client, "get", mock_get)
    html, final_url = await fetcher.fetch("http://example.com")
    assert html == "<html>OK</html>"
    assert final_url == "http://example.com"


@pytest.mark.asyncio
async def test_fetch_http_error(monkeypatch):
    semaphore = asyncio.Semaphore(1)
    fetcher = PageFetcher(semaphore, 2)

    async def mock_get(url):
        raise httpx.RequestError("fail")  # митация network error

    monkeypatch.setattr(fetcher.client, "get", mock_get)
    html, final_url = await fetcher.fetch("http://example.com")
    assert html is None
    assert final_url is None
