import html
import re


def clean_text(s: str) -> str:
    if not s:
        return ''
    s = s.replace('﻿', '')
    s = re.sub(r'\s+', ' ', s)
    return s.strip()


def clean_book_text(s: str) -> str:
    if not s:
        return ''
    s = html.unescape(str(s))
    s = s.replace('﻿', '')
    s = s.replace('[[', '').replace(']]', '')
    s = s.replace('[', '').replace(']', '')
    s = re.sub(r'\s+', ' ', s)
    return s.strip()


def is_junk_text(s: str) -> bool:
    t = clean_book_text(s).lower()
    if not t:
        return True
    junk_patterns = [
        'копировать и использовать перевод запрещено',
        'копировать перевод запрещено',
        'ссылка на телеграм канал',
        'https://t.me/bibi_yatagan',
        't.me/bibi_yatagan',
    ]
    return any(p in t for p in junk_patterns)


def safe_filename(s: str, fallback: str) -> str:
    s = clean_text(s)
    s = re.sub(r'[\\/:*?"<>|]+', '_', s)
    s = re.sub(r'\s+', '_', s).strip('_')
    return s[:80] or fallback
