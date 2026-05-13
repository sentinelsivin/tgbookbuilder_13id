import html
import re
import sys
import time
from pathlib import Path

from ebooklib import epub

from data.csv_store import read_links
from domain.text import clean_text
from infrastructure.fetcher import extract_article


def make_epub(items: list[dict], output: Path, book_title: str, author: str = 'Unknown') -> None:
    book = epub.EpubBook()
    book.set_identifier('tg-teletype-book')
    book.set_title(book_title)
    book.set_language('ru')
    book.add_author(author)

    style = '''
    body { font-family: serif; line-height: 1.55; margin: 0 5%; }
    h1 { font-size: 1.45em; margin: 1.2em 0 0.8em; text-align: left; }
    h2, h3 { margin-top: 1.1em; }
    p { margin: 0 0 0.8em 0; text-indent: 1.2em; }
    blockquote { margin: 0.8em 1em; font-style: italic; }
    .source { font-size: 0.8em; opacity: 0.65; text-indent: 0; }
    '''
    nav_css = epub.EpubItem(uid='style_nav', file_name='style/book.css', media_type='text/css', content=style)
    book.add_item(nav_css)

    chapters = []
    for idx, item in enumerate(items, start=1):
        title = item.get('title') or item.get('page_title') or f'Глава {idx}'
        title = clean_text(title)
        chapter_heading = title
        if not re.search(r'(глава|экстра|обзор|конец|день рождения|\b\d+\b)', chapter_heading, re.I):
            chapter_heading = f'Глава {idx}. {chapter_heading}'
        elif not re.search(r'глава|экстра|обзор|конец|день рождения', chapter_heading, re.I):
            chapter_heading = f'Глава {idx}'
        content = item.get('body') or '<p>[Текст главы не найден]</p>'
        xhtml = f'''<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xml:lang="ru" lang="ru">
<head><title>{html.escape(chapter_heading)}</title><link rel="stylesheet" type="text/css" href="../style/book.css" /></head>
<body>
<h1>{html.escape(chapter_heading)}</h1>
{content}
</body>
</html>'''
        ch = epub.EpubHtml(title=chapter_heading, file_name=f'chapters/chapter_{idx:04d}.xhtml', lang='ru')
        ch.content = xhtml.encode('utf-8')
        ch.add_item(nav_css)
        book.add_item(ch)
        chapters.append(ch)

    book.toc = tuple(chapters)
    book.spine = ['nav'] + chapters
    book.add_item(epub.EpubNcx())
    book.add_item(epub.EpubNav())
    epub.write_epub(str(output), book, {})


def build_book(links_path: Path, output: Path, book_title: str, author: str = 'Unknown',
               limit: int = 0, sleep_sec: float = 0.3) -> None:
    links = read_links(links_path)
    if limit:
        links = links[:limit]
    print(f'Найдено ссылок: {len(links)}')
    if not links:
        print('Нет ссылок для сборки EPUB.')
        sys.exit(1)

    good = []
    errors = []
    for i, row in enumerate(links, start=1):
        title_for_log = row.get('title') or f'Глава {i}'
        url = row['url']
        print(f'[{i}/{len(links)}] Скачиваю: {title_for_log} -> {url}')
        try:
            page_title, body = extract_article(url)
            good.append({
                'title': row.get('title') or page_title or f'Глава {i}',
                'page_title': page_title,
                'url': url,
                'body': body,
            })
        except Exception as e:
            msg = f'{i};{title_for_log};{url};{type(e).__name__}: {e}'
            print('  ОШИБКА:', msg)
            errors.append(msg)
        time.sleep(sleep_sec)

    if errors:
        Path('epub_errors.txt').write_text('\n'.join(errors), encoding='utf-8')
        print(f'Ошибок: {len(errors)} -> epub_errors.txt')
    if not good:
        print('Не удалось скачать ни одной главы. EPUB не создан.')
        sys.exit(1)

    make_epub(good, output, book_title, author)
    print(f'Готово: {output}')
    print('Важно: открывай EPUB в читалке, а не в браузере. Например: ReadEra, FBReader, Lithium, Apple Books, Calibre.')
