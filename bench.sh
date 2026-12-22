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
