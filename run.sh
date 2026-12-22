#!/bin/sh
# Rebuild everything. Needs JDK 25, Maven and Python 3. Downloads about 350 MB. The real engines are separate: scripts/engines.py.
set -e
cd "$(dirname "$0")"
[ -d venv ] || { python3 -m venv venv; venv/bin/pip install -q pythainlp==5.4.1 laonlp==1.3.0 budoux==0.11.0 pyarrow; }
mvn -q dependency:build-classpath -Dmdep.outputFile=cp.txt
mkdir -p out results sources/wikidata sources/thai-real/tweets sources/thai-real/miracl; javac -cp "$(cat cp.txt)" -d out src/*.java
get() { [ -s "$1" ] || { curl -fsSL -o "$1" "$2"; sleep 3; }; }
for l in km th lo my shn mnw blk bo dz; do
  mkdir -p data/$l; for f in page redirect; do get data/$l/$f.sql.gz https://dumps.wikimedia.org/${l}wiki/latest/${l}wiki-latest-$f.sql.gz; done
  [ -f data/$l/text.txt ] || { python3 scripts/wiki_sets.py $l; cut -f2 data/$l/docs.tsv > data/$l/text.txt; cut -f2 data/$l/queries.tsv >> data/$l/text.txt; }
done
HF=https://huggingface.co/datasets
for s in test train; do get sources/thai-real/tweets/$s.parquet $HF/pythainlp/thai-misspell-correction/resolve/main/data/$s-00000-of-00001.parquet; done
for f in 0 1; do get sources/thai-real/miracl/docs-$f.jsonl.gz $HF/miracl/miracl-corpus/resolve/main/miracl-corpus-v1.0-th/docs-$f.jsonl.gz; done
for f in topics qrels; do get sources/thai-real/miracl/$f-dev.tsv $HF/miracl/miracl/resolve/main/miracl-v1.0-th/$f/$f.miracl-v1.0-th-dev.tsv; done
for l in km lo my th; do
  [ -s sources/wikidata/$l.tsv ] || curl -fsS -G https://qlever.dev/api/wikidata -H 'Accept: text/tab-separated-values' -o sources/wikidata/$l.tsv --data-urlencode "query=PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#> PREFIX skos: <http://www.w3.org/2004/02/skos/core#> SELECT ?i ?l ?a WHERE { ?i skos:altLabel ?a . FILTER(LANG(?a)=\"$l\") ?i rdfs:label ?l . FILTER(LANG(?l)=\"$l\") } LIMIT 300000"
  [ -f fresh/wikidata/$l/text.txt ] || venv/bin/python scripts/fresh_sets.py wikidata $l
done
[ -f fresh/tweets/th/text.txt ] || venv/bin/python scripts/fresh_sets.py tweets
[ -f fresh/questions/th/text.txt ] || venv/bin/python scripts/fresh_sets.py questions
split() { [ -f $3/$1/$2.seg ] || venv/bin/python scripts/segment.py $1 $2 $3; }
split th pythainlp data; split th budoux data; split lo laonlp data; split lo laonlp-syllable data; split my myword-syllable data
split th pythainlp fresh/tweets; split th pythainlp fresh/wikidata; split lo laonlp fresh/wikidata; split my myword-syllable fresh/wikidata
python3 scripts/held_out.py; python3 scripts/names_sets.py km th lo my shn mnw blk bo dz
./bench.sh
python3 scripts/chart.py; python3 scripts/demo_data.py
