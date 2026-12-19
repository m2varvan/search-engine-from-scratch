# Search Engine from Scratch

A document search engine built from scratch in Python, featuring inverted indexing, Boolean retrieval, BM25 ranking, Porter stemming, query-biased summaries, and retrieval evaluation.

The main commands are `IndexEngine.py`, `Search.py` and `Evaluate.py`. Run the supporting tools in `scripts/` from the repository root with `uv run python -m scripts.<name>`.

## Run the example

Use Python 3.12 and [uv](https://docs.astral.sh/uv/). From the repository root, run these commands to index the three sample articles and start interactive search.

```sh
uv sync --locked
gzip -c examples/news.txt > news.gz
uv run python -m scripts.CountLines news.gz
uv run python IndexEngine.py news.gz index
uv run python Search.py index
```

Try `electric ferry`. The ferry story ranks first. Enter `1` to read it, `n` for another query, or `q` at the results prompt to quit.

You can also retrieve an article directly by its document number or zero-based internal ID.

```sh
uv run python -m scripts.GetDoc index docno LA050489-0001
uv run python -m scripts.GetDoc index id 0
```

## Batch retrieval and evaluation

Use a new output filename for each run. [queries.txt](examples/queries.txt) alternates topic IDs and query text. [qrels.txt](examples/qrels.txt) contains the corresponding relevance judgments.

```sh
uv run python -m scripts.BooleanAND index examples/queries.txt boolean.run
uv run python -m scripts.BM25 index examples/queries.txt bm25.run
uv run python Evaluate.py examples/qrels.txt bm25.run
```

The evaluator reports average precision, precision at 10, and normalized discounted cumulative gain at 10 and 1,000 for each topic.

To compare Porter stemming, build a separate index and enable stemming on both commands. Interactive search uses the unstemmed index.

```sh
uv run python IndexEngine.py news.gz index-stem --stem
uv run python -m scripts.BM25 index-stem examples/queries.txt stem.run --stem
uv run python Evaluate.py examples/qrels.txt stem.run
```

## Using your own data

Follow the record layout in [news.txt](examples/news.txt). The indexer derives dates from document numbers in the form `LAMMDDYY-NNNN` and assumes years in the 1900s. It indexes HEADLINE, TEXT and GRAPHIC sections. Compress the collection with gzip before indexing.

Supply an existing query file for custom topics. If the file is missing, the original query builder expects a local `topics.401-450.txt` and extracts 45 titles after exclusions.

## Tests

Run `uv run python -m pytest -q` to test indexing, document lookup, gzip input and retrieval.
