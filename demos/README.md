# Video demonstrations

These silent terminal replays recreate two search sessions using actual [Search.py](../Search.py) output from the [synthetic news collection](../examples/news.txt). The prompts and results come from the program. The captions and typing speed are added for readability.

## 1. [From query to full article](interactive-search.mp4) · 22 seconds

Watch how BM25 ranks partial matches and how a result number opens a stored document.

| Time | What to look for |
| --- | --- |
| 0:04 | Search for `electric ferry`. |
| 0:06 | The ferry article matches both terms. The bus article matches only `electric` and ranks second. |
| 0:13 | Entering `1` opens the first article, including its identifiers, headline, date, and raw text. |

## 2. [Recovering from invalid input](search-controls.mp4) · 28 seconds

Watch how the search prompt handles an invalid rank and an empty result set without restarting the program.

| Time | What to look for |
| --- | --- |
| 0:05 | Searching for `river` returns two articles. |
| 0:11 | Entering `9` displays the valid rank range. Pressing `n` starts another query. |
| 0:17 | The collection has no matches for `zeppelin`. The program immediately prompts for another query. |
| 0:21 | Searching for `buses` finds the bus article. Pressing `q` exits. |

Open either MP4 link and select **View raw** or **Download** if your browser doesn't show a player. To try the same searches locally, follow the [indexing and search walkthrough](../README.md#walkthrough).
