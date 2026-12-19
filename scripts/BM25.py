import gzip
import sys
from pathlib import Path
import argparse

from searchengine.bm25_rank_builder import bm25_ranking, build_queries_file

USAGE = """\
Usage: uv run python -m scripts.BM25 latimes-index queries.txt bm25-results.txt

This program is a query engine, that performs BM25 retrieval for a list of queries.
"""


def main(argv):
    """Run the program. Returns the process exit code: 0 for success."""

    parser = argparse.ArgumentParser(
        usage="uv run python -m scripts.BM25 latimes-index queries.txt bm25-results.txt or uv run python -m scripts.BM25 latimes-index-stem queries.txt bm25-stem-results.txt --stem",
        description="Reads latimes.gz and stores each document and its metadata.",
    )    
    parser.add_argument("index_path")
    parser.add_argument("query_path")
    parser.add_argument("output_path")
    parser.add_argument("--stem", action="store_true")
    args = parser.parse_args(argv[1:])

    index_path = args.index_path
    query_path = args.query_path
    ouput_path = args.output_path

    try:
        path = Path(query_path)
        path_2 = Path(ouput_path)

        if not path.exists():
            build_queries_file(query_path)

        if path_2.exists():
            raise FileExistsError(f"File already exists: {path_2}")
        
        bm25_ranking(index_path, query_path, ouput_path, stem=args.stem)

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
