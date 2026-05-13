import html
import re

import requests
from bs4 import BeautifulSoup, NavigableString, Tag

from domain.text import clean_text, clean_book_text, is_junk_text

BAD_SELECTORS = [
    'script', 'style', 'noscript', 'iframe', 'svg', 'form', 'button',
    'nav', 'footer', 'header', '.footer', '.header', '.comments', '.comment',
    '.likes', '.share', '.sharing', '.social', '.subscribe', '.related',
    '.tl_article_buttons', '.tl_article_author', '.tl_article_date',
]


def choose_content_root(soup: BeautifulSoup):
    for sel in BAD_SELECTORS:
        for tag in soup.select(sel):
            tag.decompose()

    candidates = []
    selectors = [
        'article', 'main', '.tl_article', '.tl_article_content', '.article',
        '.post', '.post__content', '.published-content', '.layout__content',
        '.page__content', '.content',
    ]
    for sel in selectors:
        for tag in soup.select(sel):
            text_len = len(tag.get_text(' ', strip=True))
            if text_len > 200:
                candidates.append((text_len, tag))
    if candidates:
        candidates.sort(key=lambda x: x[0], reverse=True)
        return candidates[0][1]
    return soup.body or soup


def tag_to_xhtml(tag: Tag) -> str:
    name = tag.name.lower() if tag.name else ''
    allowed_block = {'p', 'blockquote', 'ul', 'ol', 'li', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'hr'}
    allowed_inline = {'strong', 'b', 'em', 'i', 'u', 's', 'br', 'span'}

    if name in {'script', 'style', 'noscript'}:
        return ''
    if name in {'p', 'blockquote', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'li'} and is_junk_text(tag.get_text(' ', strip=True)):
        return ''
    if name == 'a':
        return ''.join(_node_to_xhtml(c) for c in tag.children) or html.escape(tag.get_text(' ', strip=True))
    if name == 'img':
        return ''
    inner = ''.join(_node_to_xhtml(c) for c in tag.children)
    text = BeautifulSoup(inner, 'html.parser').get_text(' ', strip=True) if inner else ''
    if name in allowed_block:
        if name == 'hr':
            return '<hr />'
        if not text and name not in {'ul', 'ol'}:
            return ''
        return f'<{name}>{inner}</{name}>'
    if name in allowed_inline:
        if name == 'span':
            return inner
        if name == 'br':
            return '<br />'
        return f'<{name}>{inner}</{name}>'
    return inner


def _node_to_xhtml(node) -> str:
    if isinstance(node, NavigableString):
        return html.escape(clean_book_text(str(node)))
    if isinstance(node, Tag):
        return tag_to_xhtml(node)
    return ''


def sanitize_xhtml_text(xhtml: str) -> str:
    soup = BeautifulSoup(xhtml or '', 'html.parser')
    for node in list(soup.find_all(string=True)):
        cleaned = clean_book_text(str(node))
        node.replace_with(cleaned)
    for tag in soup.find_all(['p', 'blockquote', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'li']):
        if is_junk_text(tag.get_text(' ', strip=True)) or not tag.get_text('', strip=True):
            tag.decompose()
    return str(soup)


def extract_article(url: str, timeout: int = 30) -> tuple[str, str]:
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'ru,en;q=0.9',
    }
    r = requests.get(url, headers=headers, timeout=timeout)
    r.raise_for_status()
    if not r.encoding or r.encoding.lower() in {'iso-8859-1', 'windows-1252'}:
        r.encoding = r.apparent_encoding or 'utf-8'
    if r.encoding and r.encoding.lower() not in {'utf-8', 'utf8'}:
        content_type = r.headers.get('content-type', '').lower()
        if 'charset' not in content_type:
            r.encoding = 'utf-8'
    soup = BeautifulSoup(r.text, 'html.parser')

    title = ''
    for selector in ['meta[property="og:title"]', 'h1', 'title']:
        el = soup.select_one(selector)
        if el:
            title = clean_text(el.get('content') if el.name == 'meta' else el.get_text(' ', strip=True))
            if title:
                break

    root = choose_content_root(soup)
    blocks = []
    direct = [c for c in root.children if isinstance(c, Tag)]
    source_tags = direct if len(direct) >= 3 else root.find_all(
        ['h1', 'h2', 'h3', 'h4', 'p', 'blockquote', 'ul', 'ol', 'hr'], recursive=True
    )
    for child in source_tags:
        x = tag_to_xhtml(child)
        if x:
            blocks.append(x)

    while blocks:
        first_text = clean_book_text(BeautifulSoup(blocks[0], 'html.parser').get_text(' ', strip=True))
        if title and first_text and (first_text == title or first_text in title or title in first_text):
            blocks.pop(0)
        else:
            break

    body = '\n'.join(blocks)
    body = sanitize_xhtml_text(body)
    plain_len = len(BeautifulSoup(body, 'html.parser').get_text('', strip=True))
    if plain_len < 50:
        ps = []
        for p in soup.find_all(['p', 'blockquote', 'h2', 'h3', 'h4']):
            raw_text = p.get_text(' ', strip=True)
            if is_junk_text(raw_text):
                continue
            text = clean_book_text(raw_text)
            if text:
                tag = p.name if p.name in {'blockquote', 'h2', 'h3', 'h4'} else 'p'
                ps.append(f'<{tag}>{html.escape(text)}</{tag}>')
        body = '\n'.join(ps)
    return title, body
