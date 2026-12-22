#!/bin/sh
# Rebuild everything: Wikipedia titles, other tools' splits, scores in results/. Needs JDK 25, Maven and Python 3. Set CHAMKHO to its wordcut binary to include it.
set -e
cd "$(dirname "$0")"
[ -d venv ] || { python3 -m venv venv; venv/bin/pip install -q pythainlp==5.4.1 laonlp==1.3.0 budoux==0.11.0; }
mvn -q dependency:build-classpath -Dmdep.outputFile=cp.txt
mkdir -p out results; javac -cp "$(cat cp.txt)" -d out src/Bench.java
for l in th lo my; do
  mkdir -p data/$l
  for f in page redirect; do [ -f data/$l/$f.sql.gz ] || { curl -fsS -o data/$l/$f.sql.gz https://dumps.wikimedia.org/${l}wiki/latest/${l}wiki-latest-$f.sql.gz; sleep 4; }; done
  [ -f data/$l/text.txt ] || { python3 scripts/wiki_sets.py $l; cut -f2 data/$l/docs.tsv > data/$l/text.txt; cut -f2 data/$l/queries.tsv >> data/$l/text.txt; }
done
split() { [ -f data/$1/$2.seg ] || venv/bin/python scripts/segment.py $1 $2; }
split th pythainlp; split th budoux; split lo laonlp; split lo laonlp-syllable; split my myword-syllable
C=""
if [ -n "$CHAMKHO" ]; then C=",seg:chamkho"; for x in thai:th lao:lo myanmar:my; do l=${x#*:}; [ -f data/$l/chamkho.seg ] || tr '\t' ' ' < data/$l/text.txt | "$CHAMKHO" -l ${x%:*} -s "$(printf '\t')" > data/$l/chamkho.seg; done; fi
bench() { java -Xmx1500m -cp "out:$(cat cp.txt)" Bench data $1 "$2" 2> out/$1.log > results/$1.txt; }
bench th "syllable pairs + 2-letter backup,syllable pairs + 3-letter backup,syllable pairs,2-letter pieces,3-letter pieces,ICU words,seg:pythainlp,seg:budoux$C" &
bench lo "syllable pairs + 2-letter backup,syllable pairs + 3-letter backup,syllable pairs,2-letter pieces,3-letter pieces,ICU words,seg:laonlp,seg:laonlp-syllable$C" &
bench my "split pairs + 2-letter backup,split pairs + 3-letter backup,split pairs,2-letter pieces,3-letter pieces,ICU words,seg:myword-syllable$C" &
wait
