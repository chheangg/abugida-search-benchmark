# Finding misspelled words in scripts written without spaces

*Working draft, December 2026. Not peer reviewed. Written with Claude Code, see [AI use](#ai-use).*

## Abstract

Khmer, Thai, Lao, Burmese and Shan are written without spaces between words. Search software usually splits such text into words before indexing it, and one wrong
letter can change the split. We measure how often a misspelled search still finds its target, on 1,201 misspellings from Khmer search sessions and Thai tweets, 4,423 typos
corrected by Wikipedia editors in five languages, and up to 60,000 long passages per language. Word splitting with fuzzy matching, a usual typo setting, finds 47% of
the Khmer and 36% of the Thai misspellings in the first 10 results. Indexing plain 2-letter pieces finds 81% and 56%, and adding the first and last letter, letters one apart, sound rules and
syllable pairs finds 92% and 72%. This needs no dictionary, but a dictionary does as well where there is one: on a larger list of 41,552 words our method finds 80%, the same as the open-source spellchecker AKARA, and on the smaller one a simple spell check finds 94% of the Khmer misspellings and puts the
right word first more often (64% against 58%). In long text, scoring the best short window helps every method. With it, our method finds 84 to 92% in four languages and fuzzy matching 51 to 75%, while correcting
the search first, with a word list that contains the answer, finds as many and puts the right text first more often in three of the four. In six languages with spaces, fuzzy matching is as good or better.

## 1. Introduction

A search for a misspelled word can be repaired in two common ways: correct the search, or match it loosely. Loose matching in Lucene, the library inside Elasticsearch and
Solr, compares whole words and allows one or two changed letters. That assumes the words are known. In a script without spaces they have to be guessed, and the
guess is made on the misspelled text.

Buoy et al. (2021) describe this for Khmer: spelling errors lead to wrong segmentation, and wrong segmentation to spelling errors. They correct the search with a
speller that uses letters and sounds. We ask a narrower question: how far can search get without correcting anything and without knowing any words?

We contribute:

1. a comparison of common search methods on misspelled Khmer, Thai, Lao, Burmese and Shan, in short titles and in long text;
2. a combination of known techniques that needs no word list, compared with fuzzy matching and with correcting the search first;
3. a test of each part alone, which shows what does the work;
4. the same test in six languages with spaces, which shows where the approach is not needed.

The pieces themselves are not new. The combination and the measurements are, as far as we know.

## 2. Earlier work

**Letter pieces.** Letter n-grams have been used for search without word splitting for decades. McNamee (2008) compared them with words for retrieval in several
languages. Vilares et al. (2011) found that 4-letter pieces hold up well against misspelled Spanish searches. They also cite McNamee for the
finding that pieces with a gap cost much more and are not clearly better, which agrees with our result on titles but not on long text. Pieces with gaps are known as
s-grams (Pirkola et al. 2002; Järvelin et al. 2007).

**Khmer.** Van and Kameyama (2014) indexed n-grams of syllables. Buoy et al. (2021) put characters in one order, correct spelling by letters and by sound, and widen the search with
word embeddings. They name ត and ដ as subscripts, which look the same, as an open problem. Kong et al. (2025) built a full Khmer spellchecker.
We did not compare with either system, only with AKARA, a simpler open-source spellchecker (section 5.1).

**Thai and Burmese.** The LK82 Thai soundex groups letters by sound, and our Thai groups start from it. Nakwijit and Purver (2022) study how Thai misspellings carry meaning.

We read Buoy et al. and Vilares et al. in full. Van and Kameyama, McNamee, Pirkola et al. and Järvelin et al. are known to us from abstracts or from papers that cite them.

## 3. Method

A text is indexed in two fields and a search is cut the same way.

**Field 1, syllable pairs.** The text is cut into written syllables (a consonant with its subscripts, vowels and signs), and each pair of neighbours is one term. The spelling is kept.

**Field 2, letter pieces.** First, letters that sound alike are merged, long and short vowels are merged, tone marks are dropped, and a repeated letter counts once. The rules are per
language and were learned from other data (section 4). Then "abcd" gives:

| Piece | Terms |
|---|---|
| neighbours | ab, bc, cd |
| letters one apart | a_c, b_d |
| first and last letter | a at the start, d at the end |

"First" and "last" mean the ends of an unbroken run of letters. The two fields are scored with BM25 at default settings and added with equal weight.

**One syllable.** A search of one syllable uses only the neighbours, and results that contain it exactly come first.

**Long text.** A text is also cut into windows of 32 letters that overlap by half. For searches of up to 16 letters, a text is scored by its
best window: the BM25 score of the window, divided by the highest one, plus twice its closeness to the search in edit distance. Windows don't use the first and last letter pieces. Longer searches use the whole text.
In section 5.3 the 2-letter and 3-letter pieces get the same windows and the same closeness score. The windows were set up on Thai only.

**Second look (optional, off).** The first 100 results are compared with the search by edit distance. It helps in dictionaries and hurts when people search by a different name.

For languages without rules we use only the letter pieces, without merging sounds and without syllable pairs. We call this "letter pieces only".

## 4. Data

| Set | Searches | Where the typos come from | Texts searched |
|---|---|---|---|
| Khmer misspellings | 447 | Khmer search sessions, each made by at least 5 people | 15,269 titles and words |
| Thai misspellings | 754 | tweets, corrected by annotators (VISTEC-TP-TH-2021) | 60,468 words and phrases |
| Wikipedia typos, no spaces | 4,423 | edits in Khmer, Lao, Burmese, Shan and Thai | 6,276 to 184,031 titles and phrases |
| Wikipedia typos, spaces | 7,551 | edits in Hindi, Nepali, Bengali, Tamil, Telugu and Amharic | 4,672 to 45,183 titles and words |
| Wikipedia typos in long text | 2,842 and 5,334 | the same edits | 11,270 to 60,000 paragraphs |
| Thai typos in long text | 363 | the tweets, inside MIRACL passages | 55,156 passages |
| English misspellings | 4,628 | AOL searches (Webis-QSpell-17) | 59,421 searches |

The Khmer pairs were mined by their publisher from typing sessions in a search box: someone typed something, changed it, and ended on a dictionary word. Only pairs within two edits were kept, which suits a spell check.
The Khmer and Thai misspellings were split in half before the rules were chosen, and these are the unseen halves. 9 of the 447 Khmer typos are in both halves.
The Wikipedia typos were collected after the method was final: one edit changes one spot by one or two letters, the old spelling is gone from today's articles, the new one is still there, and
the pair is not a redirect.

**Compared methods.** Lucene's default analyzer; ICU word splitting; ICU with fuzzy matching using the lengths of Elasticsearch's AUTO setting (words under 3 letters exact, 3 to 5 letters one change, longer
two); plain 2-letter and 3-letter pieces; and a spell check that compares the search with every title. In long text we also correct
first: the search is replaced by the closest entry of a list of titles and phrases that always contains the right answer, and then searched with ICU and fuzzy matching. That is the best case for a spell checker of this kind.

**Measures.** Found: the share of right answers in the first 10 results. First: the right answer is at the top. Intervals are 95% bootstrap intervals over searches. Differences are computed before rounding, so they can be 1 off from
the rounded tables.

## 5. Results

### 5.1 Misspelled words

| Found / first | Khmer (447) | Thai (754) |
|---|---|---|
| Lucene default | 0 / 0 | 0 / 0 |
| ICU | 11 (8-14) / 9 (6-11) | 17 (14-20) / 8 (6-10) |
| ICU + fuzzy | 47 (43-52) / 31 (27-36) | 36 (32-39) / 14 (11-16) |
| 3-letter pieces | 70 (66-74) / 42 (37-46) | 47 (44-51) / 23 (19-26) |
| 2-letter pieces | 81 (78-85) / 48 (43-52) | 56 (52-59) / 32 (29-35) |
| Spell check | 94 / 64 | 67 / 38 |
| **Full method** | **92 (89-94) / 58 (54-63)** | **72 (69-75) / 42 (38-45)** |
| Full method + second look | 92 (90-95) / 64 (59-68) | 75 (72-78) / 52 (48-55) |

The full method finds 44 points more than fuzzy matching in Khmer (39 to 49) and 36 in Thai (32 to 40). Against 2-letter pieces it is 10 points (7 to 14) and 16 points (13 to 20).
In Khmer the spell check is as good at finding the word and better at putting it first. The second look closes that gap, but is off by default because it hurts other searches.

**Against a published spellchecker.** [AKARA](https://github.com/Socret360/akara-python) is an open-source Khmer spellchecker that looks up words within two edits in its own dictionary. We ran its steps on
the same unseen misspellings, and gave every method AKARA's dictionary to search. The 19 misspellings whose right word is not in it are left out.

| Found / first, 428 Khmer misspellings among 41,552 dictionary words | |
|---|---|
| ICU + fuzzy | 43 / 14 |
| 3-letter pieces | 57 / 26 |
| 2-letter pieces | 66 / 29 |
| Spell check | 78 / 34 |
| AKARA | 80 / 32 |
| **Full method** | **80 / 35** |
| Full method + second look | 85 / 39 |

The full method and AKARA are level (difference 0, interval -4 to 4). With the second look, which suits dictionaries, our method is 4 points ahead (0 to 8) and puts the right word first 7 points more often (3 to 11). Every method does worse
here than in the first table, because there are more similar words to choose from. **The 92% above depends on a list of 15,269 titles and words**, and a larger list gives a lower number.

### 5.2 Typos from Wikipedia

| Found / first | Khmer (945) | Lao (506) | Burmese (1,464) | Shan (294) | Thai (1,214) |
|---|---|---|---|---|---|
| ICU + fuzzy | 72 / 56 | 80 / 67 | 75 / 59 | 94 / 83 | 77 / 64 |
| 2-letter pieces | 99 / 93 | 99 / 93 | 98 / 93 | 96 / 90 | 95 / 86 |
| **Full method** | 99 / 94 | 100 / 94 | 99 / 94 | 97 / 93 | 96 / 88 |

Every letter method finds almost everything here, because many searches are long phrases. The gap to fuzzy matching is 19 to 27 points in four of the five languages and 3 in Shan.
The full method is about 1 point ahead of 2-letter pieces.

### 5.3 Long text

| Found / first | Khmer (582) | Lao (343) | Burmese (999) | Shan (171) |
|---|---|---|---|---|
| ICU + fuzzy, whole text | 30 / 22 | 39 / 27 | 22 / 13 | 42 / 32 |
| 2-letter pieces, whole text | 50 / 44 | 60 / 46 | 36 / 25 | 38 / 29 |
| 3-letter pieces, whole text | 68 / 59 | 76 / 59 | 59 / 46 | 58 / 44 |
| Full method, whole text | 68 / 59 | 77 / 62 | 65 / 53 | 63 / 56 |
| ICU + fuzzy, windows | 59 / 49 | 73 / 60 | 51 / 43 | 75 / 63 |
| 2-letter pieces, windows | 84 / 73 | 89 / 74 | 77 / 64 | 75 / 61 |
| 3-letter pieces, windows | 86 / 74 | 88 / 74 | 84 / 70 | 80 / 67 |
| **Full method, windows** | 87 / 75 | 92 / 77 | 87 / 74 | 84 / 70 |
| Corrected first, then fuzzy, windows | 87 / **83** | 91 / **84** | 85 / 77 | 81 / **77** |

- **Windows help every method**, fuzzy matching included. They were set up on Thai and used unchanged here.
- **With the same windows, the full method finds more than fuzzy matching:** +28 in Khmer (25 to 31), +18 in Lao (14 to 22), +36 in Burmese (33 to 39) and +8 in Shan (3 to 14).
- **Against 3-letter pieces the lead is small:** 1 to 4 points, and in Khmer it could be chance (-0.3 to 2.7).
- **Correcting first is as good at finding the text and better at putting it first** in Khmer, Lao and Shan, by 7 to 8 points. It needs a list with the right word in it, and here that list always had it. Bold marks these differences.

Thai (747 typos) was only run on whole text, where 3-letter pieces do as well as the full method (77 / 66 against 76 / 65). On the Thai tweet words in long passages, the windows raise
the full method from 25 to 46, so short misspelled words in long text remain hard.

### 5.4 One part at a time

| Found / first | Khmer words | Thai words | Khmer long text | Burmese long text |
|---|---|---|---|---|
| 2-letter pieces | 81 / 48 | 56 / 32 | 50 / 44 | 36 / 25 |
| + letters one apart | 84 / 52 | 60 / 30 | 63 / 54 | 49 / 39 |
| + first and last letter | 91 / 55 | 66 / 41 | 53 / 45 | 37 / 27 |
| + all letter pieces | 89 / 57 | 67 / 37 | 64 / 56 | 50 / 40 |
| + all letter pieces, sound rules | 92 / 60 | 72 / 41 | 54 / 44 | 52 / 40 |
| + all letter pieces, syllable pairs | 87 / 54 | 65 / 34 | 69 / 61 | 62 / 48 |
| Full method | 92 / 58 | 72 / 42 | 68 / 59 | 65 / 53 |

Long text here means whole paragraphs, without windows.

- **First and last letter:** +10 points on words in both languages (7 to 13 in Khmer, 8 to 13 in Thai), and little in long text.
- **Letters one apart:** +3 to 4 on words, +12 to 13 in long text.
- **Sound rules:** +4 in Khmer (1 to 7) and +5 in Thai (2 to 9) on words. On Wikipedia typos they add nothing and cost up to 2 points, and in long Khmer text they cost the letter pieces 10 points. The syllable pairs win those back.
- **Syllable pairs:** nothing on words, +13 to 14 in long text.

No single set of parts is best everywhere. The full method is the one that is never far behind.

### 5.5 Languages with spaces

| Found / first | Hindi | Nepali | Bengali | Tamil | Telugu | Amharic |
|---|---|---|---|---|---|---|
| Titles, fuzzy | 94 / **84** | 95 / 91 | 97 / **93** | 99 / **93** | 98 / **97** | 90 / 87 |
| Titles, letter pieces only | 94 / 79 | **99** / 89 | 96 / 85 | 98 / 90 | **100** / 93 | **99** / 88 |
| Long text, fuzzy, whole text | **70 / 60** | **67 / 64** | **64 / 63** | **70 / 67** | **71 / 72** | **70 / 68** |
| Long text, letter pieces only, whole text | 47 / 41 | 34 / 29 | 37 / 30 | 32 / 30 | 39 / 34 | 62 / 53 |
| Long text, fuzzy, windows | **80** / 71 | 75 / **68** | 75 / **71** | 79 / **76** | 80 / **78** | **74 / 71** |
| Long text, letter pieces only, windows | 76 / 69 | 75 / 61 | 74 / 62 | 80 / 69 | 81 / 68 | 71 / 57 |

Bold marks a difference whose 95% interval leaves out zero. In whole texts fuzzy matching is far ahead. With windows the two find about the same, but fuzzy matching still puts the right text first more
often in five of the six languages. So there is no reason to replace it there. The searches here are single words, while in the languages without spaces they are often whole phrases, so this does not prove that the
spaces themselves make the difference.

On 4,628 misspelled English web searches every method does well: 100 found for letter pieces, 99 for fuzzy, 96 for the default.

## 6. What still goes wrong

| Found by the full method | Khmer | Thai |
|---|---|---|
| Up to 5 letters | 88 | 61 |
| 6 to 10 letters | 96 | 89 |
| Both spellings sound the same under our rules | 100 | 96 |
| One wrong letter | 86 | 47 |
| More than one change | 77 | 38 |

- **Short words with one wrong letter are the weak spot.** In Thai the letter pieces without sound rules find 77 of 100 of those, against 47 with them. Merging letters makes different short words look alike.
- **Unrelated results.** On Thai misspellings 4.5 of the 10 results contain neither the search nor the right word, and in Khmer 6.2.
- **Exact matches are not always first.** We tried putting every title that contains exactly what was typed above the rest. On the learning half of the Khmer misspellings the right word was first 54% of the time instead of
  61%, because a misspelling is often part of some other title. We left it out.

## 7. Limits

- Only Khmer was checked by a native speaker, who is not a linguist. The Thai, Lao, Burmese and Shan sound rules were not checked by anyone who speaks them.
- The Khmer and Thai misspellings are words out of context, not logged searches with a clicked result. Some pairs are different words, so 100% is not possible.
- Some Wikipedia pairs are small rewordings, not typos. All of them differ by at most two letters.
- The sound rules for Thai, Lao and Burmese were learned from half of the Wikipedia redirects, and the choice of parts from the learning halves.
- The index is larger. On 55,000 Thai passages it is 83 MB against 32 MB for 2-letter pieces, plus 117 MB for the windows.
- Against 2-letter pieces with the same windows (32 + 50 MB) that is 2.4 times the size, and against 2-letter pieces without windows 6 times.
- AKARA is the only published Khmer spellchecker tested, and only on single words. The systems of Buoy et al. and Kong et al. use sounds, context and language models, and would probably do better.
- The same people built the method and the tests. Nobody outside has repeated them yet.

## 8. Conclusion

In these five languages, search that guesses words first loses many misspelled searches, and fuzzy matching recovers only part of them. Small letter pieces and short windows recover most of them without a dictionary.
Where a good word list exists, correcting the search first works as well or better.
Someone adding this to a search engine could start with 2-letter pieces plus the first and last letter, which needs no language rules, then add windows for long text. Sound rules are
worth adding where people spell by ear.

The most useful next steps are searches logged from real users, a check of the rules by native speakers, and a comparison with a full spellchecker such as Kong et al. (2025).

## Reproduce

`./run.sh` rebuilds the main sets. The Wikipedia typos need the edit histories, which are large and are read as a stream, not saved:

```
curl -s <history file>.xml.bz2 | bzcat | python3 scripts/edit_typos.py km   # files: dumps.wikimedia.org/other/mediawiki_content_history
scripts/paper_runs.sh fresh/edits km                                        # every method on one set
java -cp "out:$(cat cp.txt)" Pages fresh/editpages km all 32 1:0:0,fit0:1:2  # windows; add plain, three or fuzzy for the others
java -cp "out:$(cat cp.txt)" Correct fresh/editpages km fresh/edits fresh/corrected   # correct first; then Pages fresh/corrected km ... fuzzy
python3 scripts/akara.py <folder with AKARA's model.xml and edit_distance.py>  # then Tune, Rerank, Bench and SpellCheck on fresh/dict km
node scripts/same_sound.mjs && python3 scripts/stats.py                     # results/paper.md
```

All numbers with intervals are in [results/paper.md](results/paper.md). Newer dumps will give slightly different sets.

## AI use

Claude Code wrote the code, ran the experiments and drafted this text. The question, the Khmer spelling rules, the checks of real Khmer searches and many of the decisions are from the author,
a native Khmer speaker.

## References

- Rina Buoy, Nguonly Taing, Sovisal Chenda (2021). [Khmer Word Search: Challenges, Solutions, and Semantic-Aware Search](https://arxiv.org/abs/2112.08918).
- Matthias Hagen, Martin Potthast, Marcel Gohsen, Anja Rathgeber, Benno Stein (2017). A Large-Scale Query Spelling Correction Corpus. SIGIR. [Data](https://doi.org/10.5281/zenodo.3570912), CC BY 4.0.
- Anni Järvelin, Antti Järvelin, Kalervo Järvelin (2007). s-grams: Defining generalized n-grams for information retrieval. Information Processing & Management.
- Marry Kong, Rina Buoy, Sovisal Chenda, Nguonly Taing (2025). [Khmer Spellchecking: A Holistic Approach](https://arxiv.org/abs/2511.09812).
- Paul McNamee (2008). Textual representations for corpus-based bilingual retrieval. PhD thesis.
- Pakawat Nakwijit, Matthew Purver (2022). [Misspelling Semantics in Thai](https://arxiv.org/abs/2206.09680).
- Ari Pirkola and others (2002). Targeted s-gram matching: a novel n-gram matching technique for cross- and monolingual word form variants. Information Research.
- Channa Van, Wataru Kameyama (2014). N-gram of orthographic syllable indexing for Khmer information retrieval system.
- Jesús Vilares, Manuel Vilares, Juan Otero (2011). [Managing misspelled queries in IR applications](https://doi.org/10.1016/j.ipm.2010.08.004). Information Processing & Management.
- [MIRACL](https://huggingface.co/datasets/miracl/miracl) Thai passages, Apache 2.0. [PyThaiNLP](https://github.com/PyThaiNLP/pythainlp) LK82.
