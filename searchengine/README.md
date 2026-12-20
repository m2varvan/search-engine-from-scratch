# Inside the search engine

The engine builds two ways to look up information. The **document store** answers “What does this article say?” The **inverted index** answers “Which articles contain this word?” The internal document ID connects the two.

## File guide

| File | What it does | Called by |
| --- | --- | --- |
| [index_builder.py](index_builder.py) | Stores articles, tokenizes text, and writes the inverted index. | [IndexEngine.py](../IndexEngine.py) |
| [index_decoder.py](index_decoder.py) | Retrieves one stored article by internal ID or document number. | The index builder, interactive search, and [GetDoc.py](../scripts/GetDoc.py) |
| [bm25_searcher.py](bm25_searcher.py) | Ranks a single query, builds summaries, and opens results by rank. | [Search.py](../Search.py) |
| [bm25_rank_builder.py](bm25_rank_builder.py) | Ranks a batch of queries and writes a TREC results file. | [BM25.py](../scripts/BM25.py) |
| [boolAND_query_engine.py](boolAND_query_engine.py) | Intersects posting lists and supplies the query-file builder used by both batch commands. | [BooleanAND.py](../scripts/BooleanAND.py) and [BM25.py](../scripts/BM25.py) |
| [gzlines.py](gzlines.py) | `count_lines()` streams a gzip file and counts text lines. This utility runs independently of indexing. | [CountLines.py](../scripts/CountLines.py) |
| [\_\_init\_\_.py](__init__.py) | Marks the directory as a Python package and describes its role. | Python's import system |

## How an article becomes searchable

[Start with the sample collection](../examples/news.txt). Its first article has document number `LA050489-0001`. The indexer assigns it internal ID `0` because it appears first.

1. **Store the article.** `IndexEngine.py` calls `data_extraction()`. It reads the gzip collection, extracts the headline and date, and compresses each article together with its metadata. It writes the records to `docs.bin`, their byte boundaries to `offsets.bin`, and the document numbers in ID order to `docnos.txt`.
2. **Read it back.** `build_inv_index()` calls `id_extracter()` for each internal ID. Two consecutive offsets tell the decoder where a record starts and ends. It reads and decompresses just that record. For a lookup by document number, `docno_extracter()` first finds the internal ID in `docnos.txt`.
3. **Find the terms.** `extract_text()` cleans the HEADLINE, TEXT, and GRAPHIC sections. `tokenize()` lowercases the text and splits it into alphanumeric terms. With `--stem`, the builder applies Porter stemming before assigning term IDs.
4. **Build posting lists.** `convert_tokens_to_ids()` assigns each new term an ID. `count_words()` counts its occurrences in the article. `add_to_postings()` appends the internal document ID and frequency to the term's list. For example, `ferry` appears once in the headline and once in the body, so its posting is `[0, 2]`.
5. **Save the index.** `save_inv_index()` writes terms in ID order to `lexicon.txt` and document lengths to `doc-lengths.txt`. It compresses each posting list separately in `index.bin`. The byte boundaries in `index-offsets.bin` let retrieval jump directly to a term's postings.

## How a query becomes a result

For the sample query `electric ferry`, the term `electric` occurs in the ferry and bus articles. Only the ferry article contains `ferry`.

### Interactive BM25

[Search.py](../Search.py) creates a `BM25Searcher` once. Its `__init__()` loads the lexicon, posting offsets, document numbers, and lengths for reuse across queries.

- `search()` tokenizes the query and reads postings for each distinct term. It adds a BM25 contribution for each match using term rarity, within-document frequency, and document length. The ferry article ranks first, followed by the bus article.
- For up to ten hits, `docno_extracter()` retrieves the article and `split_doc()` separates metadata from raw text. `extract_text(include_headline=False)` prepares the body for summarization.
- `create_query_biased_summary()` splits the body into sentences. `score_sentence()` rewards early positions, repeated matches, distinct query terms, and consecutive matches. The summary presents the two best sentences in their original order when available.
- `get_doc(1)` looks up the first result in the most recent ranking and retrieves the full record. A rank is specific to the query, while internal ID `0` always refers to the first indexed article.

### Batch retrieval

Both batch commands read alternating topic IDs and queries. If the query file is missing, the commands call `build_queries_file()` to extract titles from a local TREC topics file. The BM25 module imports this helper from the Boolean module.

- `boolAND_retrieve()` removes frequencies from the posting lists and calls `intersect_postings()` to merge sorted document IDs, starting with the shortest list. Only the ferry article survives the intersection.
- `bm25_ranking()` scores documents for each query and writes up to 1,000 hits per topic. It implements batch scoring separately from `BM25Searcher.search()`. Only the batch BM25 path supports stemmed queries. Use `--stem` for both indexing and ranking.

Both write results for the [evaluation package](../evaluation/README.md). See the [scripts guide](../scripts/README.md) for runnable examples.
