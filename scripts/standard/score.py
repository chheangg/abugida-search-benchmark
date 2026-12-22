"""trec_eval scores. Clean searches, and the mean of the 10 typo versions. Interval: ours minus the other, searches drawn again 2,000 times."""
import sys, json, random, collections, pathlib, pytrec_eval
for d in sys.argv[1:]:
    rel = json.load(open(d + "/qrels.json")); R = {}; print("\n" + d, len(rel), "searches\nmethod | clean nDCG@10 MRR@10 Recall@10 Recall@100 | with typo: same")
    for f in sorted(pathlib.Path(d).glob("*.run")):
        run = collections.defaultdict(dict); ten = collections.defaultdict(dict)
        for l in open(f):
            q, _, i, n, s, _ = l.split(); run[q][i] = -int(n)
            if int(n) <= 10: ten[q][i] = -int(n)
        qr = {f"{v}:{q}": r for q, r in rel.items() for v in range(11)}; run = {q: run.get(q, {"none": 0.}) for q in qr}; ten = {q: ten.get(q, {"none": 0.}) for q in qr}
        a = pytrec_eval.RelevanceEvaluator(qr, {"ndcg_cut.10", "recall.10,100"}).evaluate(run); b = pytrec_eval.RelevanceEvaluator(qr, {"recip_rank"}).evaluate(ten); M = {}
        for q in rel:
            g = lambda v: (a[f"{v}:{q}"]["ndcg_cut_10"], b[f"{v}:{q}"]["recip_rank"], a[f"{v}:{q}"]["recall_10"], a[f"{v}:{q}"]["recall_100"]); t = [g(v) for v in range(1, 11)]; M[q] = g(0) + tuple(sum(x[i] for x in t) / 10 for i in range(4))
        R[f.stem] = M; print(f"{f.stem:22}| " + " ".join(f"{sum(m[i] for m in M.values())/len(M):.3f}" for i in range(4)) + " | " + " ".join(f"{sum(m[i] for m in M.values())/len(M):.3f}" for i in range(4, 8)))
    Q = list(rel); g = random.Random(1); I = [g.choices(Q, k=len(Q)) for _ in range(2000)]
    for n in R:
        if n == "ours": continue
        o = []
        for i in (0, 4): D = sorted(sum(R["ours"][q][i] - R[n][q][i] for q in s) / len(Q) for s in I); o.append(f"{D[50]:+.3f} to {D[1949]:+.3f}")
        print(f"   ours minus {n}: clean {o[0]}, typo {o[1]}")
