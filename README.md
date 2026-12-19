# Inverted Search

A local Python search engine for tagged text collections. Build a compressed index once, then explore documents interactively or compare ranked runs against relevance judgments.

## Try it

From the repository root with Python 3.12+ and [uv](https://docs.astral.sh/uv/) installed, run the following commands.

```sh
uv sync --locked
uv run python -m searchengine index examples/news.txt index
uv run python -m searchengine search index
```

Type `electric ferry`. The first match should be the ferry story, followed by the article about buses that also matches *electric*. Enter a rank to read the original record, `n` to search again, or `q` to quit. Add `--boolean` to the search command to require both words.

```text
1. River ferry returns (R1) May 4
The electric ferry crossed the river this morning. Bikes are welcome on board.
```

## Compare retrieval methods

```sh
uv run python -m searchengine run index examples/queries.txt ranked.run
uv run python -m searchengine run index examples/queries.txt matches.run --boolean
uv run python -m searchengine evaluate examples/qrels.txt ranked.run
uv run python -m searchengine get index R1
uv run python -m searchengine get index 0 --id
uv run python -m pytest -q
```

Each query takes two lines, a topic ID followed by its text. The `topics` command converts TREC topic titles to this format. Runs use six TREC columns. Evaluation reads four-column relevance judgments, treats positive grades as relevant, and reports average precision, precision at 10, and nDCG at 10 and 1,000 for each judged topic. Missing topics score zero.

## Index your own collection

Use plain UTF-8 text or a gzip file ending in `.gz`. Follow [the example](examples/news.txt) with each opening and closing DOC tag on its own line and a unique single-token DOCNO. The indexer reads HEADLINE, TEXT and GRAPHIC sections. DATE is optional. Use a fresh output directory for each build.

```sh
uv run python -m searchengine count data/articles.gz
uv run python -m searchengine index data/articles.gz index-stemmed --stem
uv run python -m searchengine search index-stemmed
```

## How retrieval works

- The indexer lowercases alphanumeric terms and optionally applies Porter stemming. The saved index records the mode for future queries.
- Each document and term posting list is compressed separately. Offset tables let the engine read just the records it needs. Index construction keeps postings in memory, and binary arrays use native byte order.
- Boolean search intersects sorted document IDs, starting with the shortest list. BM25 uses unique query terms, positive IDF, k1 = 1.2 and b = 0.75. Scores omit the constant k1 + 1 factor, which leaves rank order unchanged.
- Batch and interactive search share one ranker. BM25 runs keep up to 1,000 hits. Interactive search displays ten and selects up to two sentences per hit using query coverage, term frequency, consecutive matches and sentence position.
