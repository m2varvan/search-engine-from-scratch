"""Command line interface for local document retrieval."""
import argparse
import gzip
import re
import time
from pathlib import Path
from .index_builder import build
from .retrieval import Index, batch
from .evaluation import evaluate


def interactive(index, boolean):
    while True:
        query = input("Search (q to quit)> ").strip()
        if query in {"q", "quit"}:
            return
        start = time.perf_counter()
        hits = index.rank(query, boolean)[:10]
        if not hits:
            print("No matches")
            continue
        for rank, (name, _) in enumerate(hits, 1):
            print(f"\n{rank}. {index.preview(name, query)}")
        print(f"\nRetrieved in {time.perf_counter() - start:.3f}s")
        while True:
            choice = input("Rank to open, n for new search, q to quit> ").strip()
            if choice == "q":
                return
            if choice == "n":
                break
            if choice.isdecimal() and 1 <= int(choice) <= len(hits):
                print(index.describe(hits[int(choice)-1][0]))
            else:
                print(f"Choose a rank between 1 and {len(hits)}")


def main():
    parser = argparse.ArgumentParser(prog="python -m searchengine")
    commands = parser.add_subparsers(dest="command", required=True)
    for name, args, help_text in [
        ("index", "source directory", "Build a new index"),
        ("get", "directory key", "Read a document by DOCNO or zero-based ID"),
        ("search", "directory", "Search interactively"),
        ("run", "directory queries output", "Write a TREC ranking"),
        ("evaluate", "qrels run", "Compute per-topic metrics"),
        ("topics", "source", "Convert TREC titles to query pairs"),
        ("count", "source", "Count lines in a gzip file"),
    ]:
        command = commands.add_parser(name, help=help_text)
        for arg in args.split():
            command.add_argument(arg)
        if name in ("search", "run"):
            command.add_argument("--boolean", action="store_true", help="Require all terms")
        if name == "index":
            command.add_argument("--stem", action="store_true", help="Use Porter stemming")
        if name == "get":
            command.add_argument("--id", action="store_true", help="Use an internal ID")
    a = parser.parse_args()
    try:
        match a.command:
            case "index":
                build(a.source, a.directory, a.stem)
            case "get":
                print(Index(a.directory).describe(int(a.key) if a.id else a.key))
            case "search":
                interactive(Index(a.directory), a.boolean)
            case "run":
                batch(a.directory, a.queries, a.output, a.boolean)
            case "evaluate":
                print("topic,AP,P@10,nDCG@10,nDCG@1000")
                for row in evaluate(a.qrels, a.run):
                    print(*row, sep=",")
            case "topics":
                text = Path(a.source).read_text()
                for topic, title in re.findall(r"<num>\s*Number:\s*(\d+).*?<title>\s*([^<\n]+)", text, re.S | re.I):
                    print(topic, title.strip(), sep="\n")
            case "count":
                with gzip.open(a.source, "rb") as source:
                    print(sum(1 for _ in source))
    except (EOFError, KeyboardInterrupt):
        print()
    except (OSError, ValueError, LookupError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
