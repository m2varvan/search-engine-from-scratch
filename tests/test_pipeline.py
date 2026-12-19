import gzip
from pathlib import Path

import pytest

from searchengine.evaluation import evaluate
from searchengine.index_builder import build
from searchengine.retrieval import Index, batch

EXAMPLES = Path(__file__).parents[1] / "examples"


def test_end_to_end(tmp_path):
    source = tmp_path / "news.gz"
    source.write_bytes(gzip.compress((EXAMPLES / "news.txt").read_bytes()))
    root = tmp_path / "store"
    build(source, root)
    index = Index(root)
    assert index.document("R1") == index.document(0)
    assert "River ferry returns" in index.preview("R1", "electric ferry")
    assert "date: May 4" in index.describe(0)
    with pytest.raises(LookupError):
        index.document(-1)
    with pytest.raises(LookupError):
        index.document("unknown")
    run = tmp_path / "test.run"
    batch(root, EXAMPLES / "queries.txt", run)
    assert list(evaluate(EXAMPLES / "qrels.txt", run)) == [
        ("1", 1, 0.1, 1, 1), ("2", 1, 0.2, 1, 1)
    ]


def test_missing_and_delayed_hits(tmp_path):
    run = tmp_path / "test.run"
    run.write_text("1 Q0 R3 1 2 test\n1 Q0 R1 2 1 test\n")
    first, second = evaluate(EXAMPLES / "qrels.txt", run)
    assert first[1:] == pytest.approx((0.5, 0.1, 0.63092975, 0.63092975))
    assert second[1:] == (0, 0, 0, 0)
