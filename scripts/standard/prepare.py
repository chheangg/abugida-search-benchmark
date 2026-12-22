"""Standard sets in one shape. Belebele: every distinct passage is a document, every question a search (as MTEB's BelebeleRetrieval does). KSE-Web3K: pages and graded judgments.
Typos (as in English typo research): one random insert, delete, substitution or swap of neighbouring letters per search, 10 versions of each; letters drawn evenly from those in the documents."""
import json, random, csv, pathlib, re, collections, urllib.request
HF = "https://huggingface.co/datasets/"
def get(u, p):
    p = pathlib.Path(p); p.parent.mkdir(parents=True, exist_ok=True)
    if not p.exists(): urllib.request.urlretrieve(HF + u, p)
    return p
S = {"km": ("khm_Khmr", "\u1780-\u17d3"), "th": ("tha_Thai", "\u0e01-\u0e4e"), "lo": ("lao_Laoo", "\u0e81-\u0ecd"), "my": ("mya_Mymr", "\u1000-\u103f")}
one = lambda s: " ".join((s or "").split())
def typo(s, g, L, rx):
    I = [i for i, c in enumerate(s) if rx.match(c)]
    if len(I) < 3: return s
    k = g.randrange(4)
    for _ in range(50):
        i = g.choice(I)
        t = s[:i] + g.choice(L) + s[i:] if k == 0 else s[:i] + s[i + 1:] if k == 1 else s[:i] + g.choice(L) + s[i + 1:] if k == 2 else s[:i] + s[i + 1] + s[i] + s[i + 2:] if i + 1 < len(s) and rx.match(s[i + 1]) else s
        if t != s: return t
    return s
def write(d, l, docs, qs, rel):
    d = pathlib.Path(d); d.mkdir(parents=True, exist_ok=True); rx = re.compile(f"[{S[l][1]}]"); L = sorted({c for _, t in docs for c in t if rx.match(c)}); g = random.Random(2026); Q = [(f"0:{i}", q) for i, q in qs]
    for v in range(1, 11): Q += [(f"{v}:{i}", typo(q, g, L, rx)) for i, q in qs]
    (d / "docs.tsv").write_text("".join(f"{i}\t{t}\n" for i, t in docs)); (d / "queries.tsv").write_text("".join(f"{i}\t{q}\n" for i, q in Q)); json.dump(rel, open(d / "qrels.json", "w")); (d / "text.txt").write_text("".join(f"{t}\n" for t in dict.fromkeys([t for _, t in docs] + [q for _, q in Q])))
    n = sorted(len(q) for _, q in qs); print(d, len(docs), "documents", len(qs), "searches, middle length", n[len(n) // 2], "| e.g.", qs[1][1][:60], "->", Q[len(qs) + 1][1][:60])
for l, (f, _) in S.items():
    P, qs, rel = {}, [], {}
    for r in map(json.loads, open(get(f"facebook/belebele/resolve/main/data/{f}.jsonl", f"sources/belebele/{f}.jsonl"))):
        p = one(r["flores_passage"]); P.setdefault(p, f"d{len(P)}"); q = one(r["question"]); i = f"q{len(qs)}"; qs.append((i, q)); rel[i] = {P[p]: 1}
    write(f"fresh/belebele/{l}", l, [(i, t) for t, i in P.items()], qs, rel)
K = pathlib.Path("sources/kse")  # CC BY-NC-ND 4.0: downloaded, never stored here
for f in ("documents.jsonl", "queries.csv", "qrels_silver_v2.csv"): get(f"Backkh/KSE-Web3K/resolve/main/data/{f}", K / f)
docs = [(r["doc_id"], one(r["title"] + " " + r["text"])) for r in map(json.loads, (x for x in open(K / "documents.jsonl", encoding="utf-8-sig") if x.strip()))]; rel = collections.defaultdict(dict)
for r in csv.DictReader(open(K / "qrels_silver_v2.csv", encoding="utf-8-sig")): rel[r["query_id"]][r["doc_id"]] = int(r["relevance"])
rel = {q: v for q, v in rel.items() if max(v.values()) > 0}; write("fresh/kse/km", "km", docs, [(q["query_id"], one(q["query"])) for q in csv.DictReader(open(K / "queries.csv", encoding="utf-8-sig")) if q["query_id"] in rel], rel)
