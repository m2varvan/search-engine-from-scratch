"""Binary relevance metrics for TREC runs."""
from collections import defaultdict
from math import log2
from pathlib import Path


def rows(path, width):
    for number, line in enumerate(Path(path).read_text().splitlines(), 1):
        fields = line.split()
        if not fields:
            continue
        if len(fields) != width:
            raise ValueError(f"{path} line {number} expected {width} columns")
        yield fields


def evaluate(qrels, run):
    relevant = defaultdict(set)
    rankings = defaultdict(dict)
    for topic, _, name, grade in rows(qrels, 4):
        docs = relevant[topic]
        if int(grade) > 0:
            docs.add(name)
    for topic, _, name, rank, score, _ in rows(run, 6):
        if name in rankings[topic]:
            raise ValueError(f"Duplicate document {name} for topic {topic}")
        rankings[topic][name] = (int(rank), -float(score))

    for topic, docs in sorted(relevant.items()):
        ranked = sorted(rankings[topic], key=rankings[topic].get)
        hits = [r for r, name in enumerate(ranked, 1) if name in docs]
        ap = sum(n / r for n, r in enumerate(hits, 1)) / max(1, len(docs))
        p10 = sum(r <= 10 for r in hits) / 10

        def ndcg(k):
            dcg = sum(1 / log2(r + 1) for r in hits if r <= k)
            ideal = sum(1 / log2(r + 1) for r in range(1, min(k, len(docs)) + 1))
            return dcg / ideal if ideal else 0.0

        yield topic, ap, p10, ndcg(10), ndcg(1000)
