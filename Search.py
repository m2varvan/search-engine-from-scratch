"""
Search.py: interactive BM25 search with query-biased snippets.
"""

import sys
import time
from searchengine.bm25_searcher import BM25Searcher

USAGE = """\
Usage: uv run python Search.py latimes-index

Loads the unstemmed index built by IndexEngine.py and lets you search it
interactively with BM25. Shows the top 10 results with query-biased snippets.
"""


def main(argv):
    """Run the program. Returns the process exit code: 0 for success."""
    if len(argv) != 2:
        print(USAGE, file=sys.stderr)
        return 1

    index_dir = argv[1]
    try:
        searcher = BM25Searcher(index_dir)
    except (OSError, ValueError, ZeroDivisionError) as error:
        print(f"Error: cannot read index: {error}", file=sys.stderr)
        return 1

    while True:
        query = input("Enter a search query: ").strip()

        start_time = time.perf_counter()
        output_ranking = searcher.search(query)
        elapsed = time.perf_counter() - start_time

        if not output_ranking:
            print("No results found. Try a different query.")
            continue

        for output in output_ranking:
            print(f"\n{output}\n")

        print(f"\nRetrieval took {elapsed:.2f} seconds\n")


        while True:
            choice = input("Enter a document rank to view, 'n' for a new query, or 'q' to quit: ").strip().lower()

            if choice in {"q", "quit"}:
                return 0

            if choice in {"n", "new query"}:
                break

            if choice.isdigit():
                try:
                    rank = int(choice)
                except ValueError:
                    rank = 0
                if 1 <= rank <= len(output_ranking):
                    print(searcher.get_doc(rank))
                    continue

            print(f"Enter a rank from 1 to {len(output_ranking)}, 'n', or 'q'.")


if __name__ == "__main__":
    sys.exit(main(sys.argv))
