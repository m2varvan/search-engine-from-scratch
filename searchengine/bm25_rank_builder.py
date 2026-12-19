from pathlib import Path
from searchengine.index_builder import tokenize
import os
import array
import gzip
import math
from searchengine.boolAND_query_engine import build_queries_file
from nltk.stem import PorterStemmer

def bm25_ranking(index_path, queries_path, results_path, stem=False):
    
    if stem == True:
        stemmer = PorterStemmer()
        stemmer.mode = PorterStemmer.ORIGINAL_ALGORITHM
        run_tag = "m2varvanSTEM"
    else:
        run_tag = "m2varvanBASE"

    # Create path to index directory
    index_path = Path(index_path)

    # Variables to access the different files int the index directory
    lexicon_dir = index_path / "lexicon.txt"
    inv_index_path = index_path / "index.bin"
    inv_index_offsets_path = index_path / "index-offsets.bin"
    doc_lengths_path = index_path / "doc-lengths.txt"
    docno_path = index_path / "docnos.txt"

    # Create dictionary to store the tokens as token -> id, this way itseasier to access in later steps
    lexicon_dict = {}

    # Create the offsets array
    offsets = array.array("I")

    # B25 formula willl require the average document lengths so we're calculating it here before we loop through each query
    with open(doc_lengths_path, "rt", encoding="utf-8") as doc_length_file:
        try:
            doc_lengths = [int(line) for line in doc_length_file if line.strip()]
        except ValueError as e:
            raise ValueError("Invalid non-integer value found in doc_length_file") from e

        num_docs = len(doc_lengths)
        sum_lengths = 0
        for i in range(len(doc_lengths)):
                sum_lengths += doc_lengths[i]
        avdl = sum_lengths / num_docs

    # Read in the docnos and add it to a list for the TREC results formatting
    with open(docno_path, "rt", encoding="utf-8") as docno_file:
        docnos = docno_file.read().splitlines()
        
    # Create the lexicon dictionary
    with open(lexicon_dir, "rt") as lexicon_file:
        for token_id, token in enumerate(lexicon_file):
            token = token.strip()
            lexicon_dict[token] = token_id

    # Read in the offsets for the inverted index
    with open(inv_index_offsets_path, "rb") as offsets_file:
        num_offsets = os.path.getsize(inv_index_offsets_path) // offsets.itemsize
        offsets.fromfile(offsets_file, num_offsets)

    # Get it into a list so you can skip every other line that contains the topic number
    with open(queries_path, "rt", encoding="utf-8") as queries_file:
        queries = queries_file.read().splitlines()

    with open(results_path, "wt", encoding="utf-8") as output_file:
        with open(inv_index_path, "rb") as inv_index_file:
            for query_index in range(0, len(queries), 2):
                topic_number = queries[query_index]
                query = queries[query_index + 1]

                token_list = tokenize(query, [])
                if stem == True:
                    # Stem each token
                    stemmed_tokens = [stemmer.stem(token) for token in token_list]
                    token_list = stemmed_tokens

                unique_token_list = set()
                for token in token_list:
                    if token in unique_token_list:
                        continue
                    unique_token_list.add(token)

                bm25_scores = {}
                k1 = 1.2
                b = 0.75

                for token in unique_token_list:
                    if token in lexicon_dict:
                        token_id = lexicon_dict[token]
                    else:
                        continue
                    start = offsets[token_id]
                    end = offsets[token_id + 1]
                    inv_index_file.seek(start)
                    gzipped_posting = inv_index_file.read(end-start)
                    # The whole wasn't compressed only each posting
                    posting_bytes = gzip.decompress(gzipped_posting)
                    
                    # Decode the bytes
                    posting = array.array("I")
                    # frombytes groups the raw bytes into chunks of the array type size and converts them into numbers
                    posting.frombytes(posting_bytes)

                    # Calculate outside of posting look sinceits the same for every document in a tokens postings list
                    ni = len(posting) // 2 # num of doc containing i
                    n = num_docs # total num docs in collection
                    idf = math.log(1+((n-ni+0.5) / (ni+0.5)))

                    for j in range(0, len(posting), 2):
                        doc_id = posting[j]
                        docno = docnos[doc_id]
                        dl = doc_lengths[doc_id] # document length
                        fi = posting[j+1] # freq of i in doc d
                        k = k1 * ((1-b) + ((b * dl) / avdl))
                        calculation = ((fi / (k+fi)) * idf)
                        if docno in bm25_scores:
                            bm25_scores[docno] += calculation
                        else:
                            bm25_scores[docno] = calculation
                
                # scores.items() breaks the dictionary into (key, value) tuples like ('Docno', 88).
                # key=lambda item: item[1] tells sorted() to look at index 1 of each tuple (the value) instead of index 0 (the key).
                sorted_bm25_scores = dict(sorted(bm25_scores.items(), key=lambda item: item[1], reverse=True))
                rank = 1
                for docno, score in sorted_bm25_scores.items():
                    output = f"{topic_number} Q0 {docno} {rank} {score} {run_tag}\n"
                    output_file.write(output)
                    rank += 1
                    if rank == 1001:
                        break
