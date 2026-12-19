import gzip
import sys

from searchengine.index_decoder import docno_extracter, id_extracter

USAGE = """\
Usage: uv run python -m scripts.GetDoc latimes-index docno LA021590-0062
Or:    uv run python -m scripts.GetDoc latimes-index id 17

This program aims to extract the raw text with the metadata based on if you enter a docno or the internal integer id
"""

def main(argv):
    """Run the program. Returns the process exit code: 0 for success."""
    if len(argv) != 4:
        print(USAGE, file=sys.stderr)
        return 1

    index_path = argv[1]
    extraction_method = argv[2]
    uid = argv[3]

    if extraction_method.lower() != "docno" and extraction_method.lower() != "id":
        print ("Error: method must be 'docno' or 'id'.", file=sys.stderr)
        return 1
    try:
        if extraction_method == "docno":
            doc = docno_extracter(index_path, uid)
        else:
            doc = id_extracter(index_path, uid)
    except FileNotFoundError:
        print(f"Error: Index directory is incorrect {index_path}", file=sys.stderr)
        return 1
    except ValueError:
        print(f"Error: invalid document internal id: {uid}", file=sys.stderr)
        return 1
    except IndexError:
        print(f"Error: document not found: {uid}", file=sys.stderr)
        return 1
    except gzip.BadGzipFile as e:
        print(f"Error: a stored document is not valid gzip data: {e}", file=sys.stderr)
        return 1
    except OSError as e:
        print(f"Error: could not read the index: {e}", file=sys.stderr)
        return 1
    except LookupError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    print(doc)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
