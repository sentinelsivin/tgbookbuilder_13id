import csv
from pathlib import Path

from domain.text import clean_text
from domain.urls import extract_first_url


def read_links(path: Path) -> list[dict]:
    raw = path.read_text(encoding='utf-8-sig', errors='replace')
    sample = raw[:4096]
    delimiter = ';' if sample.count(';') >= sample.count(',') else ','
    rows = []
    reader = csv.reader(raw.splitlines(), delimiter=delimiter)
    for row in reader:
        if not row:
            continue
        if len(row) == 1 and ('url' in row[0].lower() or 'link' in row[0].lower()):
            continue
        url = ''
        title = ''
        source = ''
        for cell in row:
            u = extract_first_url(cell)
            if u:
                url = u
                break
        if not url:
            continue
        if row:
            title = clean_text(row[0])
            if extract_first_url(title) == url or title.lower() in {'title', 'name'}:
                title = ''
        for cell in row:
            if 't.me/' in cell:
                source = cell.strip()
        rows.append({'title': title, 'url': url, 'source': source})
    seen = set()
    out = []
    for r in rows:
        if r['url'] in seen:
            continue
        seen.add(r['url'])
        out.append(r)
    return out
