"""Shared retrieval for interactive queries and TREC runs."""
import gzip
import math
from array import array
from collections import defaultdict
from pathlib import Path
from datetime import datetime
from itertools import batched
import re

import pysbd

from .index_builder import extract_text, field, terms


def block(path, offsets, i):
    with path.open("rb") as stream:
        stream.seek(offsets[i])
        return gzip.decompress(stream.read(offsets[i + 1] - offsets[i]))


class Index:
    def __init__(self, directory):
        self.root = Path(directory)
        self.stem = (self.root / "mode").read_text() == "porter"
        self.names = (self.root / "docnos.txt").read_text().splitlines()
        self.ids = {name: i for i, name in enumerate(self.names)}
        self.lengths = list(map(int, (self.root / "doc-lengths.txt").read_text().split()))
        self.average = sum(self.lengths) / len(self.names)
        words = (self.root / "lexicon.txt").read_text().splitlines()
        self.lexicon = {word: i for i, word in enumerate(words)}
        self.docs = array("Q", (self.root / "offsets.bin").read_bytes())
        self.offsets = array("Q", (self.root / "index-offsets.bin").read_bytes())

    def document(self, key):
        i = self.ids[key] if isinstance(key, str) else key
        if not 0 <= i < len(self.names):
            raise LookupError("Document out of range")
        return block(self.root / "docs.bin", self.docs, i).decode()

    def posting(self, word):
        if word not in self.lexicon:
            return array("I")
        data = block(self.root / "index.bin", self.offsets, self.lexicon[word])
        return array("I", data)

    def rank(self, query, boolean=False):
        words = dict.fromkeys(terms(query, self.stem))
        if boolean:
            lists = sorted((self.posting(w)[::2] for w in words), key=len)
            matches = lists[0] if lists else []
            for other in lists[1:]:
                matches = intersect_postings(matches, other)
            return [(self.names[i], len(matches)-r) for r, i in enumerate(matches, 1)]

        scores = defaultdict(float)
        for word in words:
            posting = self.posting(word)
            df = len(posting) // 2
            idf = math.log1p((len(self.names) - df + 0.5) / (df + 0.5))
            for i, freq in batched(posting, 2):
                k = 1.2 * (0.25 + 0.75 * self.lengths[i] / self.average)
                scores[i] += idf * freq / (k + freq)
        order = sorted(scores, key=lambda i: (-scores[i], i))
        return [(self.names[i], scores[i]) for i in order[:1000]]

    def metadata(self, name, raw):
        date = field(raw, "DATE")
        if not date and re.fullmatch(r"LA[0-9]{6}-[0-9]+", name):
            try:
                date = datetime.strptime(name[2:6] + "19" + name[6:8], "%m%d%Y").date().isoformat()
            except ValueError:
                pass
        return {"docno": name, "internal id": self.ids[name],
                "date": date, "headline": field(raw, "HEADLINE")}

    def describe(self, key):
        raw = self.document(key)
        name = self.names[key] if isinstance(key, int) else key
        header = "\n".join(f"{k}: {v}" for k, v in self.metadata(name, raw).items())
        return f"{header}\nraw document:\n{raw}"

    def preview(self, name, query):
        raw = self.document(name)
        sentences = pysbd.Segmenter(language="en", clean=False).segment(extract_text(raw, False))
        keywords = set(terms(query, self.stem))

        def score(i):
            tokens = terms(sentences[i], self.stem)
            hits = longest = streak = 0
            for token in tokens:
                streak = streak + 1 if token in keywords else 0
                longest = max(streak, longest)
                hits += token in keywords
            position = 1 - i / max(1, len(sentences)-1)
            return position + hits + len(keywords.intersection(tokens)) + longest

        best = sorted(range(len(sentences)), key=score, reverse=True)[:2]
        snippet = " ".join(sentences[i].strip() for i in sorted(best))
        metadata = self.metadata(name, raw)
        title = metadata["headline"] or snippet[:50]
        date = metadata["date"]
        return f"{title} ({name}) {date}\n{snippet}".strip()


def batch(directory, queries, output, boolean=False):
    index = Index(directory)
    lines = Path(queries).read_text().splitlines()
    if len(lines) % 2:
        raise ValueError("Expected alternating topic IDs and queries")
    tag = "and" if boolean else "bm25"
    if index.stem:
        tag += "-porter"
    with open(output, "w", encoding="utf8") as out:
        for topic, query in zip(lines[::2], lines[1::2]):
            for rank, (name, score) in enumerate(index.rank(query, boolean), 1):
                print(topic, "Q0", name, rank, score, tag, file=out)


def intersect_postings(first, second):
    result = []
    i = 0
    j = 0

    while i < len(first) and j < len(second):
        if first[i] < second[j]:
            i+=1
        elif first[i] > second[j]:
            j+=1
        else:
            result.append(first[i])
            i+=1
            j+=1
    return result
