# Search for languages written without spaces

Thai, Lao and Burmese don't put spaces between words, so a search engine has to decide where to cut the text. This compares ways of cutting it. For Khmer, see [khmer-search-benchmark](https://github.com/chheangg/khmer-search-benchmark).

How often the right Wikipedia title is in the first 10 results. **Typo**: a near-identical spelling that a Wikipedia editor added as a redirect. **Part**: a short title that also appears inside longer ones.

| | Thai typo | Thai part | Lao typo | Lao part | Burmese typo | Burmese part |
|---|---|---|---|---|---|---|
| **Syllable pairs + letter backup** | 95.2 | 97.0 | **98.9** | **98.5** | 96.5 | 98.2 |
| 2-letter pieces | **95.5** | 94.6 | 98.6 | 97.3 | **97.0** | 92.3 |
| 3-letter pieces | 91.7 | **97.5** | 97.1 | 98.7 | 96.0 | 96.6 |
| Syllable pairs | 85.2 | 97.1 | 94.6 | 98.7 | 88.9 | **98.6** |
| ICU words | 76.2 | 92.4 | 77.4 | 93.8 | 81.8 | 91.5 |
| chamkho | 75.2 | 92.4 | 82.4 | 96.7 | 82.8 | 90.7 |
| PyThaiNLP (newmm) | 73.4 | 92.5 | | | | |
| BudouX | 61.4 | 86.1 | | | | |
| LaoNLP words | | | 73.5 | 92.3 | | |
| LaoNLP syllables | | | 95.3 | 93.9 | | |
| sylbreak / myWord syllables | | | | | 89.9 | 89.3 |

## How the first row works

1. Cut the text into written syllables: a letter with its vowels and marks. In Burmese a closing consonant (`က်`) is its own piece.
2. Index each pair of neighbours, like Lucene does for Chinese and Japanese.
3. In a second field, merge letters that sound the same (Thai `ก`/`ค`, Lao `ຣ`/`ລ`), drop tone marks, and index 2-letter pieces. Both fields count equally.

## Earlier work

- Channa Van and Wataru Kameyama indexed n-grams of written syllables for Khmer in 2014 ("N-gram of orthographic syllable indexing for Khmer information retrieval system"), so step 2 is not a new idea. We know the paper through later ones that cite it.
- [Blind Evaluation for Thai Search Engines](https://www.researchgate.net/publication/228800022_Blind_Evaluation_for_Thai_Search_Engines) found that search without a dictionary beat word-based indexing for Thai.
- [KSE-Web](https://arxiv.org/abs/2608.21365) found letter pieces to be a strong baseline for Khmer web pages.

## Limits

- Typos are 290 Thai, 279 Lao and 198 Burmese searches: every other one. The weight was picked with the other half. The same-sound rules were written after looking at common swaps in both halves, so the first row may be slightly flattering.
- 2-letter pieces still put the right title *first* a bit more often for typos (83.4 against 81.7 in Thai).
- Every method here also returns many unrelated titles for a typo, 7 to 9 of the 10.
- The word splitters weren't made for typos. This says nothing about how well they split words.
- Everything runs in Lucene with BM25. It is not a test of Typesense, Meilisearch or Elasticsearch themselves.
- LaoNLP's syllable splitter drops digits. The sylbreak row uses its published rule, not the package.
- Two fields make a bigger index than one.

`./run.sh` rebuilds it. Full numbers are in `results/`. Titles are from Wikipedia, CC BY-SA 4.0. Built with Claude Code.
