def test_index_files_are_create(indexed_collection):
    assert (indexed_collection / "docs.bin").exists()
    assert (indexed_collection / "offsets.bin").exists()
    assert (indexed_collection / "docnos.txt").exists()

def test_index_contains_all_documents(indexed_collection):
    docnos = (indexed_collection / "docnos.txt").read_text().splitlines()
    assert len(docnos) == 9
    