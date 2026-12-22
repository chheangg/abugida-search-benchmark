#!/bin/sh
# Scores every method on every set that has been built (data/ = Wikipedia redirects, fresh/ = the rest). At most four at a time.
cd "$(dirname "$0")"; mkdir -p results out;
X="ICU words,ICU words + 2-letter backup,2-letter pieces,3-letter pieces"
b() { [ -d "$1/$2" ] || return 0; n=$(basename $1)-$2; java -Xmx1400m -cp "out:$(cat cp.txt)" Bench $1 $2 "$3" 2> out/$n.log > results/$n.txt; }
T="syllable pairs,syllable pairs + 2-letter backup,$X,Elasticsearch thai"
P=",seg:pythainlp,seg:pythainlp + 2-letter backup"
(b data th "$T$P,seg:budoux") &
(b fresh/tweets th "$T$P"; b data lo "syllable pairs,syllable pairs + 2-letter backup,$X,seg:laonlp,seg:laonlp + 2-letter backup,seg:laonlp-syllable"; b fresh/wikidata lo "syllable pairs,syllable pairs + 2-letter backup,$X,seg:laonlp"; b fresh/wikidata km "syllable pairs,syllable pairs + 2-letter backup,$X") &
(b fresh/wikidata th "$T$P"; b fresh/wikidata my "split pairs,split pairs + 2-letter backup,$X,seg:myword-syllable") &
(b data my "split pairs,split pairs + 2-letter backup,$X,seg:myword-syllable"; b fresh/questions th "$T"; N="Lucene default,ICU words,ICU words + 2-letter backup,2-letter pieces"; for l in shn mnw blk bo dz; do b data $l "split pairs + 2-letter backup,$N"; b fresh/names $l "split pairs + 2-letter backup,$N"; done; b fresh/names my "split pairs + 2-letter backup,$N"; for l in km lo th; do b fresh/names $l "syllable pairs + 2-letter backup,$N"; done; b fresh/typos km "syllable pairs + 2-letter backup,syllable pairs,3-letter pieces,$N") &
wait
# the upgraded letter pieces (RSE), plain 2-letter pieces (N), and those with the same upgrade (NRSE)
t() { [ -d "$1/$2" ] || return 0; n=$(basename $1)-$2; java -Xmx1400m -cp "out:$(cat cp.txt)" Tune $1 $2 $3 "$4" 0 2> out/tune-$n.log > results/upgraded-$n.txt; }
s() { [ -d "$1/$2" ] || return 0; n=$(basename $1)-$2; java -Xmx1400m -cp "out:$(cat cp.txt)" Rerank $1 $2 $3 RSE none,whole0.7,1:0.5:0 2> out/second-$n.log > results/second-look-$n.txt; }
V=-,RSE,N,NRSE
(b fresh/typos th "$T,Lucene default"; t fresh/typos th all $V; t fresh/typos km all $V; for l in km th lo; do t fresh/names $l all $V; done) &
(b fresh/pages th "ICU words,3-letter pieces,Elasticsearch thai,Lucene default"; t fresh/pages th all $V; for l in my shn mnw blk bo dz; do t fresh/names $l all $V; done; for l in km lo; do t data $l test $V; done) &
(t fresh/questions th all $V; t data th test $V; t data my test $V) &
(for l in km th; do s fresh/typos $l all; done; s fresh/pages th all; for l in km lo my th; do s data $l test; done) &
wait
# long pages with windows, and typos from Wikipedia edits
g() { [ -d "$1/th" ] || return 0; java -Xmx2g -cp "out:$(cat cp.txt)" Pages $1 th $2 32 1:0:0,fit0:1:2 $3 2> /dev/null; }
(g fresh/pages all; g fresh/pages all plain; g fresh/pagesright all; g fresh/pagesright all plain; g fresh/questions test; g fresh/questions test plain) > results/long-pages.txt &
(for l in km lo my; do t fresh/edits $l all $V; s fresh/edits $l all; b fresh/edits $l "ICU words,3-letter pieces,Lucene default"; [ -d fresh/edits/$l ] && java -cp "out:$(cat cp.txt)" SpellCheck fresh/edits $l; done) > results/spell-check-edits.txt &
wait
node scripts/short_searches.mjs > results/short-searches.txt
