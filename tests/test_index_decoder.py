import pytest
from searchengine.index_decoder import docno_extracter, id_extracter

def test_lookup_by_first_id(indexed_collection):
    document = id_extracter(indexed_collection, "0")
    assert "LA010189-0001" in document

def test_lookup_by_last_id(indexed_collection):
    document = id_extracter(indexed_collection, "8")
    assert 'LA050189-7001' in document

def test_lookup_by_docno(indexed_collection):
    document = docno_extracter(indexed_collection, "LA022590-3001")
    assert "LA022590-3001" in document

def test_invalid_id(indexed_collection):
    with pytest.raises(LookupError):
        id_extracter(indexed_collection, "999999")

def test_invalid_docno(indexed_collection):
    with pytest.raises(LookupError):
        docno_extracter(indexed_collection, "does-not-exist")

def test_date_extraction(indexed_collection):
    document = id_extracter(indexed_collection, "3")
    assert "date: March 22, 1990" in document

def test_multiline_tagged_headline(indexed_collection):
    document = id_extracter(indexed_collection, "0")
    assert "headline: Doc 1 has a multiline headline with tags." in document

def test_missing_headline(indexed_collection):
    document = id_extracter(indexed_collection, "2")
    assert "headline: " in document

def test_multiline_text(indexed_collection):
    document = id_extracter(indexed_collection, "3")
    assert "First line." in document
    assert "Fourth line." in document

def test_empty_text(indexed_collection):
    document = id_extracter(indexed_collection, "4")
    assert "<TEXT>\n</TEXT>" in document

def test_empty_text_with_space(indexed_collection):
    document = id_extracter(indexed_collection, "5")
    assert "<TEXT>\n\n\n</TEXT>" in document

def test_mutliple_space_and_punctuation_text(indexed_collection):
    document = id_extracter(indexed_collection, "6")
    assert "headline: Doc 7 has more punctuation and excessive spacing!!! !! !" in document
    assert "First line.      !" in document
    assert "Fourth line.     !!!!" in document

def test_metadata_output(indexed_collection):
    document = id_extracter(indexed_collection, "7")
    assert "docno: LA041290-6001\ninternal id: 7\ndate: April 12, 1990\nheadline: Doc 8 no text tag\nraw document:\n" in document

def test_full_output(indexed_collection):
    document = id_extracter(indexed_collection, "8")
    assert "<DOC>" in document
    assert "</DOC>" in document
    assert "A b c d. A a b." in document


