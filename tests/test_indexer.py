"""Unit tests for indexer module — tokenize, stem, build/save/load, TF-IDF."""
import os
import tempfile
import unittest

from src.indexer import tokenize, stem, build_index, save_index, load_index, compute_tfidf


class TokenizeTests(unittest.TestCase):
    def test_simple_words(self):
        self.assertEqual(tokenize("Hello world"), ["hello", "world"])

    def test_punctuation_removed(self):
        self.assertEqual(
            tokenize('"The world is my idea!"'),
            ["the", "world", "is", "my", "idea"],
        )

    def test_numbers_preserved(self):
        self.assertEqual(tokenize("Page 2 of 10"), ["page", "2", "of", "10"])

    def test_empty_string(self):
        self.assertEqual(tokenize(""), [])

    def test_contractions(self):
        self.assertEqual(tokenize("don't can't"), ["don't", "can't"])


class StemTests(unittest.TestCase):
    def test_plurals_s(self):
        self.assertEqual(stem("words"), "word")

    def test_plurals_ies(self):
        self.assertEqual(stem("stories"), "story")

    def test_ing_suffix(self):
        self.assertEqual(stem("running"), "runn")

    def test_ed_suffix(self):
        self.assertEqual(stem("walked"), "walk")

    def test_ly_adverb(self):
        self.assertEqual(stem("quickly"), "quick")

    def test_short_word_no_change(self):
        self.assertEqual(stem("word"), "word")

    def test_being_to_be(self):
        self.assertEqual(stem("being"), "be")

    def test_ment_suffix(self):
        self.assertEqual(stem("development"), "develop")


class BuildIndexTests(unittest.TestCase):
    def setUp(self):
        self.pages = {
            "http://a.com": "Hello world. Hello again.",
            "http://b.com": "World is big.",
        }

    def test_build_returns_correct_structure(self):
        idx = build_index(self.pages)
        self.assertIn("documents", idx)
        self.assertIn("index", idx)
        self.assertEqual(idx["total_docs"], 2)

    def test_build_contains_stemmed_terms(self):
        idx = build_index(self.pages)
        inverted = idx["index"]
        self.assertIn("hello", inverted)
        self.assertIn("world", inverted)
        self.assertIn("again", inverted)
        doc0_id = [k for k, v in idx["documents"].items() if "a.com" in v][0]
        self.assertEqual(inverted["hello"][doc0_id]["freq"], 2)
        self.assertListEqual(inverted["hello"][doc0_id]["positions"], [0, 2])

    def test_build_empty_pages(self):
        idx = build_index({})
        self.assertEqual(idx["total_docs"], 0)
        self.assertEqual(len(idx["index"]), 0)


class PersistenceTests(unittest.TestCase):
    def setUp(self):
        self.index = {
            "documents": {"doc0": "http://x.com", "doc1": "http://y.com"},
            "total_docs": 2,
            "index": {
                "test": {
                    "doc0": {"freq": 2, "positions": [0, 3]},
                    "doc1": {"freq": 1, "positions": [5]},
                }
            },
        }

    def test_save_and_load_roundtrip(self):
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".json") as f:
            path = f.name
        try:
            save_index(self.index, path)
            self.assertTrue(os.path.exists(path))
            loaded = load_index(path)
            self.assertIsNotNone(loaded)
            self.assertEqual(loaded["total_docs"], 2)
            self.assertIn("test", loaded["index"])
            self.assertEqual(loaded["index"]["test"]["doc0"]["freq"], 2)
        finally:
            os.unlink(path)

    def test_load_missing_file(self):
        result = load_index("/nonexistent/path.json")
        self.assertIsNone(result)


class TFIDFTests(unittest.TestCase):
    def test_tfidf_nonzero_for_rare_term(self):
        idx = {
            "documents": {"doc0": "a", "doc1": "b"},
            "total_docs": 2,
            "index": {
                "common": {
                    "doc0": {"freq": 1, "positions": [0]},
                    "doc1": {"freq": 1, "positions": [0]},
                },
                "rare": {
                    "doc0": {"freq": 3, "positions": [1, 2, 4]},
                },
            },
        }
        scores = compute_tfidf(idx)
        self.assertGreater(scores["rare"]["doc0"], 0.0)
        self.assertEqual(scores["common"]["doc0"], 0.0)
        self.assertEqual(scores["common"]["doc1"], 0.0)

    def test_higher_freq_gives_higher_tfidf(self):
        idx = {
            "documents": {"doc0": "a", "doc1": "b", "doc2": "c"},
            "total_docs": 3,
            "index": {
                "word": {
                    "doc0": {"freq": 1, "positions": [0]},
                    "doc1": {"freq": 5, "positions": list(range(5))},
                },
            },
        }
        scores = compute_tfidf(idx)
        self.assertGreater(scores["word"]["doc1"], scores["word"]["doc0"])


if __name__ == "__main__":
    unittest.main()
