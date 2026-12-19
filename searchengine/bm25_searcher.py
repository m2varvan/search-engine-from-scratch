"""
This file is different from bm25_rank_builder.py, that file is designed for batch evaluation: it reads queries from a file and writes TREC formatted results
This file serves Search.py needs and is designed for users
"""
from pathlib import Path
import array
import os
import math
import gzip
import pysbd
from searchengine.index_builder import tokenize, extract_text
from searchengine.index_decoder import docno_extracter

class BM25Searcher:
    def __init__(self, index_path):

        # Create path to index directory
        self.index_path = Path(index_path)

        # Variables to access the different files int the index directory
        lexicon_dir = self.index_path / "lexicon.txt"
        inv_index_offsets_path = self.index_path / "index-offsets.bin"
        doc_lengths_path = self.index_path / "doc-lengths.txt"
        docno_path = self.index_path / "docnos.txt"

        # Create dictionary to store the tokens as token -> id, this way itseasier to access in later steps
        self.lexicon_dict = {}

        # Create the offsets array
        self.offsets = array.array("I")

        # List of displayed docnos, this is used in the get_doc function in case the user wants to view a specific ranked document
        self.ranked_docnos = []

        # B25 formula willl require the average document lengths so we're calculating it here before we loop through each query
        with open(doc_lengths_path, "rt", encoding="utf-8") as doc_length_file:
            try:
                self.doc_lengths = [int(line) for line in doc_length_file if line.strip()]
            except ValueError as e:
                raise ValueError("Invalid non-integer value found in doc_length_file") from e
            
            if not self.doc_lengths:
                raise ValueError("Index contains no documents")
            
            self.num_docs = len(self.doc_lengths)
            sum_lengths = 0
            for i in range(len(self.doc_lengths)):
                    sum_lengths += self.doc_lengths[i]
            self.avdl = sum_lengths / self.num_docs

        # Read in the docnos and add it to a list for the TREC results formatting
        with open(docno_path, "rt", encoding="utf-8") as docno_file:
            self.docnos = docno_file.read().splitlines()
            
        # Create the lexicon dictionary
        with open(lexicon_dir, "rt") as lexicon_file:
            for token_id, token in enumerate(lexicon_file):
                token = token.strip()
                self.lexicon_dict[token] = token_id

        # Read in the offsets for the inverted index
        with open(inv_index_offsets_path, "rb") as offsets_file:
            num_offsets = os.path.getsize(inv_index_offsets_path) // self.offsets.itemsize
            self.offsets.fromfile(offsets_file, num_offsets)

    def search(self, query):
        # Reset the docnos list 
        self.ranked_docnos = []

        inv_index_path = self.index_path / "index.bin"
        with open(inv_index_path, "rb") as inv_index_file:
            token_list = tokenize(query, [])
            unique_token_list = set(token_list)
            bm25_scores = {}
            k1 = 1.2
            b = 0.75
            for token in unique_token_list:
                if token in self.lexicon_dict:
                    token_id = self.lexicon_dict[token]
                else:
                    continue
                start = self.offsets[token_id]
                end = self.offsets[token_id + 1]
                inv_index_file.seek(start)
                gzipped_posting = inv_index_file.read(end-start)
                
                # The whole wasn't compressed only each posting
                posting_bytes = gzip.decompress(gzipped_posting)
                
                # Decode the bytes
                posting = array.array("I")
                # frombytes groups the raw bytes into chunks of the array type size and converts them into numbers
                posting.frombytes(posting_bytes)

                # Calculate outside of posting look since its the same for every document in a tokens postings list
                ni = len(posting) // 2 # num of doc containing i
                n = self.num_docs # total num docs in collection
                idf = math.log(1+((n-ni+0.5) / (ni+0.5)))

                for j in range(0, len(posting), 2):
                    doc_id = posting[j]
                    docno = self.docnos[doc_id]
                    dl = self.doc_lengths[doc_id] # document length
                    fi = posting[j+1] # freq of i in doc d
                    k = k1 * ((1-b) + ((b * dl) / self.avdl))
                    calculation = ((fi / (k+fi)) * idf)
                    if docno in bm25_scores:
                        bm25_scores[docno] += calculation
                    else:
                        bm25_scores[docno] = calculation
            
            # scores.items() breaks the dictionary into (key, value) tuples like ('Docno', 88).
            # key=lambda item: item[1] tells sorted() to look at index 1 of each tuple (the value) instead of index 0 (the key).
            sorted_bm25_scores = dict(sorted(bm25_scores.items(), key=lambda item: item[1], reverse=True))
            rank = 1
            output_ranking = []
            for docno, score in list(sorted_bm25_scores.items())[:10]:
                doc = docno_extracter(self.index_path, docno)
                metadata, raw_doc = self.split_doc(doc)
                headline = metadata["headline"]
                date = metadata["date"]
                cleaned_doc = extract_text(raw_doc, include_headline=False)
                doc_summary = self.create_query_biased_summary(cleaned_doc, query)
                
                # In case the document only has a headline
                if not doc_summary:
                    doc_summary = headline
                    
                # In case the document doesn't have a headline or its too long
                if not headline:
                    headline = doc_summary[:50].strip() + "..."
                elif len(headline) > 50:
                    headline = headline[:50].strip() + "..."

                output_text = f"{rank}. {headline} ({date})\n{doc_summary} ({docno})"
                output_ranking.append(output_text)
                self.ranked_docnos.append(docno)
                rank += 1
            
        return output_ranking

    @staticmethod
    def split_doc(stored_doc):
        metadata_text, raw_doc = stored_doc.split("raw document:\n", 1)

        metatdata = {}
        for line in metadata_text.splitlines():
            if ": " not in line:
                continue

            key, value = line.split(": ", 1)
            metatdata[key] = value

        return metatdata, raw_doc

    def create_query_biased_summary(self, cleaned_doc, query):
        ranked_sentences = {}

        seg = pysbd.Segmenter(language="en", clean=False)
        sentences = seg.segment(cleaned_doc)
        query_tokens = set(tokenize(query, []))
        sentence_position = 0
        for sentence in sentences:
            list_of_tokens = tokenize(sentence, [])
            sentence_score = self.score_sentence(list_of_tokens, query_tokens, sentence_position, len(sentences))
            ranked_sentences[sentence_position] = sentence_score
            sentence_position += 1
        
        # Pick the two highest-scoring sentences.
        top_positions = sorted(
            ranked_sentences,
            key=ranked_sentences.get,
            reverse=True
        )[:2]

        # Display those sentences in the order they appeared in the document.
        top_positions.sort()

        return " ".join(sentences[position].strip() for position in top_positions)

    @staticmethod
    def score_sentence(list_of_tokens, query_tokens, position, sentence_count, is_heading=False):
        # H represents whether or not the sentence is a heading
        h = int(is_heading)

        #L represents the position of the sentence, a earlier sentence will receive a higher position score (score ranges from 1 down to 0)
        l = 1 - position / max(sentence_count-1, 1)

        # C represents the total matching query term occurences
        c = 0
        for token in list_of_tokens:
            if token in query_tokens:
                c+=1

        # D represents the number of distinct matching query term occurences in the sentence
        matching_query_terms = set()
        for token in list_of_tokens:
            if token in query_tokens:
                matching_query_terms.add(token)
        d = len(matching_query_terms)

        # K represents the longest consecutive run of tokens that are query terms
        k = 0
        current_run = 0
        for token in list_of_tokens:
            if token in query_tokens:
                current_run += 1
                k = max(k, current_run)
            else:
                current_run = 0

        # Weights assigned to each feature
        wh = 1
        wl = 1
        wc = 1
        wd = 1
        wk = 1

        # Final combined sentence score
        v = (wh * h) + (wl * l) + (wc * c) + (wd * d) + (wk * k)

        return v

    def get_doc(self, rank):
        rank = int(rank)
        docno = self.ranked_docnos[rank - 1]
        doc = docno_extracter(self.index_path, docno)
        return doc
        

