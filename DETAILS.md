# More results and notes

The short version is the [README](README.md), and the full write-up with margins of error is the [paper](PAPER.md). This page keeps the other experiments: nine languages, real search engines, how people type, short searches. The Wikipedia typo sets here are an earlier build with 22 more searches (2,937 instead of 2,915), so some numbers differ slightly from the paper.

Khmer, Thai, Lao and Burmese are written without spaces between words. A search engine has to guess where one word ends and the next begins, and one wrong letter often makes the right result disappear.

**Demo**: download this repository and open `docs/index.html`. You can compare the methods on your own searches, or run the whole nine-language test in your browser.

This project measures how bad that is in nine languages, and tests a small fix. **Blue in every graph is this project.**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/khmer-dark.svg">
  <img alt="Khmer misspellings found by each method" src="charts/khmer-light.svg">
</picture>

In Khmer, Typesense finds 35 of 100 misspelled words. With this fix inside it, it finds 73.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/thai-dark.svg">
  <img alt="Thai typos found by each method" src="charts/thai-light.svg">
</picture>

In Thai it goes from 25 to 65.

## The main finding: a small upgrade to 2-letter pieces

Many search engines can already cut text into 2-letter pieces. For "abcd" that is "ab", "bc", "cd". One wrong letter in the middle breaks two of the three. So we add a few more pieces that survive it:

| Piece | "abcd" gives |
|---|---|
| Neighbours (what plain 2-letter pieces do) | ab, bc, cd |
| **Added:** letters one apart | a_c, b_d |
| **Added:** first and last letter | a at the start, d at the end |

A letter typed many times also counts once. **None of this needs a dictionary, a trained model or any knowledge of the language.** Sound rules and syllable pairs can be added on top, for people who spell by ear.

| Found / right at #1 | Khmer typos (447) | Thai typos (754) |
|---|---|---|
| Plain 2-letter pieces | 81 / 48 | 56 / 32 |
| + letters one apart only | 84 / 52 | 60 / 30 |
| **+ first and last letter only** | **91 / 55** | **66 / 41** |
| + all the extra pieces | 89 / 57 | 67 / 37 |
| **+ sound rules** | **92 / 60** | **72 / 41** |
| + syllable pairs (my method) | 92 / 58 | 72 / 42 |

**The first and last letter do most of the work.** The sound rules add 4 to 5 more. Letters one apart and syllable pairs don't help with these typos. They stay because they help in long text, and syllable pairs also help when only part of a title is typed.

**This is for scripts written without spaces.** In Hindi, Nepali and Telugu, which have spaces, ordinary fuzzy search does about as well on titles and much better in long text (Hindi: 70 against 47). In Khmer long text it is the other way round (30 against 68).

**Where it beats plain 2-letter pieces:** misspelled words, above all short ones, typos inside long pages (46 against 40), and fewer unrelated results on Thai typos (4.5 of 10 against 6.7).

**Where it doesn't:** on long phrases and full names both find 95 or more of 100. For one-syllable searches, plain pieces are slightly better at putting an exact match first in Khmer, Thai and Lao. The index is also bigger: 83 MB against 32 MB on 55,000 Thai passages.

## How the fix works

Most people who misspell a word still write it the way it sounds. So the fix ignores the differences you can't hear:

1. **Merge letters that sound the same.** Thai `ก` and `ค`, Lao `ຣ` and `ລ`, Khmer `ដ` and `ត` become one letter. Long and short vowels are merged too, tone marks are dropped, and a letter typed many times ("soooo") counts once.
2. **Cut the result into small pieces.** "abcd" becomes "ab", "bc", "cd", then "a_c", "b_d" (one letter apart), and "a" as the first and "d" as the last letter. One wrong letter breaks some pieces, and the others still match.
3. **Search this next to the normal text**, as a second field. The normal field holds pairs of neighbouring syllables. An exact match scores in both, so it usually stays on top.

It needs no trained model and no dictionary. Step 2 knows nothing about any language.

**Optional second look.** For dictionaries and name search, the first 100 results can be compared with the search letter by letter. If one is nearly the whole title, it moves up. Right at #1 goes from 58 to 64 in Khmer and from 42 to 52 in Thai. It is off by default because it hurts when someone uses a completely different name: right at #1 goes from 48 to 44 in Burmese and from 43 to 41 in Khmer.

## What we learned about typos

