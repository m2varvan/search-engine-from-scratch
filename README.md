# Search Engine from Scratch

A Python search engine that indexes news articles, ranks documents with BM25, and shows the sentences most relevant to a query. You can also run a list of queries and measure how well the results match human relevance judgments.

[Watch the video demonstrations](demos/README.md) to see ranked search, full article lookup, and how the CLI handles invalid input using the synthetic collection.

## File structure

| Path | Role |
| --- | --- |
| [IndexEngine.py](IndexEngine.py) · [Search.py](Search.py) · [Evaluate.py](Evaluate.py) | **Root-level command-line interface (CLI) scripts.** These entry points read arguments, call functions in the underlying packages, and display results or errors. |
| [`searchengine/`](searchengine/) | **Core engine package.** Reusable Python modules implement document storage, tokenization, inverted indexing, Boolean retrieval, BM25 scoring, and query-biased summaries. |
| [`evaluation/`](evaluation/) | Parses relevance judgments and search results, then calculates retrieval metrics. |
| [`scripts/`](scripts/README.md) | Supporting CLI tools for batch retrieval, document lookup, and counting lines in compressed files. |
| [`examples/`](examples/) | Three sample articles, two queries, and the relevance judgments used in the walkthrough. |
| [`tests/`](tests/) | Automated tests and small document collections in [`fixtures/`](tests/fixtures/). |
| [`pyproject.toml`](pyproject.toml) · [`uv.lock`](uv.lock) · [`.python-version`](.python-version) | Project dependencies, locked package versions, test settings, and Python version. |

## Walkthrough

Use Python 3.12 and [uv](https://docs.astral.sh/uv/). Run all commands from the repository root.

### 1. Build the index with `IndexEngine.py`

Compress the sample collection and pass the input file and output directory to the indexer.

```sh
uv sync --locked
gzip -c examples/news.txt > news.gz
uv run python IndexEngine.py news.gz index
```

The indexer stores each article with its document number, internal ID, date, and headline. It then builds an inverted index that maps each term to the documents containing it and records how often it appears in each one. Both search modes reuse the files in `index/`.

> **Porter stemming** is optional. Only the [BM25 batch script](scripts/README.md#bm25py) supports testing a stemmed index. Pass `--stem` to both `IndexEngine.py` and `scripts.BM25` so they process documents and queries the same way. Use the regular index for interactive search and Boolean AND.

### 2. Search interactively with `Search.py`

```sh
uv run python Search.py index
```

Try `electric ferry`. The ferry article ranks first because it matches both words. The electric bus article also appears because BM25 can rank a document that matches just one term.

The searcher displays up to ten results with headlines, dates, document numbers, and query-biased summaries. At the results prompt, enter a rank such as `1` to read the full article, `n` to start a new query, or `q` to quit.

### 3. Measure retrieval quality with `Evaluate.py`

Interactive search displays results on screen. To evaluate a ranking, first run the [batch tools](scripts/README.md) on the same [queries](examples/queries.txt). Each tool writes a plain-text results file. Use fresh output filenames when repeating a run.

```sh
uv run python -m scripts.BooleanAND index examples/queries.txt boolean.run
uv run python -m scripts.BM25 index examples/queries.txt bm25.run
uv run python Evaluate.py examples/qrels.txt boolean.run
uv run python Evaluate.py examples/qrels.txt bm25.run
```

The first argument to `Evaluate.py` is the [relevance judgments file](examples/qrels.txt). The second is the results file to score. Each output row describes one topic.

| Metric | What it measures |
| --- | --- |
| Average precision | Precision at each relevant hit, summed and divided by the total number of relevant documents. |
| Precision at 10 | The number of relevant documents in the first ten results divided by ten. |
| nDCG at 10 and 1,000 | How close the ranking comes to the ideal order at each cutoff, giving more weight to earlier relevant hits. |

For the first sample query, BM25 puts the only relevant article first. That earns average precision of 1.0 and precision at 10 of 0.1.

## Dataset availability

The original Los Angeles Times collection (1989–1990) used during development is excluded from this repository due to TREC licensing and copyright restrictions. The [synthetic sample collection](examples/news.txt) is included for demonstrations and testing. Researchers can request access to the original collection through [NIST TREC Disks 4 and 5](https://trec.nist.gov/data/cd45/).

## Using your own data

Follow the record layout in [news.txt](examples/news.txt). The indexer derives dates from document numbers in the form `LAMMDDYY-NNNN` and assumes years in the 1900s. It indexes HEADLINE, TEXT and GRAPHIC sections. Compress the collection with gzip before indexing.

Supply an existing query file for custom topics. If the file is missing, the original query builder expects a local `topics.401-450.txt` and extracts 45 titles after exclusions.

## Tests

```sh
uv run python -m pytest -q
```

[`conftest.py`](tests/conftest.py) prepares temporary gzip files and indexes from the shared test collections.

| Test file | Coverage |
| --- | --- |
| [test_gzlines.py](tests/test_gzlines.py) | Counts lines in normal and empty gzip files and checks errors for missing or invalid files. |
| [test_index_builder.py](tests/test_index_builder.py) | Checks that the document store creates the expected files and includes every input document. |
| [test_build_inv_index.py](tests/test_build_inv_index.py) | Tests text extraction, tag removal, tokenization, term IDs, word counts, posting lists, and saved index files. |
| [test_index_decoder.py](tests/test_index_decoder.py) | Checks lookup by ID and document number, invalid lookups, metadata, and articles with missing or multiline fields. |
| [test_boolAND_retrieve.py](tests/test_boolAND_retrieve.py) | Checks single-term matches, intersections of two or three terms, and queries with no matches or unknown terms. |
| [test_bm25_retrieval.py](tests/test_bm25_retrieval.py) | Checks ranked document order and scores for single-term, multi-term, and stemmed queries. |
