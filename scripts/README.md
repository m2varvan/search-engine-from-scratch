# Supporting command-line tools

Run these commands from the **repository root** with `uv run python -m scripts.<name>`. The `-m` option lets Python find the shared `searchengine` package. Leave off the `.py` extension.

Follow [step 1 of the main walkthrough](../README.md#1-build-the-index-with-indexenginepy) to create `news.gz` and `index/` before trying the examples.

## [CountLines.py](CountLines.py)

Count the lines in a gzip-compressed text file without writing an uncompressed copy to disk.

```sh
uv run python -m scripts.CountLines news.gz
```

The sample contains 18 lines across three articles. This is a quick way to check that the compressed input is readable.

## [GetDoc.py](GetDoc.py)

Retrieve a stored article and its metadata. The first argument selects the index, the second selects the lookup method, and the third supplies the identifier.

```sh
uv run python -m scripts.GetDoc index docno LA050489-0001
uv run python -m scripts.GetDoc index id 0
```

Both commands return the ferry article. Use `docno` for the document number from the collection or `id` for the zero-based position assigned during indexing.

## Batch input and output

Both retrieval scripts take an index directory, a query file, and an output path, in that order. The [sample query file](../examples/queries.txt) alternates topic IDs and query text.

```text
1
electric ferry
2
river
```

Each matching document gets one line in a plain-text TREC results file. The six columns are topic ID, the placeholder `Q0`, document number, rank, score, and run tag. The `.run` extension is optional. Both scripts refuse to overwrite existing files, so choose a fresh results path for each run.

## [BooleanAND.py](BooleanAND.py)

Return only documents containing every query term. The script intersects the terms’ posting lists and lists matches in internal document order. For `electric ferry`, only the ferry article qualifies.

```sh
uv run python -m scripts.BooleanAND index examples/queries.txt and-example.run
```

The score counts how many matches follow that document in the list. Use the unstemmed index for this command.

## [BM25.py](BM25.py)

Rank up to 1,000 documents per query using term frequency, term rarity, and document length. A document can match just part of the query. For `electric ferry`, the ferry article ranks above the article about electric buses.

```sh
uv run python -m scripts.BM25 index examples/queries.txt baseline.run
```

### Compare Porter stemming

Build a separate index with `--stem`, then use the same flag when ranking queries. This is the only retrieval script that supports stemmed queries.

```sh
uv run python IndexEngine.py news.gz index-stem --stem
uv run python -m scripts.BM25 index-stem examples/queries.txt stem.run --stem
uv run python Evaluate.py examples/qrels.txt baseline.run
uv run python Evaluate.py examples/qrels.txt stem.run
```

Here `index-stem` is the index directory and `stem.run` is the results path. Compare the [evaluation metrics](../README.md#3-measure-retrieval-quality-with-evaluatepy) for each topic. The sample queries produce the same scores in both runs. To see stemming change which documents match, use a separate query file containing topic ID `3` on the first line and `runner` on the second. Only the stemmed run finds the trail article containing `Runners`.
