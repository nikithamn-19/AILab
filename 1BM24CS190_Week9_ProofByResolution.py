def is_var(t):
    return isinstance(t, str) and len(t) == 1 and t.islower()

def parse_lit(s):
    s = s.strip()
    neg = s.startswith(("¬", "~", "-"))
    if neg:
        s = s[1:].strip()
    pred, rest = s.split("(", 1)
    args = [a.strip() for a in rest[:-1].split(",") if a.strip()]
    return (pred.strip(), tuple(args), neg)

def fmt_lit(lit):
    pred, args, neg = lit
    return f"{'¬' if neg else ''}{pred}({', '.join(args)})"

def fmt_clause(lits):
    return "{ }" if not lits else " V ".join(fmt_lit(x) for x in lits)

def subst_lit(lit, sub):
    pred, args, neg = lit
    out = []
    for a in args:
        while is_var(a) and a in sub:
            a = sub[a]
        out.append(a)
    return (pred, tuple(out), neg)

def unify(l1, l2):
    p1, a1, n1 = l1
    p2, a2, n2 = l2
    if p1 != p2 or n1 == n2 or len(a1) != len(a2):
        return None
    sub = {}
    for x, y in zip(a1, a2):
        while is_var(x) and x in sub:
            x = sub[x]
        while is_var(y) and y in sub:
            y = sub[y]
        if x == y:
continue
        if is_var(x):
            sub[x] = y
        elif is_var(y):
            sub[y] = x
        else:
            return None
    return sub

def resolve(c1, c2):
    for i, l1 in enumerate(c1):
        for j, l2 in enumerate(c2):
            sub = unify(l1, l2)
            if sub is not None:
                rem = [subst_lit(x, sub) for k, x in enumerate(c1) if k != i] + [
                    subst_lit(x, sub) for k, x in enumerate(c2) if k != j
                ]
                dedup = []
                for x in rem:
                    if x not in dedup:
                        dedup.append(x)
                return dedup, sub
    return None, None

DEFAULT_STMTS = [
    ("a", "¬food(x) V likes(John, x)"),
    ("b", "food(Apple)"),
    ("c", "food(vegetables)"),
    ("d", "¬eats(y, z) V killed(y) V food(z)"),
    ("e", "eats(Anil, Peanuts)"),
    ("f", "alive(Anil)"),
    ("g", "¬eats(Anil, w) V eats(Harry, w)"),
    ("h", "killed(g) V alive(g)"),
    ("i", "¬alive(k) V ¬killed(k)"),
    ("j", "¬likes(John, Peanuts)"),
]

def main():
    print("Enter CNF clauses as 'label: clause' (blank line = defaults):")
    raw = []
    while True:
line = input("> ").strip()
        if not line:
            break
        lbl, body = line.split(":", 1)
        raw.append((lbl.strip(), body.strip()))

    stmts = raw if raw else DEFAULT_STMTS
    clauses = {lbl: [parse_lit(p) for p in body.split(" V ")] for lbl, body in stmts}

    print("\nInitial Statements:")
    for lbl, _ in stmts:
        print(f"  {lbl}. {fmt_clause(clauses[lbl])}")

    current_lbl = stmts[-1][0]
    labels_order = [lbl for lbl, _ in stmts]

    print("\nSteps:")
    step_no = 1
    while clauses[current_lbl]:
        curr = clauses[current_lbl]
        found = False
        for cand_lbl in labels_order:
            if cand_lbl == current_lbl:
                continue
            res, sub = resolve(curr, clauses[cand_lbl])
            if res is not None:
                r_lbl = f"R{step_no}"
                clauses[r_lbl] = res
                labels_order.append(r_lbl)
                u = f" {{{', '.join(f'{v}/{k}' for k, v in sub.items())}}}" if sub else ""
                print(
                    f"{step_no}) [{fmt_clause(curr)}] + [{fmt_clause(clauses[cand_lbl])}]"
                    f" -> {fmt_clause(res)}{u}"
                )
                current_lbl = r_lbl
                step_no += 1
                found = True
                break
        if not found:
            print("No further resolution possible.")
            return
print("=> { } Hence proved.")

if __name__ == "__main__":
    main()

