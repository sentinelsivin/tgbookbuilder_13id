import csv

from data.credentials import get_credentials
from domain.urls import parse_tme_post_url
from infrastructure.telegram import make_client, extract_links_from_message


async def collect_links(posts_file: str, output_csv: str) -> None:
    api_id, api_hash = get_credentials()

    posts = []
    with open(posts_file, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#"):
                posts.append(line)

    if not posts:
        raise SystemExit(f"В файле {posts_file} нет ссылок на посты")

    client = make_client(api_id, api_hash)
    await client.start()

    rows = []
    seen_urls: set[str] = set()

    for idx, post_url in enumerate(posts, start=1):
        print(f"[{idx}/{len(posts)}] Читаю пост: {post_url}")
        try:
            channel, msg_id = parse_tme_post_url(post_url)
            msg = await client.get_messages(channel, ids=msg_id)
            if not msg:
                print("    пост не найден или нет доступа")
                continue

            links = extract_links_from_message(msg)
            added = 0
            for label, url in links:
                if url in seen_urls:
                    continue
                seen_urls.add(url)
                rows.append({
                    "index": len(rows) + 1,
                    "title": label,
                    "url": url,
                    "source_post": post_url,
                })
                added += 1
            print(f"    найдено ссылок на главы: {added}")
        except Exception as e:
            print(f"    ошибка: {e}")

    with open(output_csv, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["index", "title", "url", "source_post"])
        writer.writeheader()
        writer.writerows(rows)

    print(f"\nГотово. Сохранено ссылок: {len(rows)} -> {output_csv}")
