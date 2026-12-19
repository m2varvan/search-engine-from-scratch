import re
from pathlib import Path
import gzip
import array
import os
from searchengine.index_builder import tokenize

def boolAND_retrieve(index_path, query_path, results_path):
    
    index_dir = Path(index_path)
    lexicon_path = index_dir / "lexicon.txt"
    inv_index_path = index_dir / "index.bin"
    inv_index_offsets_path = index_dir / "index-offsets.bin"
    lexicon_dict = {}
    offsets = array.array("I")

    # Read in the offsets array
    with open(inv_index_offsets_path, "rb") as offsets_file:
        num_offsets = os.path.getsize(inv_index_offsets_path) // offsets.itemsize
        offsets.fromfile(offsets_file, num_offsets)

    # Read in the docnos file so we can get a mapping of id to docno later on when we're initializing the output
    with open(os.path.join(index_path, "docnos.txt"), "rt", encoding="utf-8") as docnos_file:
            docnos = [line.strip() for line in docnos_file]

    # Read in the lexicon as dictionary
    with open(lexicon_path, "rt", encoding="utf-8") as lexicon_file:
        for token_id, token in enumerate(lexicon_file):
            token = token.strip()
            lexicon_dict[token] = token_id
    
    # Open queries file, read in the lines and add each line to a seperate index in the list using .readlines()
    with open(query_path, "rt", encoding="utf-8") as queries_file:
        queries = queries_file.readlines()

    with open(results_path, "wt", encoding="utf-8") as output_file:

        should_continue = False
        for query_index in range(0, len(queries), 2):
            topic_number = queries[query_index].strip()
            query = queries[query_index+1].strip()
            should_continue = False

            # Tokenize each query the same way the documents were tokenized
            token_list = tokenize(query, [])

            # For the current query, see if all of its tokens exist in the lexicon since its AND
            token_ids = []
            for i in range(len(token_list)):
                if token_list[i] in lexicon_dict:
                    token_ids.append(lexicon_dict[token_list[i]])
                else:
                    should_continue = True
                    break

            if should_continue:
                continue
        
            # If they exists using the token_id grab its posting list from the inverted index
            with open(inv_index_path, "rb") as inv_index_file:

                postings = []
                for id in token_ids:
                    start = offsets[id]
                    end = offsets[id + 1]
                    # .seek() does not need assigning it just moves the read position
                    inv_index_file.seek(start)
                    g_zipped_posting = inv_index_file.read(end-start)
                    posting_bytes = gzip.decompress(g_zipped_posting)

                    posting = array.array("I")
                    posting.frombytes(posting_bytes)

                    postings.append(posting)

                # Sort the postings list from smallest size posting to largest for efficiency in merge intersection algorithm step
                postings = sorted(postings, key=len)

                # Strip the counts from each posting list
                for i in range(len(postings)):
                    postings[i] = postings[i][::2]

                # Go through all token postings using the merge intersection algorithm to find all the doc id's that contain the query tokens
                merged_posting = postings[0]
                for posting in postings[1:]:
                    merged_posting = intersect_postings(merged_posting, posting)

                total_documents_matched = len(merged_posting)
                for i in range(len(merged_posting)):
                    rank = i+1
                    docno_id = merged_posting[i]
                    docno = docnos[docno_id]
                    score = total_documents_matched - rank
                    output = f"{topic_number} Q0 {docno} {rank} {score} m2varvanAND\n"
                    output_file.write(output)




def intersect_postings(first, second):
    result = []
    i = 0
    j = 0

    while i < len(first) and j < len(second):
        if first[i] < second[j]:
            i+=1
        elif first[i] > second[j]:
            j+=1
        else:
            result.append(first[i])
            i+=1
            j+=1
    return result


def build_queries_file(query_path):
    
    project_root = Path(__file__).resolve().parent.parent
    topics_path = project_root / "topics.401-450.txt"

    excluded_topics = {416, 423, 437, 444, 447}

    number_pattern = re.compile(r"<num>\s*Number:\s*(\d+)", re.IGNORECASE)
    title_pattern = re.compile(r"<title>\s*(.*)", re.IGNORECASE)

    extracted_count = 0
    current_topic = None

    with open(topics_path, "rt", encoding="utf-8") as topic_file:
        with open(query_path, "wt", encoding="utf-8") as query_file:
            for line in topic_file:
                number_match = number_pattern.match(line)
                if number_match:
                    current_topic = int(number_match.group(1))
                    continue

                title_match = title_pattern.match(line)
                if title_match and current_topic not in excluded_topics:
                    title = title_match.group(1).strip()
                    query_file.write(f"{current_topic}\n")
                    query_file.write(f"{title}\n")

                    extracted_count += 1
    if extracted_count != 45:
        raise ValueError(f"Expected 45 queries, but extracted {extracted_count}")
    
    return extracted_count