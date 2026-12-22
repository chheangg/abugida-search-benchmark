# Search in Khmer, Thai, Lao and Burmese when the spelling is off

These scripts are abugidas written without spaces between words. A search engine has to guess where to cut the text, and one wrong letter often makes the right result disappear. This measures how badly, and tests a simple fix. Shan, Mon, Pa'O, Tibetan and Dzongkha are included with fewer methods. Scripts that do use spaces, like Devanagari, are not covered.

It grew out of [khmer-search-benchmark](https://github.com/chheangg/khmer-search-benchmark).

| Thai tweet typos (1,508) | Found | Right at #1 |
|---|---|---|
| **Syllable pairs + letter backup** (Lucene) | 65% | 35% |
| PyThaiNLP words + letter backup (Lucene) | 68% | 26% |
| ICU words + letter backup (Lucene) | 64% | 28% |
| **Typesense + our letter pieces** | 61% | 35% |
| 2-letter pieces (Lucene) | 54% | 28% |
| Meilisearch 1.60 | 35% | 21% |
| Typesense 30.2 | 26% | 18% |
| Typesense 30.2, set to Thai | 17% | 10% |
| ICU words (Lucene) | 17% | 8% |
| Lucene 10.6's Thai analyzer | 10% | 5% |

**Found**: the right word is in the first 10 results, out of 60,468 Thai words. The typos were made by real people on Twitter and corrected by annotators.

## The fix

Next to the normal search field, add a second one:

1. Turn letters that sound the same into one letter (Thai `ก`/`ค`, Lao `ຣ`/`ລ`, Khmer `ដ`/`ត`), do the same for short and long vowels, and drop tone marks.
2. Index every 2 neighbouring letters of the result.

**This second field does most of the work.** It helps about as much next to ICU words as next to our own syllable pairs. Syllable pairs put the right word first more often on the tweets (6 points over ICU, 95% interval 4 to 8) and on the Wikidata names in Burmese (4 points, 2 to 5). On most other sets the two are too close to call, and for completely different names of the same thing (`other` in `results/`) ICU words put the right one first slightly more often.

## Spelling variants of names

W: Wikipedia redirects within two letters of the title. D: other names in Wikidata within two letters of the label.

| Found, in % | Thai W | Thai D | Lao W | Lao D | Burmese W | Burmese D | Khmer D |
|---|---|---|---|---|---|---|---|
| searches | 585 | 1,500 | 544 | 102 | 403 | 1,500 | 256 |
| **Syllable pairs + letter backup** | 95 | 96 | 99 | 100 | 97 | 100 | 99 |
| ICU words + letter backup | 95 | 96 | 99 | 100 | 96 | 100 | 98 |
| 2-letter pieces | 95 | 97 | 99 | 100 | 97 | 100 | 99 |
| Syllable pairs alone | 86 | 93 | 95 | 99 | 88 | 98 | 97 |
| ICU words | 77 | 80 | 78 | 98 | 82 | 94 | 77 |
| Meilisearch | | 63 | | 82 | | 20 | 72 |
| Typesense, language set | | 48 | | 78 | | 17 | 71 |

Plain 2-letter pieces are just as good here. They fall behind on the tweets above, and when you type only part of a title (`partial` in `results/`).

## Smaller languages

| Found, in % | Searches | Lucene default | ICU words | 2-letter pieces |
|---|---|---|---|---|
| Shan | 120 | 64 | 92 | 97 |
| Mon | 105 | 33 | 92 | 97 |
| Pa'O | 199 | 11 | 94 | 75 |
| Tibetan | 1,764 | 99 | 99 | 99 |
| Dzongkha | 106 | 97 | 97 | 97 |

Shan, Mon and Pa'O need help. Tibetan and Dzongkha mark every syllable, so default search already works.

## Whole questions

| 733 real Thai questions | Found | Right at #1 |
|---|---|---|
| ICU words + letter backup | 80% | 46% |
| ICU words | 79% | 42% |
| **Syllable pairs + letter backup** | 79% | 44% |
| Lucene's Thai analyzer | 78% | 41% |
| 2-letter pieces | 75% | 43% |

Little difference: a long, correctly spelt question gives every method enough to go on. These are the [MIRACL](https://huggingface.co/datasets/miracl/miracl) development questions, searched over about 55,000 of its 542,000 passages, so don't compare them with published MIRACL scores.

## What is standard here and what is ours

- **Standard:** BM25, recall in the first 10, right at #1, paired-bootstrap intervals (`scripts/compare.py`), the MIRACL questions.
- **Ours:** turning tweet corrections, redirects and Wikidata names into searches, and `junk` in `results/` (results containing neither the search nor the right title).

## Limits

- No native speaker of Thai, Lao or Burmese has checked the rules or the searches. Corrections are welcome.
- The Thai, Lao and Burmese rules were written after looking at swaps in the Wikipedia redirects (W), so W may flatter us. The tweets and Wikidata were collected after that.
- PyThaiNLP uses the same word list the tweet test searches in, which helps it there.
- Some Wikidata names look machine-made. Lao has only 102 of those searches.
- Typos still bring back many unrelated results, about 5 of 10 on the tweets and 8 to 9 of 10 on names.
- The engines and the Typesense row were run once, by hand, before a small fix to how we cut mixed digits and Latin letters.
- Engines ran with default ranking, only the language was set. "Typesense + our letter pieces" was given text we had already cut.
- Two fields make a bigger index.

## Earlier work

- Channa Van and Wataru Kameyama, "N-gram of orthographic syllable indexing for Khmer information retrieval system" (2014): syllable n-grams for Khmer. We know it through papers that cite it.
- Rina Buoy et al., [Khmer Word Search: Challenges, Solutions, and Semantic-Aware Search](https://arxiv.org/abs/2112.08918): spelling variants and sound in Khmer search.
- [Blind Evaluation for Thai Search Engines](https://www.researchgate.net/publication/228800022_Blind_Evaluation_for_Thai_Search_Engines): search without a dictionary beat word-based indexing.
- Trey Jones, [Permuting Khmer](https://diff.wikimedia.org/2020/06/02/permuting-khmer-restructuring-khmer-syllables-for-search/): letter order in Khmer syllables.
- Pakawat Nakwijit and Matthew Purver, [Misspelling Semantics in Thai](https://arxiv.org/abs/2206.09680), and [ThaiEditBench](https://aclanthology.org/2026.aacl-short.17/): what Thai misspellings look like.
- [Myanmar Spelling Error Classification](https://ph05.tci-thaijo.org/index.php/JIIST/article/download/95/127): 39% of errors are phonetic, 35% typographic.
- [LK82](https://github.com/PyThaiNLP/pythainlp/blob/dev/pythainlp/soundex/lk82.py) Thai soundex in PyThaiNLP: our Thai letter groups start from it.
- Richard Ishida's notes on [Lao](https://r12a.github.io/scripts/laoo/lo) and [Burmese](https://r12a.github.io/scripts/mymr/my).
- People asking for this: [Typesense #228](https://github.com/typesense/typesense/issues/228), [Meilisearch charabia #388](https://github.com/meilisearch/charabia/issues/388), [Discourse](https://meta.discourse.org/t/thai-language-support-for-searching/53635), [Mattermost](https://forum.mattermost.com/t/title-unable-to-search-thai-language-by-individual-words/18223).

## Run it

`./run.sh` rebuilds the data and `results/`. For the engines, start them locally and use `scripts/engines.py`. `java Fuzz` throws garbage text at the splitter.

No data is stored here. Sources: Wikipedia titles (CC BY-SA 4.0), Wikidata (CC0), [pythainlp/thai-misspell-correction](https://huggingface.co/datasets/pythainlp/thai-misspell-correction) from VISTEC-TP-TH-2021 (CC BY-SA 3.0), MIRACL (Apache 2.0).

Built with Claude Code.
