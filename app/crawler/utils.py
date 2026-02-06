"""
Утилиты для работы с URL.
"""

from urllib.parse import urlparse, urlunparse


def normalize_url(url: str) -> str:
    """
    Приводит URL к каноническому виду:
    - схема и домен lowercase
    - удаление фрагмента
    - гарантирует '/' в конце пути
    """
    parsed = urlparse(url)
    scheme = parsed.scheme.lower()
    netloc = parsed.netloc.lower()
    path = parsed.path or "/"
    if not path.endswith("/"):
        path += "/"

    normalized = parsed._replace(scheme=scheme, netloc=netloc, path=path,
                                 fragment="")
    return urlunparse(normalized)
