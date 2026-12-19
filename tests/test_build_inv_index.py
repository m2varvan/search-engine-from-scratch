"""Since build_inv_index() has many core features such as extracting the text to index, tokenization, the lexicon, the postings list and thier counts, 
the document lengths and saving the index and reading it back. This file aims to test all those core features within that function."""

from searchengine.index_builder import extract_text, tokenize, convert_tokens_to_ids, count_words, add_to_postings, build_inv_index
import array

"""Tests for extract_text()"""

def test_extract_headline_graphic_text_sections():
    document = """
    <HEADLINE>
    Important &amp; news
    </HEADLINE>
    <TEXT>
    First, Second, Third.
    </TEXT>
    <GRAPHIC> Some graphic </GRAPHIC>
    """

    result = extract_text(document)

    assert result == "Important & news First, Second, Third. Some graphic"

def test_extract_text_ignores_other_sections():
    document = """
    <DOCNO>LA010189-0001</DOCNO>
    <DATE>January 1, 1989</DATE>
    <TEXT>Indexed text</TEXT>
    """

    assert extract_text(document) == "Indexed text"

def test_remove_tags_inside_section():
    document = """
    <HEADLINE>
    <P>
    AT&amp;T's Q3 PROFIT
    </P>
    </HEADLINE>
    """
    result = extract_text(document)

    assert result == "AT&T's Q3 PROFIT"


"""Tests for tokenize()"""

def test_tokenize():
    
    document = """
    <HEADLINE>
    <P>
    AT&amp;T's Q3 PROFIT
    </P>
    </HEADLINE>
    """
    
    text = extract_text(document)
    list_of_tokens = tokenize(text, [])
    
    assert list_of_tokens == ["at", "t", "s", "q3", "profit"]

def test_tokenize_keeps_digits_inside_tokens():
    text = "version 2.0 model123"

    tokens = tokenize(text, [])

    assert tokens == ["version", "2", "0", "model123"]


"""Tests for convert_token_to_ids()"""

def test_convert_tokens_to_ids_builds_lexicon():
    lexicon = {}
    inverted_index = []

    token_ids = convert_tokens_to_ids(["apple", "banana", "apple"], lexicon, inverted_index)

    assert token_ids == [0, 1, 0]
    assert lexicon == {
        "apple": 0,
        "banana": 1,
    }
    assert len(inverted_index) == 2


"""Tests for count_words()"""

def test_count_words():
    token_ids = [0, 1, 0, 2, 1, 0]

    counts = count_words(token_ids)

    assert counts == {
        0: 3,
        1: 2,
        2: 1,
    }

def test_add_to_postings():
    inverted_index = [
        array.array("I"),
        array.array("I"),
    ]

    word_counts = {
        0: 3,
        1: 1,
    }

    result = add_to_postings(
        word_counts,
        doc_id=7,
        inv_index=inverted_index,
    )

    assert result is inverted_index
    assert inverted_index[0].tolist() == [7, 3]
    assert inverted_index[1].tolist() == [7, 1]

def test_add_to_postings_for_multiple_documents():
    inverted_index = [
        array.array("I"),
    ]

    add_to_postings({0: 2}, 0, inverted_index)
    add_to_postings({0: 5}, 1, inverted_index)

    assert inverted_index[0].tolist() == [0, 2, 1, 5]

def test_save_index(indexed_collection):

    lexicon_path = indexed_collection / "lexicon.txt"
    index_path = indexed_collection / "index.bin"
    offsets_path = indexed_collection / "index-offsets.bin"
    doc_lengths_path = indexed_collection / "doc-lengths.txt"

    assert lexicon_path.exists()
    assert index_path.exists()
    assert offsets_path.exists()
    assert doc_lengths_path.exists()
