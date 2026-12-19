"""Evaluate.py: compute effectiveness measures for one TREC results file.

Usage:
    uv run python Evaluate.py <qrels-file> <results-file>

"""

import sys

from evaluation.effectiveness_measures import calculate_statistics
from evaluation.parsers import ResultsParser, QrelsParser

USAGE = """\
Usage: uv run python Evaluate.py <qrels-file> <results-file>

Reads one qrels file and one TREC results file and prints, for every topic
in the qrels, average precision, P@10, NDCG@10, and NDCG@1000.
"""



def main(argv):
    """Run the program. Returns the process exit code: 0 for success."""
    if len(argv) != 3:
        print(USAGE, file=sys.stderr)
        return 1

    qrels_path = argv[1]
    results_path = argv[2]

    try:
        per_topic_scores = calculate_statistics(results_path, qrels_path)
    except ResultsParser.ResultsParseError as error:
        print(f"Results file error: {error}", file=sys.stderr)
        return 1
    except QrelsParser.QrelsParseError as error:
        print(f"Qrels file error: {error}", file=sys.stderr)
        return 1
    except OSError as error:
        print(f"File error {error}", file=sys.stderr)
        return 1

    print("Topic, Average Precision, Precision@10, NDCG@10, NDCG@1000")
    for topic, scores in sorted(per_topic_scores.items()):
        print(f"{topic}, {scores[0]}, {scores[1]}, {scores[2]}, {scores[3]}")
    
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
