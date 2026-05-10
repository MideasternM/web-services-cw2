# XJCO3011 Coursework 2 — Video Demonstration Script

**Duration:** 5 minutes (hard limit — marks deducted if exceeded)
**Format:** Screen recording with audio narration

---

## SECTION 1 — Live Demo (2:00)

*[0:00–0:15]*

**Show:** Open terminal at project root. Run `python src/main.py`.

**Say:** "This is my search engine tool for Coursework 2. I'll demonstrate all four commands — build, load, print, and find — using quotes.toscrape.com as the target website."

*[0:15–0:35]*

**Show:** Type `load` and press Enter.

**Say:** "First, I'll load the pre-built index from disk. The index contains 10 crawled pages and 782 unique terms. You can see it loaded instantly from the data/index.json file."

*[0:35–0:55]*

**Show:** Type `print life` and press Enter. Scroll through output.

**Say:** "The print command shows the inverted index entry for the word 'life'. For each page, you can see the word frequency and its exact positions in the text. This word appears across 8 of the 10 pages, with the highest frequency on page 2."

*[0:55–1:20]*

**Show:** Type `find good friends` and press Enter.

**Say:** "The find command performs a boolean AND search — both words must appear on the page. Results are ranked by TF-IDF score. Page 2 ranks highest because 'good' and 'friends' appear frequently together there."

*[1:20–1:35]*

**Show:** Type `find "the world"` and press Enter.

**Say:** "I can also search for exact phrases using double quotes. This uses the positional index to verify that words appear contiguously, not just on the same page."

*[1:35–1:50]*

**Show:** Type `find nonexistentword` and press Enter. Then type `find` with no arguments.

**Say:** "Edge cases are handled gracefully. Unknown words return a clear 'no pages found' message. Missing arguments show usage instructions instead of crashing."

*[1:50–2:00]*

**Show:** Type `quit`.

**Say:** "That covers all four commands. Now let me walk you through how the code is structured."

---

## SECTION 2 — Code Walkthrough & Design (1:30)

*[2:00–2:15]*

**Show:** Open `src/` directory listing, scroll through file names.

**Say:** "The project follows the required structure: source code in src/, tests in tests/, and the compiled index in data/. Four modules, each with a single responsibility."

*[2:15–2:35]*

**Show:** Open `src/crawler.py`, scroll through `crawl_site()`. Highlight the BFS loop and politeness `time.sleep()`.

**Say:** "The crawler uses BFS traversal — starting from the homepage, it follows pagination links until all pages are visited. A politeness window of 6 seconds between requests prevents overloading the target server. I chose BeautifulSoup's `.select()` over regex-based parsing because it's robust against minor HTML variations."

*[2:35–3:00]*

**Show:** Open `src/indexer.py`, scroll through `build_index()`, then `stem()`, then `compute_tfidf()`.

**Say:** "The indexer is the core of the system. I chose a dictionary-of-dictionaries structure: each term maps to document IDs, which store frequency and position arrays. This gives O(1) lookup for the print command. The stemmer uses suffix-stripping — it handles plurals, verb forms, and derivational endings. For ranking, I implemented sublinear TF-IDF scaling, which dampens the effect of very frequent terms."

*[3:00–3:15]*

**Show:** Open `src/search.py`. Highlight `find()` and `find_phrase()` functions.

**Say:** "The search module first parses queries — extracting phrases in double quotes and treating remaining words as boolean AND terms. Phrases use the positional index: I check that word positions form a consecutive sequence. Results are scored by summing TF-IDF scores for all query terms."

*[3:15–3:30]*

**Show:** Open `src/main.py`. Show the command dispatch loop.

**Say:** "The CLI uses a simple dispatch loop. Each command validates its input before processing. All output goes to stdout while logging goes to stderr, keeping them separate. The build command chains crawl and index steps; load reads from the JSON file."

---

## SECTION 3 — Testing (0:30)

*[3:30–3:45]*

**Show:** Run `python -m pytest tests/ -v`. Let the 35-pass summary appear on screen.

**Say:** "I wrote 35 unit tests across three test files — one per source module. The crawler tests use mock HTTP responses, so they run without network access. The indexer tests cover tokenization, stemming, index construction, persistence round-trips, and TF-IDF computation. The search tests verify boolean AND logic, phrase adjacency checking, and ranking order."

*[3:45–4:00]*

**Show:** Run `python -m pytest tests/ --tb=short -q` for the clean output.

**Say:** "My testing strategy focused on three principles: test each module independently, mock external dependencies, and cover edge cases — empty strings, missing files, unknown words, and query syntax variations."

---

## SECTION 4 — Version Control (0:30)

*[4:00–4:15]*

**Show:** Run `git log --oneline`.

**Say:** "I used Git throughout development with incremental commits. You can see I started with project setup, then built each module separately — indexer first, then crawler, then search, then CLI. Each commit message uses conventional format with a clear scope. This demonstrates iterative development rather than a single bulk submission."

*[4:15–4:30]*

**Show:** Run `git diff --stat HEAD~5 HEAD` or `git log --graph --oneline`.

**Say:** "The commit history shows the logical progression: the indexer was built first because the search depends on it, then the crawler provides the data, and finally the CLI ties everything together. This dependency-driven ordering is how I approach real-world software development."

---

## SECTION 5 — GenAI Critical Evaluation (0:30)

*[4:30–4:45]*

**Say:** "For this coursework, I used Claude Code running DeepSeek-V4 as my primary GenAI tool. It helped in several specific ways, but also required critical judgment."

*[4:45–5:00]*

**Say:** "The AI was genuinely helpful for: first, scaffolding the project structure according to the brief's specification; second, suggesting the mock-based testing approach for the crawler, which I hadn't considered initially; and third, helping debug the BeautifulSoup text extraction — the `.quote` div selector was more reliable than my original `.col-md-8` approach.

However, I had to critically evaluate its output. The AI initially proposed a full Porter Stemmer implementation that was over-engineered for this project — I replaced it with a simpler suffix-stripping approach that I fully understand and can explain line by line. The AI-generated tests also missed the edge case where token positions shift because of punctuation removal.

Reflecting on this experience: GenAI accelerated my development speed significantly, but it was essential that I reviewed every line of code. I learned more by debugging and improving AI-generated code than I would have by writing everything from scratch. The key lesson is that GenAI is a powerful pair programmer, but the engineer must retain ownership of design decisions and code quality."

---

## Quick Reference Card

| Section | Time | What to Show |
|---------|------|-------------|
| Live Demo | 0:00–2:00 | Terminal: `load`, `print life`, `find good friends`, `find "the world"`, edge cases |
| Code Walkthrough | 2:00–3:30 | IDE: crawler, indexer, search, main — highlight key logic |
| Testing | 3:30–4:00 | Terminal: `pytest tests/ -v` — 35 green dots |
| Version Control | 4:00–4:30 | Terminal: `git log --oneline` — 6 commits |
| GenAI Evaluation | 4:30–5:00 | Webcam/talking head: reflective discussion |

## Tips

- **Practice** the full recording at least twice for timing
- **Zoom in** on terminal text so it's readable at 720p
- **Speak clearly** — the audio matters more than the video quality
- **Upload as Unlisted** on YouTube, test the link in incognito
- **Screenshots** of GenAI usage can supplement the GenAI section