- **The first letter is usually right**: 88 to 98% of the time in seven of the eight languages we could measure. That is why the first letter gets its own piece.
- **The best size depends on the task, not on the language.** Syllables are 1.6 letters long in Thai and 2.6 in Shan, but 2-letter pieces are the best size for typos, or within a point of it, in all eight languages we measured. For typing part of a title, 2 syllables do better in five of the six we measured.
- **People shorten names differently.** Lao and Shan redirects keep the end of the title (86% and 91%), Burmese and Tibetan ones keep the beginning (88% and 90%), Khmer and Thai are mixed. A likely reason is grammar: Lao and Shan put the general word first ("province X"), Burmese and Tibetan put it last. A search box that only matches the start of a title would miss most of the short Lao and Shan names.

These come from the half of the data used for learning (`scripts/how_people_type.py`, `src/Size.java`). The names are Wikipedia redirects, not logged searches. We found no published study of what people type into search in these languages.

## Nine languages, same test

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/languages-dark.svg">
  <img alt="Misspelled Wikipedia titles found in nine languages" src="charts/languages-light.svg">
</picture>

Each search is a spelling that a Wikipedia editor saved as pointing to the right article, at most two letters away from the title.

- **In Lucene, default search is weakest in the languages without spaces.** Tibetan and Dzongkha mark every syllable, so they already work well there, but not in Typesense.
- **The fix is weaker inside Typesense than in Lucene**, probably because Typesense first looks for titles that contain every piece. On Burmese, Mon and Pa'O names, plain Meilisearch finds more than Typesense with the fix.
- **This test is easy.** Titles are short and the search is at most two letters off, so any letter method finds 95 of 100, plain 2-letter pieces included. It shows how the default settings do, not which letter method is best. The harder tests are below.
- Shan, Mon, Pa'O and Dzongkha have few searches (52 to 104), so a few points there mean nothing.

<details><summary>All numbers, out of 100</summary>

| Found / right at #1 | Searches | **My method** | **Mine in Typesense** | 2-letter pieces | ICU | Lucene default | Meilisearch | Typesense | Typesense, language set |
|---|---|---|---|---|---|---|---|---|---|
| Khmer | 306 | 98 / 85 | 78 / 64 | 98 / 84 | 64 / 37 | 17 / 8 | 54 / 38 | 49 / 42 | 41 / 34 |
| Thai | 290 | 96 / 87 | 67 / 58 | 96 / 83 | 76 / 58 | 36 / 20 | 59 / 46 | 51 / 41 | 46 / 41 |
| Lao | 279 | 99 / 90 | 88 / 80 | 99 / 90 | 77 / 62 | 43 / 36 | 87 / 78 | 68 / 62 | 54 / 49 |
| Burmese | 198 | 97 / 88 | 70 / 62 | 97 / 85 | 82 / 64 | 31 / 24 | 76 / 71 | 47 / 38 | 34 / 31 |
| Shan | 56 | 98 / 96 | 89 / 88 | 96 / 93 | 95 / 63 | 70 / 13 | 43 / 43 | 23 / 21 | n/a |
| Mon | 52 | 100 / 92 | 77 / 69 | 98 / 92 | 92 / 81 | 33 / 27 | 90 / 79 | 56 / 50 | n/a |
| Pa'O | 104 | 99 / 91 | 88 / 80 | 98 / 95 | 96 / 85 | 15 / 13 | 95 / 92 | 68 / 64 | n/a |
| Tibetan | 893 | 100 / 97 | 97 / 94 | 99 / 96 | 99 / 96 | 99 / 96 | 96 / 93 | 73 / 68 | 91 / 77 |
| Dzongkha | 55 | 100 / 95 | 96 / 82 | 98 / 95 | 96 / 93 | 96 / 93 | 86 / 80 | 53 / 42 | 73 / 58 |

Typesense only accepts two-letter language codes, so it has no language setting for Shan, Mon and Pa'O. The Lao engine runs have 283 searches instead of 279.

</details>

## Harder tests

| Found / right at #1 | Khmer typos (447) | Thai typos (754) | Thai typos in long pages (363) |
|---|---|---|---|
| **My method** | 92 / 58 | 72 / 42 | 25 / 23 |
| **My method + second look** | 92 / 64 | 76 / 52 | 25 / 23 |
| 2-letter pieces with the same upgrade, no sound rules | 89 / 57 | 67 / 37 | 19 / 21 |
| 2-letter pieces | 81 / 48 | 56 / 32 | 13 / 15 |

