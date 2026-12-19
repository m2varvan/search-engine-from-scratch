import gzip
import sys
import argparse

from searchengine.index_builder import data_extraction, build_inv_index

USAGE = """\
Usage: uv run python IndexEngine.py latimes.gz latimes-index --stem

Reads latimes.gz and stores each document and its metadata so that it can be efficiently retrieved later on
"""


def main(argv):
    """Run the program. Returns the process exit code: 0 for success."""

    parser = argparse.ArgumentParser(
        usage="uv run python IndexEngine.py latimes.gz latimes-index or uv run python IndexEngine.py latimes.gz latimes-index-stem --stem",
        description="Reads latimes.gz and stores each document and its metadata.",
    )    
    parser.add_argument("file_path")
    parser.add_argument("index_path")
    parser.add_argument("--stem", action="store_true")
    args = parser.parse_args(argv[1:])

    file_path = args.file_path
    index_path = args.index_path

    try:
        data_extraction(file_path, index_path)
        build_inv_index(index_path, stem=args.stem)
    except FileNotFoundError as e:
        print(f"Error: file or directory not found: {e.filename}", file=sys.stderr)
        return 1
    except gzip.BadGzipFile:
        print(f"Error: not a gzip'd file: {file_path}", file=sys.stderr)
        return 1
    except ValueError as e:
        print(f"Error: {e}")
        return 1
    except OSError as e:
        print(f"Error: could not read {file_path} or create binary document or offset store : {e}", file=sys.stderr)
        return 1

    print("Successfully Indexed Data")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
