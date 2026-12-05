"""Claude, 2026-12-06. LaTeX table of a labelled certificate (rows E1.., voters v1..), with sizes and Condorcet winners."""
import sys, itertools
rows = [l.rstrip("\r\n").split("\t") for l in open(sys.argv[1], encoding="utf8") if l.strip()]
A = "abcde"
def cw(r):
    v = [c for c in r if c != "-"]
    for a in A:
        if all(sum(x.index(a) < x.index(b) for x in v) * 2 > len(v) for b in A if b != a):
            return a
    return ""
K = len(rows[0])
out = []
for n, r in enumerate(rows, 1):
    cells = " & ".join(r"\texttt{" + c + "}" if c != "-" else r"$\cdot$" for c in r)
    out.append(f"$P_{{{n}}}$ & {cells} & {K - r.count('-')} & " + ("$" + cw(r) + "$" if cw(r) else "") + r" \\")
open(sys.argv[2], "w", encoding="utf8", newline="\n").write("\n".join(out) + "\n")
ranks = {c for r in rows for c in r if c != "-"}
print(len(rows), "rows;", K, "voters;", len(ranks), "distinct rankings; sizes", sorted({K - r.count('-') for r in rows}))
