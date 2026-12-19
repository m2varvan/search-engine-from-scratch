"""
This file aims to extract the raw text with the metadata based on if user enters a docno or the internal integer id
"""
import gzip
import array
import os

def docno_extracter(index_path, input_docno):

    offsets = array.array("I")
    docno_to_id = {}

    # Load in offsets data
    offsets_path = os.path.join(index_path, "offsets.bin")
    with open(offsets_path, "rb") as offsets_file:
        num_offsets = os.path.getsize(offsets_path) // offsets.itemsize
        offsets.fromfile(offsets_file, num_offsets)

    with open(os.path.join(index_path, "docnos.txt"), "rt", encoding="utf-8") as docnos_file:
        # Create a dictionary using enumerate setting the docno as the key and id as the value
        for internal_id, line in enumerate (docnos_file):
            docno = line.strip()
            docno_to_id[docno] = internal_id

    # Map the docno to the internal id
    internal_id = docno_to_id.get(input_docno)
    if internal_id is None:
        raise LookupError(f"Document not found: {input_docno}")

    with open(os.path.join(index_path, "docs.bin"), "rb") as docs_file:

        # There are as many internal id's as offsets so its a direct mapping
        start = offsets[internal_id]
        length = offsets[internal_id + 1] - start

        # Jumps to the offset and reads the doc based on the calculated offset length
        docs_file.seek(start)
        gzipped_doc = docs_file.read(length) 
        doc = gzip.decompress(gzipped_doc).decode()

    return doc

def id_extracter(index_path, input_internal_id):
    # Integer array which can only take 4bytes per index which is the samae number of bytes as each offset in offset.bin
    offsets = array.array("I")

    offsets_path = os.path.join(index_path, "offsets.bin")
    
    # Open offsets.bin as raw bytes
    with open(offsets_path, "rb") as offsets_file:

        # Get the file size in bytes, because each offset takes up 4 bytes (integers). 
        # If we divide the total number of bytes by 4 we get the number of offsets that exist
        num_offsets = os.path.getsize(offsets_path) // offsets.itemsize
        
        # Read that many groups of bytes and convert each group into an integer in offsets
        offsets.fromfile(offsets_file, num_offsets)
    
    with open(os.path.join(index_path, "docs.bin"), "rb") as docs_file:
        # Value inputted as string so need to convert
        internal_id = int(input_internal_id)
        
        # Non-negativity check
        if internal_id < 0 :
            raise LookupError(f"Internal id must be greater than or equal to 0")
        
        # There are as many internal id's as (offsets + 1) so its almost a direct mapping
        start = offsets[internal_id]
        length = offsets[internal_id + 1] - start
    
        # Jumps to the offset and reads the doc based on the calculated offset length
        docs_file.seek(start)
        gzipped_doc = docs_file.read(length) 
        doc = gzip.decompress(gzipped_doc).decode()

    return doc