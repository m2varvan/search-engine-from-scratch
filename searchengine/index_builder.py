"""Build a random-access document store and a compressed inverted index."""
import array
import gzip
import re
from pathlib import Path
from nltk.stem import PorterStemmer

STEMMER = PorterStemmer(mode=PorterStemmer.ORIGINAL_ALGORITHM)


def records(source):
    lines = None
    for line in source:
        if line.strip() == "<DOC>":
            if lines is not None:
                raise ValueError("Nested document")
            lines = []
        if lines is not None:
            lines.append(line)
            if line.strip() == "</DOC>":
                yield "".join(lines)
                lines = None
    if lines is not None:
        raise ValueError("Unclosed document")


def field(raw, name):
    match = re.search(fr"<{name}>(.*?)</{name}>", raw, re.S | re.I)
    return " ".join(re.sub(r"<[^>]+>", " ", match[1]).split()) if match else ""


def terms(text, stem):
    tokens = tokenize(text, [])
    return [STEMMER.stem(t) for t in tokens] if stem else tokens


def build(source, directory, stem=False):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=False)
    lexicon, postings, lengths, seen = {}, [], [], set()
    offsets = array.array("Q", [0])
    opener = gzip.open if str(source).endswith(".gz") else open
    with (opener(source, "rt", encoding="utf8") as stream,
          (directory / "docs.bin").open("wb") as docs,
          (directory / "docnos.txt").open("w", encoding="utf8") as names):
        for i, raw in enumerate(records(stream)):
            name = field(raw, "DOCNO")
            if not name or name in seen or len(name.split()) != 1:
                raise ValueError(f"Missing, invalid or duplicate document ID at record {i}")
            seen.add(name)
            print(name, file=names)
            docs.write(gzip.compress(raw.encode(), mtime=0))
            offsets.append(docs.tell())
            tokens = terms(extract_text(raw), stem)
            lengths.append(len(tokens))
            ids = convert_tokens_to_ids(tokens, lexicon, postings)
            add_to_postings(count_words(ids), i, postings)
    if not lengths:
        raise ValueError("No documents found")
    (directory / "offsets.bin").write_bytes(offsets.tobytes())
    save_inv_index(directory, lexicon, postings, lengths)
    (directory / "mode").write_text("porter" if stem else "plain")


def extract_text(doc, include_headline = True):
    """Extract and clean TEXT, HEADLINE, and GRAPHIC sections."""
    if include_headline:
        tags = "TEXT|HEADLINE|GRAPHIC"
    else:
        tags = "TEXT|GRAPHIC"
    pattern = rf"<({tags})\b[^>]*>(.*?)</\1\s*>"

    sections = []

    for match in re.finditer(pattern, doc, flags=re.DOTALL | re.IGNORECASE):

        section_text = match.group(2)

        section_text = re.sub(r"<[^>]+>", " ", section_text)

        section_text = section_text.replace("&amp;", "&")

        sections.append(section_text)

    return " ".join(" ".join(sections).split())

def tokenize(text, tokens):
    """Simple Tokenization Schema - Convert all letters to lowercase and break strings up on non-alphanumeric"""

    text = text.lower()

    start = 0
    i = 0
    for curr_char in text:
        if not curr_char.isdigit() and not curr_char.isalpha():
            if start != i:
                token = text[start:i]
                tokens.append(token)
            start = i + 1
        i += 1

    if start != i:
        tokens.append(text[start:i])

    return tokens

def convert_tokens_to_ids(new_tokens, lexicon_dict, inv_index):

    token_ids = []

    for token in new_tokens:
        if token in lexicon_dict:
            token_ids.append(lexicon_dict[token])

        else:
            lexicon_dict[token] = len(lexicon_dict)
            token_ids.append(lexicon_dict[token])
            inv_index.append(array.array("I"))

    return token_ids


def count_words(token_ids):

    word_counts = {}

    for id in token_ids:
        if id in word_counts:
            word_counts[id] += 1
        else:
            word_counts[id] = 1

    return word_counts

def add_to_postings(word_counts, doc_id, inv_index):
    for token_id in word_counts:
        postings = inv_index[token_id]

        postings.append(doc_id)
        postings.append(word_counts[token_id])

        inv_index[token_id] = postings

    return inv_index

def save_inv_index(index_path, lexicon_dict, inv_index, document_length):
    index_dir = Path(index_path)

    lexicon_path = index_dir / "lexicon.txt"
    doc_length_path = index_dir / "doc-lengths.txt"
    inv_index_path = index_dir / "index.bin"
    inv_index_offsets_path = index_dir / "index-offsets.bin"

    offsets = array.array("Q")
    offset = 0

    with open(lexicon_path, "wt", encoding="utf-8") as lexicon_file:
        for token in lexicon_dict.keys():
            lexicon_file.write(f"{token}\n")

    with open(doc_length_path, "wt", encoding="utf-8") as doc_length_file:
        for length in document_length:
            doc_length_file.write(f"{length}\n")

    with open(inv_index_path, "wb") as index_file:
        with open(inv_index_offsets_path, "wb") as offsets_file:
            for posting in inv_index:
                compressed_posting = gzip.compress(posting.tobytes())
                index_file.write(compressed_posting)
                offsets.append(offset)
                offset += len(compressed_posting)

            offsets.append(offset)
            offsets.tofile(offsets_file)

    return None