- **The upgrade helps plain 2-letter pieces too**, but they stay behind: by 5 points in Thai and 3 in Khmer (0 to 6). That gap is the sound rules and the syllable pairs.
- **Long pages are hard**, because small pieces turn up all over a long text by chance. The next section helps.
- **Junk:** on Thai typos 4.5 of the 10 results are unrelated, against 6.7 for plain 2-letter pieces. In Khmer it is 6.2 against 6.9. On names there is no difference.
- **Plain spell check**, comparing the search with every title by edit distance, puts the right word first for 64 of 100 Khmer and 38 of 100 Thai typos. My method alone gets 58 and 42, with the second look 64 and 52. So on Khmer dictionary words spell check is just as good. It cannot search inside longer text, and it compares with every title on every search.

### Long pages

A page is also cut into windows of 32 letters that overlap by half, and it counts as much as its best window. This is used only when the search is at most 16 letters long, because then some window always holds all of it. Longer searches use whole pages.

| Found / right at #1, Thai | Whole pages | Best window | 2-letter pieces, best window |
|---|---|---|---|
| Misspelled words (363) | 25 / 23 | **46 / 36** | 40 / 29 |
| The same words spelt right (363) | 80 / 84 | **99 / 99** | 100 / 99 |
| Real questions (366) | 78 / 45 | **78 / 46** | 74 / 42 |

The window size and the rule were chosen on the learning half, where misspelled words reached 52. The windows more than double the index (83 MB, plus 117 MB). Lucene does not do this for you: the windows have to be indexed as documents of their own. It has been tried on Thai only.

### Very short searches

One syllable is too short to hold a typo anyone could recognise. For those, only neighbouring letters are used, and titles that contain exactly what was typed come first. The first result then contains the search 94 to 100% of the time, up from 37% in Thai and 57% in Khmer. It costs 0.8 points on the Thai typos.

## New data: 2,937 typos fixed by Wikipedia editors

After the rules above were final, we collected small corrections from the edit histories of the Khmer, Lao and Burmese Wikipedias: one spot changed by one or two letters, the old spelling gone from today's articles and the new one still there. Redirects are left out. The method was run once and not changed afterwards.

| Found / right at #1 | Khmer (948) | Lao (507) | Burmese (1,482) |
|---|---|---|---|
| **My method** | 99 / 94 | 100 / 95 | 99 / 94 |
| **My method + second look** | 99 / 96 | 100 / 96 | 99 / 97 |
| 2-letter pieces with the same upgrade, no sound rules | 100 / 94 | 100 / 95 | 99 / 95 |
| 2-letter pieces | 99 / 93 | 99 / 93 | 98 / 93 |
| Plain spell check | 100 / 95 | 100 / 97 | 100 / 98 |
| ICU | 68 / 48 | 82 / 63 | 78 / 59 |
| Lucene default | 0 / 0 | 1 / 1 | 0 / 0 |

- **The gap to normal word search is large and shows up in all three languages.**
- **The sound rules add nothing here.** The letter pieces alone do as well. The sound rules help on the Thai tweets and the Khmer dictionary words, where people spell by ear. Wikipedia editors mostly make slips of the finger. So the part that needs no knowledge of the language does most of the work.
- **Many of these are easy**, because the phrases are long. With 8 letters or fewer, my method finds 98 in Khmer, 99 in Lao and 90 in Burmese, against 94, 95 and 87 for plain 2-letter pieces.
- Not every pair is a typo. Some are small rewordings that differ by one or two letters. The Burmese set covers only the newer half of its articles.

## Where it doesn't help

| 733 real Thai questions | Found | Right at #1 |
|---|---|---|
| **My method** | 79% | 45% |
| Word splitter ICU | 79% | 42% |
| Lucene's own Thai search | 78% | 41% |
| 2-letter pieces | 75% | 43% |

