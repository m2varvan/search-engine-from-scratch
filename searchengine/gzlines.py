"""Example internals module: count the lines in a gzip'd text file.

This module exists to show the pattern you should follow for your own code:

- It contains only pure logic. It does not print, does not call sys.exit,
  and does not parse command line arguments. Those belong in the script
  that calls it.
- It raises exceptions on failure and lets the caller decide what to do.
- It is easy to unit test, because a test can call it with a small file
  and check the return value. See tests/test_gzlines.py.
"""

import gzip


def count_lines(path):
    """Return the number of lines in a gzip'd text file.

    The file is read one line at a time and is never uncompressed on disk,
    so this works on files far larger than RAM.

    Raises FileNotFoundError if the file does not exist and gzip.BadGzipFile
    if it is not gzip'd.
    """
    # Mode "rt" means read in text mode: gzip decompresses the bytes and
    # decodes them with the given encoding, so each line is a str. The
    # default for gzip.open is "rb", binary mode, which would give bytes.
    count = 0
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            count += 1
    return count
