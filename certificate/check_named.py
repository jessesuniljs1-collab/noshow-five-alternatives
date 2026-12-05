"""Check nine named columns with the standard library. One TSV row is one profile."""
from collections import Counter
from itertools import combinations
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OPTIONS = "abcde"


def read_rows(path):
    rows = [tuple(line.split("\t")) for line in path.read_text(encoding="ascii").splitlines()]
    if not rows or len(set(rows)) != len(rows):
        raise ValueError("empty table or duplicate rows")
    for row in rows:
        if len(row) != 9 or row == ("-",)*9:
            raise ValueError("expected a nonempty profile on nine IDs")
        if any(v != "-" and "".join(sorted(v)) != OPTIONS for v in row):
            raise ValueError("invalid linear order")
    return rows


def premises(rows):
    domains = []
    for row in rows:
        voters = [v for v in row if v != "-"]
        cw = {a for a in OPTIONS if all(2*sum(v.index(a)<v.index(b) for v in voters)>len(voters)
                                       for b in OPTIONS if b != a)}
        domains.append(cw or set(OPTIONS))
    edges = []
    for i,j in combinations(range(len(rows)),2):
        diff = [(a,b) for a,b in zip(rows[i],rows[j]) if a!=b]
        if len(diff)==1:
            a,b = diff[0]
            if a=="-": edges.append((i,j,b))
            if b=="-": edges.append((j,i,a))
    return domains, edges


def contradiction(domains, edges):
    for t in range(1,5*len(domains)+2):
        after = [s.copy() for s in domains]
        for i,j,v in edges:
            ok = [(a,b) for a in domains[i] for b in domains[j] if v.index(b)<=v.index(a)]
            after[i].intersection_update(a for a,b in ok)
            after[j].intersection_update(b for a,b in ok)
        empty = [k+1 for k,s in enumerate(after) if not s]
        if empty or after==domains:
            return t,empty
        domains = after
    raise ArithmeticError("finite-domain iteration failed")


def clauses(domains, edges):
    def lit(i,a): return 5*i+OPTIONS.index(a)+1
    formula = [tuple(lit(i,a) for a in sorted(d)) for i,d in enumerate(domains)]
    for i,j,v in edges:
        formula.extend((-lit(i,a),-lit(j,b)) for a,b in combinations(v,2))
    return formula


def audit_mus(path, formula, row_count):
    lines = path.read_text().splitlines()
    cs = []
    for line in lines[1:]:
        items = list(map(int,line.split()))
        if not items or items[-1]!=0 or 0 in items[:-1]: raise ValueError("bad CNF syntax")
        cs.append(tuple(items[:-1]))
    if lines[0] != f"p cnf {row_count*5} {len(cs)}" or not set(cs) <= set(formula) or len(cs)!=len(set(cs)):
        raise ValueError("invalid MUS or unjustified clause")
    models = path.with_suffix(".models").read_text().splitlines()
    if len(models)!=len(cs): raise ValueError("missing minimality witnesses")
    for i,bits in enumerate(models):
        if len(bits)!=row_count*5 or set(bits)-set("01"): raise ValueError("invalid model")
        failed = [j for j,c in enumerate(cs) if not any((bits[abs(l)-1]=="1") == (l>0) for l in c)]
        if failed != [i]: raise ValueError(f"bad deletion witness for clause {i+1}")
    print(f"All {len(cs)} MUS clauses follow from the named rows. Each single deletion has a checked model.")


def main():
    path = Path(sys.argv[1]) if len(sys.argv)>1 else HERE/"labelled_9.tsv"
    rows = read_rows(path)
    domains,edges = premises(rows)
    t,empty = contradiction(domains,edges)
    print("Profiles",len(rows),"sizes", dict(sorted(Counter(sum(v!="-" for v in r) for r in rows).items())),
          "CW rows",sum(len(d)==1 for d in domains),"edges",len(edges),"round",t,"empty TSV rows",empty)
    if not empty: raise ValueError("no contradiction")
    if len(sys.argv)==1:
        audit_mus(HERE/"named_mus.cnf",clauses(domains,edges),len(rows))
        outcomes=(HERE/"row_deletions.txt").read_text().splitlines()
        if len(outcomes)!=len(rows): raise ValueError("missing row deletion witnesses")
        for omit,winner in enumerate(outcomes):
            if len(winner)!=len(rows) or winner[omit]!="-": raise ValueError("incorrect row deletion")
            if any(winner[i] not in d for i,d in enumerate(domains) if i!=omit): raise ValueError("incorrect winner")
            if any(v.index(winner[j])>v.index(winner[i]) for i,j,v in edges if omit not in (i,j)):
                raise ValueError("participation violation")
        print(f"All {len(rows)} single-row deletions have checked winner assignments.")

if __name__ == "__main__":
    main()

