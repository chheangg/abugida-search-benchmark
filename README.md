# Can search still find it if you misspell it?

Khmer, Thai, Lao and Burmese are written without spaces between words. Many search tools guess where each word starts and ends, and one wrong letter breaks
the guess. So people type a real word slightly wrong and find nothing.

This project measures how often that happens, and tests a fix that needs no dictionary and no trained model. **[Read the paper](PAPER.md)** for the method, all
results with margins of error, and the limits.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/khmer-dark.svg">
  <img alt="Khmer misspellings found by each method" src="charts/khmer-light.svg">
</picture>

## Results

"Found" means the right answer is in the first 10 results. The second number is how often it is first. Out of 100.

| Found / first | Khmer misspellings (447) | Thai misspellings (754) | Burmese typos in long text (999) | Khmer typos in long text (582) |
|---|---|---|---|---|
| Lucene default\* | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| ICU word splitter\* | 11 / 9 | 17 / 8 | 24 / 14 | 30 / 23 |
| ICU + fuzzy search (a usual typo setting) | 47 / 31 | 36 / 14 | 51 / 43 | 59 / 49 |
| 2-letter pieces | 81 / 48 | 56 / 32 | 77 / 64 | 84 / 72 |
| 3-letter pieces | 70 / 42 | 47 / 23 | 84 / 70 | 86 / 74 |
| Spell check first, with a list that has the word | 94 / 64 | 67 / 38 | 85 / 77 | 87 / 83 |
| **This method** | **92 / 58** | **72 / 42** | **87 / 74** | **87 / 75** |

\*In long text these two search whole paragraphs. The rest use the best 32-letter window, which helps every method.

## The method

Every text is stored in two ways, and a search is cut the same way:

1. **Pairs of neighbouring syllables**, with the spelling kept.
2. **Small letter pieces.** Letters that sound alike become one letter first (Khmer ដ and ត, Thai ก and ค). Then "abcd" gives ab, bc, cd, a_c, b_d,
   "starts with a" and "ends with d".

A misspelled word still shares most of its pieces with the right one. Both parts are scored with BM25 and added. Long texts are also cut into overlapping
windows, and a text counts as much as its best window.

## What we found

- **The usual typo fix doesn't work well without spaces.** Fuzzy search needs to know the words first, and a typo also changes where the words are cut.
- **Cutting text into letters does.** Even plain 2-letter pieces beat word splitting by far, and that is an old idea.
- **The first and last letter are the most useful addition** (Khmer 81 to 91 found, Thai 56 to 66). Merging letters that sound alike adds 4 to 5 more when
  people spell by ear.

## Where it doesn't help

- **When you have a good word list.** Correcting the spelling first finds as many, and puts the right one first more often in Khmer, Lao and Shan. This method is for when you
  don't have one.
