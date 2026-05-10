"""Unit tests for crawler — HTTP mocking, pagination, error handling."""
import unittest
from unittest.mock import patch, Mock

from src.crawler import crawl_site


class CrawlerTests(unittest.TestCase):
    def setUp(self):
        self.page1_html = """
        <html><body>
        <div class="quote">
            <span class="text">"The world as we have created it."</span>
            <span>by <small class="author">Albert Einstein</small></span>
            <div class="tags">
                <a class="tag" href="/tag/change/">change</a>
            </div>
        </div>
        <nav><ul class="pager">
            <li class="next"><a href="/page/2/">Next</a></li>
        </ul></nav>
        </body></html>
        """
        self.page2_html = """
        <html><body>
        <div class="quote">
            <span class="text">"This is page two."</span>
            <span>by <small class="author">Someone</small></span>
            <div class="tags">
                <a class="tag" href="/tag/test/">test</a>
            </div>
        </div>
        </body></html>
        """

    @patch("src.crawler.requests.get")
    @patch("src.crawler.time.sleep")
    def test_crawls_all_pages(self, mock_sleep, mock_get):
        mock_get.side_effect = [
            Mock(text=self.page1_html, status_code=200),
            Mock(text=self.page2_html, status_code=200),
        ]
        with patch("src.crawler.BASE_URL", "https://quotes.toscrape.com"):
            result = crawl_site(politeness=0)

        self.assertEqual(len(result), 2)
        urls = list(result.keys())
        self.assertIn("https://quotes.toscrape.com/", urls[0])
        self.assertIn("page two", result[urls[1]].lower())

    @patch("src.crawler.requests.get")
    @patch("src.crawler.time.sleep")
    def test_handles_network_error(self, mock_sleep, mock_get):
        mock_get.side_effect = [
            Mock(text=self.page1_html, status_code=200),
            Exception("Connection timeout"),
        ]
        with patch("src.crawler.BASE_URL", "https://quotes.toscrape.com"):
            result = crawl_site(politeness=0)
        self.assertEqual(len(result), 1)

    @patch("src.crawler.requests.get")
    @patch("src.crawler.time.sleep")
    def test_respects_politeness_window(self, mock_sleep, mock_get):
        mock_get.side_effect = [
            Mock(text=self.page1_html, status_code=200),
            Mock(text=self.page2_html, status_code=200),
        ]
        with patch("src.crawler.BASE_URL", "https://quotes.toscrape.com"):
            crawl_site(politeness=2.5)
        mock_sleep.assert_called_once_with(2.5)


if __name__ == "__main__":
    unittest.main()
