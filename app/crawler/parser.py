"""
HTML-парсер страниц.
"""

from bs4 import BeautifulSoup
from urllib.parse import urljoin
from typing import Set, Tuple


class PageParser:
    """Парсит HTML, извлекает title и ссылки."""

    @staticmethod
    def parse(html: str, base_url: str) -> Tuple[str | None, Set[str]]:
        """Парсит HTML документ и возвращает title и множество ссылок."""
        soup = BeautifulSoup(html, "html.parser")

        title = soup.title.string.strip() if soup.title and soup.title.string else None

        links: Set[str] = set()
        for a in soup.find_all("a", href=True):
            links.add(urljoin(base_url, a["href"]))

        return title, links