A long, correctly spelt question gives every method enough to go on. These are the [MIRACL](https://huggingface.co/datasets/miracl/miracl) development questions, searched over about 55,000 of its 542,000 passages, so don't compare them with published MIRACL scores.

## What is standard here and what is ours

- **Standard:** BM25, recall in the first 10, right at #1, paired-bootstrap intervals (`scripts/compare.py`), the MIRACL questions, and Belebele and KSE-Web3K with random typos, scored with trec_eval (`scripts/standard`).
- **Ours:** turning tweet corrections, redirects and Wikidata names into searches, and `junk` in `results/` (results containing neither the search nor the right title).

## Words used here

- **Found**: the right answer is in the first 10 results. **Right at #1**: it is the first one.
- **Lucene**: the search library inside Elasticsearch, OpenSearch and Solr. **Typesense** and **Meilisearch** are search engines many apps use.
- **ICU**: the common free tool for splitting text into words.
- **2-letter pieces, 3-letter pieces**: cutting the text every 2 or 3 letters, without merging any.

## Limits

- No native speaker of any language here except Khmer has checked the rules or the searches. Corrections are welcome.
- The Thai, Lao and Burmese rules were written after looking at swaps in the Wikipedia redirects, so the nine-language graph may flatter us there. The tweets were collected after that.
- `results/` also has a test on Wikidata names. Some of those names look machine-made, and Lao has only 102 searches.
- Typos still bring back many unrelated results, 4 to 6 of 10 on real typos and 8 to 9 of 10 on names.
- The engines were run once, by hand. Their Wikidata rows and three of their Thai typo rows are from before a small fix to our rules, which does not touch what the engines do.
- Engines ran with default ranking, and someone who knows them well could tune them to do better. "Inside Typesense" means it was given letter pieces we had already cut, without the syllable pairs or the second look.
- Two fields and more pieces make a bigger index. We did not measure how much.
- Slang and short forms ("k" for "okay") are different words, not typos. They need a synonym list, as in English.
- The second look was adjusted after a first version hurt different names and partial titles on the test half. Its settings were still chosen on the learning half.
- The Khmer and Thai typos were split in half before the rules were chosen, and the graphs use only the unseen half (9 of the 447 Khmer typos are in both halves). The rules for the five smaller languages were learned from half of the redirects (`scripts/swaps.py`). The nine-language graph uses only the other half.
- The Khmer typos and rules come from [khmer-search-benchmark](https://github.com/chheangg/khmer-search-benchmark), which explains how they were collected. `run.sh` can't rebuild that one set.

## Earlier work

- Channa Van and Wataru Kameyama, "N-gram of orthographic syllable indexing for Khmer information retrieval system" (2014): syllable n-grams for Khmer. We know it through papers that cite it.
- Rina Buoy, Nguonly Taing and Sovisal Chenda, [Khmer Word Search: Challenges, Solutions, and Semantic-Aware Search](https://arxiv.org/abs/2112.08918) (2021): the closest earlier work, and the first we know of to match Khmer words by sound for search. Section 3.2 argues that a misspelled word can be far from the right one in letters but close in sound, and corrects the search with a trained sound model. Section 5 adds the corrections to the search in Elasticsearch and counts hits for example words. Section 6.1 names the subscripts ត and ដ, which look the same, as an open problem. Here the letters are merged when the text is indexed (ត and ដ included), without a model or a word list, and measured on real typos.
- [Blind Evaluation for Thai Search Engines](https://www.researchgate.net/publication/228800022_Blind_Evaluation_for_Thai_Search_Engines): search without a dictionary beat word-based indexing.
- Trey Jones, [Permuting Khmer](https://diff.wikimedia.org/2020/06/02/permuting-khmer-restructuring-khmer-syllables-for-search/): letter order in Khmer syllables.
- Pakawat Nakwijit and Matthew Purver, [Misspelling Semantics in Thai](https://arxiv.org/abs/2206.09680), and [ThaiEditBench](https://aclanthology.org/2026.aacl-short.17/): what Thai misspellings look like.
- [Myanmar Spelling Error Classification](https://ph05.tci-thaijo.org/index.php/JIIST/article/download/95/127): 39% of errors are phonetic, 35% typographic.
- [LK82](https://github.com/PyThaiNLP/pythainlp/blob/dev/pythainlp/soundex/lk82.py) Thai soundex in PyThaiNLP: our Thai letter groups start from it.
- Richard Ishida's notes on [Lao](https://r12a.github.io/scripts/laoo/lo) and [Burmese](https://r12a.github.io/scripts/mymr/my).
- People asking for this: [Typesense #228](https://github.com/typesense/typesense/issues/228), [Meilisearch charabia #388](https://github.com/meilisearch/charabia/issues/388), [Discourse](https://meta.discourse.org/t/thai-language-support-for-searching/53635), [Mattermost](https://forum.mattermost.com/t/title-unable-to-search-thai-language-by-individual-words/18223).

## Run it

`./run.sh` rebuilds the data and `results/`. For the engines, start them locally and use `scripts/engines.py`. `java Fuzz` throws garbage text at the splitter.

`docs/data` holds Wikipedia titles for the demo. No other data is stored here. `node scripts/check_demo.mjs` checks the demo against the Lucene results. Sources: Wikipedia titles (CC BY-SA 4.0), Wikipedia edit histories (CC BY-SA 4.0, `scripts/edit_typos.py`), Wikidata (CC0), [pythainlp/thai-misspell-correction](https://huggingface.co/datasets/pythainlp/thai-misspell-correction) from VISTEC-TP-TH-2021 (CC BY-SA 3.0), MIRACL (Apache 2.0).

Built with Claude Code.
