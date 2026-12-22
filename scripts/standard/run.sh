#!/bin/sh
# Standard tests: Belebele (Khmer, Thai, Lao, Burmese) and KSE-Web3K, clean and with the usual random typos, scored with trec_eval.
# Needs run.sh first, and: pip install pytrec_eval-terrier. Other splitters: put NAME.seg beside text.txt and add seg:NAME.
cd "$(dirname "$0")/../.."; P=${PYTHON:-python3}; $P scripts/standard/prepare.py
one() { java -Xmx1800m -cp "out:$(cat cp.txt)" StandardBench $1/$2 $2 $3 $1/$2/$(echo $3 | tr ':' '-').run; }
for m in icu icufuzzy 2 3 ours; do for l in km th lo my; do one fresh/belebele $l $m; done; one fresh/kse km $m; done
$P scripts/standard/score.py fresh/belebele/km fresh/belebele/th fresh/belebele/lo fresh/belebele/my fresh/kse/km | tee results/standard.txt
