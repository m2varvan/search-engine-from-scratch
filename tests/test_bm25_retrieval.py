from searchengine.bm25_rank_builder import bm25_ranking
import pytest

def test_single_keyword(indexed_bm25_collection, tmp_path):

    query_path = tmp_path / "queries.txt"
    results_path = tmp_path / "results.txt"

    query_path.write_text(
            "401\n"
            "accident\n"
        )

    bm25_ranking(indexed_bm25_collection, query_path, results_path)

    rows = [line.split() for line in results_path.read_text(encoding='utf-8').splitlines()]
    assert [row[2] for row in rows] == [
        "LA021523-0042",
        "LA010123-0001",
        "LA031884-0107"
    ]
    assert [int(row[3]) for row in rows] == [1, 2, 3]
    assert [float(row[4]) for row in rows] == pytest.approx([0.36025473056683455, 0.2705387841515418, 0.20077233551647372])

def test_two_query_terms(indexed_bm25_collection, tmp_path):
    # one query term is more prominant than the other
    query_path = tmp_path / "queries.txt"
    results_path = tmp_path / "results.txt"

    query_path.write_text(
            "402\n"
            "accident accident solar\n"
        )

    bm25_ranking(indexed_bm25_collection, query_path, results_path)

    rows = [line.split() for line in results_path.read_text(encoding='utf-8').splitlines()]
    assert [row[2] for row in rows] == [
        "LA122999-9999",
        "LA021523-0042",
        "LA010123-0001",
        "LA031884-0107"
    ]
    assert [int(row[3]) for row in rows] == [1, 2, 3, 4]
    assert [float(row[4]) for row in rows] == pytest.approx([0.6958234245003312, 0.36025473056683455, 0.2705387841515418, 0.20077233551647372])

def test_stemmed_index_and_query(stemmed_indexed_bm25_collection, tmp_path):
    # one query term is more prominant than the other
    query_path = tmp_path / "queries.txt"
    results_path = tmp_path / "results.txt"

    query_path.write_text(
            "403\n"
            "accident accidents\n"
        )

    bm25_ranking(stemmed_indexed_bm25_collection, query_path, results_path, stem=True)

    rows = [line.split() for line in results_path.read_text(encoding='utf-8').splitlines()]
    assert [row[2] for row in rows] == [
        "LA021523-0042",
        "LA010123-0001",
        "LA072405-0239",
        "LA031884-0107"
    ]
    assert [int(row[3]) for row in rows] == [1, 2, 3, 4]
    assert [float(row[4]) for row in rows] == pytest.approx([0.19228107670298974, 0.14439640702212939, 0.1230219388774063, 0.10715951122845706])