#!/usr/bin/env python3
"""Command-line search engine for quotes.toscrape.com.

Commands:
    build     - Crawl, index, save to data/index.json
    load      - Load index from disk
    print <w> - Show index entry for a word
    find <w>  - Search for pages (AND, "quotes" = phrase)
    help      - Show commands
    quit      - Exit
"""

import logging
import os
import sys

# Allow running as: python src/main.py  (from project root)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.crawler import crawl_site
from src.indexer import build_index, save_index, load_index
from src.search import find, print_index_entry

HERE = os.path.dirname(__file__)
INDEX_PATH = os.path.join(HERE, "..", "data", "index.json")

logging.basicConfig(
    level=logging.INFO, format="[%(levelname)s] %(message)s", stream=sys.stderr
)

HELP = """Commands:
  build               Crawl the site, build index, save to disk
  load                Load a previously saved index from disk
  print <word>        Show inverted index entry for a word
  find <word ...>     Find pages containing all specified words
                      Use "double quotes" for exact phrase matching
  help                Show this message
  quit / exit         Exit the program"""


def main() -> None:
    print("=" * 56)
    print("  XJCO3011 Coursework 2 — Search Engine Tool")
    print("  Target: https://quotes.toscrape.com")
    print("=" * 56)
    print('Type "help" for available commands.')

    index: dict | None = None

    while True:
        try:
            raw = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            break

        if not raw:
            continue

        parts = raw.split(maxsplit=1)
        cmd = parts[0].lower()
        args = parts[1] if len(parts) > 1 else ""

        if cmd in ("quit", "exit"):
            print("Goodbye.")
            break
        if cmd == "help":
            print(HELP)
            continue
        if cmd == "build":
            print("Crawling website (this may take ~1 minute)...")
            try:
                pages = crawl_site()
                index = build_index(pages)
                save_index(index, INDEX_PATH)
                print(
                    f"Done. {index['total_docs']} pages, "
                    f"{len(index['index'])} terms."
                )
            except Exception as exc:
                logging.error("Build failed: %s", exc, exc_info=True)
                print(f"Build failed: {exc}")
            continue
        if cmd == "load":
            index = load_index(INDEX_PATH)
            if index is not None:
                print(
                    f"Loaded: {index['total_docs']} pages, "
                    f"{len(index['index'])} terms."
                )
            else:
                print(f"No index found. Run 'build' first.")
            continue
        if cmd == "print":
            if not args:
                print("Usage: print <word>")
                continue
            if index is None:
                print("No index loaded. Run 'build' or 'load' first.")
                continue
            print(print_index_entry(index, args))
            continue
        if cmd == "find":
            if not args:
                print("Usage: find <word ...>")
                continue
            if index is None:
                print("No index loaded. Run 'build' or 'load' first.")
                continue
            results = find(index, args)
            if not results:
                print(f"No pages found matching: {args}")
            else:
                print(f"Found {len(results)} page(s) for '{args}':")
                for i, (url, score) in enumerate(results, 1):
                    print(f"  {i}. {url}  (score: {score:.4f})")
            continue
        print(f"Unknown command: {cmd}. Type 'help' for available commands.")


if __name__ == "__main__":
    main()
