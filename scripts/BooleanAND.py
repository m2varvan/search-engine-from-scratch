import gzip
import sys
from pathlib import Path

from searchengine.boolAND_query_engine import boolAND_retrieve, build_queries_file

USAGE = """\
Usage: uv run python -m scripts.BooleanAND latimes-index queries.txt boolean-results.txt

This program is a query engine, that performs boolean and retrieval for a list of queries.
"""


def main(argv):
    """Run the program. Returns the process exit code: 0 for success."""
    if len(argv) != 4:
        print(USAGE, file=sys.stderr)
        return 1

    index_path = argv[1]                                                    
    query_path = argv[2]
    ouput_path = argv[3]
    try:
        path = Path(query_path)
        path_2 = Path(ouput_path)

        if not path.exists():
            build_queries_file(query_path)

        if path_2.exists():
            raise FileExistsError(f"File already exists: {path_2}")
        
        boolAND_retrieve(index_path, query_path, ouput_path)

    except FileExistsError as e:
        print(f"Error: {e}")
        return 1
    except FileNotFoundError as e:
        print(f"Error: file or directory not found: {e.filename}", file=sys.stderr)
        return 1
    except gzip.BadGzipFile:
        print(f"Error: index.bin or index-offsets.bin contain invalid compressed data", file=sys.stderr)
        return 1
    except ValueError as e:
        print(f"Error: Invalid query data, 45 queries were not extracted", file=sys.stderr)
        return 1
    except IndexError as e:
        print(f"Error: Invalid index data when going throuhg the tokens or postings", file=sys.stderr)
        return 1
    except OSError as e:
        print(f"Error: could not read or write files : {e}", file=sys.stderr)
        return 1

    print("Successfully processed queries")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
