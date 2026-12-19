"""Shared pytest fixtures.

The name conftest.py is special: pytest finds and loads this file on its
own before running the tests in this directory. Anything defined here is
available to every test file without an import. Do not rename this file.
Put fixtures here that more than one test file needs.
"""

import gzip
import shutil
from pathlib import Path
from searchengine.index_builder import data_extraction, build_inv_index
from searchengine.boolAND_query_engine import build_queries_file

import pytest

# The directory holding hand-made test data, found relative to this file so
# tests work no matter which directory pytest is run from.
FIXTURES_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture
def mini_collection_gz(tmp_path):
    """Path to a gzip'd copy of tests/fixtures/mini_collection.txt.

    The plain text file is committed to the repository so you can read and
    edit it by hand. This fixture gzips it into pytest's temporary directory
    (tmp_path), which is created fresh for each test and deleted afterwards.
    That way your tests exercise the real gzip code path and never leave
    files behind.
    """
    src = FIXTURES_DIR / "mini_collection.txt"
    dst = tmp_path / "mini_collection.gz"
    with open(src, "rb") as f_in, gzip.open(dst, "wb") as f_out:
        shutil.copyfileobj(f_in, f_out)
    return dst

@pytest.fixture
def indexed_collection(tmp_path, mini_collection_gz):
    index_path = tmp_path / "index"
    index_path.mkdir()

    data_extraction(mini_collection_gz, index_path)
    build_inv_index(index_path)
    return index_path

@pytest.fixture
def boolean_collection_gz(tmp_path):
    """Path to a gzip'd copy of tests/fixtures/boolean_collection.txt.

    The plain text file is committed to the repository so you can read and
    edit it by hand. This fixture gzips it into pytest's temporary directory
    (tmp_path), which is created fresh for each test and deleted afterwards.
    That way your tests exercise the real gzip code path and never leave
    files behind.
    """
    src = FIXTURES_DIR / "boolean_collection.txt"
    dst = tmp_path / "boolean_collection.gz"
    with open(src, "rb") as f_in, gzip.open(dst, "wb") as f_out:
        shutil.copyfileobj(f_in, f_out)
    return dst

@pytest.fixture
def indexed_boolean_collection(tmp_path, boolean_collection_gz):
    index_path = tmp_path / "index"
    index_path.mkdir()

    data_extraction(boolean_collection_gz, index_path)
    build_inv_index(index_path)
    return index_path

@pytest.fixture
def queries_file(tmp_path):
    query_path = tmp_path / "queries.txt"

    query_path.write_text(
        "401\n"
        "a\n"
        "402\n"
        "a b\n"
        "403\n"
        "a b c\n"
        "404\n"
        "z"
    )

    return query_path

@pytest.fixture
def output_file(tmp_path):
    output_path = tmp_path / "boolean-results.txt"
    return output_path

@pytest.fixture
def bm25_collection_gz(tmp_path):
    """Path to a gzip'd copy of tests/fixtures/bm25_collection.txt.

    The plain text file is committed to the repository so you can read and
    edit it by hand. This fixture gzips it into pytest's temporary directory
    (tmp_path), which is created fresh for each test and deleted afterwards.
    That way your tests exercise the real gzip code path and never leave
    files behind.
    """
    src = FIXTURES_DIR / "bm25_collection.txt"
    dst = tmp_path / "bm25_collection.gz"
    with open(src, "rb") as f_in, gzip.open(dst, "wb") as f_out:
        shutil.copyfileobj(f_in, f_out)
    return dst

@pytest.fixture
def indexed_bm25_collection(tmp_path, bm25_collection_gz):
    index_path = tmp_path / "index"
    index_path.mkdir()

    data_extraction(bm25_collection_gz, index_path)
    build_inv_index(index_path)
    return index_path

@pytest.fixture
def stemmed_indexed_bm25_collection(tmp_path, bm25_collection_gz):
    index_path = tmp_path / "index"
    index_path.mkdir()

    data_extraction(bm25_collection_gz, index_path)
    build_inv_index(index_path, stem=True)
    return index_path