- **Bigger word lists make it harder for everyone.** Among 41,552 dictionary words it finds 80 of 100 Khmer misspellings, the same as the open-source spellchecker
  [AKARA](https://github.com/Socret360/akara-python).
- **Languages with spaces.** In Hindi, Bengali, Tamil, Telugu, Nepali and Amharic, ordinary fuzzy search is as good or better.
- **Slips of the finger.** On typos fixed by Wikipedia editors, the sound rules add nothing.
- **Unrelated results.** For a typo, 4 to 6 of the 10 results are unrelated. The right one is usually near the top.
- **Long questions.** On standard tests it is level with good word splitters or slightly behind, and plain 3-letter pieces are as good or better. See below.

Only the Khmer has been checked by a native speaker. Corrections are welcome, especially for Thai, Lao, Burmese and Shan.

## On standard tests

The tables above use short searches with real misspellings, collected for this project. These are tests other people made, with typos added the way
[research on English search](https://arxiv.org/abs/2306.10348) does it: one random typo per search, ten versions, averaged.

| nDCG@10 (1 is perfect) | Khmer web pages | with typos | Belebele Khmer | with typos | Belebele Thai | with typos |
|---|---|---|---|---|---|---|
| **This method** | 0.844 | 0.743 | 0.735 | 0.717 | 0.829 | 0.816 |
| 3-letter pieces | 0.833 | **0.779** | 0.749 | **0.744** | 0.848 | **0.841** |
| 2-letter pieces | 0.522 | 0.455 | 0.639 | 0.631 | 0.772 | 0.763 |
| ICU word splitter | 0.834 | 0.670 | 0.752 | 0.709 | 0.855 | 0.815 |
| ICU + fuzzy search | 0.709 | 0.560 | 0.743 | 0.699 | 0.808 | 0.762 |
| khmer-nltk | 0.838 | 0.667 | 0.758 | 0.722 | | |
| Meilisearch's splitter | 0.812 | 0.632 | 0.730 | 0.678 | | |
| [khmerlang](https://github.com/khmerlang/elasticsearch-analysis-khmerlang) | 0.809 | 0.642 | 0.639 | 0.602 | | |
| multilingual-e5-small (neural) | 0.516 | 0.356 | 0.515 | 0.471 | | |

- **Spelled right:** the differences between this method, 3-letter pieces, ICU and khmer-nltk are small. In Thai and Lao it is behind ICU.
- **With typos, 3-letter pieces win or tie everywhere.** They are simpler, so use them if your searches are long. This method beats every word splitter on web pages, but not on Belebele.
- **So the claim is narrow:** this method is for short searches, where it finds 92 of 100 real Khmer misspellings and 3-letter pieces find 70.
- **These typos aren't realistic for Khmer.** The usual recipe drops in random letters. People here mostly mix up letters that sound alike (ដ and ត, ិ and ឹ) or leave a sign
  out, which is what the sound rules are for, and a long question still has many correct words to match. A fairer test would put real Khmer mistakes into these same questions.
  We don't know of one, and haven't built it.
- khmerlang's splitter ran here with its default settings, outside Elasticsearch. It isn't made to fix typos. On the 447 real misspellings it finds 15, and 53 with fuzzy search.
- Here the method ran on whole texts, without windows. Lao, Burmese, more scores and margins of error are in [results/standard.txt](results/standard.txt).

The tests are [Belebele](https://huggingface.co/datasets/facebook/belebele) (CC BY-SA 4.0; 488 passages and 900 questions per language) and
[KSE-Web3K](https://huggingface.co/datasets/Backkh/KSE-Web3K) (CC BY-NC-ND 4.0; 3,000 pages, 293 searches, judgments only partly checked by people). Neither is stored here.

## Try it

- **Demo:** download this repository and open `docs/index.html`. Everything runs in your browser.
- **Rebuild:** `./run.sh` builds the main data and results, and the [paper](PAPER.md#reproduce) lists the rest.
- **More results:** [DETAILS.md](DETAILS.md) has nine languages, Typesense and Meilisearch, and how people type. [results/paper.md](results/paper.md) has every number.
- **Khmer:** [khmer-search-benchmark](https://github.com/chheangg/khmer-search-benchmark), where this started.

## Credits

The closest earlier work is [Khmer Word Search](https://arxiv.org/abs/2112.08918) by Rina Buoy, Nguonly Taing and Sovisal Chenda (2021), which corrects Khmer searches by sound.
All references are in the [paper](PAPER.md#references).

Data: Wikipedia titles and edits (CC BY-SA 4.0), [Khmer spelling corrections](https://huggingface.co/datasets/seanghay/khmer-spelling-corrections) (CC BY-SA 4.0),
[Thai misspellings](https://huggingface.co/datasets/pythainlp/thai-misspell-correction) from VISTEC-TP-TH-2021 (CC BY-SA 3.0). Only the Wikipedia titles for the demo are stored here.

The code, tests and text were written with Claude Code, guided by a native Khmer speaker.
