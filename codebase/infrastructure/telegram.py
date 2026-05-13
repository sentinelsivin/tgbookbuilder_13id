from telethon import TelegramClient
from telethon.tl.types import MessageEntityTextUrl, MessageEntityUrl

from domain.urls import normalize_url, is_supported_chapter_url

SESSION_NAME = "telegram_book"


def make_client(api_id: int, api_hash: str) -> TelegramClient:
    return TelegramClient(SESSION_NAME, api_id, api_hash)


def extract_links_from_message(message) -> list[tuple[str, str]]:
    text = message.message or ""
    result: list[tuple[str, str]] = []

    for ent in message.entities or []:
        label = text[ent.offset: ent.offset + ent.length].strip().replace("\n", " ")
        url = None

        if isinstance(ent, MessageEntityTextUrl):
            url = ent.url
        elif isinstance(ent, MessageEntityUrl):
            url = label

        if not url:
            continue

        url = normalize_url(url)
        if is_supported_chapter_url(url):
            result.append((label, url))

    return result
