"""multilingual-e5-small (MIT): nearest documents by meaning. Documents are cut at 512 tokens, as the model requires."""
# usage: dense.py fresh/kse/km   (needs torch and transformers)
import sys, torch, pathlib; from transformers import AutoTokenizer, AutoModel
d = pathlib.Path(sys.argv[1]); T = AutoTokenizer.from_pretrained("intfloat/multilingual-e5-small"); dev = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"; M = AutoModel.from_pretrained("intfloat/multilingual-e5-small").to(dev).eval()
def enc(X, k):
    O = [None] * len(X); I = sorted(range(len(X)), key=lambda i: len(X[i]))
    for s in range(0, len(I), 32):
        b = I[s:s + 32]; z = T([k + X[i][:4000] for i in b], padding=True, truncation=True, max_length=512, return_tensors="pt").to(dev)
        with torch.no_grad(): h = M(**z).last_hidden_state
        m = z["attention_mask"][..., None]; e = torch.nn.functional.normalize((h * m).sum(1) / m.sum(1), dim=-1).cpu()
        for i, v in zip(b, e): O[i] = v
    return torch.stack(O)
rd = lambda f: [l.rstrip("\n").split("\t", 1) for l in open(d / f, encoding="utf8")]
D, Q = rd("docs.tsv"), rd("queries.tsv"); A, B = enc([x[1] for x in D], "passage: "), enc([x[1] for x in Q], "query: ")
with open(d / "e5-small.run", "w") as o:
    for (q, _), s in zip(Q, B @ A.T):
        v, i = s.topk(100)
        for n, (a, b) in enumerate(zip(v.tolist(), i.tolist())): o.write(f"{q} Q0 {D[b][0]} {n+1} {a:.5f} x\n")
print("e5", d)
