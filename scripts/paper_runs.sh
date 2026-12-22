#!/bin/sh
# paper_runs.sh root lang: every method on one set, logs in out/paper/ for scripts/stats.py. Languages without rules get -Dany=true.
cd "$(dirname "$0")/.."; CP="${CLASSES:-out}:$(cat cp.txt)"; n=$(basename $1)-$2; o=out/paper; mkdir -p $o; X="ICU words,ICU words fuzzy,3-letter pieces,Lucene default"
case $2 in km|th|lo|my|shn|mnw|blk|bo|dz) java -Xmx1500m -cp "$CP" Tune $1 $2 all N,NR,NS,NE,NRSE,NRSEOP,RSEX,RSE 0 2> $o/$n.err > $o/$n.txt; java -Xmx1500m -cp "$CP" Rerank $1 $2 all RSE whole0.7 2> $o/$n.second > /dev/null;; *) A=-Dany=true; java -Xmx1500m $A -cp "$CP" Tune $1 $2 all N,NR,NS,NE,NRSE 0 2> $o/$n.err > $o/$n.txt;; esac
java -Xmx1500m $A -cp "$CP" Bench $1 $2 "$X" 2> $o/$n.bench > /dev/null
