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
- **Long questions that are spelled right.** Every method does about the same.

Only the Khmer has been checked by a native speaker. Corrections are welcome, especially for Thai, Lao, Burmese and Shan.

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
