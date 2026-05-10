"""Web crawler for quotes.toscrape.com.

Performs BFS from the homepage, following pagination links
while respecting a configurable politeness window.
"""

import time
import logging

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

BASE_URL = "https://quotes.toscrape.com"


def crawl_site(politeness: float = 6.0) -> dict[str, str]:
    """Crawl all pages of quotes.toscrape.com via pagination links.

    Args:
        politeness: Minimum seconds between successive HTTP requests.

    Returns:
        dict mapping each page URL to its visible text content.
    """
    visited: dict[str, str] = {}
    queue: list[str] = [BASE_URL + "/"]

    while queue:
        url = queue.pop(0)
        if url in visited:
            continue

        logger.info("Fetching: %s", url)
        try:
            resp = requests.get(url, timeout=10)
            resp.raise_for_status()
        except Exception as exc:
            logger.warning("Failed to fetch %s: %s", url, exc)
            continue

        soup = BeautifulSoup(resp.text, "html.parser")

        # Extract text from quote blocks (the meaningful content)
        quotes = soup.select(".quote")
        if quotes:
            body = " ".join(
                q.get_text(separator=" ", strip=True) for q in quotes
            )
        else:
            body = soup.get_text(separator=" ", strip=True)

        visited[url] = body

        # Follow next-page link if present and unseen
        next_link = soup.select_one("li.next a")
        if next_link and next_link.get("href"):
            next_url = requests.compat.urljoin(BASE_URL, next_link["href"])
            if next_url not in visited and next_url not in queue:
                queue.append(next_url)

        if queue:
            time.sleep(politeness)

    logger.info("Crawl complete: %d pages fetched.", len(visited))
    return visited
