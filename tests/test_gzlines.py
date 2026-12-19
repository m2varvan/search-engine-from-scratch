"""Unit tests for searchengine.gzlines.

This file shows the pattern for testing your internals: call a function from
the package directly, with a small hand-made input, and assert on the result.
No command line, no printing, no full LA Times collection.

How pytest runs this file:

- It collects every function whose name starts with test_ and runs each one.
  A test passes if it returns without an assert failing or an exception.

- Test functions can take arguments. When pytest sees an argument name, it
  looks for a fixture with that name, calls the fixture, and passes in the
  result. Nothing in this file calls a fixture directly; pytest does it.

- tmp_path is a fixture built into pytest. It is a pathlib.Path to a fresh,
  empty temporary directory, created for that one test and cleaned up later.
  Use it whenever a test needs to write files, such as a document store.

- mini_collection_gz is our own fixture, defined in conftest.py. It uses
  tmp_path to make a gzip'd copy of tests/fixtures/mini_collection.txt and
  returns the path to it.
"""

import gzip

import pytest

from searchengine.gzlines import count_lines


def test_count_lines_on_mini_collection(mini_collection_gz):
    # pytest passes in the path returned by the mini_collection_gz fixture.
    # tests/fixtures/mini_collection.txt has exactly 75 lines.
    assert count_lines(mini_collection_gz) == 75


def test_count_lines_on_empty_file(tmp_path):
    # tmp_path is an empty temporary directory that pytest created for this
    # test. We build the input file we need inside it.
    empty = tmp_path / "empty.gz"
    with gzip.open(empty, "wt") as f:
        pass
    assert count_lines(empty) == 0


def test_missing_file_raises(tmp_path):
    # pytest.raises checks that the code inside the block raises the given
    # exception. The test fails if it does not.
    with pytest.raises(FileNotFoundError):
        count_lines(tmp_path / "does-not-exist.gz")


def test_not_gzipped_raises(tmp_path):
    plain = tmp_path / "plain.txt"
    plain.write_text("this is not gzip'd\n")
    with pytest.raises(gzip.BadGzipFile):
        count_lines(plain)
