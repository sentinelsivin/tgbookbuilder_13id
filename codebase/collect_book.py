import asyncio
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from services.collector import collect_links


def main() -> None:
    parser = argparse.ArgumentParser(description="Collect chapter links from Telegram table-of-contents posts.")
    parser.add_argument("--posts", default="posts.txt", help="Файл со ссылками на Telegram-посты-оглавления")
    parser.add_argument("--output", default="collected_links.csv", help="CSV-файл для сохранения ссылок")
    parser.add_argument("--output-docx", default=None, help=argparse.SUPPRESS)
    args = parser.parse_args()

    output = args.output
    if output.lower().endswith(".docx"):
        print("Ты указала .docx, но DOCX-генерация отключена. Сохраняю ссылки в collected_links.csv")
        output = "collected_links.csv"

    asyncio.run(collect_links(args.posts, output))


if __name__ == "__main__":
    main()
