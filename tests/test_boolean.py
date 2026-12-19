import pytest
from searchengine.retrieval import batch


@pytest.mark.parametrize("query, expected", [
    ("a", ["LA010123-0001", "LA021523-0042", "LA072405-0239"]),
    ("a b", ["LA010123-0001", "LA021523-0042"]),
    ("a b c", ["LA010123-0001"]),
    ("a e", []),
    ("a z", []),
    ("", []),
])
def test_intersection(indexed_boolean_collection, tmp_path, query, expected):
    source, output = tmp_path / "queries", tmp_path / "results"
    source.write_text(f"1\n{query}\n")
    batch(indexed_boolean_collection, source, output, boolean=True)
    assert output.read_text().splitlines() == [
        f"1 Q0 {name} {rank} {len(expected) - rank} and"
        for rank, name in enumerate(expected, 1)
    ]
