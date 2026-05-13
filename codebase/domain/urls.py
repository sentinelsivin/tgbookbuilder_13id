import re
from urllib.parse import urlparse

CHAPTER_URL_RE = re.compile(r"https?://(?:teletype\.in|telegra\.ph|graph\.org)/[^\s;\"'<>]+", re.I)
SUPPORTED_DOMAINS = ("teletype.in", "telegra.ph", "graph.org")


def normalize_url(url: str) -> str:
    url = url.strip()
    if url.startswith("http://"):
        url = "https://" + url[len("http://"):]
    return url


def is_supported_chapter_url(url: str) -> bool:
    try:
        host = urlparse(url).netloc.lower().split(":")[0]
    except Exception:
        return False
    return host in SUPPORTED_DOMAINS


def parse_tme_post_url(url: str) -> tuple[str, int]:
    url = url.strip()
    m = re.search(r"(?:https?://)?t\.me/(?:s/)?([^/?#]+)/([0-9]+)", url)
    if not m:
        raise ValueError(f"Не понимаю ссылку на пост: {url}")
    return m.group(1), int(m.group(2))


def extract_first_url(value: str) -> str:
    if not value:
        return ''
    m = CHAPTER_URL_RE.search(value)
    return m.group(0).rstrip(').,') if m else ''
