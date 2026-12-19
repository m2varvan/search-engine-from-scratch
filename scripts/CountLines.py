"""Example user-facing program: count the lines in a gzip'd file.

Usage:
    uv run python -m scripts.CountLines latimes.gz

This script shows the pattern your IndexEngine.py and GetDoc.py should
follow. Notice what it does and does not do:

- It checks its arguments and prints a usage message if they are wrong.
- It calls a function in the searchengine package to do the real work.
- It catches the exceptions that function can raise and turns them into
  a short message for the user. An uncaught exception with a stack trace
  is never an acceptable way to report an error to a user.
- It contains no logic worth unit testing. We test this script with a
  few manual end-to-end runs, and we put the unit tests on the package.
"""

import gzip
import sys

from searchengine.gzlines import count_lines

USAGE = """\
Usage: uv run python -m scripts.CountLines <path-to-gzipped-file>

Counts the lines in a gzip'd text file without uncompressing it on disk.
"""


def main(argv):
    """Run the program. Returns the process exit code: 0 for success."""
    if len(argv) != 2:
        print(USAGE, file=sys.stderr)
        return 1

    path = argv[1]
    try:
        n = count_lines(path)
    except FileNotFoundError:
        print(f"Error: file not found: {path}", file=sys.stderr)
        return 1
    except gzip.BadGzipFile:
        print(f"Error: not a gzip'd file: {path}", file=sys.stderr)
        return 1
    except OSError as e:
        print(f"Error: could not read {path}: {e}", file=sys.stderr)
        return 1

    print(f"{n} lines")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
