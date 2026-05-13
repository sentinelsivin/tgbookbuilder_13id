import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from services.builder import build_book


def main() -> None:
    parser = argparse.ArgumentParser(description='Build a real EPUB book from collected Teletype/Telegraph links.')
    parser.add_argument('--links', required=True, help='Path to collected_links.csv')
    parser.add_argument('--output', required=True, help='Output EPUB file')
    parser.add_argument('--title', default='Собранная книга', help='Book title')
    parser.add_argument('--author', default='Unknown', help='Book author')
    parser.add_argument('--limit', type=int, default=0, help='Limit chapters for testing')
    parser.add_argument('--sleep', type=float, default=0.3, help='Pause between requests')
    args = parser.parse_args()

    build_book(
        links_path=Path(args.links),
        output=Path(args.output),
        book_title=args.title,
        author=args.author,
        limit=args.limit,
        sleep_sec=args.sleep,
    )


if __name__ == '__main__':
    main()
