# How retrieval evaluation works

The evaluator compares a **run** (the documents returned for each query) with **qrels** (the documents judged relevant for each query). It joins them by topic ID and document number. It can score a saved run without reopening the search index.

## File guide

| File | Responsibility |
| --- | --- |
| [parsers.py](parsers.py) | Reads the two input formats and builds the objects used by the metrics. |
| [Results.py](Results.py) | Defines one retrieved document (`Result`), groups hits by topic (`Results`), and determines ranking order. |
| [Qrels.py](Qrels.py) | Defines one relevance label (`Judgement`) and the collection of labels (`Qrels`). |
| [effectiveness_measures.py](effectiveness_measures.py) | Coordinates parsing and calculates four scores per topic. |
| [\_\_init\_\_.py](__init__.py) | Marks the directory as a Python package and describes its purpose. |

## Follow one query through the code

After [building the sample index](../README.md#1-build-the-index-with-indexenginepy), run these commands from the repository root. Choose a fresh output path if `example.run` already exists.

```sh
uv run python -m scripts.BM25 index examples/queries.txt example.run
uv run python Evaluate.py examples/qrels.txt example.run
```

[Evaluate.py](../Evaluate.py) accepts the judgments first and the run second. Its `main()` passes those paths to `calculate_statistics(results_path, qrels_path)` in the reverse order.

### 1. Read the ranking

`ResultsParser.parse()` expects six whitespace-separated fields per row.

```text
topic_id  Q0  document_number  rank  score  run_id
```

It parses the rank and score, checks for a consistent run ID and duplicate topic-document pairs, and calls `Results.add_result()` for each hit. It returns the run ID and the populated `Results` object.

The metric functions call `Results.get_result(topic_id)` and sort the hits. **The score determines evaluation order.** `Result.__lt__()` puts higher scores first and breaks ties by descending document number. The supplied rank is stored but does not control sorting.

### 2. Read the judgments

The first two lines of [qrels.txt](../examples/qrels.txt) describe topic `1`, the query `electric ferry`.

```text
1 0 LA050489-0001 1
1 0 LA050689-0003 0
```

`QrelsParser.parse()` reads the topic ID, ignores the second column, and converts the document number and integer relevance label into a `Judgement`. Here the ferry article is relevant and the bus article is not.

`Judgement.key()` identifies the topic-document pair. `Qrels.add_judgement()` rejects duplicates and maintains a set of relevant documents per topic. `get_relevance()` returns zero for an unjudged document.

Use binary labels `0` and `1`. The set of relevant documents includes any nonzero label, while the scoring functions count only positive labels as hits. `get_query_ids()` iterates over topics with at least one nonzero judgment. A topic with only zero labels is omitted. A topic with relevant documents but no retrieved hits receives zeros.

### 3. Calculate and print the metrics

`calculate_statistics()` collects the scores in a list for each topic. It calls `calculate_ap_and_p10()` once, then `ndcg_k()` twice with cutoffs of 10 and 1,000. [Evaluate.py](../Evaluate.py) prints the lists in topic order.

| Metric | Calculation | Topic 1 |
| --- | --- | --- |
| Average precision | Sum precision at each relevant hit and divide by the number of known relevant documents. | The only relevant article is first, so AP is **1.0**. |
| Precision at 10 | Count relevant documents in the first ten positions and divide by ten, even for shorter runs. | One relevant article gives **0.1**. |
| nDCG at 10 and 1,000 | Each relevant hit contributes `1 / log2(rank + 1)`. Divide the total at each cutoff by the best possible total for that topic. | The relevant article is already in the best position, so both scores are **1.0**. |

The output row for this query is `1, 1.0, 0.1, 1.0, 1.0`. Returning the bus article second leaves all four scores unchanged because the only relevant article was already first.
