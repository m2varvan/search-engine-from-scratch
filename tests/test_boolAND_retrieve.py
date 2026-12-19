from searchengine.boolAND_query_engine import boolAND_retrieve

def test_single_term_match_query(indexed_boolean_collection, tmp_path):
    query_path = tmp_path / "queries.txt"
    results_path = tmp_path / "results.txt"

    query_path.write_text(
        "401\n"
        "a\n",
        encoding="utf-8",
    )

    boolAND_retrieve(indexed_boolean_collection, query_path, results_path)

    lines = results_path.read_text(encoding='utf-8').splitlines()
    assert len(lines) == 3

    document_results = set()
    topic_results = set()
    rank_results = set()
    score_results = set()

    for i in range(len(lines)):

        result = lines[i].split()
        document_result = result[2]
        topic_result = int(result[0])
        rank_result = int(result[3])
        score_result = int(result[4])

        document_results.add(document_result)
        topic_results.add(topic_result)
        rank_results.add(rank_result)
        score_results.add(score_result)
    
    assert document_results == {"LA010123-0001", "LA021523-0042", "LA072405-0239"}
    assert topic_results == {401}
    assert rank_results == {1, 2, 3}
    assert score_results == {2, 1, 0}

def test_two_term_intersection(indexed_boolean_collection, tmp_path):
    query_path = tmp_path / "queries.txt"
    results_path = tmp_path / "results.txt"

    query_path.write_text(
        "402\n"
        "a b\n",
        encoding="utf-8",
    )

    boolAND_retrieve(indexed_boolean_collection, query_path, results_path)

    lines = results_path.read_text(encoding='utf-8').splitlines()
    assert len(lines) == 2

    document_results = set()
    topic_results = set()
    rank_results = set()
    score_results = set()

    for i in range(len(lines)):
        result = lines[i].split()
        document_result = result[2]
        topic_result = int(result[0])
        rank_result = int(result[3])
        score_result = int(result[4])

        document_results.add(document_result)
        topic_results.add(topic_result)
        rank_results.add(rank_result)
        score_results.add(score_result)
    
    assert document_results == {"LA010123-0001", "LA021523-0042"}
    assert topic_results == {402}
    assert rank_results == {1, 2}
    assert score_results == {1, 0}

def test_three_term_intersection(indexed_boolean_collection, tmp_path):
    query_path = tmp_path / "queries.txt"
    results_path = tmp_path / "results.txt"

    query_path.write_text(
        "403\n"
        "a b c\n",
        encoding="utf-8",
    )

    boolAND_retrieve(indexed_boolean_collection, query_path, results_path)

    lines = results_path.read_text(encoding='utf-8').splitlines()
    assert len(lines) == 1

    document_results = set()
    topic_results = set()
    rank_results = set()
    score_results = set()

    for i in range(len(lines)):
        result = lines[i].split()
        document_result = result[2]
        topic_result = int(result[0])
        rank_result = int(result[3])
        score_result = int(result[4])

        document_results.add(document_result)
        topic_results.add(topic_result)
        rank_results.add(rank_result)
        score_results.add(score_result)
    
    assert document_results == {"LA010123-0001"}
    assert topic_results == {403}
    assert rank_results == {1}
    assert score_results == {0}

def test_no_match_query(indexed_boolean_collection, tmp_path):
    query_path = tmp_path / "queries.txt"
    results_path = tmp_path / "results.txt"

    query_path.write_text(
        "404\n"
        "a e\n",
        encoding="utf-8",
    )

    boolAND_retrieve(indexed_boolean_collection, query_path, results_path)

    lines = results_path.read_text(encoding='utf-8').splitlines()
    assert len(lines) == 0

    document_results = set()
    topic_results = set()

    for i in range(len(lines)):
        result = lines[i].split()
        document_result = result[2]
        topic_result = int(result[0])
        document_results.add(document_result)
        topic_results.add(topic_result)
    
    assert document_results == set()
    assert topic_results == set()

def test_no_term_query(indexed_boolean_collection, tmp_path):
    query_path = tmp_path / "queries.txt"
    results_path = tmp_path / "results.txt"

    query_path.write_text(
        "405\n"
        "z\n",
        encoding="utf-8",
    )

    boolAND_retrieve(indexed_boolean_collection, query_path, results_path)

    lines = results_path.read_text(encoding='utf-8').splitlines()
    assert len(lines) == 0

    document_results = set()
    topic_results = set()

    for i in range(len(lines)):
        result = lines[i].split()
        document_result = result[2]
        topic_result = int(result[0])
        document_results.add(document_result)
        topic_results.add(topic_result)
    
    assert document_results == set()
    assert topic_results == set()