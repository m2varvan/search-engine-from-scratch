"""
This file aims to read latimes.gz and store each document with its metadata and tokenizes all relevant text so that it can be efficiently retrieved later on. 
"""
import gzip
import array
import os
from pathlib import Path
import itertools
import re
from nltk.stem import PorterStemmer

from searchengine.index_decoder import id_extracter


def data_extraction(file_path, index_path):
    """Opens latimez.gz file which contains all the documents. Goes line by line storing one document at a time with its metadata in the binary document store."""
    """Also tracking the position of each document in the offsets binary file"""
    path = Path(index_path)
    path.mkdir(parents=True, exist_ok=True)

    # Getting the month names
    month_names = ["", "January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
    # Setup an offsets array - integer only
    offsets = array.array("I")
    # Setup a list for docnos
    docnos = []


    # Read in the latimes file
    with gzip.open(file_path, "rt", encoding="utf-8") as infile:
        # Writing to the binary document store
        with open(os.path.join(index_path, "docs.bin"), "wb") as outfile:
            offset = 0
            internal_id = 0
            metadata = {
                "docno": "", 
                "internal_id": 0, 
                "date": "", 
                "headline": ""
            }

            for line in infile:

                # New doc means resetting doc_lines list
                if line.startswith("<DOC>"):
                    doc_lines = []

                if line.startswith("<DOCNO>") and line.strip().endswith("</DOCNO>"):

                    # Convert <DOCNO> LA010389-0090 </DOCNO> to LA010389-0090
                    docno = line.replace("<DOCNO>", "").replace("</DOCNO>", "").strip()
                    
                    month = docno[2:4] # 01
                    day = docno[4:6] # 03
                    year = docno[6:8] # 89

                    try:
                        full_year = 1900 + int(year)
                    except ValueError as e:
                        raise ValueError(
                            f"Invalid year in document number:{docno}, the date should be encoded in the in the DOCNO as LAMMDDYY-NNNN"
                        ) from e
                    
                    # January 3, 1989
                    date_str = f"{month_names[int(month)]} {int(day)}, {full_year}"

                    # Update metadata 
                    metadata["docno"] = docno
                    metadata["date"] = date_str

                    # Update docnos list            
                    docnos.append(docno)

                # End of doc means combining all the lines in the document, extracting the metadata, encoding and compressing it, then sending it to binary document store
                if line.strip().endswith("</DOC>"):
                    
                    # Add the last line containing the </DOC> tag
                    doc_lines.append(line)

                    # Join all the lines together
                    document = "".join(doc_lines)

                    # Extracting Headline metadata if it exists and updating internal id

                    #Internal Id
                    metadata["internal_id"] = internal_id

                    # Headline
                    start = document.find("<HEADLINE>")
                    end = document.find("</HEADLINE>")
                    
                    if start != -1 and end != -1:
                        headline = document[start + len("<HEADLINE>"):end]
                        headline = headline.replace("<P>", " ")
                        headline = headline.replace("</P>", " ")
                        headline = " ".join(headline.split())
                        metadata["headline"] = headline

                    else:
                        headline = ""
                        metadata["headline"] = headline

                    # New document with metadata
                    metadata_str = f"docno: {metadata.get('docno')}\ninternal id: {metadata.get('internal_id')}\ndate: {metadata.get('date')}\nheadline: {metadata.get('headline')}\nraw document:\n"
                    combined_document = metadata_str + document
                    
                    gzipped_d = gzip.compress(combined_document.encode())
                    outfile.write(gzipped_d)
                    
                    # Record position of encoded document for offset file
                    offsets.append(offset)
                    offset+=len(gzipped_d)

                    internal_id +=1

                    # Reset metadata once document is processed
                    metadata['date'] = ""
                    metadata["docno"] = ""
                    metadata["headline"] = ""
                
                else:
                    doc_lines.append(line)

            offsets.append(offset)

    # Writing offsets list into binary file, you do not need to compress or encode like with docs.bin. 
    # Offsets.bin contain fixed size integers which are already stored efficiently as binary values
    # Encode is only for converting text into bytes not integers          
    with open(os.path.join(index_path, "offsets.bin"), "wb") as offsets_file:
        # tofile() saves the array as a raw binary file instead of converting to text
        offsets.tofile(offsets_file)

    # Writing to docno's txt file
    with open(os.path.join(index_path, "docnos.txt"), "w", encoding="utf-8") as docno_file:
        for docno in docnos:
            docno_file.write(docno + "\n")

    return None


def extract_text(doc, include_headline = True):
    """Extract and clean TEXT, HEADLINE, and GRAPHIC sections."""
    if include_headline:
        tags = "TEXT|HEADLINE|GRAPHIC"
    else:
        tags = "TEXT|GRAPHIC"
    # Define a pattern to find the three section types and their contents.
    pattern = rf"<({tags})\b[^>]*>(.*?)</\1\s*>"

    # Initialize a list to store the cleaned text from each section.
    sections = []

    # Find every matching section, including sections spanning multiple lines.
    for match in re.finditer(pattern, doc, flags=re.DOTALL | re.IGNORECASE):

        # Extract the content inside the section tags.
        section_text = match.group(2)

        # Remove any tags within the section, replacing them with spaces.
        section_text = re.sub(r"<[^>]+>", " ", section_text)

        # Replace the HTML entity &amp; with the ampersand character.
        section_text = section_text.replace("&amp;", "&")

        # Store the cleaned section text as a string.
        sections.append(section_text)

    # Combine all extracted sections into one string, separated by spaces and removing any newline charachters. 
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

    # Above for loop appends only when it encounters a non-alphanumeric.
    # But if a text doesnt end with that then the last word in a string wont get appended
    if start != i:
        tokens.append(text[start:i])
        
    return tokens

def convert_tokens_to_ids(new_tokens, lexicon_dict, inv_index):
    
    token_ids = []
    
    for token in new_tokens:
        # If the token already exists in our dictionary mapping then it just needs to be added to the returned token_ids list
        if token in lexicon_dict:
            token_ids.append(lexicon_dict[token])

        # If the token doesn't already exists it needs to be added to the dictionary and added to the returned token_id list.
        # And an empty list needs to created for it in the inverted index
        else:
            lexicon_dict[token] = len(lexicon_dict)
            token_ids.append(lexicon_dict[token])
            inv_index.append(array.array("I"))

    return token_ids
    

def count_words(token_ids):
    
    word_counts = {}
    
    for id in token_ids:
        # If the id alreaedy exists in the dictionary just need to increment otherwise need to add
        if id in word_counts:
            word_counts[id] += 1
        else:
            word_counts[id] = 1

    return word_counts
        
def add_to_postings(word_counts, doc_id, inv_index):
    # Does not account for delta encoding?
    for token_id in word_counts:
        postings = inv_index[token_id]
        
        postings.append(doc_id)
        postings.append(word_counts[token_id])
        
        inv_index[token_id] = postings
    
    return inv_index

def build_inv_index(index_path, stem=False):
    lexicon_dict = {} # token: token_id
    inv_index = []
    internal_id = 0
    document_length = array.array("I")
    if stem == True:
        stemmer = PorterStemmer()
        stemmer.mode = PorterStemmer.ORIGINAL_ALGORITHM

    while True:
        try:
            doc = id_extracter(index_path, internal_id)
        except IndexError:
            break

        offset = 0

        # Get the entire doocument content after the metadata
        doc_text = doc.split("raw document:", 1)[1].strip()

        # Prepare the text before tokenizing
        text = extract_text(doc_text)

        # Tokenize text
        list_of_tokens = tokenize(text, [])

        if stem == True:
            # Stem each token
            stemmed_tokens = [stemmer.stem(token) for token in list_of_tokens]
            list_of_tokens = stemmed_tokens

        # Update the document length array with the number of tokens in document i
        document_length.append(len(list_of_tokens))

        # Get the token ids so the inverted index can be updated accordingly
        token_ids = convert_tokens_to_ids(list_of_tokens, lexicon_dict, inv_index)

        # Get the word count for each token id in the current doc, this is for the postings list
        word_counts = count_words(token_ids)

        # Update the matching token_id postings in the inverted index
        inv_index = add_to_postings(word_counts, internal_id, inv_index)

        # Move to next document
        internal_id += 1

    save_inv_index(index_path, lexicon_dict, inv_index, document_length)
        
    return None

def save_inv_index(index_path, lexicon_dict, inv_index, document_length):
    index_dir = Path(index_path)

    lexicon_path = index_dir / "lexicon.txt"
    doc_length_path = index_dir / "doc-lengths.txt"
    inv_index_path = index_dir / "index.bin"
    inv_index_offsets_path = index_dir / "index-offsets.bin"

    offsets = array.array("I")
    offset = 0

    # Saving the lexicon on disk, this will store the tokens, one per line, in order of token_id
    with open(lexicon_path, "wt", encoding="utf-8") as lexicon_file:
        for token in lexicon_dict.keys():
            lexicon_file.write(f"{token}\n")

    # Saving the document length on disk, this will store the length of every document, one per line in order of internal id
    with open(doc_length_path, "wt", encoding="utf-8") as doc_length_file:
        for length in document_length:
            doc_length_file.write(f"{length}\n")

    # Loops through the inverted index saving one tokens' posting at a time and recording the offset
    with open(inv_index_path, "wb") as index_file:
        with open(inv_index_offsets_path, "wb") as offsets_file:
            for posting in inv_index:
                compressed_posting = gzip.compress(posting.tobytes())
                index_file.write(compressed_posting)
                offsets.append(offset)
                offset += len(compressed_posting)
            
            offsets.append(offset)
            # Note array.tofile() requires a binary file
            offsets.tofile(offsets_file)

    return None