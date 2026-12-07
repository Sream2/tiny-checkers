import importlib.util, os, random
os.environ["MAKEFUN_ENV_URL"] = "x"
spec = importlib.util.spec_from_file_location("engine", "main.py")
eng = importlib.util.module_from_spec(spec)
spec.loader.exec_module(eng)
S, J, N, R = eng.STEP, eng.JUMP, eng.NAME, eng.RANK

def ref(sq, turn):
    mine = ("b", "B") if turn == 0 else ("w", "W")
    theirs = ("w", "W") if turn == 0 else ("b", "B")
    fwd = (0, 1) if turn == 0 else (2, 3)
    far = 7 if turn == 0 else 0
    caps = []

    def jumps(bd, s, p, path):
        ext = False
        for d in (0, 1, 2, 3) if p.isupper() else fwd:
            mid, land = S[s][d], J[s][d]
            if land >= 0 and bd[mid] in theirs and bd[land] == ".":
                ext = True
                nb = bd[:]
                nb[s] = nb[mid] = "."
                if not p.isupper() and R[land] == far:
                    caps.append(path + [land])
                else:
                    nb[land] = p
                    jumps(nb, land, p, path + [land])
        if not ext and len(path) > 1:
            caps.append(path)

    for s, p in enumerate(sq):
        if p in mine:
            jumps(sq, s, p, [s])
    return caps or [[s, S[s][d]] for s, p in enumerate(sq) if p in mine
                    for d in ((0, 1, 2, 3) if p.isupper() else fwd)
                    if S[s][d] >= 0 and sq[S[s][d]] == "."]

def text(p):
    return "".join(N[s] for s in p)

rng = random.Random(7)
for t in range(300):
    bm = sum(1 << i for i in range(12))
    wm = sum(1 << i for i in range(20, 32))
    bk = wk = turn = 0
    for _ in range(rng.randrange(50)):
        ms = eng.gen(bm, bk, wm, wk, turn)
        if not ms:
            break
        _, bm, bk, wm, wk, nc = rng.choice(ms)
        turn = 1 - turn
    sq = ["b" if (bm >> i) & 1 else "B" if (bk >> i) & 1 else "w" if (wm >> i) & 1 else "W" if (wk >> i) & 1 else "." for i in range(32)]
    assert sorted(text(m[0]) for m in eng.gen(bm, bk, wm, wk, turn)) == sorted(text(p) for p in ref(sq, turn)), t
print("PASS")
