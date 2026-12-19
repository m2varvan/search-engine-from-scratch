from pathlib import Path
import pytest
from searchengine.index_builder import build

FIXTURES = Path(__file__).parent / "fixtures"


def make_index(tmp_path, kind="bm25", stem=False):
    directory = tmp_path / "index"
    build(FIXTURES / f"{kind}_collection.txt", directory, stem)
    return directory


@pytest.fixture
def indexed_boolean_collection(tmp_path):
    return make_index(tmp_path, "boolean")


@pytest.fixture
def indexed_bm25_collection(tmp_path):
    return make_index(tmp_path)


@pytest.fixture
def stemmed_indexed_bm25_collection(tmp_path):
    return make_index(tmp_path, stem=True)
